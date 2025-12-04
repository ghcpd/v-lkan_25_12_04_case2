import os
import json
import io
import sys
import pytest
from pathlib import Path

# Ensure project root is on sys.path so tests can import the module
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import convert_jsonl_to_mp3 as conv


class DummyTTS:
    def __init__(self, text, lang="en"):
        self.text = text
        self.lang = lang

    def save(self, path):
        # write small dummy mp3-like bytes so file exists and is non-empty
        with open(path, "wb") as fh:
            fh.write(b"ID3\x03\x00\x00\x00dummy")


@pytest.fixture(autouse=True)
def patch_gtts(monkeypatch):
    # Patch gTTS class used by the module so tests run offline
    monkeypatch.setattr(conv, "gTTS", DummyTTS)
    yield


def test_convert_creates_files(tmp_path):
    sample = [
        {"id": "1", "conversations": [{"from": "human", "value": "Hello"}, {"from": "gpt", "value": "Hi"}]},
        {"id": "2", "conversations": [{"from": "human", "value": "How are you?"}]},
        {"id": "3", "conversations": [{"from": "gpt", "value": "I am fine."}]},
    ]
    jsonl = tmp_path / "sample.jsonl"
    with open(jsonl, "w", encoding="utf-8") as fh:
        for item in sample:
            fh.write(json.dumps(item) + "\n")
    out_dir = tmp_path / "out"
    conv.convert_jsonl_to_mp3(str(jsonl), str(out_dir))

    # Check files exist
    assert (out_dir / "human_1.mp3").exists()
    assert (out_dir / "gpt_1.mp3").exists()
    assert (out_dir / "human_2.mp3").exists()
    assert (out_dir / "gpt_3.mp3").exists()

    # Check files are non-empty
    for p in ["human_1.mp3", "gpt_1.mp3", "human_2.mp3", "gpt_3.mp3"]:
        path = out_dir / p
        assert path.stat().st_size > 0


def test_handles_invalid_and_missing(tmp_path):
    lines = [
        '{"id": "4", "conversations": [{"from": "human", "value": "Test"}]}',
        'not a json',
        '{"conversations": [{"from": "gpt", "value": "No id"}]}',
    ]
    jsonl = tmp_path / "bad.jsonl"
    jsonl.write_text("\n".join(lines), encoding="utf-8")
    out_dir = tmp_path / "out2"
    conv.convert_jsonl_to_mp3(str(jsonl), str(out_dir))
    assert (out_dir / "human_4.mp3").exists()
    # Ensure nothing else was created for invalid lines
    files = list(out_dir.iterdir())
    assert len(files) == 1
