"""Read-only NVIDIA catalog proof. No driver installation or trust override.

The alternative requires the active display INF, its OS-mapped DriverStore
package and explicit SignTool membership checks. It never accepts an R4 JSON
receipt, a basename, or an asserted hash as proof of signature membership.
"""
from __future__ import annotations

import ctypes
from ctypes import wintypes
import json
import os
from pathlib import Path
import re

from evidence import digest, plain_path
from windows_observation import AdmissionBlocked, checked_capture, windows_ps_command

WHCP = "microsoft windows hardware compatibility publisher"


def publisher(record, names):
    """Match the expected common name and organization, not a substring."""
    fields = [part.strip().casefold() for part in str(record.get("subject", "")).split(",")]
    cn = [part[3:] for part in fields if part.startswith("cn=")]
    org = [part[2:] for part in fields if part.startswith("o=")]
    return (record.get("status") == "Valid" and len(cn) == 1
            and cn[0] in names and org == ["microsoft corporation"])


def metadata_version(record):
    """Validate the narrow WHCP catalog case before invoking additional tools."""
    if not isinstance(record, dict) or not publisher(record, {WHCP}):
        raise RuntimeError("unapproved catalog publisher")
    if record.get("signature_type") != "Catalog":
        raise RuntimeError("catalog signature required")
    if any(record.get(key) != "" for key in ("original_filename", "internal_name")):
        raise RuntimeError("catalog alternative requires both optional PE names empty")
    if str(record.get("company", "")).strip().casefold() != "nvidia corporation":
        raise RuntimeError("unexpected NVIDIA company")
    match = re.fullmatch(r"NVIDIA-SMI ([0-9]{3,4}\.[0-9]{2})", str(record.get("product", "")), re.I)
    if not match or record.get("description") != record.get("product"):
        raise RuntimeError("NVIDIA-SMI product/description mismatch")
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+){3}", str(record.get("file_version", ""))):
        raise RuntimeError("invalid PE file version")
    if not re.fullmatch(r"[0-9A-Fa-f]{40}", str(record.get("thumbprint", ""))):
        raise RuntimeError("missing signer thumbprint")
    return match.group(1)


def active_driver(rows, record):
    """Use structured WMI properties, independent of localized PnPUtil output."""
    if not isinstance(rows, list):
        raise RuntimeError("display driver inventory not an array")
    matches = [r for r in rows if isinstance(r, dict)
               and r.get("DeviceName") == "NVIDIA GeForce GTX 1050"]
    if len(matches) != 1:
        raise RuntimeError("exactly one target display driver required")
    row = matches[0]
    if (row.get("IsSigned") is not True
            or str(row.get("DriverProviderName", "")).casefold() not in {"nvidia", "nvidia corporation"}
            or not re.fullmatch(r"oem[0-9]+\.inf", str(row.get("InfName", "")), re.I)
            or not re.fullmatch(r"[0-9]+(?:\.[0-9]+){3}", str(row.get("DriverVersion", "")))):
        raise RuntimeError("target signed OEM display package not established")
    if row["DriverVersion"].split(".")[-2:] != record["file_version"].split(".")[-2:]:
        raise RuntimeError("PE and display driver versions disagree")
    return row


def regular(path):
    """Reuse the existing reparse-point guard before reading each file."""
    path = plain_path(path)
    if not path.is_file():
        raise RuntimeError("required ordinary file missing: " + path.name)
    return path


def driverstore_inf(system, published):
    """Ask SetupAPI for the package corresponding to the installed OEM INF."""
    path = regular(system / "INF" / published)
    dll = ctypes.WinDLL(str(regular(system / "System32/setupapi.dll")), use_last_error=True)
    api = dll.SetupGetInfDriverStoreLocationW
    api.argtypes = [wintypes.LPCWSTR, ctypes.c_void_p, wintypes.LPCWSTR,
                    wintypes.LPWSTR, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD)]
    api.restype = wintypes.BOOL
    buffer = ctypes.create_unicode_buffer(32768)
    required = wintypes.DWORD()
    if not api(str(path), None, None, buffer, len(buffer), ctypes.byref(required)):
        raise AdmissionBlocked("SetupGetInfDriverStoreLocationW failed: " + str(ctypes.get_last_error()))
    inf = regular(Path(buffer.value))
    root = plain_path(system / "System32/DriverStore/FileRepository")
    if (inf.parent.parent != root or not re.fullmatch(r"nv[^\\/]*\.inf_amd64_[0-9a-f]+", inf.parent.name, re.I)
            or not re.fullmatch(r"nv[^\\/]*\.inf", inf.name, re.I)
            or not inf.parent.name.casefold().startswith(inf.name.casefold() + "_amd64_")):
        raise RuntimeError("unexpected DriverStore INF location")
    if digest(path) != digest(inf):
        raise RuntimeError("published and DriverStore INF bytes differ")
    return inf


def catalog_name(raw, driver_version, *, ansi_encoding=None):
    """Read [Version] with Windows INF encoding rules; never replace invalid bytes.

    Microsoft documents ANSI and UTF-16 LE INF files. On Windows use the
    native ANSI code page (mbcs), not an assumed UTF-8 encoding. The optional
    encoding is only a test seam; live callers always use the OS code page.
    """
    if len(raw) > 4 * 1024 * 1024:
        raise RuntimeError("INF exceeds review limit")
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        text = raw.decode("utf-16", errors="strict")
    elif raw.startswith(b"\xef\xbb\xbf"):
        text = raw.decode("utf-8-sig", errors="strict")
    else:
        text = raw.decode(ansi_encoding or ("mbcs" if os.name == "nt" else "ascii"), errors="strict")
    if "\x00" in text:
        raise RuntimeError("invalid NUL in INF")
    values = {}
    inside = False
    seen = False
    for line in text.splitlines():
        line = line.split(";", 1)[0].strip()
        if line.startswith("[") and line.endswith("]"):
            inside = line.casefold() == "[version]"
            if inside and seen:
                raise RuntimeError("duplicate INF Version section")
            seen = seen or inside
        elif inside and "=" in line:
            key, value = (part.strip() for part in line.split("=", 1))
            key = key.casefold()
            if key in {"catalogfile", "catalogfile.ntamd64", "classguid", "driverver"}:
                if key in values:
                    raise RuntimeError("ambiguous INF Version directive")
                values[key] = value.strip('"')
    if (values.get("classguid", "").casefold() != "{4d36e968-e325-11ce-bfc1-08002be10318}"
            or values.get("driverver", "").split(",")[-1].strip() != driver_version):
        raise RuntimeError("INF class or driver version mismatch")
    name = values.get("catalogfile.ntamd64", values.get("catalogfile", ""))
    if not re.fullmatch(r"[A-Za-z0-9_.-]+\.cat", name, re.I):
        raise RuntimeError("invalid or absent x64 catalog filename")
    return name


def signature(path, log):
    """Get Windows trust result for the exact path, not a PATH lookup."""
    quoted = str(path).replace("'", "''")
    return json.loads(windows_ps_command(
        "Import-Module Microsoft.PowerShell.Security -ErrorAction Stop;"
        f"$s=Get-AuthenticodeSignature -LiteralPath '{quoted}';"
        "[ordered]@{status=[string]$s.Status;subject=[string]$s.SignerCertificate.Subject;"
        "thumbprint=[string]$s.SignerCertificate.Thumbprint}|ConvertTo-Json -Compress", log=log))


def sdk_signtool():
    """Discover an existing x64 Windows SDK tool only; never download/install."""
    root = os.environ.get("ProgramFiles(x86)")
    if not root:
        raise AdmissionBlocked("Windows SDK root unavailable")
    folder = Path(root) / "Windows Kits/10/bin"
    if not folder.is_dir():
        raise AdmissionBlocked("Windows SDK SignTool not installed")
    folder = plain_path(folder)
    candidates = []
    for item in folder.iterdir():
        if re.fullmatch(r"[0-9]+(?:\.[0-9]+){3}", item.name):
            tool = item / "x64/signtool.exe"
            if tool.is_file():
                candidates.append((tuple(map(int, item.name.split("."))), tool))
    if not candidates:
        raise AdmissionBlocked("existing x64 Windows SDK SignTool not found")
    return regular(max(candidates, key=lambda row: row[0])[1])


def verify_catalog_package(path, record, log=None):
    """Require live signed catalog proof for both the INF and exact utility.

    The existing Windows trust store remains the authority. This additional
    branch cannot be satisfied by metadata or a previously saved receipt.
    """
    version = metadata_version(record)
    system = plain_path(Path(os.environ["SystemRoot"]))
    path = regular(path)
    if path != system / "System32/nvidia-smi.exe":
        raise RuntimeError("catalog alternative requires the fixed System32 utility")
    def log_for(name):
        return None if log is None else log.with_name("nvidia-catalog-" + name + ".log")

    before = digest(path)
    rows = json.loads(windows_ps_command(
        "Import-Module CimCmdlets -ErrorAction Stop;"
        "$r=@(Get-CimInstance -ClassName Win32_PnPSignedDriver -Filter \"DeviceClass='DISPLAY'\" |"
        " Select-Object DeviceName,DriverProviderName,DriverVersion,InfName,IsSigned);"
        "ConvertTo-Json -InputObject $r -Compress", timeout=45, log=log_for("display")))
    driver = active_driver(rows, record)
    inf = driverstore_inf(system, driver["InfName"])
    copy = regular(inf.parent / "nvidia-smi.exe")
    if digest(copy) != before:
        raise RuntimeError("DriverStore utility differs from System32")
    inf_hash = digest(inf)
    cat = regular(inf.parent / catalog_name(inf.read_bytes(), driver["DriverVersion"]))
    cat_hash = digest(cat)
    cat_sig = signature(cat, log_for("signature"))
    if (not publisher(cat_sig, {WHCP})
            or str(cat_sig.get("thumbprint", "")).casefold() != record["thumbprint"].casefold()):
        raise RuntimeError("specific catalog signer does not match utility catalog signer")
    tool = sdk_signtool()
    tool_hash = digest(tool)
    if not publisher(signature(tool, log_for("sdk-signature")), {"microsoft corporation", "microsoft windows"}):
        raise RuntimeError("Windows SDK SignTool publisher not established")
    env = {k.upper(): v for k, v in os.environ.items()}
    env["PATH"] = os.pathsep.join(map(str, (tool.parent, system / "System32", system)))
    # SignTool verify /pa /c checks membership AND trust. Any nonzero exit,
    # including warning exit 2, is rejected by checked_capture.
    for label, args in (("trust", [tool, "verify", "/pa", "/v", cat]),
                        ("inf", [tool, "verify", "/pa", "/v", "/c", cat, inf]),
                        ("utility", [tool, "verify", "/pa", "/v", "/c", cat, path])):
        if digest(regular(tool)) != tool_hash:
            raise RuntimeError("SignTool changed during verification")
        checked_capture(args, env=env, cwd=tool.parent, timeout=90, log=log_for(label))
    for item, expected in ((path, before), (copy, before), (inf, inf_hash),
                           (cat, cat_hash), (tool, tool_hash)):
        if digest(regular(item)) != expected:
            raise RuntimeError("catalog proof input changed: " + item.name)
    return {"policy": "WHCP_EXPLICIT_CATALOG_MEMBERSHIP", "driver_version": driver["DriverVersion"],
            "smi_version": version, "published_inf": driver["InfName"], "driverstore_inf": str(inf),
            "inf_sha256": inf_hash, "catalog": str(cat), "catalog_sha256": cat_hash,
            "utility_sha256": before, "signtool_sha256": tool_hash, "catalog_signer": cat_sig,
            "scope": "live Windows trust and membership checks, not inference or certification"}
