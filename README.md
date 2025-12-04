# Generate MP3s from JSONL conversations ✅

This repository snippet includes a small Python script that converts each record in a JSONL file into two MP3 audio files: one for the human text and one for the GPT text.

Files added:

- `generate_mp3_from_jsonl.py` — main script
- `requirements.txt` — Python dependencies (gTTS)

Usage (Windows cmd.exe):

1) Create a virtual environment and install dependencies:

   python -m venv .venv
   .venv\Scripts\activate
   python -m pip install -r requirements.txt

2) Run the script:

   python generate_mp3_from_jsonl.py -i text_convert_mp3.jsonl -o output_mp3

Options:
- `--lang` specify language code (default: en)
- `--slow` produce slower speech

Output files will be placed in the `output_mp3` folder and named like `human_<id>.mp3` and `gpt_<id>.mp3`.

Notes
- The script uses gTTS (Google Translate TTS) which requires an internet connection.
- The script concatenates multiple human or GPT turns into a single file per record.
