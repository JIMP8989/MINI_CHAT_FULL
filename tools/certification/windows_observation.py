"""Native Windows observation helpers; no system settings or trust bypass."""
from __future__ import annotations

import base64
import ctypes
import os
import pathlib
import re
import socket
import struct
import subprocess
import time
from ctypes import wintypes


class AdmissionBlocked(RuntimeError):
    """An unmet resource prerequisite, not a failed inference."""


def windows_ps_environment(source=None):
    """Do not inherit the PS7 module path into Windows PowerShell 5.1."""
    env = {k.upper(): v for k, v in (os.environ if source is None else source).items()}
    if not env.get("SYSTEMROOT"):
        raise RuntimeError("SYSTEMROOT missing from Windows environment")
    root = pathlib.Path(env["SYSTEMROOT"])
    home = root / "System32/WindowsPowerShell/v1.0"
    env["PSMODULEPATH"] = str(home / "Modules")
    return home / "powershell.exe", env


def checked_capture(args, *, env=None, cwd=None, timeout=90, log=None):
    """Retain both output streams before raising; never log environment/secrets."""
    result = subprocess.run([str(x) for x in args], env=env, cwd=cwd,
                            capture_output=True, timeout=timeout)
    stdout = result.stdout.decode("utf-8", errors="replace")
    stderr = result.stderr.decode("utf-8", errors="replace")
    if log is not None:
        with log.open("x", encoding="utf-8") as stream:
            stream.write(f"exit_code={result.returncode}\n--- stdout ---\n{stdout}\n--- stderr ---\n{stderr}")
    if result.returncode:
        detail = (stderr.strip() or stdout.strip() or "no output")[-700:]
        raise RuntimeError(f"{pathlib.Path(args[0]).name} exit {result.returncode}: {detail}")
    return stdout, stderr


def windows_ps_command(code, *, timeout=20, log=None):
    exe, env = windows_ps_environment()
    # EncodedCommand preserves Unicode. It does not change execution policy.
    prefix = "$ErrorActionPreference='Stop';[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false);"
    encoded = base64.b64encode((prefix + code).encode("utf-16-le")).decode("ascii")
    stdout, _ = checked_capture([exe, "-NoProfile", "-NonInteractive", "-EncodedCommand", encoded],
                                env=env, timeout=timeout, log=log)
    return stdout.strip()


def validate_nvidia_signature(record):
    """Windows catalog trust is legitimate; bind it to signed NVIDIA file metadata."""
    if not isinstance(record, dict):
        raise ValueError("invalid NVIDIA signature record")
    if record.get("status") != "Valid":
        raise RuntimeError("NVIDIA utility Authenticode status: " + str(record.get("status")))
    subject = str(record.get("subject", ""))
    # Known publisher distinguished names; never match an arbitrary substring.
    fields = [part.strip().casefold() for part in subject.split(",")]
    cn = [v[3:] for v in fields if v.startswith("cn=")]
    org = [v[2:] for v in fields if v.startswith("o=")]
    if cn == ["nvidia corporation"] and org == ["nvidia corporation"]:
        signer = "NVIDIA_AUTHENTICODE"
    elif cn == ["microsoft windows hardware compatibility publisher"] and org == ["microsoft corporation"]:
        signer = "MICROSOFT_HARDWARE_COMPATIBILITY"
    else:
        raise RuntimeError("Valid signature but unapproved NVIDIA utility publisher: " + subject[:200])
    company = str(record.get("company", "")).strip().casefold()
    original = str(record.get("original_filename", "")).strip().casefold()
    internal = str(record.get("internal_name", "")).strip().casefold()
    # Version resources belong to the exact authenticated PE file. Require vendor
    # and executable identity, not merely a Microsoft signature or a filename.
    names = {"nvidia-smi", "nvidia-smi.exe"}
    if company not in {"nvidia corporation", "nvidia"}:
        raise RuntimeError("Signed utility does not identify NVIDIA as company: " + company[:100])
    if ((original and original not in names) or (internal and internal not in names)
            or (original not in names and internal not in names)):
        raise RuntimeError("Signed utility executable identity not confirmed: " + repr((original, internal))[:160])
    return signer


def native_cuda_inventory(cuda_bin, directory, env, out, expected_server, backend_sha):
    """Inspect the exact CUDA 12 toolkit and DLL directly, without PowerShell."""
    from evidence import digest
    nvcc, cuobjdump = (cuda_bin / name for name in ("nvcc.exe", "cuobjdump.exe"))
    for exe in (nvcc, cuobjdump):
        if not exe.is_file() or exe.is_symlink() or getattr(exe.lstat(), "st_file_attributes", 0) & 0x400:
            raise ValueError("missing or redirected CUDA tool: " + exe.name)
    tool_env = dict(env)
    system = pathlib.Path(env["SystemRoot"])
    tool_env["PATH"] = os.pathsep.join(map(str, (cuda_bin, system/"System32", system)))
    versions = []
    for exe in (nvcc, cuobjdump):
        stdout, stderr = checked_capture([exe, "--version"], env=tool_env, cwd=cuda_bin,
                                         log=out / (exe.stem + "-version.log"))
        version = stdout + stderr
        match = re.search(r"release\s+(12\.\d+)\b", version)
        if not match:
            raise ValueError("CUDA 12.x required: " + exe.name)
        versions.append(match.group(1))
    if versions[0] != versions[1]:
        raise ValueError("CUDA toolkit versions disagree")
    backend, server = directory / "ggml-cuda.dll", directory / "llama-server.exe"
    if digest(backend) != backend_sha or digest(server) != expected_server:
        raise ValueError("runtime changed before static inspection")
    stdout, stderr = checked_capture([cuobjdump, "--list-elf", backend.name], env=tool_env, cwd=directory,
                                    timeout=120, log=out / "cuobjdump-sm61.log")
    if not re.search(r"\bsm_61\b", stdout):
        # Some cuobjdump filenames use underscore before sm_61; use digit/letter boundary instead.
        if not re.search(r"(?<![A-Za-z0-9])sm_61(?![0-9A-Za-z])", stdout):
            raise ValueError("native SM61 ELF object not confirmed in exact CUDA DLL")
    if digest(backend) != backend_sha or digest(server) != expected_server:
        raise ValueError("runtime changed during static inspection")
    return {"status": "SM61_OBJECT_PRESENT", "backend_sha256": backend_sha,
            "server_sha256": expected_server, "cuda_toolkit": versions[0],
            "scope": "static inspection only; not physical CUDA inference"}


def tcp_table_owns(raw, port, pid):
    """MIB_TCPTABLE_OWNER_PID, little-endian Win32 DWORDs, IPv4 listener only."""
    if len(raw) < 4:
        raise ValueError("TCP table truncated")
    count, = struct.unpack_from("<I", raw)
    if count > (len(raw) - 4) // 24:
        raise ValueError("TCP rows truncated")
    found = False
    for state, addr, local_port, _, _, owner in struct.iter_unpack("<6I", raw[4:4+24*count]):
        if socket.ntohs(local_port & 0xffff) != port:
            continue
        if addr not in (0, 0x0100007f):
            continue
        if state != 2 or addr != 0x0100007f or owner != pid or found:
            raise RuntimeError("unexpected listener for owned loopback port")
        found = True
    return found


def owns_loopback(port, pid):
    """Same IPv4 ownership contract as production Rust, without CIM/PowerShell."""
    api = ctypes.WinDLL("iphlpapi", use_last_error=True).GetExtendedTcpTable
    api.argtypes = [ctypes.c_void_p, ctypes.POINTER(wintypes.DWORD), wintypes.BOOL,
                    wintypes.DWORD, ctypes.c_int, wintypes.DWORD]
    api.restype = wintypes.DWORD
    size = wintypes.DWORD(0)
    if api(None, ctypes.byref(size), False, 2, 3, 0) != 122:
        raise RuntimeError("IPv4 listener table sizing failed")
    for _ in range(3):
        if not 4 <= size.value <= 8*1024*1024:
            raise RuntimeError("invalid listener table size")
        buffer = ctypes.create_string_buffer(size.value)
        status = api(buffer, ctypes.byref(size), False, 2, 3, 0)
        if status == 122:
            continue
        if status != 0 or not 4 <= size.value <= len(buffer):
            raise RuntimeError(f"IPv4 listener table failed: {status}")
        return tcp_table_owns(buffer.raw[:size.value], port, pid)
    raise RuntimeError("listener table repeatedly changed")


def check_memory(row, minimum=4096):
    available, commit = row["ram_available_mib"], row["commit_available_mib"]
    if min(available, commit) < minimum:
        raise AdmissionBlocked(f"RAM available={available} MiB; commit available={commit} MiB; minimum={minimum} MiB each")
    return row


def wait_memory(read, *, seconds=0, emit=lambda row: None, clock=time.monotonic, sleep=time.sleep):
    if type(seconds) is not int or not 0 <= seconds <= 300:
        raise ValueError("memory wait must be 0..300 seconds")
    deadline = clock() + seconds
    while True:
        row = read()
        emit(row)
        try:
            return check_memory(row)
        except AdmissionBlocked:
            remaining = deadline - clock()
            if remaining <= 0:
                raise
            sleep(min(5, remaining))
