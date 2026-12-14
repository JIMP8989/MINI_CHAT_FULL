"""Regression tests for bounded W3C responses; no desktop, driver, or network needed."""
import io
import pathlib
import sys
import unittest
import urllib.error
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "e2e"))
from desktop_smoke import MAX_RESPONSE, decode_response, request, validate_profile


class TestWebDriverResponses(unittest.TestCase):
    def test_profile_validation(self):
        validate_profile(None,"cpu",0)
        validate_profile("model.gguf","gpu",1)
        for args in [(None,"gpu",1),("model.gguf","gpu",0),("model.gguf","cpu",1),("model.gguf","gpu",129),("model.gguf","gpu",True)]:
            with self.subTest(args=args),self.assertRaises(ValueError):validate_profile(*args)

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
