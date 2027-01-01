import copy, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import pytest
from voice import plan
from retime import retime

VOICES = json.load(open(os.path.join(os.path.dirname(__file__), "..", "..", "channel", "voices.json"), encoding="utf-8"))


def lesson():
    return {"id": "t", "languages": ["en", "hi"], "fps": 24, "scenes": [{
        "id": "s1", "seconds": 9.0, "set": "courtyard", "voice": "kabir", "voice_at": 0.3, "speak": [0.35, 8.0],
        "cast": [{"who": "kabir", "pose": "count", "at": "right"}],
        "narration": {"en": "One, two, three. Three? Again. One, two, three, four. Four leaves!",
                      "hi": "One, two, three. Three? फिर से। One, two, three, four. Four पत्ते!"},
        "texts": [{"id": "t1", "at": "board", "from": 7.0, "to": 9.0, "content": {"en": "4 leaves", "hi": "4 पत्ते"}}],
        "props": {"items": {"kind": "leaf", "count": 4, "layout": "row", "from": 0.0, "clear": 4.0,
                            "touch": [[1, 1.0, 1], [3, 1.5, 2], [4, 2.0, 3], [1, 5.0, 1], [2, 5.5, 2], [3, 6.0, 3], [4, 6.5, 4]]}}}]}


WORDS = {"s1": {"seconds": 12.0, "words": [["One,", 0.1, 0.4], ["two,", 0.8, 1.0], ["three.", 1.5, 1.9], ["Three?", 2.6, 3.0],
                                            ["फिर", 3.6, 3.8], ["से।", 3.9, 4.1], ["One,", 6.0, 6.3], ["two,", 6.8, 7.0], ["three,", 7.5, 7.8],
                                            ["four.", 8.2, 8.6], ["Four", 9.5, 9.8], ["पत्ते!", 9.9, 10.4]]}}


def test_each_scene_gets_its_speakers_voice():
    p = plan(lesson(), "hi", VOICES)
    assert p[0]["voice"] == "hi-IN-MadhurNeural" and p[0]["pitch"] == "+60Hz"
    assert p[0]["text"].startswith("One, two, three.")


def test_changing_the_line_changes_its_key():
    a = plan(lesson(), "hi", VOICES)[0]["key"]
    l = lesson(); l["scenes"][0]["narration"]["hi"] += " वाह!"
    assert plan(l, "hi", VOICES)[0]["key"] != a


def test_language_without_voices_is_refused():
    with pytest.raises(ValueError, match="no voices are set for ta"):
        plan(lesson(), "ta", VOICES)


def test_retime_sets_length_speaking_and_touches_from_the_words():
    l = retime(lesson(), "hi", WORDS, {"s1/t1": ["four", 2]})
    s = l["scenes"][0]
    assert s["seconds"] == {"en": 9.0, "hi": 12.9}               # 0.3 lead + 12.0 + 0.6 tail
    assert s["speak"] == {"en": [0.35, 8.0], "hi": [0.35, 12.3]}
    hi = s["props"]["items"]["touch"]["hi"]
    assert [t[1] for t in hi] == [0.4, 1.1, 1.8, 6.3, 7.1, 7.8, 8.5]   # each number's own word, in order
    assert [t[0] for t in hi] == [1, 3, 4, 1, 2, 3, 4]
    assert s["props"]["items"]["touch"]["en"] == lesson()["scenes"][0]["props"]["items"]["touch"]
    assert s["props"]["items"]["clear"] == {"en": 4.0, "hi": 4.8}  # 1.5 s before the second count starts
    assert s["texts"][0]["from"] == {"en": 7.0, "hi": 9.8} and s["texts"][0]["to"] == {"en": 9.0, "hi": 12.9}


def test_retime_stops_when_a_number_is_not_spoken():
    w = copy.deepcopy(WORDS); w["s1"]["words"] = w["s1"]["words"][:8]
    with pytest.raises(ValueError, match="s1: cannot find 'three' for touch 6"):
        retime(lesson(), "hi", w, {})


def test_retime_keeps_stay_marks_and_english_untouched():
    l = lesson(); l["scenes"][0]["props"]["items"]["touch"][1].append("stay")
    out = retime(l, "hi", WORDS, {})
    assert out["scenes"][0]["props"]["items"]["touch"]["hi"][1][3] == "stay"


def test_retime_adds_the_language_to_the_lesson():
    l = lesson(); l["languages"] = ["en"]
    out = retime(l, "hi", WORDS, {})
    assert out["languages"] == ["en", "hi"]
    assert out["scenes"][0]["seconds"] == {"en": 9.0, "hi": 12.9}


def test_retime_anchor_may_be_given_per_language():
    out = retime(lesson(), "hi", WORDS, {"s1/t1": {"en": ["four", 2], "hi": ["पत्ते", 1]}})
    assert out["scenes"][0]["texts"][0]["from"]["hi"] == 10.2
