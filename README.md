# JSONL -> MP3 converter

This repository contains a small script to convert each record in a JSONL file into two MP3 audio files: one for the human text and one for the GPT text.

Files added:

- `convert_jsonl_to_mp3.py` — main converter script.
- `requirements.txt` — Python package requirements (gTTS).

Usage
1. Install dependencies:

```sh
python -m pip install -r requirements.txt
```

2. Run the converter (defaults to `text_convert_mp3.jsonl` in the current directory):

```sh
python convert_jsonl_to_mp3.py --input text_convert_mp3.jsonl --outdir mp3_output
```

This will produce files with names like `human_<id>.mp3` and `gpt_<id>.mp3` in the output directory.

Notes
- The script uses `gTTS` (Google Text-to-Speech) so an internet connection is required.
- If your JSONL schema differs, adjust the script accordingly (it expects `id` and a `conversations` array with `from` and `value` fields).
