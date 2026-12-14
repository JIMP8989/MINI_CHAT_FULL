import json,pathlib,struct,sys,tempfile,unittest,zipfile
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"tools"))
from package_release import build
from verify_runtime import entries
class PackageTests(unittest.TestCase):
    def fixture(self,d):
        p=pathlib.Path(d);cpu=p/"cpu";cpu.mkdir()
        b=bytearray(70);b[:2]=b"MZ";struct.pack_into("<I",b,60,64);b[64:70]=b"PE\0\0\x64\x86"
        exe=p/"mini.exe";exe.write_bytes(b);(cpu/"llama-server.exe").write_bytes(b)
        (cpu/"runtime-manifest.json").write_text(json.dumps({"schema":1,"files":entries(cpu)}))
        trusted=p/"trusted";trusted.mkdir();(trusted/"cpu.json").write_bytes((cpu/"runtime-manifest.json").read_bytes())
        return p,exe,cpu
    def test_repeatable(self):
        with tempfile.TemporaryDirectory() as d:
            p,e,c=self.fixture(d);a=build(e,c,None,p/"a.zip","a"*64);b=build(e,c,None,p/"b.zip","a"*64)
            self.assertEqual(a["sha256"],b["sha256"])
            with zipfile.ZipFile(p/"a.zip") as z:self.assertIn("INICIAR.cmd",z.namelist());self.assertIsNone(z.testzip())
    def test_notices_packaged_exactly(self):
        with tempfile.TemporaryDirectory() as d:
            p,e,c=self.fixture(d);build(e,c,None,p/"a.zip","a"*64)
            with zipfile.ZipFile(p/"a.zip") as z:
                expected=(pathlib.Path(__file__).resolve().parents[1]/"docs"/"THIRD_PARTY_NOTICES.md").read_bytes()
                self.assertEqual(z.read("THIRD_PARTY_NOTICES.md"),expected)
    def test_reject_mutation(self):
        with tempfile.TemporaryDirectory() as d:
            p,e,c=self.fixture(d);(c/"llama-server.exe").write_bytes(b"modified")
            with self.assertRaises(ValueError):build(e,c,None,p/"a.zip","a"*64)
            self.assertFalse((p/"a.zip").exists())
    def test_preserve_existing(self):
        with tempfile.TemporaryDirectory() as d:
            p,e,c=self.fixture(d);out=p/"a.zip";out.write_bytes(b"keep")
            with self.assertRaises(FileExistsError):build(e,c,None,out,"a"*64)
            self.assertEqual(out.read_bytes(),b"keep")

    def test_manifest_substitution_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p,e,c=self.fixture(d)
            b=bytearray((c/"llama-server.exe").read_bytes());b[8]=1;(c/"llama-server.exe").write_bytes(b)
            (c/"runtime-manifest.json").write_text(json.dumps({"schema":1,"files":entries(c)}))
            with self.assertRaises(ValueError):build(e,c,None,p/"a.zip","a"*64)
            self.assertFalse((p/"a.zip").exists())

    def test_independent_zip_verifier(self):
        from verify_candidate import verify_candidate
        with tempfile.TemporaryDirectory() as d:
            p,e,c=self.fixture(d);result=build(e,c,None,p/"a.zip","a"*64)
            self.assertEqual(verify_candidate(p/"a.zip",result["sha256"])["status"],"MATCH")
            with self.assertRaises(ValueError):verify_candidate(p/"a.zip","0"*64)
    def test_extra_zip_member_rejected(self):
        from verify_candidate import verify_candidate
        with tempfile.TemporaryDirectory() as d:
            p,e,c=self.fixture(d);build(e,c,None,p/"a.zip","a"*64)
            with zipfile.ZipFile(p/"a.zip","a") as z:z.writestr("unexpected.txt","bad")
            with self.assertRaises(ValueError):verify_candidate(p/"a.zip")

    def test_reviewed_linker_and_license_files_preserved(self):
        with tempfile.TemporaryDirectory() as d:
            p,e,c=self.fixture(d)
            for name in ["llama.lib","LICENSE-llama.cpp","ggml.pdb"]:(c/name).write_bytes(b"reviewed fixture")
            ref=json.dumps({"schema":1,"files":entries(c)})
            (c/"runtime-manifest.json").write_text(ref);(p/"trusted"/"cpu.json").write_text(ref)
            build(e,c,None,p/"a.zip","a"*64)
            with zipfile.ZipFile(p/"a.zip") as z:
                for name in ["llama.lib","LICENSE-llama.cpp","ggml.pdb"]:self.assertIn("runtime/cpu/"+name,z.namelist())
    def test_reviewed_model_not_packaged(self):
        with tempfile.TemporaryDirectory() as d:
            p,e,c=self.fixture(d);(c/"private.gguf").write_bytes(b"fixture")
            ref=json.dumps({"schema":1,"files":entries(c)})
            (c/"runtime-manifest.json").write_text(ref);(p/"trusted"/"cpu.json").write_text(ref)
            with self.assertRaisesRegex(ValueError,"forbidden runtime payload"):build(e,c,None,p/"a.zip","a"*64)

    def test_install_preserves_existing_directory(self):
        from install_candidate import install
        with tempfile.TemporaryDirectory() as d:
            p,e,c=self.fixture(d);z=p/"a.zip";result=build(e,c,None,z,"a"*64);dest=p/"existing";dest.mkdir();(dest/"keep").write_text("keep")
            with self.assertRaises(FileExistsError):install(z,dest,result["sha256"])
            self.assertEqual((dest/"keep").read_text(),"keep")
    def test_explicit_existing_guard_preserves_marker(self):
        from install_candidate import check_existing_guard
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d);dest=p/"existing";dest.mkdir();marker=dest/"keep";marker.write_text("keep")
            self.assertEqual(check_existing_guard(p/"unused.zip",dest,"a"*64)["status"],"EXISTING_VERSION_PRESERVED")
            self.assertEqual(marker.read_text(),"keep")
    def test_existing_guard_rejects_missing_destination(self):
        from install_candidate import check_existing_guard
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d);dest=p/"absent"
            with self.assertRaises(ValueError):check_existing_guard(p/"unused.zip",dest,"a"*64)
            self.assertFalse(dest.exists())
    @unittest.skipUnless(sys.platform=="win32","Windows installation")
    def test_install_verified_new_version(self):
        from install_candidate import install
        with tempfile.TemporaryDirectory() as d:
            p,e,c=self.fixture(d);z=p/"a.zip";result=build(e,c,None,z,"a"*64);dest=p/"new"
            self.assertFalse(install(z,dest,result["sha256"])["activated"])
            self.assertTrue((dest/"INICIAR.cmd").is_file())
            self.assertTrue(z.is_file())
