import contextlib
import hashlib
import io
import json
import pathlib
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'tools'))
import assemble_local as a


def fixture(path, marker=0):
    data = bytearray(70)
    data[:2] = b'MZ'
    data[8] = marker
    struct.pack_into('<I', data, 60, 64)
    data[64:70] = b'PE\0\0\x64\x86'
    path.write_bytes(data)
    return {'bytes': len(data), 'sha256': a.digest(path)}


class AssemblyTests(unittest.TestCase):
    def test_plan_inert(self):
        with patch.object(a, 'assemble', side_effect=AssertionError), contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(a.main([]), 0)
        self.assertEqual(json.loads(out.getvalue())['scope'], 'PLAN_ONLY')

    def test_receipt_exact_and_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / 'receipt.json'
            path.write_bytes(b'{"x": 1}')
            expected = a.digest(path)
            self.assertEqual(a.exact_json(path, expected), {'x': 1})
            path.write_bytes(b'{"x": 1,"x":2}')
            with self.assertRaisesRegex(ValueError, 'mismatch'):
                a.exact_json(path, expected)
            with self.assertRaisesRegex(ValueError, 'duplicate'):
                a.exact_json(path, a.digest(path))

    def test_exact_copy_and_modified_binary(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            source = root / 'bin'
            source.mkdir()
            rows = {name: fixture(source / name, i) for i, name in enumerate(('llama-server.exe', 'ggml-base.dll'))}
            server = rows['llama-server.exe']['sha256']
            record = {'server_sha256': server, 'files': rows}
            result = a.copy_observed(source, root / 'copy', record, server)
            self.assertEqual(len(result), 2)
            self.assertEqual(a.digest(root / 'copy/ggml-base.dll'), rows['ggml-base.dll']['sha256'])
            fixture(source / 'ggml-base.dll', 99)
            with self.assertRaisesRegex(ValueError, 'changed'):
                a.copy_observed(source, root / 'modified', record, server)
            fixture(source / 'extra.dll')
            with self.assertRaisesRegex(ValueError, 'inventory differs'):
                a.copy_observed(source, root / 'extra', record, server)

    def test_ambiguous_and_traversal_names(self):
        row = {'bytes': 70, 'sha256': 'a' * 64}
        record = {'server_sha256': 'a' * 64, 'files': {'llama-server.exe': row}}
        for name in ('../extra.dll', 'x.ps1', 'LLAMA-SERVER.EXE'):
            with self.subTest(name=name), self.assertRaises(ValueError):
                a.reference_rows({**record, 'files': {**record['files'], name: row}}, 'a' * 64)
        with self.assertRaises(ValueError):
            a.reference_rows(record, 'b' * 64)

    def test_signature_protocol_separate_stdout_and_strict_fields(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            dll = root / "cuda.dll"
            fixture(dll)
            valid = {"status": "Valid", "subject": "CN=NVIDIA Corporation, O=NVIDIA Corporation",
                     "company": "NVIDIA Corporation", "version": "12.9"}
            with patch.object(a, "windows_ps_command", return_value=json.dumps(valid)) as capture:
                row = a.cuda_library(dll, root)
                self.assertEqual(row["signature"], valid)
                self.assertIn("Import-Module Microsoft.PowerShell.Security", capture.call_args.args[0])
                self.assertEqual(capture.call_args.kwargs["log"], root / "cuda.dll.signature.log")
            for invalid in ("", "#< CLIXML", "[]", json.dumps({**valid, "company": 42}),
                            json.dumps({**valid, "status": "NotSigned"}),
                            json.dumps({**valid, "subject": "CN=Other, O=Other"})):
                with self.subTest(invalid=invalid), patch.object(a, "windows_ps_command", return_value=invalid):
                    with self.assertRaises(ValueError):
                        a.cuda_library(dll, root)

    def test_require_gpu_prevents_desktop_work_on_failed_staging(self):
        from types import SimpleNamespace
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            receipt = root / "EVIDENCIAS" / "receipt"
            receipt.mkdir(parents=True)
            args = SimpleNamespace(expected_head="a"*64, receipt=receipt, require_gpu=True)
            with patch.object(a, "os", SimpleNamespace(name="nt", environ={})), \
                 patch.object(a, "ROOT", root), patch.object(a, "check_source"), \
                 patch.object(a.shutil, "disk_usage", return_value=SimpleNamespace(free=5*1024**3)), \
                 patch.object(a, "stage_profile", side_effect=[root, ValueError("signature invalid")]), \
                 patch.object(a, "desktop") as desktop, contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(a.assemble(args), 2)
                desktop.assert_not_called()
            report = json.loads(next((root/"EVIDENCIAS").glob("MCF_ENTREGA_*/RESULTADOS.json")).read_text())
            self.assertEqual(report["phases"]["gpu"]["status"], "INCOMPLETE")
            self.assertEqual(report["result"], "INCOMPLETE")

    def test_gpu_stage_and_dual_package_synthetic(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            receipt = root / 'receipt'
            receipt.mkdir()
            work = root / 'work'
            work.mkdir()
            (work / 'runtime').mkdir()
            out = root / 'out'
            out.mkdir()
            cuda = root / 'program/NVIDIA GPU Computing Toolkit/CUDA/v12.9/bin'
            cuda.mkdir(parents=True)
            receipts, servers = {}, {}
            for profile in ('cpu', 'gpu'):
                source = root / 'core' / f'build-ninja-{profile}' / 'bin'
                source.mkdir(parents=True)
                names = ['llama-server.exe', 'ggml-base.dll']
                if profile == 'gpu':
                    names.append('ggml-cuda.dll')
                rows = {name: fixture(source / name, i) for i, name in enumerate(names)}
                server = rows['llama-server.exe']['sha256']
                record = {'server_sha256': server, 'files': rows}
                if profile == 'gpu':
                    record['static_sm61'] = {'status': 'SM61_OBJECT_PRESENT', 'cuda_toolkit': '12.9', 'server_sha256': server, 'backend_sha256': rows['ggml-cuda.dll']['sha256']}
                path = receipt / f'inventory-{profile}.json'
                path.write_text(json.dumps(record), encoding='utf-8')
                receipts[profile], servers[profile] = a.digest(path), server
            for name in a.CUDA_DLLS:
                fixture(cuda / name)
            def signed(path, _out):
                return {'name': path.name, 'bytes': path.stat().st_size, 'sha256': a.digest(path), 'signature': {'status': 'Valid'}}
            with patch.multiple(a, ROOT=root, RECEIPTS=receipts, SERVERS=servers), patch.dict(a.os.environ, {'ProgramFiles': str(root/'program'), 'SYSTEMROOT': str(root/'windows')}), patch.object(a, 'cuda_library', side_effect=signed), patch.object(a, 'git', return_value=b'MIT fixture license'), patch.object(a, 'run', side_effect=[a.REVISION[:7], a.REVISION[:7], 'CUDA0 NVIDIA GeForce GTX 1050']):
                cpu = a.stage_profile('cpu', receipt, work, out)
                gpu = a.stage_profile('gpu', receipt, work, out)
            self.assertEqual(len(list(gpu.glob('*.dll'))), 5)
            exe = work / 'mini-chat-full.exe'
            fixture(exe)
            archive = out / 'candidate.zip'
            built = a.build(exe, cpu, gpu, archive, 'a' * 64)
            self.assertEqual(a.verify_candidate(archive, built['sha256'])['status'], 'MATCH')
            self.assertTrue((out / 'cuda-libraries.json').exists())


if __name__ == '__main__':
    unittest.main()
