import os
import json
from gtts import gTTS


def ensure_dir(path):
    if not os.path.exists(path):
        os.makedirs(path, exist_ok=True)


def convert_file(jsonl_path, out_dir):
    ensure_dir(out_dir)
    with open(jsonl_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                print(f"Skipping invalid JSON line: {line[:60]}")
                continue

            id_ = obj.get('id')
            convs = obj.get('conversations')
            if id_ is None or not convs:
                print(f"Skipping entry without id or conversations: {obj}")
                continue

            # find human and gpt messages
            human_text = None
            gpt_text = None
            for msg in convs:
                if msg.get('from') == 'human' and human_text is None:
                    human_text = msg.get('value')
                elif msg.get('from') == 'gpt' and gpt_text is None:
                    gpt_text = msg.get('value')

            if human_text:
                out_path = os.path.join(out_dir, f"human_{id_}.mp3")
                try:
                    tts = gTTS(human_text, lang='en')
                    tts.save(out_path)
                    print(f"Wrote {out_path}")
                except Exception as e:
                    print(f"Failed to synth human for id {id_}: {e}")

            if gpt_text:
                out_path = os.path.join(out_dir, f"gpt_{id_}.mp3")
                try:
                    tts = gTTS(gpt_text, lang='en')
                    tts.save(out_path)
                    print(f"Wrote {out_path}")
                except Exception as e:
                    print(f"Failed to synth gpt for id {id_}: {e}")


if __name__ == '__main__':
    import argparse

    p = argparse.ArgumentParser(description='Convert JSONL conversation file to MP3s')
    p.add_argument('jsonl', nargs='?', default='text_convert_mp3.jsonl', help='Path to JSONL file')
    p.add_argument('--out', default='mp3_output', help='Output directory')

    args = p.parse_args()
    convert_file(args.jsonl, args.out)
