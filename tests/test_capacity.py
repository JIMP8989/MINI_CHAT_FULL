import pathlib,sys,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"tools"))
from capacity import screen
class CapacityChecks(unittest.TestCase):
    def test_dense_kv(self):
        r=screen(2048,8192,32768,32,8,128,128,8192)
        self.assertEqual(r["f16_kv_estimated_mib"],1024)
        self.assertEqual(r["screen"],"CANDIDATE")
    def test_pressure_no_shrink(self):
        r=screen(4096,8192,32768,32,8,128,128,4096)
        self.assertEqual(r["screen"],"PRESSURE")
        self.assertEqual(r["context"],8192)
    def test_rejects_below_minimum(self):
        with self.assertRaises(ValueError):screen(2048,4096,32768,32,8,128,128,8192)
    def test_rejects_above_native(self):
        with self.assertRaises(ValueError):screen(2048,16384,8192,32,8,128,128,8192)
