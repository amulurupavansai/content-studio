import copy, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lesson import check_lesson


def good():
    return {"id": "t", "languages": ["en", "hi", "te"], "fps": 24, "scenes": [{
        "id": "s1", "seconds": 5.0, "set": "courtyard",
        "cast": [{"who": "anu", "pose": "wonder", "at": "left"}],
        "narration": {"en": "Three plus two is five.", "hi": "तीन और दो मिलकर पाँच होते हैं।", "te": "మూడు, రెండు కలిపితే ఐదు."},
        "texts": [{"id": "t1", "at": "board", "from": 1.0, "to": 5.0,
                   "content": {"en": "3 + 2 = 5", "hi": "3 + 2 = 5", "te": "3 + 2 = 5"}}]}]}


def test_clean_lesson_has_no_errors():
    assert check_lesson(good()) == []


def test_missing_language_names_scene_and_language():
    l = good(); del l["scenes"][0]["texts"][0]["content"]["te"]
    assert "s1/t1 has no text for te" in check_lesson(l)


def test_missing_narration_language_is_reported():
    l = good(); l["scenes"][0]["narration"]["hi"] = ""
    assert "s1 has no narration for hi" in check_lesson(l)


def test_number_on_screen_not_in_narration_is_reported():
    l = good(); l["scenes"][0]["texts"][0]["content"]["en"] = "3 + 2 = 6"
    errs = check_lesson(l)
    assert any("s1/t1 shows 6 but the en narration does not say it" in e for e in errs)


def test_number_said_as_digits_counts():
    l = good(); l["scenes"][0]["narration"]["en"] = "3 plus 2 is 5."
    assert check_lesson(l) == []


def test_two_digit_number_words_count_in_each_language():
    l = good()
    s = l["scenes"][0]
    s["texts"][0]["content"] = {k: "21" for k in ("en", "hi", "te")}
    s["narration"] = {"en": "There are twenty-one mangoes.", "hi": "यहाँ इक्कीस आम हैं।", "te": "ఇక్కడ ఇరవై ఒకటి మామిడి పండ్లు ఉన్నాయి."}
    assert check_lesson(l) == []


def test_two_is_not_found_inside_twenty():
    l = good()
    s = l["scenes"][0]
    s["texts"][0]["content"]["en"] = "2"
    s["narration"]["en"] = "Twenty birds sat on a wire."
    assert any("s1/t1 shows 2 but the en narration does not say it" in e for e in check_lesson(l))


def test_text_window_outside_scene_is_reported():
    l = good(); l["scenes"][0]["texts"][0]["to"] = 6.0
    assert "s1/t1 ends at 6.0 but the scene is 5.0 seconds" in check_lesson(l)


def test_unknown_cast_member_is_reported():
    l = good(); l["scenes"][0]["cast"][0]["who"] = "raju"
    assert "s1 uses unknown character raju" in check_lesson(l)


def test_scene_for_language_picks_that_languages_timing():
    from lesson import scene_for
    s = good()["scenes"][0]
    s["texts"][0]["from"] = {"en": 1.0, "hi": 2.5, "te": 3.0}
    s["cast"][0]["enters"] = {"en": 1.0, "hi": 1.5, "te": 2.0}
    s["props"] = {"mangoes": {"left": 3, "right": 2, "action": "count",
                              "beats": {"en": [1, 2, 3, 4, 5], "hi": [1.5, 2, 2.5, 3, 3.5], "te": [1, 2, 3, 4, 4.5]}}}
    hi = scene_for(s, "hi")
    assert hi["texts"][0]["from"] == 2.5 and hi["texts"][0]["to"] == 5.0
    assert hi["cast"][0]["enters"] == 1.5
    assert hi["props"]["mangoes"]["beats"] == [1.5, 2, 2.5, 3, 3.5]
    assert hi["narration"]["hi"].startswith("तीन")           # language text is left alone
    assert s["texts"][0]["from"]["hi"] == 2.5                 # the lesson itself is not changed


def test_per_language_timing_is_checked_for_each_language():
    l = good(); l["scenes"][0]["texts"][0]["to"] = {"en": 5.0, "hi": 5.0, "te": 9.0}
    assert check_lesson(l) == ["s1/t1 ends at 9.0 but the scene is 5.0 seconds (te)"]


def test_per_language_timing_missing_a_language_is_named():
    l = good(); l["scenes"][0]["texts"][0]["from"] = {"en": 1.0, "hi": 1.0}
    assert check_lesson(l) == ["s1/t1 has no 'from' time for te"]


def with_mangoes(**more):
    l = good(); l["scenes"][0]["props"] = {"mangoes": {"left": 3, "right": 2, **more}}
    return l


def test_known_prop_with_good_values_has_no_errors():
    assert check_lesson(with_mangoes(action="count", beats=[1, 2, 3, 4, 4.5])) == []


def test_unknown_prop_is_reported():
    l = good(); l["scenes"][0]["props"] = {"balloons": {"count": 4}}
    assert "s1 uses unknown prop balloons" in check_lesson(l)


def test_mangoes_without_counts_is_reported():
    l = good(); l["scenes"][0]["props"] = {"mangoes": {"left": 3}}
    assert "s1 mangoes needs whole numbers 'left' and 'right'" in check_lesson(l)


def test_unknown_mango_action_is_reported():
    assert "s1 mangoes has unknown action spin" in check_lesson(with_mangoes(action="spin"))


def test_beats_must_match_the_number_of_mangoes_in_each_language():
    l = with_mangoes(action="count", beats={"en": [1, 2, 3, 4, 4.5], "hi": [1, 2, 3, 4, 4.5], "te": [1, 2]})
    assert check_lesson(l) == ["s1 mangoes has 2 beats but 5 mangoes (te)"]


def test_prop_timing_missing_a_language_is_named():
    l = with_mangoes(action="arrive", at={"en": 1.0, "hi": 1.2})
    assert check_lesson(l) == ["s1 mangoes has no 'at' time for te"]
