"""
Generate MP3 audio files from a JSONL file containing conversation records.

Each JSON object should have an `id` and a `conversations` array where each entry
is an object with a `from` field (e.g., "human" or "gpt") and a `value` field
with the text.

Creates files named `human_<id>.mp3` and `gpt_<id>.mp3` in the output folder.

Usage (Windows cmd.exe):
  python generate_mp3_from_jsonl.py -i text_convert_mp3.jsonl -o output_mp3

Requires: gTTS (pip install -r requirements.txt)
"""

import argparse
import json
import os
import sys
from typing import List

try:
    from gtts import gTTS
except Exception as e:
    print("gTTS package is required. Install with: pip install gTTS")
    raise


def extract_texts(conversations: List[dict]):
    human_texts = []
    gpt_texts = []
    for item in conversations:
        who = item.get("from", "").strip().lower()
        val = item.get("value", "").strip()
        if not val:
            continue
        if who == "human" or who == "user":
            human_texts.append(val)
        elif who == "gpt" or who == "assistant":
            gpt_texts.append(val)
    return " \n".join(human_texts), " \n".join(gpt_texts)


def make_mp3(text: str, filename: str, lang: str = "en", slow: bool = False):
    if not text:
        return False
    tts = gTTS(text=text, lang=lang, slow=slow)
    tts.save(filename)
    return True


def process_file(input_path: str, output_dir: str, lang: str = "en", slow: bool = False):
    os.makedirs(output_dir, exist_ok=True)
    created = []
    with open(input_path, "r", encoding="utf-8") as fh:
        for line_no, line in enumerate(fh, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError as e:
                print(f"Skipping invalid JSON on line {line_no}: {e}")
                continue

            record_id = obj.get("id") or obj.get("record_id") or str(line_no)
            conversations = obj.get("conversations", [])
            human_text, gpt_text = extract_texts(conversations)

            human_file = os.path.join(output_dir, f"human_{record_id}.mp3")
            gpt_file = os.path.join(output_dir, f"gpt_{record_id}.mp3")

            if human_text:
                try:
                    make_mp3(human_text, human_file, lang=lang, slow=slow)
                    created.append(human_file)
                    print(f"Created: {human_file}")
                except Exception as e:
                    print(f"Failed to create human MP3 for id={record_id}: {e}")
            else:
                print(f"No human text for id={record_id}, skipping human_{record_id}.mp3")

            if gpt_text:
                try:
                    make_mp3(gpt_text, gpt_file, lang=lang, slow=slow)
                    created.append(gpt_file)
                    print(f"Created: {gpt_file}")
                except Exception as e:
                    print(f"Failed to create gpt MP3 for id={record_id}: {e}")
            else:
                print(f"No gpt text for id={record_id}, skipping gpt_{record_id}.mp3")

    return created


def main(argv=None):
    parser = argparse.ArgumentParser(description="Generate MP3 files from JSONL conversation file")
    parser.add_argument("-i", "--input", required=True, help="Path to JSONL file")
    parser.add_argument("-o", "--output", default="output_mp3", help="Output directory")
    parser.add_argument("--lang", default="en", help="Language code for TTS (default: en)")
    parser.add_argument("--slow", action="store_true", help="Send slow flag to gTTS (slower speech)")
    args = parser.parse_args(argv)

    # Debug: show working directory and resolved paths
    print(f"CWD: {os.getcwd()}")
    print(f"Script file: {__file__}")
    resolved_input = os.path.abspath(args.input)
    resolved_output = os.path.abspath(args.output)
    print(f"Resolved input: {resolved_input}")
    print(f"Resolved output: {resolved_output}")

    if not os.path.isfile(resolved_input):
        print(f"Input file not found: {resolved_input}")
        sys.exit(2)

    try:
        created = process_file(resolved_input, resolved_output, lang=args.lang, slow=args.slow)
        print(f"Done. Created {len(created)} files in {resolved_output}")
    except Exception as e:
        print(f"Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Crash in main: {e}")
        import traceback
        traceback.print_exc()
        raise
