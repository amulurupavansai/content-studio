import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from PIL import Image
from render_text import render_texts

LESSON = {"id": "t", "languages": ["en", "hi", "te"], "fps": 24, "scenes": [{
    "id": "s1", "seconds": 5.0, "set": "courtyard", "cast": [], "narration": {"en": "Count to three.", "hi": "तीन तक गिनो।", "te": "మూడు వరకు లెక్కించు."},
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


def test_maths_symbols_in_the_bundled_fonts_are_accepted_and_others_named():
    from render_text import uncovered
    assert uncovered("3 + □ = 5  √9 ≠ ≤ π ₹ × ÷ − ½ △ अनु అను") == []
    assert uncovered("⅓ of 9") == ["⅓"]


def test_text_the_fonts_cannot_draw_stops_the_render(tmp_path):
    import pytest
    from render_text import render_texts
    lesson = {"languages": ["en"], "scenes": [{"id": "s1", "seconds": 2, "set": "courtyard", "narration": {"en": "a third"},
              "texts": [{"id": "t1", "at": "board", "from": 0, "to": 1, "content": {"en": "⅓"}}]}]}
    with pytest.raises(ValueError, match="s1/t1 uses ⅓, which the bundled fonts cannot draw"):
        render_texts(lesson, "en", str(tmp_path))


def test_a_lesson_that_fails_its_check_is_not_drawn(tmp_path):
    import pytest
    from render_text import render_texts
    lesson = {"languages": ["en", "te"], "scenes": [{"id": "s1", "seconds": 2, "set": "courtyard", "narration": {"en": "hello", "te": "హలో"},
              "texts": [{"id": "t1", "at": "board", "from": 0, "to": 1, "content": {"en": "hello"}}]}]}
    with pytest.raises(ValueError, match="s1/t1 has no text for te"):
        render_texts(lesson, "en", str(tmp_path))
