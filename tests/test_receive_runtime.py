import hashlib,pathlib,struct,sys,tempfile,unittest,zipfile
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"tools"))
from receive_runtime import receive
class ReceiveTests(unittest.TestCase):
    def fixture(self,d,extra=None):
        root=pathlib.Path(d);archive=root/"llama-b1-bin-win-cpu-x64.zip";b=bytearray(70);b[:2]=b"MZ";struct.pack_into("<I",b,60,64);b[64:70]=b"PE\0\0\x64\x86"
        with zipfile.ZipFile(archive,"w") as z:
            z.writestr("llama-server.exe",b)
            if extra:z.writestr(extra,b)
        lock={"schema":1,"repository":"ggml-org/llama.cpp","profile":"cpu","tag":"b1","asset":{"name":archive.name,"size":archive.stat().st_size,"sha256":hashlib.sha256(archive.read_bytes()).hexdigest()}}
        return archive,root/"runtime"/"cpu",lock
    def test_receipt(self):
        with tempfile.TemporaryDirectory() as d:
            a,p,l=self.fixture(d);self.assertEqual(receive(a,p,l)["status"],"RECEIPT_MATCH")
    def test_path_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            a,p,l=self.fixture(d,"../outside.dll")
            with self.assertRaises(ValueError):receive(a,p,l)
            self.assertFalse(p.exists())
    def test_wrong_digest(self):
        with tempfile.TemporaryDirectory() as d:
            a,p,l=self.fixture(d);l["asset"]["sha256"]="0"*64
            with self.assertRaises(ValueError):receive(a,p,l)
    def test_gpu_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            a,p,l=self.fixture(d,"ggml-cuda.dll")
            with self.assertRaises(ValueError):receive(a,p,l)
