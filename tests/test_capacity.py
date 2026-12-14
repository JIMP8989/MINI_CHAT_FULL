import pathlib,sys,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"tools"))
from capacity import screen,hybrid_screen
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

class HybridCapacityChecks(unittest.TestCase):
    def estimate(self,**overrides):
        base=dict(weights_mib=2048,context=8192,native_context=32768,layers=32,kv_heads=8,
                  k_width=128,v_width=128,free_ram_mib=8192,free_commit_mib=8192,
                  gpu_weights_mib=1024,gpu_kv_layers=16,free_vram_mib=3000)
        return hybrid_screen(**(base|overrides))
    def test_separate_host_device_kv_and_weights(self):
        r=self.estimate()
        self.assertEqual(r["host_f16_kv_estimated_mib"],512)
        self.assertEqual(r["gpu_f16_kv_estimated_mib"],512)
        self.assertEqual(r["host_estimated_mib"],4096)
        self.assertEqual(r["gpu_estimated_mib"],2048)
        self.assertEqual(r["screen"],"CANDIDATE")
    def test_pressure_independent_of_nominal_capacity(self):
        for key in ("free_ram_mib","free_commit_mib","free_vram_mib"):
            r=self.estimate(**{key:0})
            self.assertEqual(r["screen"],"PRESSURE")
            self.assertEqual(r["context"],8192)
    def test_gpu_kv_disabled_and_all_layers(self):
        self.assertEqual(self.estimate(gpu_kv_layers=0)["gpu_f16_kv_estimated_mib"],0)
        self.assertEqual(self.estimate(gpu_kv_layers=32)["host_f16_kv_estimated_mib"],0)
    def test_requires_explicit_placement_and_observations(self):
        for invalid in ({"gpu_weights_mib":2049},{"gpu_weights_mib":0},{"gpu_kv_layers":33},
                        {"free_commit_mib":None},{"free_vram_mib":-1},{"context":4096}):
            with self.subTest(invalid=invalid),self.assertRaises(ValueError):self.estimate(**invalid)
    def test_cpu_commit_unknown_or_pressure(self):
        self.assertIsNone(screen(2048,8192,32768,32,8,128,128,8192)["fits_commit_estimate"])
        self.assertEqual(screen(2048,8192,32768,32,8,128,128,8192,free_commit_mib=1024)["screen"],"PRESSURE")
