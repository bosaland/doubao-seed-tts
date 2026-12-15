"""Command line interface: doubao-tts tts --text "你好" --out hello.mp3"""
import argparse
import json
import sys

from .client import DEFAULT_RESOURCE, DEFAULT_SPEAKER, TTSError, synthesize


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="doubao-tts",
        description="Doubao Seed-TTS 2.0 text-to-speech helper")
    sub = parser.add_subparsers(dest="command", required=True)
    tts = sub.add_parser("tts", help="synthesize text to an MP3 file")
    src = tts.add_mutually_exclusive_group(required=True)
    src.add_argument("--text", help="text to synthesize")
    src.add_argument("--text-file", help="UTF-8 file holding the text")
    tts.add_argument("--out", required=True, help="output MP3 path")
    tts.add_argument("--speaker", default=DEFAULT_SPEAKER,
                     help="speaker id (default: 快乐小东 2.0)")
    tts.add_argument("--resource-id", default=DEFAULT_RESOURCE)
    tts.add_argument("--speech-rate", type=int, default=0,
                     help="API speech_rate [-50, 100], 0 is normal")
    tts.add_argument("--tone", help="optional tone/style instruction text")
    args = parser.parse_args(argv)
    if args.command == "tts":
        text = args.text
        if args.text_file:
            with open(args.text_file, encoding="utf-8") as fh:
                text = fh.read().strip()
        context = [args.tone] if args.tone else None
        try:
            usage = synthesize(text, args.out, speaker=args.speaker,
                               resource_id=args.resource_id,
                               context_texts=context,
                               speech_rate=args.speech_rate)
        except TTSError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        print(json.dumps({"out": args.out, "usage": usage},
                         ensure_ascii=False))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
