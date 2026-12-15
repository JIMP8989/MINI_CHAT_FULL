import pathlib
import os
import sys
import socket
import struct
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools/certification"))
import windows_observation as obs


class WindowsObservationTests(unittest.TestCase):
    def test_powershell_module_isolation(self):
        source = {"SystemRoot": "C:/Windows", "PSMODULEPATH": "wrong", "TEMP": "keep"}
        exe, env = obs.windows_ps_environment(source)
        self.assertEqual(exe.name, "powershell.exe")
        self.assertTrue(env["PSMODULEPATH"].replace("\\", "/").endswith("WindowsPowerShell/v1.0/Modules"))
        self.assertNotIn("PSModulePath", env)
        self.assertEqual(source["PSMODULEPATH"], "wrong")
        self.assertEqual(env["TEMP"], "keep")

    def test_windows_environ_uppercase_and_mixed_case(self):
        for key in ("SYSTEMROOT", "SystemRoot", "systemroot"):
            source = {key: "C:/Windows", "PsModulePath": "wrong"}
            exe, env = obs.windows_ps_environment(source)
            self.assertEqual(env["SYSTEMROOT"], "C:/Windows")
            self.assertEqual(set(env), {"SYSTEMROOT", "PSMODULEPATH"})
            self.assertEqual(exe.name, "powershell.exe")
        with self.assertRaisesRegex(RuntimeError, "SYSTEMROOT missing"):
            obs.windows_ps_environment({})

    @unittest.skipUnless(os.name == "nt", "native Windows environment")
    def test_actual_windows_environment(self):
        exe, env = obs.windows_ps_environment()
        self.assertTrue(exe.is_file())
        self.assertEqual(env["SYSTEMROOT"], os.environ["SYSTEMROOT"])
        self.assertEqual(obs.windows_ps_command("'MCF_PS_ENV_OK'"), "MCF_PS_ENV_OK")

    def test_nvidia_whcp_catalog_identity(self):
        # Reproduces the operator's actual Valid WHCP subject.
        record = {"status":"Valid",
            "subject":"CN=Microsoft Windows Hardware Compatibility Publisher, O=Microsoft Corporation, L=Redmond, S=Washington, C=US",
            "company":"NVIDIA Corporation", "original_filename":"nvidia-smi.exe", "signature_type":"Catalog"}
        self.assertEqual(obs.validate_nvidia_signature(record), "MICROSOFT_HARDWARE_COMPATIBILITY")
        self.assertEqual(obs.validate_nvidia_signature({**record,
            "subject":"CN=NVIDIA Corporation, O=NVIDIA Corporation, C=US"}), "NVIDIA_AUTHENTICODE")
        self.assertEqual(obs.validate_nvidia_signature({**record, "original_filename":"",
            "internal_name":"nvidia-smi"}), "MICROSOFT_HARDWARE_COMPATIBILITY")

    def test_nvidia_signature_rejects_untrusted_or_wrong_file(self):
        good = {"status":"Valid", "subject":"CN=Microsoft Windows Hardware Compatibility Publisher, O=Microsoft Corporation",
                "company":"NVIDIA Corporation", "original_filename":"nvidia-smi.exe"}
        for change in ({"status":"NotSigned"}, {"status":"HashMismatch"}, {"status":"UnknownError"},
                       {"subject":"CN=Microsoft Corporation, O=Microsoft Corporation"},
                       {"subject":"CN=Fake NVIDIA Corporation, O=NVIDIA Corporation"},
                       {"subject":"CN=Microsoft Windows Hardware Compatibility Publisher, O=Other"},
                       {"company":"Microsoft Corporation"}, {"company":""},
                       {"original_filename":"other.exe", "internal_name":"nvidia-smi"},
                       {"original_filename":""}):
            with self.subTest(change=change), self.assertRaises(RuntimeError):
                obs.validate_nvidia_signature({**good, **change})

    def test_capture_retains_failed_stderr(self):
        from subprocess import CompletedProcess
        with tempfile.TemporaryDirectory() as folder:
            log = pathlib.Path(folder) / "error.log"
            with patch.object(obs.subprocess, "run", return_value=CompletedProcess([], 7, b"out", b"specific failure")):
                with self.assertRaisesRegex(RuntimeError, "specific failure"):
                    obs.checked_capture(["tool.exe"], log=log)
            self.assertIn("exit_code=7", log.read_text(encoding="utf-8"))
            self.assertIn("specific failure", log.read_text(encoding="utf-8"))

    def test_tcp_owner_fail_closed(self):
        def table(*rows):
            return struct.pack("<I", len(rows)) + b"".join(struct.pack("<6I", *row) for row in rows)
        row = (2, 0x0100007f, socket.htons(8080), 0, 0, 42)
        self.assertTrue(obs.tcp_table_owns(table(row), 8080, 42))
        self.assertFalse(obs.tcp_table_owns(table(row), 8081, 42))
        for bad in (table(row), table(row, row), table((2, 0, row[2], 0, 0, 42))):
            with self.assertRaises(RuntimeError):
                obs.tcp_table_owns(bad, 8080, 99 if bad == table(row) else 42)
        with self.assertRaises(ValueError):
            obs.tcp_table_owns(table(row)[:-1], 8080, 42)

    @unittest.skipUnless(os.name == "nt", "native Windows TCP table")
    def test_actual_windows_listener(self):
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            sock.listen(1)
            port = sock.getsockname()[1]
            self.assertTrue(obs.owns_loopback(port, os.getpid()))
            with self.assertRaises(RuntimeError):
                obs.owns_loopback(port, 0)

    def test_memory_both_reserves_and_bounded_wait(self):
        low = {"ram_available_mib": 4000, "commit_available_mib": 9000}
        good = {"ram_available_mib": 4096, "commit_available_mib": 4096}
        with self.assertRaisesRegex(obs.AdmissionBlocked, "4000 MiB"):
            obs.check_memory(low)
        with self.assertRaises(obs.AdmissionBlocked):
            obs.check_memory({"ram_available_mib": 8000, "commit_available_mib": 4095})
        rows = iter((low, good))
        seen = []
        self.assertEqual(obs.wait_memory(lambda: next(rows), seconds=5, emit=seen.append,
                                        clock=lambda: 0, sleep=lambda _: None), good)
        self.assertEqual(seen, [low, good])
        with self.assertRaises(obs.AdmissionBlocked):
            obs.wait_memory(lambda: low, seconds=0)
        with self.assertRaises(ValueError):
            obs.wait_memory(lambda: good, seconds=301)

    def test_cuda_direct_tool_and_native_object(self):
        from evidence import digest
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            cuda, runtime, out = (root / n for n in ("cuda", "runtime", "out"))
            for folder in (cuda, runtime, out):
                folder.mkdir()
            for path in (cuda/"nvcc.exe", cuda/"cuobjdump.exe", runtime/"llama-server.exe", runtime/"ggml-cuda.dll"):
                path.write_bytes(path.name.encode())
            server, backend = (digest(runtime / n) for n in ("llama-server.exe", "ggml-cuda.dll"))
            env = {"SystemRoot": "C:/Windows"}
            calls = []
            def capture(args, **kwargs):
                calls.append((args, kwargs))
                return ("ELF file 1: kernel.sm_61.cubin", "") if args[1] == "--list-elf" else ("release 12.9, V12.9.86", "")
            with patch.object(obs, "checked_capture", side_effect=capture):
                result = obs.native_cuda_inventory(cuda, runtime, env, out, server, backend)
            self.assertEqual(result["status"], "SM61_OBJECT_PRESENT")
            self.assertEqual(calls[-1][0][-1], "ggml-cuda.dll")
            self.assertEqual(calls[-1][1]["cwd"], runtime)
            with patch.object(obs, "checked_capture", side_effect=lambda args, **kw: ("ELF file: sm_610.cubin", "") if args[1] == "--list-elf" else ("release 12.9, V12.9", "")):
                with self.assertRaisesRegex(ValueError, "SM61"):
                    obs.native_cuda_inventory(cuda, runtime, env, out, server, backend)


if __name__ == "__main__":
    unittest.main()
