import argparse
import json
import os
from pathlib import Path
from typing import List, Dict

try:
    from gtts import gTTS
except ImportError as e:  # pragma: no cover - informative message when dependency missing
    raise SystemExit("gTTS is required. Install with `pip install gtts`.") from e


def load_jsonl(path: Path) -> List[Dict]:
    records = []
    with path.open("r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError as e:
                raise ValueError(f"Invalid JSON on line {line_no}: {e}") from e
            records.append(rec)
    return records


def collect_texts(conversations: List[Dict], speaker: str, sep: str = " ") -> str:
    parts = [c.get("value", "") for c in conversations if c.get("from") == speaker]
    return sep.join(p.strip() for p in parts if p and p.strip())


def synthesize(text: str, outfile: Path, lang: str = "en", slow: bool = False):
    if not text:
        print(f"[skip] Empty text for {outfile.name}")
        return
    tts = gTTS(text=text, lang=lang, slow=slow)
    tts.save(str(outfile))
    print(f"[ok] {outfile}")


def process(input_path: Path, output_dir: Path, lang: str = "en", sep: str = " ", skip_existing: bool = True, slow: bool = False):
    output_dir.mkdir(parents=True, exist_ok=True)
    records = load_jsonl(input_path)

    for rec in records:
        rec_id = str(rec.get("id", ""))
        if not rec_id:
            print("[warn] Record without id, skipping")
            continue
        conv = rec.get("conversations") or []
        if not isinstance(conv, list):
            print(f"[warn] Record {rec_id} has malformed conversations, skipping")
            continue

        human_text = collect_texts(conv, "human", sep=sep)
        gpt_text = collect_texts(conv, "gpt", sep=sep)

        human_out = output_dir / f"human_{rec_id}.mp3"
        gpt_out = output_dir / f"gpt_{rec_id}.mp3"

        if skip_existing and human_out.exists():
            print(f"[skip] {human_out} exists")
        else:
            synthesize(human_text, human_out, lang=lang, slow=slow)

        if skip_existing and gpt_out.exists():
            print(f"[skip] {gpt_out} exists")
        else:
            synthesize(gpt_text, gpt_out, lang=lang, slow=slow)


def main():
    parser = argparse.ArgumentParser(description="Convert JSONL conversation records to MP3 using gTTS.")
    parser.add_argument("--input", "-i", type=Path, default=Path("text_convert_mp3.jsonl"), help="Path to JSONL file")
    parser.add_argument("--output-dir", "-o", type=Path, default=Path("audio_output"), help="Directory to store MP3 files")
    parser.add_argument("--lang", "-l", default="en", help="Language code for TTS (default: en)")
    parser.add_argument("--sep", default=" ", help="Separator when joining multiple utterances per speaker")
    parser.add_argument("--no-skip-existing", action="store_true", help="Re-generate files even if they exist")
    parser.add_argument("--slow", action="store_true", help="Use slow speech (gTTS slow=True)")

    args = parser.parse_args()
    skip_existing = not args.no_skip_existing

    process(args.input, args.output_dir, lang=args.lang, sep=args.sep, skip_existing=skip_existing, slow=args.slow)


if __name__ == "__main__":
    main()
