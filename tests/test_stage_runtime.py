import json,pathlib,sys,tempfile,unittest,struct
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"tools"))
from stage_runtime import stage
from verify_runtime import entries
class StageTests(unittest.TestCase):
    def fixture(self,d):
        root=pathlib.Path(d);src=root/"source";src.mkdir();b=bytearray(70);b[:2]=b"MZ";struct.pack_into("<I",b,60,64);b[64:70]=b"PE\0\0\x64\x86"
        (src/"llama-server.exe").write_bytes(b);ref=root/"ref.json";ref.write_text(json.dumps({"schema":1,"files":entries(src)}));return src,ref,root/"runtime"/"cpu"
    def test_exact_stage(self):
        with tempfile.TemporaryDirectory() as d:
            src,ref,dst=self.fixture(d);self.assertEqual(stage(src,ref,dst)["status"],"STAGED_MATCH");self.assertTrue((dst/"runtime-manifest.json").is_file())
    def test_no_replace(self):
        with tempfile.TemporaryDirectory() as d:
            src,ref,dst=self.fixture(d);dst.mkdir(parents=True);(dst/"keep").write_text("keep")
            with self.assertRaises(FileExistsError):stage(src,ref,dst)
            self.assertEqual((dst/"keep").read_text(),"keep")
    def test_mutation_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            src,ref,dst=self.fixture(d);(src/"llama-server.exe").write_bytes(b"bad")
            with self.assertRaises(ValueError):stage(src,ref,dst)
            self.assertFalse(dst.exists())
