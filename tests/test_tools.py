import unittest,tempfile,pathlib,struct,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"tools"))
from check_model import inspect
class TestHeader(unittest.TestCase):
    def test_valid(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/"test.gguf";p.write_bytes(b"GGUF"+struct.pack("<IQQ",3,0,0))
            self.assertEqual(inspect(p)["version"],3)
    def test_truncated(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/"test.gguf";p.write_bytes(b"GGUF")
            with self.assertRaises(ValueError):inspect(p)
if __name__=="__main__":unittest.main()
