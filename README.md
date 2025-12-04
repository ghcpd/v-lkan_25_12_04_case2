# JSONL to MP3 converter

Usage:

1. Install dependencies:

```
pip install -r requirements.txt
```

2. Run the converter from the repo root:

```
python convert_jsonl_to_mp3.py text_convert_mp3.jsonl --out mp3_output
```

This writes `human_<id>.mp3` and `gpt_<id>.mp3` into `mp3_output/`.
