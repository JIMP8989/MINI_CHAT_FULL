"""Regression tests for bounded W3C responses; no desktop, driver, or network needed."""
import io
import pathlib
import sys
import tempfile
import uuid
import unittest
import urllib.error
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "e2e"))
from desktop_smoke import (MAX_RESPONSE, decode_response, log_tail, request,
                           session_payload, validate_profile, validate_session,
                           app_origin, wait_for_app, WebDriverError, backup_matches_fixture, lab_model_pair, chat_digest, restart_fixture, validate_restart_fixture, matching_model_options, webdriver_window_rect, restart_from_receipt, semantic_quality_report, original_histories_preserved)


class TestWebDriverResponses(unittest.TestCase):
    def test_switch_history_checks_original_fixture_not_encoder_path(self):
        fixture = {"title": "LAB", "messages": [{"role": "user", "content": "ñ"}]}
        ids = ["one", "two"]
        rows = [dict(fixture, id=chat_id) for chat_id in ids]
        self.assertTrue(original_histories_preserved(fixture, ids, rows))
        for wrong in (rows[::-1], rows[:1], [rows[0], {**rows[1], "title": "other"}],
                      [rows[0], {**rows[1], "messages": []}]):
            self.assertFalse(original_histories_preserved(fixture, ids, wrong))

    def test_encoder_admission_error_not_quality_rejection(self):
        self.assertEqual(semantic_quality_report({"failure":"Contexto nativo del encoder 511 menor que 512; no se extrapola","active":None}),("FAIL",None))
        self.assertEqual(semantic_quality_report({"failure":"Encoder no supera aceptación de recuperación; FTS5 sigue activo. {}","active":None}),("FAIL",None))

    def test_encoder_full_quality_report_classification(self):
        import json
        def family(mrr,recall,rejected=0):
            return {"n":40,"mrr10":mrr,"recall5":recall,"recall10":recall,"rejected":rejected}
        baseline={"positive":{"n":160,"mrr10":.35,"recall10":.37},"by_family":{"exact":family(1,1),"paraphrase":family(.06,.075),"synonym":family(.2,.2),"crosslang":family(.15,.2),"no_hit":family(0,0,28)}}
        hybrid={"positive":{"n":160,"mrr10":.75,"recall10":.79},"by_family":{"exact":family(1,1),"paraphrase":family(.74,.825),"synonym":family(.475,.5),"crosslang":family(.81,.825),"no_hit":family(0,0,33)}}
        report={"baseline":baseline,"hybrid":hybrid}
        self.assertEqual(semantic_quality_report({"receipt":report})[0],"PASS")
        hybrid["by_family"]["synonym"]["mrr10"]=.44
        self.assertEqual(semantic_quality_report({"receipt":report})[0],"FAIL")
        prefix="Encoder no supera aceptación de recuperación; FTS5 sigue activo. "
        self.assertEqual(semantic_quality_report({"failure":prefix+json.dumps(report),"active":None})[0],"NOT_ACCEPTED")
        self.assertEqual(semantic_quality_report({"failure":prefix+json.dumps(report),"active":"unexpected"})[0],"FAIL")
        hybrid["by_family"]["no_hit"]["n"]=39
        self.assertEqual(semantic_quality_report({"failure":prefix+json.dumps(report),"active":None})[0],"FAIL")

    def test_raw_synthetic_scores_are_separate_from_restart_receipt(self):
        import hashlib
        import json
        import tempfile
        from pathlib import Path
        from desktop_smoke import separate_raw_scores
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory)/"desktop-gguf.json"
            report={"measurements":[{"stage":"native_real_embedding_eval","receipt":{"diagnostics":{"raw_scores":[[["a",.83],["b",.82]]]}}}]}
            separate_raw_scores(report,p)
            artifact=report["raw_score_artifact"]
            raw=p.with_name(artifact["name"]).read_bytes()
            self.assertEqual(artifact["sha256"],hashlib.sha256(raw).hexdigest())
            self.assertEqual(json.loads(raw)["canonical"][0][0],["a",.83])
            self.assertNotIn("raw_scores",report["measurements"][0]["receipt"]["diagnostics"])
    def test_restart_after_quality_failure_still_requires_full_functional_receipt(self):
        rows=[{"id":str(uuid.uuid4()),"title":"LAB","messages":[{"role":"user","content":"test"}]} for _ in range(4)]
        fixture=restart_fixture(rows,["a"*64,"b"*64])
        receipt={"status":"FAIL","functional_status":"PASS","deferred_quality":["native_gguf_extraction_model_quality"],"restart_fixture":fixture}
        self.assertEqual(restart_from_receipt(receipt),fixture)
        for change in ({"functional_status":"FAIL"},{"deferred_quality":[]},{"deferred_quality":["arbitrary_failure"]}):
            with self.assertRaises(ValueError):restart_from_receipt({**receipt,**change})

    def test_w3c_session_payload(self):
        caps = session_payload("mini-chat-full.exe")["capabilities"]
        self.assertEqual(caps["firstMatch"], [{}])
        self.assertEqual(caps["alwaysMatch"]["browserName"], "wry")
        self.assertEqual(caps["alwaysMatch"]["tauri:options"]["application"], "mini-chat-full.exe")
        self.assertEqual(caps["alwaysMatch"]["tauri:options"]["webviewOptions"], {})
        self.assertEqual(caps["alwaysMatch"]["tauri:options"]["args"], [])

    def test_app_origin_is_exact(self):
        for url in ("http://tauri.localhost/", "https://tauri.localhost/index.html", "tauri://localhost/"):
            self.assertIsNotNone(app_origin(url))
        for url in ("about:blank", "https://example.org", "http://tauri.localhost.evil.test/",
                    "http://tauri.localhost:8000/", "http://tauri.localhost@evil.test/"):
            self.assertIsNone(app_origin(url))

    def test_wait_selects_real_app_only(self):
        seen = []
        selected = [None]
        ready = {"document_ready": True, "title_matches": True,
                 "prompt_present": True, "native_bridge": True}
        def call(method, path, body=None):
            seen.append((method, path, selected[0]))
            if path == "/window/handles":
                return ["blank", "real"]
            if path == "/window":
                selected[0] = body["handle"]
                return None
            if path == "/url":
                return "about:blank" if selected[0] == "blank" else "http://tauri.localhost/"
            if path == "/execute/sync":
                self.assertEqual(selected[0], "real")
                return ready
            self.fail(path)
        wait_for_app(call)
        self.assertEqual([x[2] for x in seen if x[1] == "/execute/sync"], ["real"])

    def test_wait_retries_incomplete_document(self):
        ticks = [0.0]
        count = [0]
        def call(method, path, body=None):
            if path == "/window/handles": return ["real"]
            if path == "/window": return None
            if path == "/url": return "http://tauri.localhost/"
            if path == "/execute/sync":
                count[0] += 1
                return {"document_ready": count[0] >= 2, "title_matches": True,
                        "prompt_present": True, "native_bridge": count[0] >= 2}
            self.fail(path)
        wait_for_app(call, timeout=2, clock=lambda: ticks[0], pause=lambda dt: ticks.__setitem__(0,ticks[0]+dt))
        self.assertEqual(count[0], 2)

    def test_wait_fails_closed_without_local_app(self):
        ticks = [0.0]
        def call(method, path, body=None):
            if path == "/window/handles": return ["blank"]
            if path == "/window": return None
            if path == "/url": return "about:blank"
            self.fail("must not execute script in unrelated document")
        with self.assertRaisesRegex(TimeoutError, '"app_origin": false'):
            wait_for_app(call, timeout=1, clock=lambda: ticks[0], pause=lambda dt: ticks.__setitem__(0,ticks[0]+dt))

    def test_wait_preserves_unexpected_driver_error(self):
        def call(*args):
            raise WebDriverError(500, "unknown error", "driver failed")
        with self.assertRaisesRegex(WebDriverError,"driver failed"):
            wait_for_app(call)

    def test_valid_session(self):
        self.assertEqual(validate_session({"sessionId": "valid-123", "capabilities": {}}),
                         ("valid-123", {}))

    def test_reject_malformed_session_before_cleanup(self):
        for value in (None, {}, {"sessionId": "../other", "capabilities": {}},
                      {"sessionId": "valid-123", "capabilities": None}):
            with self.subTest(value=value), self.assertRaises(RuntimeError):
                validate_session(value)

    def test_log_tail_is_bounded(self):
        self.assertEqual(log_tail(io.BytesIO(b"x" * 100 + b"end"), 3), "end")
        self.assertEqual(log_tail(io.BytesIO(b"")), "")

    def test_profile_validation(self):
        validate_profile(None,"cpu",0)
        validate_profile("model.gguf","gpu",1)
        validate_profile("model.gguf","gpu",1,True)
        with self.assertRaises(ValueError):validate_profile("model.gguf","cpu",0,True)
        for args in [(None,"gpu",1),("model.gguf","gpu",0),("model.gguf","cpu",1),("model.gguf","gpu",129),("model.gguf","gpu",True)]:
            with self.subTest(args=args),self.assertRaises(ValueError):validate_profile(*args)

    def test_lab_pair_requires_distinct_data_and_colocated_files(self):
        with tempfile.TemporaryDirectory() as directory:
            folder=pathlib.Path(directory)
            a,b=folder/"a.gguf",folder/"b.gguf"
            a.write_bytes(b"fixture A");b.write_bytes(b"fixture A")
            with self.assertRaises(ValueError):lab_model_pair(a,b)
            with self.assertRaises(ValueError):lab_model_pair(None,b)
            b.write_bytes(b"fixture B")
            model,sha,second,sha_b=lab_model_pair(a,b)
            self.assertEqual((model,second),(a.resolve(),b.resolve()))
            self.assertNotEqual(sha,sha_b)
            self.assertEqual(lab_model_pair(a,None)[2:],(None,None))
            other=folder/"other";other.mkdir()
            misplaced=other/"c.gguf";misplaced.write_bytes(b"fixture C")
            with self.assertRaises(ValueError):lab_model_pair(a,misplaced)

    def test_model_options_compare_actual_file_and_reject_disabled_or_other_model(self):
        with tempfile.TemporaryDirectory() as folder:
            base=pathlib.Path(folder)
            a=base/"a.gguf";a.write_bytes(b"model A")
            sub=base/"sub";sub.mkdir()
            b=base/"b.gguf";b.write_bytes(b"model B")
            alias=str(sub/".."/"b.gguf")
            options=[{"value":str(a),"disabled":False},{"value":alias,"disabled":False},
                     {"value":str(b),"disabled":True},{"value":str(base/"missing.gguf"),"disabled":False}]
            self.assertEqual(matching_model_options(options,b),[alias])
            self.assertEqual(matching_model_options(options,a),[str(a)])

    def test_webdriver_window_rect_roundtrip(self):
        rects=[]
        def call(method,path,body=None):
            self.assertEqual(path,"/window/rect")
            if method=="GET":return {"width":1024,"height":768,"x":0,"y":0}
            rects.append(body)
            return body
        original,resize=webdriver_window_rect(call)
        self.assertEqual(original,(1024,768))
        self.assertEqual(resize(800,560),(800,560))
        self.assertEqual(rects,[{"width":1024,"height":768},{"width":800,"height":560}])

    def test_webdriver_window_rect_rejects_bad_dimensions(self):
        with self.assertRaisesRegex(RuntimeError,"invalid window dimensions"):
            webdriver_window_rect(lambda *args:{"width":0,"height":560})

    def test_restart_receipt_never_contains_chat_content_and_rejects_duplicate(self):
        rows=[{"id":str(uuid.uuid4()),"title":"LAB only","messages":[{"role":"user","content":"¿Unicode?"}]} for _ in range(4)]
        receipt=restart_fixture(rows,["a"*64,"b"*64])
        self.assertEqual(receipt["chats"][0]["sha256"],chat_digest(rows[0]))
        self.assertNotIn("LAB only",str(receipt))
        self.assertNotIn("Unicode",str(receipt))
        self.assertEqual(chat_digest(rows[0]),chat_digest(dict(reversed(list(rows[0].items())))))
        receipt["chats"][1]["id"]=receipt["chats"][0]["id"]
        with self.assertRaises(ValueError):validate_restart_fixture(receipt)

    def test_backup_checks_content_independent_of_json_key_order(self):
        fixture = {"title": "LAB Unicode", "messages": [
            {"role": "user", "content": "¿Hola?"},
            {"role": "assistant", "content": "Sí."}]}
        copies = [{"id": str(i), "title": fixture["title"], "messages": [
            {"content": item["content"], "role": item["role"]} for item in fixture["messages"]]}
            for i in range(4)]
        self.assertTrue(backup_matches_fixture(fixture, ["0", "1"], copies))
        self.assertFalse(backup_matches_fixture(fixture, ["0", "missing"], copies))
        self.assertFalse(backup_matches_fixture(fixture, ["0", "1"], copies[:3]))
        self.assertFalse(backup_matches_fixture(fixture, ["0", "1"], copies[:3]+[copies[2]]))
        copies[-1]["messages"].reverse()
        self.assertFalse(backup_matches_fixture(fixture, ["0", "1"], copies))
        copies[-1]["messages"].reverse()
        copies[0]["messages"][0]["content"] = "alterado"
        self.assertFalse(backup_matches_fixture(fixture, ["0", "1"], copies))

    def test_success(self):
        self.assertEqual(decode_response(io.BytesIO(b'{"value":{"ready":true}}'), 200),
                         {"ready": True})

    def test_http_error_with_details(self):
        # Simulate the exact HTTPError path that used to discard the W3C message.
        exc = urllib.error.HTTPError("http://127.0.0.1:4444/session", 500,
                                    "Internal Server Error", {},
                                    io.BytesIO(b'{"value":{"error":"session not created","message":"driver mismatch"}}'))
        with patch("desktop_smoke.urllib.request.build_opener") as opener:
            opener.return_value.open.side_effect = exc
            with self.assertRaisesRegex(RuntimeError, "HTTP 500: session not created: driver mismatch"):
                request(4444, "POST", "/session", {})
        self.assertTrue(exc.fp.closed)

    def test_error_in_success_envelope(self):
        with self.assertRaisesRegex(RuntimeError, "HTTP 200: bad"):
            decode_response(io.BytesIO(b'{"value":{"error":"bad"}}'), 200)

    def test_redirect_is_not_success(self):
        with self.assertRaisesRegex(RuntimeError, "HTTP 302"):
            decode_response(io.BytesIO(b'{"value":null}'), 302)

    def test_invalid_json(self):
        with self.assertRaisesRegex(RuntimeError, "invalid JSON"):
            decode_response(io.BytesIO(b'not json'), 500)

    def test_missing_value(self):
        with self.assertRaisesRegex(RuntimeError, "missing W3C value"):
            decode_response(io.BytesIO(b'[]'), 200)

    def test_bounded_response(self):
        with self.assertRaisesRegex(RuntimeError, "exceeds limit"):
            decode_response(io.BytesIO(b'x' * (MAX_RESPONSE + 1)), 200)


if __name__ == "__main__":
    unittest.main()
