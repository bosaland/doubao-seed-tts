"""Batch-synthesize a voiceover script, one MP3 per paragraph.

The script is split on blank lines. Each paragraph is written as
001.mp3, 002.mp3, and so on in the output directory.

Usage:
    export DOUBAO_API_KEY="your key"
    python3 examples/batch_script.py script.txt out_dir

This example calls the real API and is billed by the provider.
It reads the key only from the DOUBAO_API_KEY environment variable.
"""
import argparse
import sys
from pathlib import Path

from doubao_tts import TTSError, synthesize


def paragraphs(text):
    chunks = []
    current = []
    for line in text.splitlines():
        if line.strip():
            current.append(line.strip())
        elif current:
            chunks.append("".join(current))
            current = []
    if current:
        chunks.append("".join(current))
    return chunks


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Synthesize each paragraph of a script to its own MP3")
    parser.add_argument("script", help="UTF-8 voiceover script")
    parser.add_argument("out_dir", help="directory for the MP3 files")
    parser.add_argument("--speaker", default=None)
    parser.add_argument("--speech-rate", type=int, default=0)
    args = parser.parse_args(argv)

    text = Path(args.script).read_text(encoding="utf-8")
    parts = paragraphs(text)
    if not parts:
        print("error: script has no paragraphs", file=sys.stderr)
        return 1

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    kwargs = {"speech_rate": args.speech_rate}
    if args.speaker:
        kwargs["speaker"] = args.speaker

    for index, part in enumerate(parts, start=1):
        out_path = out_dir / f"{index:03d}.mp3"
        try:
            usage = synthesize(part, str(out_path), **kwargs)
        except TTSError as exc:
            print(f"error on paragraph {index}: {exc}", file=sys.stderr)
            return 1
        print(f"{out_path} ({len(part)} chars) usage={usage}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
