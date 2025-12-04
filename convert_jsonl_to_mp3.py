#!/usr/bin/env python3
"""
convert_jsonl_to_mp3.py

Read a JSONL file with records containing an `id` and `conversations` array and
write two MP3 files per record: `human_<id>.mp3` and `gpt_<id>.mp3`.

Uses gTTS (Google Text-to-Speech). This requires an internet connection.

Usage:
    python convert_jsonl_to_mp3.py --input text_convert_mp3.jsonl --outdir mp3_output

"""
import argparse
import json
import os
import sys
from typing import Dict

try:
    from gtts import gTTS
except Exception as e:
    print("Missing dependency 'gtts'. Install with: pip install gTTS")
    raise


def safe_filename_component(value: str) -> str:
    """Create a safe filename component from a string (simple)."""
    return "".join(c for c in value if c.isalnum() or c in ('-', '_')).strip() or "unknown"


def extract_texts(record: Dict) -> Dict[str, str]:
    """Given a record with conversations, return dict with human and gpt texts.

    It concatenates all messages from the same speaker (if multiple entries exist).
    """
    out = {"human": [], "gpt": []}
    conv = record.get("conversations") or []
    for item in conv:
        speaker = item.get("from", "").lower()
        value = item.get("value", "")
        if not isinstance(value, str):
            value = str(value)
        if speaker in out:
            out[speaker].append(value.strip())

    return {
        "human": "\n\n".join([x for x in out["human"] if x]),
        "gpt": "\n\n".join([x for x in out["gpt"] if x]),
    }


def synthesize_to_mp3(text: str, filepath: str, lang: str = "en") -> None:
    """Synthesize text to mp3 using gTTS and write to filepath.

    Notes: gTTS will call Google services and needs network access.
    """
    if not text:
        raise ValueError("Empty text cannot be synthesized")
    tts = gTTS(text=text, lang=lang)
    tts.save(filepath)


def convert_file(input_path: str, outdir: str, lang: str = "en") -> int:
    """Convert the JSONL input file to MP3s in outdir.

    Returns the number of mp3 files produced.
    """
    os.makedirs(outdir, exist_ok=True)
    produced = 0

    with open(input_path, "r", encoding="utf-8") as fh:
        for lineno, line in enumerate(fh, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError as e:
                print(f"Skipping line {lineno}: JSON decode error: {e}")
                continue

            record_id = obj.get("id")
            if record_id is None:
                record_id = f"line{lineno}"
            record_id = str(record_id)
            record_id_safe = safe_filename_component(record_id)

            texts = extract_texts(obj)

            # human
            human_text = texts.get("human", "")
            if human_text:
                human_path = os.path.join(outdir, f"human_{record_id_safe}.mp3")
                try:
                    synthesize_to_mp3(human_text, human_path, lang=lang)
                    produced += 1
                    print(f"Wrote: {human_path}")
                except Exception as e:
                    print(f"Failed to synthesize human text for {record_id}: {e}")

            # gpt
            gpt_text = texts.get("gpt", "")
            if gpt_text:
                gpt_path = os.path.join(outdir, f"gpt_{record_id_safe}.mp3")
                try:
                    synthesize_to_mp3(gpt_text, gpt_path, lang=lang)
                    produced += 1
                    print(f"Wrote: {gpt_path}")
                except Exception as e:
                    print(f"Failed to synthesize gpt text for {record_id}: {e}")

    return produced


def main(argv=None):
    parser = argparse.ArgumentParser(description="Convert JSONL conversations to MP3 files (human_*.mp3, gpt_*.mp3)")
    parser.add_argument("--input", "-i", default="text_convert_mp3.jsonl", help="Path to the JSONL input file")
    parser.add_argument("--outdir", "-o", default="mp3_output", help="Output directory for mp3 files")
    parser.add_argument("--lang", default="en", help="TTS language code (default: en)")

    args = parser.parse_args(argv)

    if not os.path.isfile(args.input):
        print(f"Input file not found: {args.input}")
        sys.exit(2)

    print(f"Converting {args.input} -> {args.outdir} (lang={args.lang})")
    produced = convert_file(args.input, args.outdir, lang=args.lang)
    print(f"Done. Produced {produced} mp3 files in '{args.outdir}'")


if __name__ == "__main__":
    main()
