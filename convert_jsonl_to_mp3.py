import json
import os
import argparse
from gtts import gTTS


def text_to_mp3(text: str, out_path: str, lang: str = "en") -> None:
    """Convert text to an MP3 file using gTTS."""
    tts = gTTS(text=text, lang=lang)
    tts.save(out_path)


def convert_jsonl_to_mp3(jsonl_path: str, out_dir: str) -> None:
    os.makedirs(out_dir, exist_ok=True)
    with open(jsonl_path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError:
                print(f"Skipping invalid JSON line: {line}")
                continue
            id_ = item.get("id")
            if id_ is None:
                print(f"Skipping item with no id: {item}")
                continue
            conversations = item.get("conversations", [])
            human_text = None
            gpt_text = None
            for msg in conversations:
                if msg.get("from") == "human":
                    human_text = msg.get("value")
                elif msg.get("from") == "gpt":
                    gpt_text = msg.get("value")
            if human_text:
                out_file = os.path.join(out_dir, f"human_{id_}.mp3")
                text_to_mp3(human_text, out_file)
            if gpt_text:
                out_file = os.path.join(out_dir, f"gpt_{id_}.mp3")
                text_to_mp3(gpt_text, out_file)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("jsonl_path", help="Path to the JSONL file")
    parser.add_argument("out_dir", help="Directory to write MP3 files into")
    args = parser.parse_args()
    convert_jsonl_to_mp3(args.jsonl_path, args.out_dir)
