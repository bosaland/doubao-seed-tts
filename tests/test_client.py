"""Offline tests for doubao_tts. HTTP is mocked; no network, no real key."""
import base64
import io
import json
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from doubao_tts import TTSError, synthesize
from doubao_tts.client import DEFAULT_SPEAKER


class FakeResponse:
    def __init__(self, payload):
        self._buf = io.BytesIO(payload)

    def read(self, n=-1):
        return self._buf.read(n)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def stream(*objects):
    return "".join(json.dumps(obj, ensure_ascii=False) for obj in objects).encode("utf-8")


class SynthesizeTests(unittest.TestCase):
    def setUp(self):
        self.out = os.path.join(os.path.dirname(__file__), "_out.mp3")
        self.addCleanup(lambda: os.path.exists(self.out) and os.remove(self.out))

    def test_missing_key_does_not_call_http(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            with mock.patch("urllib.request.build_opener") as opener:
                with self.assertRaises(TTSError) as ctx:
                    synthesize("你好", self.out)
                opener.assert_not_called()
        self.assertIn("DOUBAO_API_KEY", str(ctx.exception))

    def test_writes_decoded_audio_and_returns_usage(self):
        audio = b"ID3fake-mp3"
        body = stream(
            {"code": 0, "data": base64.b64encode(audio).decode("ascii")},
            {"code": 20000000, "usage": {"text_words": 2}},
        )
        captured = {}

        def fake_open(request, timeout=60):
            captured["url"] = request.full_url
            captured["headers"] = {k.lower(): v for k, v in request.header_items()}
            captured["body"] = json.loads(request.data.decode("utf-8"))
            return FakeResponse(body)

        opener = mock.Mock()
        opener.open.side_effect = fake_open
        with mock.patch.dict(os.environ, {"DOUBAO_API_KEY": "test-key"}, clear=False):
            with mock.patch("urllib.request.build_opener", return_value=opener):
                usage = synthesize("你好", self.out, speech_rate=10,
                                   context_texts=["请用自然的声音。"])

        self.assertEqual(usage, {"text_words": 2})
        with open(self.out, "rb") as fh:
            self.assertEqual(fh.read(), audio)
        self.assertEqual(captured["headers"]["x-api-key"], "test-key")
        self.assertEqual(captured["body"]["req_params"]["speaker"], DEFAULT_SPEAKER)
        self.assertEqual(captured["body"]["req_params"]["audio_params"]["speech_rate"], 10)
        additions = json.loads(captured["body"]["req_params"]["additions"])
        self.assertEqual(additions["context_texts"], ["请用自然的声音。"])

    def test_provider_error_raises(self):
        body = stream({"code": 45000000, "message": "bad request"})
        opener = mock.Mock()
        opener.open.return_value = FakeResponse(body)
        with mock.patch("urllib.request.build_opener", return_value=opener):
            with self.assertRaises(TTSError) as ctx:
                synthesize("你好", self.out, api_key="test-key")
        self.assertIn("45000000", str(ctx.exception))
        self.assertFalse(os.path.exists(self.out))

    def test_no_audio_raises(self):
        body = stream({"code": 20000000, "usage": {}})
        opener = mock.Mock()
        opener.open.return_value = FakeResponse(body)
        with mock.patch("urllib.request.build_opener", return_value=opener):
            with self.assertRaises(TTSError):
                synthesize("你好", self.out, api_key="test-key")


if __name__ == "__main__":
    unittest.main()
