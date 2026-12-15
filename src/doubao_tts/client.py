"""Doubao Seed-TTS 2.0 client (zero-dependency).

Calls the V3 HTTP Chunked unidirectional endpoint
https://openspeech.bytedance.com/api/v3/tts/unidirectional

Auth: set the DOUBAO_API_KEY environment variable to the API key from
the Volcengine speech console (new console). The key is sent as the
X-Api-Key header together with X-Api-Resource-Id (default seed-tts-2.0).

The response is a chunked stream of JSON objects; each audio frame
carries base64 MP3 in "data", and the stream ends with code 20000000.
"""
import base64
import json
import os
import urllib.error
import urllib.request
import uuid

BASE = "https://openspeech.bytedance.com/api/v3/tts/unidirectional"
DEFAULT_SPEAKER = "zh_male_kuailexiaodong_uranus_bigtts"  # 快乐小东 2.0
DEFAULT_RESOURCE = "seed-tts-2.0"
ENV_KEY = "DOUBAO_API_KEY"


class TTSError(RuntimeError):
    """Raised when the TTS endpoint returns an error or no audio."""


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise TTSError("redirect refused, verify the endpoint")


def synthesize(text, out_path, speaker=DEFAULT_SPEAKER,
               resource_id=DEFAULT_RESOURCE, context_texts=None,
               speech_rate=0, api_key=None, uid="doubao-tts"):
    """Synthesize one text with Seed-TTS 2.0 and write MP3 to out_path.

    speech_rate follows the API range [-50, 100]: 0 is normal, 100 is 2x,
    -50 is 0.5x. context_texts optionally carries tone/style instructions
    (only the first value is effective, and it is not billed).
    Returns the usage dict from the final frame (may be empty).
    Raises TTSError with the provider code and message on failure.
    """
    api_key = api_key or os.environ.get(ENV_KEY)
    if not api_key:
        raise TTSError(
            f"missing API key: set the {ENV_KEY} environment variable "
            "or pass api_key=")
    additions = {}
    if context_texts:
        additions["context_texts"] = context_texts
    audio_params = {"format": "mp3", "sample_rate": 24000}
    if speech_rate:
        audio_params["speech_rate"] = speech_rate
    payload = {
        "user": {"uid": uid},
        "req_params": {
            "text": text,
            "speaker": speaker,
            "audio_params": audio_params,
        },
    }
    if additions:
        # Per the official doc, additions is a JSON string, not an object.
        payload["req_params"]["additions"] = json.dumps(
            additions, ensure_ascii=False)
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(BASE, data=data, method="POST")
    request.add_header("Content-Type", "application/json")
    request.add_header("X-Api-Key", api_key)
    request.add_header("X-Api-Resource-Id", resource_id)
    request.add_header("X-Api-Request-Id", str(uuid.uuid4()))

    audio = bytearray()
    usage = {}
    frames = 0
    decoder = json.JSONDecoder()
    try:
        with urllib.request.build_opener(_NoRedirect()).open(
                request, timeout=60) as resp:
            buf = ""
            while True:
                chunk = resp.read(65536)
                if not chunk:
                    break
                buf += chunk.decode("utf-8", errors="replace")
                while buf.strip():
                    try:
                        obj, idx = decoder.raw_decode(buf)
                    except json.JSONDecodeError:
                        break  # incomplete object, wait for more bytes
                    buf = buf[idx:].lstrip()
                    frames += 1
                    code = obj.get("code")
                    if code == 20000000:
                        usage = obj.get("usage") or {}
                        continue
                    if code != 0:
                        raise TTSError(
                            f"TTS failed code={code} "
                            f"message={obj.get('message')!r}")
                    b64 = obj.get("data")
                    if b64:
                        audio.extend(base64.b64decode(b64))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:500]
        raise TTSError(
            f"HTTP {exc.code} from TTS endpoint: {body}") from exc
    if not audio:
        raise TTSError(f"no audio frames received ({frames} frames)")
    with open(out_path, "wb") as fh:
        fh.write(audio)
    return usage
