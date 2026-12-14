import pathlib, sys, tempfile, struct, unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"tools"))
from verify_runtime import entries, verify
def pe(machine=0x8664):
    b=bytearray(70);b[:2]=b"MZ";struct.pack_into("<I",b,60,64);b[64:68]=b"PE\0\0";struct.pack_into("<H",b,68,machine);return b
class RuntimeChecks(unittest.TestCase):
    def test_inventory_and_mutation(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/"llama-server.exe";p.write_bytes(pe())
            ref={"schema":1,"files":entries(d)}
            self.assertEqual(verify(d,ref)["status"],"MATCH")
            p.write_bytes(pe()+b"x")
            with self.assertRaises(ValueError):verify(d,ref)
    def test_wrong_arch(self):
        with tempfile.TemporaryDirectory() as d:
            (pathlib.Path(d)/"llama-server.exe").write_bytes(pe(0x14c))
            with self.assertRaises(ValueError):entries(d)
    def test_extra_file(self):
        with tempfile.TemporaryDirectory() as d:
            root=pathlib.Path(d);(root/"llama-server.exe").write_bytes(pe())
            ref={"schema":1,"files":entries(d)};(root/"extra.dll").write_bytes(pe())
            with self.assertRaises(ValueError):verify(d,ref)
