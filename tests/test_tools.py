import unittest,tempfile,pathlib,struct,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"tools"))
from check_model import inspect,inspect_layout,inspect_encoder
class TestHeader(unittest.TestCase):
    def test_valid(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/"test.gguf";p.write_bytes(b"GGUF"+struct.pack("<IQQ",3,0,0))
            self.assertEqual(inspect(p)["version"],3)
    def test_truncated(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/"test.gguf";p.write_bytes(b"GGUF")
            with self.assertRaises(ValueError):inspect(p)

class TestTensorLayout(unittest.TestCase):
    def fixture(self,rows,payload=128):
        def string(s):
            b=s.encode();return struct.pack("<Q",len(b))+b
        data=b"GGUF"+struct.pack("<IQQ",3,len(rows),1)
        data+=string("general.alignment")+struct.pack("<II",4,32)
        for name,dim,kind,offset in rows:
            data+=string(name)+struct.pack("<IQIQ",1,dim,kind,offset)
        return data+b"\0"*((-len(data))%32)+b"\0"*payload
    def audit(self,b):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/"model.gguf";p.write_bytes(b)
            return inspect_layout(p)
    def test_valid_layout(self):
        self.assertEqual(self.audit(self.fixture([("a",8,0,0),("b",16,1,32)]))["status"],"SUPPORTED_TENSOR_LAYOUT_PASS")
    def test_split_metadata_rejected_before_tensor_read(self):
        def ggstr(value):
            raw=value.encode("utf-8");return struct.pack("<Q",len(raw))+raw
        for key,kind,number in [("split.count",2,2),("split.no",2,0),("split.tensors.count",5,12)]:
            raw=b"GGUF"+struct.pack("<IQQ",3,1,1)+ggstr(key)+struct.pack("<II",kind,number)
            with self.subTest(key=key),self.assertRaisesRegex(ValueError,"split GGUF"):
                self.audit(raw)
    def test_non_model_type_rejected(self):
        def ggstr(value):
            raw=value.encode("utf-8");return struct.pack("<Q",len(raw))+raw
        for kind in ("adapter","mmproj"):
            raw=b"GGUF"+struct.pack("<IQQ",3,1,1)+ggstr("general.type")+struct.pack("<I",8)+ggstr(kind)
            with self.subTest(kind=kind),self.assertRaisesRegex(ValueError,"independent inference"):
                self.audit(raw)
    def test_tensor_payload_inventory_not_resident_vram(self):
        r=self.audit(self.fixture([("blk.0.attn_q.weight",8,0,0),("blk.0.attn_k.weight",16,1,32),
                                   ("blk.1.ffn.weight",8,0,64),("output.weight",8,0,96)]))
        self.assertEqual(r["stored_tensor_bytes"],128)
        self.assertEqual(r["stored_block_tensor_bytes"],{"0":64,"1":32})
        self.assertEqual(r["stored_nonblock_tensor_bytes"],32)
    def test_overlap(self):
        with self.assertRaisesRegex(ValueError,"overlapping"):self.audit(self.fixture([("a",16,0,0),("b",8,1,32)]))
    def test_duplicate(self):
        with self.assertRaisesRegex(ValueError,"name"):self.audit(self.fixture([("a",8,0,0),("a",8,0,32)]))
    def test_truncated_tensor(self):
        with self.assertRaises(ValueError):self.audit(self.fixture([("a",64,0,0)],16))
    def test_misaligned(self):
        with self.assertRaisesRegex(ValueError,"alignment"):self.audit(self.fixture([("a",8,0,1)]))
    def test_quant_block(self):
        with self.assertRaisesRegex(ValueError,"block"):self.audit(self.fixture([("a",255,12,0)],512))
    def test_unsupported_quant(self):
        with self.assertRaisesRegex(ValueError,"unsupported tensor type"):self.audit(self.fixture([("a",32,999,0)]))

class TestEncoderFixture(unittest.TestCase):
    def fixture(self,context=512,token_types=2):
        def string(s):
            b=s.encode();return struct.pack("<Q",len(b))+b
        fields={"general.architecture":"bert","bert.context_length":context,"bert.embedding_length":384,
                "bert.block_count":12,"bert.attention.head_count":12,"bert.pooling_type":1,
                "tokenizer.ggml.token_type_count":token_types}
        data=b"GGUF"+struct.pack("<IQQ",3,1,len(fields))
        for k,v in fields.items():
            data+=string(k)+(struct.pack("<I",8)+string(v) if isinstance(v,str) else struct.pack("<II",4,v))
        data+=string("blk.0.weight")+struct.pack("<IQIQ",1,8,0,0)
        return data+b"\0"*((-len(data))%32)+b"\0"*32
    def audit(self,context=512,token_types=2,wrong_hash=False):
        import hashlib
        raw=self.fixture(context,token_types)
        with tempfile.TemporaryDirectory() as d:
            path=pathlib.Path(d)/"fixture.gguf";path.write_bytes(raw)
            lock={"sha256":"0"*64 if wrong_hash else hashlib.sha256(raw).hexdigest(),"bytes":len(raw),
                  "architecture":"bert","dimension":384,"native_context":512,"block_count":12,
                  "attention_heads":12,"pooling_type":1,"token_type_count":2}
            return inspect_encoder(path,lock)
    def test_valid_fixture(self):
        self.assertEqual(self.audit()["layout"]["metadata"]["bert.context_length"],512)
    def test_context_511_rejected(self):
        with self.assertRaisesRegex(ValueError,"511 below 512"):self.audit(context=511)
    def test_identity_and_geometry_rejected(self):
        with self.assertRaisesRegex(ValueError,"identity"):self.audit(wrong_hash=True)
        with self.assertRaisesRegex(ValueError,"geometry"):self.audit(token_types=1)

class UpstreamGgufAdversarialTests(unittest.TestCase):
    # Exact upstream fixture writer and vectors, stdlib-only.
    def setUp(self):
        import runpy
        vendor=pathlib.Path(__file__).resolve().parents[1]/"tools/certification/vendor/koboldcpp"
        self.write_gguf=runpy.run_path(str(vendor/"gguf_adversarial.py"))["_write_gguf"]
        temporary=tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.path=pathlib.Path(temporary.name)/"attack.gguf"

    def test_rank_one_million_rejected(self):
        self.write_gguf(self.path,1_000_000,[1]*8)
        with self.assertRaisesRegex(ValueError,"rank"):
            inspect_layout(self.path)

    def test_dims_uint64_wrap_rejected(self):
        dims=[4194305,4194305,211106198978564]
        self.assertEqual((dims[0]*dims[1]*dims[2]) % 2**64,4)
        self.write_gguf(self.path,len(dims),dims)
        with self.assertRaisesRegex(ValueError,"exceeds file"):
            inspect_layout(self.path)

    def test_maximum_uint64_offset_rejected(self):
        self.write_gguf(self.path,1,[4],offset=2**64-1)
        with self.assertRaises(ValueError):
            inspect_layout(self.path)

    def test_positive_fixture_and_tensor_name_bound(self):
        self.write_gguf(self.path,1,[4])
        self.assertEqual(inspect_layout(self.path)["stored_tensor_bytes"],16)
        for name in ("a"*64,"a\0b","é"*32):
            data=TestTensorLayout().fixture([(name,8,0,0)])
            with self.assertRaisesRegex(ValueError,"name"):
                TestTensorLayout().audit(data)


if __name__=="__main__":unittest.main()

