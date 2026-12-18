"""SIMULATED contract/regression tests; no neural model execution is claimed."""
import hashlib
import json
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
import memory_neural_contract as neural


class NeuralValidationTests(unittest.TestCase):
    def test_v4_regression_keeps_denominators_and_surfaces_errors(self):
        result = neural.evaluate_nli_v4(lambda a,b: ("contradiction", {}))
        self.assertEqual((result["total"], result["correct"], result["false_conflicts"]), (90,30,60))
        self.assertEqual(len(result["records"]), 90)
        with self.assertRaises(neural.ContractError):
            neural.evaluate_nli_v4(lambda a,b: ("invalid", {}))
        with self.assertRaises(TimeoutError):
            neural.evaluate_nli_v4(lambda a,b: self.fail_predict())

    @staticmethod
    def fail_predict():
        raise TimeoutError()

    def test_explicit_reviewed_gguf_revisions(self):
        self.assertEqual(neural.gguf_reference("embedding",None)[:2],
                         (neural.EMBEDDING_SHA256,neural.EMBEDDING_SOURCE))
        for sha,source in neural.EMBEDDING_SOURCES.items():
            self.assertEqual(neural.gguf_reference("embedding",sha)[:2],(sha,source))
        with self.assertRaises(neural.ContractError):
            neural.gguf_reference("embedding",neural.GGML_RERANKER_SHA256)
        with self.assertRaises(neural.Blocked):
            neural.gguf_reference("reranker",None)
        self.assertEqual(neural.gguf_reference("reranker",neural.GGML_RERANKER_SHA256)[1],
                         neural.GGML_RERANKER_SOURCE)

    def test_embedding_contract(self):
        unit = [1.0]+[0.0]*(neural.DIMENSION-1)
        payload = {"model":"fixture","data":[{"index":1,"embedding":unit},{"index":0,"embedding":unit}]}
        self.assertEqual(neural.validate_embedding(payload,2,"fixture"),[unit,unit])
        for invalid in ([],[1], [0]*neural.DIMENSION, [float("nan")]+unit[1:],
                        [float("inf")]+unit[1:], [True]+unit[1:], [2]+unit[1:]):
            payload["data"][1]["embedding"]=invalid
            with self.assertRaises(ValueError):
                neural.validate_embedding(payload,2,"fixture")
        payload["data"][1]["embedding"]=unit
        payload["data"][1]["index"]=1
        with self.assertRaises(ValueError):
            neural.validate_embedding(payload,2,"fixture")

    def test_reranker_requires_yes_probability_and_identity(self):
        payload = {"model":"ranker","results":[{"index":2,"relevance_score":0.1},
                   {"index":0,"relevance_score":0.8},{"index":1,"relevance_score":0.2}]}
        self.assertEqual(neural.validate_reranking(payload,3,"ranker"),[.8,.2,.1])
        with self.assertRaises(ValueError):
            neural.validate_reranking(payload,3,"different-model")
        for bad in (-0.1,1.001,float("nan"),float("inf"),True,"0.7"):
            payload["results"][0]["relevance_score"]=bad
            with self.assertRaises(ValueError):
                neural.validate_reranking(payload,3,"ranker")
        with self.assertRaises(ValueError):
            neural.require_order([.7,.7,.2])
        with self.assertRaises(ValueError):
            neural.require_order([.2,.7,.1])
        neural.require_order([.9,.7,.1])

    def test_nli_mapping_and_stable_softmax(self):
        labels = {"0":"contradiction","1":"entailment","2":"neutral"}
        scores = neural.validate_nli([5000,5001,4999],labels)
        self.assertEqual(max(scores,key=scores.get),"entailment")
        self.assertAlmostEqual(sum(scores.values()),1.0)
        with self.assertRaises(ValueError):
            neural.validate_nli([1,2,float("inf")],labels)
        with self.assertRaises(ValueError):
            neural.validate_nli([1,2,3],{"0":"entailment","1":"neutral","2":"neutral"})
        with self.assertRaises(ValueError):
            neural.validate_nli([1,2,3,4],labels)

    def test_metadata_wrong_pooling_is_not_accepted(self):
        metadata = {"general.architecture":"qwen3","qwen3.embedding_length":1024,
                    "qwen3.block_count":28,"qwen3.pooling_type":3}
        neural.validate_gguf_metadata(metadata,"embedding")
        with self.assertRaises(ValueError):
            neural.validate_gguf_metadata(metadata,"reranker")
        metadata["qwen3.pooling_type"]=4
        neural.validate_gguf_metadata(metadata,"reranker")
        metadata["qwen3.block_count"]=36
        with self.assertRaises(ValueError):
            neural.validate_gguf_metadata(metadata,"reranker")

    def test_checksum_failure_and_missing_distinct(self):
        with tempfile.TemporaryDirectory() as root:
            p=Path(root)/"model.gguf"
            sha=hashlib.sha256(b"content").hexdigest()
            with self.assertRaises(neural.Blocked):
                neural.check_file(p,sha)
            p.write_bytes(b"content")
            self.assertEqual(neural.check_file(p,sha),p.resolve())
            p.write_bytes(b"altered")
            with self.assertRaises(ValueError):
                neural.check_file(p,sha)

    def test_strict_json(self):
        for raw in (b'{"a":1,"a":2}', b'{"a":NaN}', b'{"a":Infinity}'):
            with self.assertRaises(ValueError):
                neural.strict_json(raw)

    def test_absent_prerequisite_is_not_pass(self):
        result = subprocess.run([sys.executable,str(Path(neural.__file__)),"embedding","--isolated-lab"],
                                capture_output=True,check=False)
        self.assertEqual(result.returncode,2)
        self.assertEqual(json.loads(result.stdout)["status"],"BLOCKED")


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        pass

    def do_POST(self):
        self.rfile.read(int(self.headers["Content-Length"]))
        self.do_GET()

    def do_GET(self):
        if self.path == "/props" and self.headers.get("Authorization") != "Bearer temporary":
            self.send_response(401)
            self.send_header("Content-Length","0")
            self.end_headers()
            return
        body = b'{"status":"ok"}'
        self.send_response(200)
        self.send_header("Content-Type","application/json")
        self.send_header("Transfer-Encoding","chunked")
        self.end_headers()
        self.wfile.write(b"5\r\n"+body[:5]+b"\r\n"+f"{len(body)-5:x}".encode()+b"\r\n"+body[5:]+b"\r\n0\r\n\r\n")


class LocalTransportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def test_loopback_authentication_and_chunked_json(self):
        port=self.server.server_address[1]
        self.assertIsNone(neural.local_json(port,"/props",None,time.monotonic()+5,expected=401))
        self.assertEqual(neural.local_json(port,"/props","temporary",time.monotonic()+5),{"status":"ok"})
        with self.assertRaises(ValueError):
            neural.local_json(port,"/props","incorrect",time.monotonic()+5)
        with self.assertRaises(ValueError):
            neural.local_json(port,"/unapproved",None,time.monotonic()+5)

    def test_inference_header_wait_uses_remaining_budget(self):
        from unittest.mock import patch
        from http.client import HTTPConnection
        original = HTTPConnection.getresponse
        observed = []
        def measure(connection):
            observed.append(connection.sock.gettimeout())
            return original(connection)
        with patch.object(HTTPConnection, "getresponse", measure):
            neural.local_json(self.server.server_address[1],"/v1/rerank","temporary",
                              time.monotonic()+60,{"query":"test"})
        self.assertGreater(observed[0],5)
        self.assertLessEqual(observed[0],60)

    def test_expired_deadline_fails_prior_to_request(self):
        with self.assertRaises(TimeoutError):
            neural.local_json(self.server.server_address[1],"/props",None,time.monotonic()-1)


if __name__ == "__main__":
    unittest.main()
