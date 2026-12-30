import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from PIL import Image
from render_text import render_texts

LESSON = {"id": "t", "languages": ["en", "hi", "te"], "fps": 24, "scenes": [{
    "id": "s1", "seconds": 5.0, "set": "courtyard", "cast": [], "narration": {"en": "", "hi": "", "te": ""},
    "texts": [{"id": "t1", "at": "board", "from": 0, "to": 5,
               "content": {"en": "Count: 3", "hi": "गिनती: क्षत्रिय 3", "te": "లెక్క: త్రిభుజం 3"}}]}]}


def has_ink(path):
    return Image.open(path).convert("RGBA").getchannel("A").getextrema()[1] > 0


def test_png_is_made_for_each_text(tmp_path):
    out = render_texts(LESSON, "en", str(tmp_path))
    assert set(out) == {"s1/t1"} and os.path.getsize(out["s1/t1"]) > 0


def test_telugu_and_hindi_pngs_have_ink(tmp_path):
    for lang in ("hi", "te"):
        out = render_texts(LESSON, lang, str(tmp_path / lang))
        assert has_ink(out["s1/t1"])


def test_png_background_is_transparent(tmp_path):
    out = render_texts(LESSON, "en", str(tmp_path))
    assert Image.open(out["s1/t1"]).convert("RGBA").getpixel((0, 0))[3] == 0
