import copy, json, os, sys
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


def errs_after(change):
    l = good(); change(l["scenes"][0]); return check_lesson(l)


def test_shunya_the_name_is_not_the_number_zero_in_hindi():
    def ch(s):
        s["narration"]["hi"] = "शून्य कहता है तीन और दो मिलकर पाँच होते हैं।"
        s["texts"][0]["content"]["hi"] = "3 + 2 + 0 = 5"
    assert "s1/t1 shows 0 but the hi narration does not say it" in errs_after(ch)


def test_zero_said_as_zero_counts_in_hindi_and_telugu():
    from lesson import numbers_said
    assert "0" in numbers_said("तीन में से तीन गए तो ज़ीरो बचा", "hi")
    assert "0" in numbers_said("మూడు లోంచి మూడు తీస్తే జీరో", "te")


def test_telugu_article_oka_is_not_the_number_one():
    from lesson import numbers_said
    assert "1" not in numbers_said("అను ఒక పండు తిన్నది", "te")


def test_lesson_without_languages_is_reported():
    l = good(); del l["languages"]
    assert check_lesson(l) == ["lesson has no 'languages' list"]


def test_character_without_a_model_is_reported():
    import lesson as L
    saved = L.POSES.pop("kabir")
    try:
        assert "s1 uses kabir, who has no 3D model yet" in errs_after(lambda s: s["cast"][0].update(who="kabir", pose="rest"))
    finally:
        L.POSES["kabir"] = saved


def test_unknown_pose_is_reported():
    assert "s1 anu has no pose dance" in errs_after(lambda s: s["cast"][0].update(pose="dance"))
    assert "s1 anu has no pose dance" in errs_after(lambda s: s["cast"][0].update(then="dance", enters=1.0))


def test_unknown_place_for_a_character_is_reported():
    assert "s1 puts anu at unknown place roof" in errs_after(lambda s: s["cast"][0].update(at="roof"))


def test_unknown_set_is_reported():
    assert "s1 uses unknown set beach" in errs_after(lambda s: s.update(set="beach"))


def test_unknown_place_for_a_text_is_reported():
    assert "s1/t1 is at unknown place wall" in errs_after(lambda s: s["texts"][0].update(at="wall"))


def test_text_without_a_start_time_is_reported():
    assert "s1/t1 has no 'from' time" in errs_after(lambda s: s["texts"][0].pop("from"))


def test_repeated_scene_and_text_ids_are_reported():
    l = good(); l["scenes"].append(copy.deepcopy(l["scenes"][0]))
    l["scenes"][0]["texts"].append(copy.deepcopy(l["scenes"][0]["texts"][0]))
    errs = check_lesson(l)
    assert "scene id s1 is used twice" in errs and "s1 has two texts called t1" in errs


def test_entry_time_is_checked_for_each_language():
    assert "s1 anu has no 'enters' time for te" in errs_after(lambda s: s["cast"][0].update(enters={"en": 1, "hi": 1}))
    assert "s1 anu enters at 9.0 but the scene is 5.0 seconds" in errs_after(lambda s: s["cast"][0].update(enters=9.0))


def test_prop_times_must_be_inside_the_scene():
    assert "s1 mangoes has a beat at 99 but the scene is 5.0 seconds" in check_lesson(
        with_mangoes(action="count", beats=[1, 2, 3, 4, 99]))
    assert "s1 mangoes arrives at 7.0 but the scene is 5.0 seconds" in check_lesson(with_mangoes(action="arrive", at=7.0))


def test_more_mangoes_than_the_bench_holds_is_reported():
    l = good(); l["scenes"][0]["props"] = {"mangoes": {"left": 12, "right": 8}}
    assert "s1 mangoes has 20 mangoes but the bench holds 8" in check_lesson(l)


def test_scene_stamp_changes_with_settings_and_with_the_text_pictures(tmp_path):
    from lesson import scene_stamp
    s = good()["scenes"][0]
    d = tmp_path / "s1"; d.mkdir(); (d / "t1.png").write_bytes(b"one")
    a = scene_stamp(s, str(tmp_path), "en", 100, "eevee", 32)
    assert a == scene_stamp(s, str(tmp_path), "en", 100, "eevee", 32)
    assert a != scene_stamp(s, str(tmp_path), "en", 25, "eevee", 32)
    assert a != scene_stamp(s, str(tmp_path), "hi", 100, "eevee", 32)
    (d / "t1.png").write_bytes(b"two")
    assert a != scene_stamp(s, str(tmp_path), "en", 100, "eevee", 32)


def test_lists_of_models_poses_places_and_sets_match_the_blender_code():
    import ast, lesson as L
    blender = os.path.join(os.path.dirname(__file__), "..", "..", "blender")
    def names(file, var):
        tree = ast.parse(open(os.path.join(blender, file), encoding="utf-8").read())
        node = next(n.value for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) == var)
        return node
    poses = {k.value: {p.value for p in v.keys} for k, v in zip(names("characters.py", "POSES").keys, names("characters.py", "POSES").values)}
    assert poses == L.POSES
    assert {k.value for k in names("characters.py", "BUILDERS").keys} == set(L.POSES)
    assert {k.value for k in names("build_scene.py", "SLOT_X").keys} == L.CAST_PLACES
    assert {k.value for k in names("build_scene.py", "SETS").keys} == L.SETS
    assert {k.value for k in names("build_scene.py", "CAMERAS").keys} == L.CAMERAS
    assert {k.value for k in names("build_scene.py", "PORTRAIT").keys} == L.CAMERAS
    props = open(os.path.join(blender, "props.py"), encoding="utf-8").read()
    assert all(('"%s"' % k) in props or k == "token" for k in L.ITEM_KINDS)


def with_items(**more):
    l = good()
    l["scenes"][0]["props"] = {"items": {"kind": "leaf", "count": 3, "layout": "row", "from": 0.5,
                                         "touch": [[1, 1.0, 1], [2, 2.0, 2], [3, 3.0, 3]], **more}}
    l["scenes"][0]["narration"] = {"en": "One, two, three. Three plus two is five.", "hi": "एक, दो, तीन। तीन और दो मिलकर पाँच होते हैं।",
                                   "te": "ఒకటి, రెండు, మూడు. మూడు, రెండు కలిపితే ఐదు."}
    return l


def test_scene_with_items_voice_and_camera_passes():
    l = with_items(); l["scenes"][0].update(voice="anu", camera="bench", speak=[0.2, 4.0]); l["short"] = ["s1"]
    assert check_lesson(l) == []


def test_voice_must_be_the_narrator_or_someone_in_the_scene():
    assert "s1 is voiced by shunya, who is not in the scene" in errs_after(lambda s: s.update(voice="shunya"))


def test_unknown_camera_is_reported():
    assert "s1 uses unknown camera drone" in errs_after(lambda s: s.update(camera="drone"))


def test_short_must_name_real_scenes():
    l = good(); l["short"] = ["s1", "s9"]
    assert "short names unknown scene s9" in check_lesson(l)


def test_speaking_window_must_be_inside_the_scene():
    assert "s1 speaking ends at 9.0 but the scene is 5.0 seconds" in errs_after(lambda s: s.update(voice="anu", speak=[0.5, 9.0]))


def test_unknown_item_kind_is_reported():
    assert "s1 items has unknown kind dragon" in check_lesson(with_items(kind="dragon"))


def test_item_count_must_be_one_to_nine():
    assert "s1 items needs a count from 1 to 9" in check_lesson(with_items(count=12))


def test_touching_an_item_that_is_not_there_is_reported():
    assert "s1 items touches item 4 but there are only 3" in check_lesson(with_items(touch=[[4, 1.0, 1]]))


def test_touch_after_the_scene_ends_is_reported():
    assert "s1 items has a touch at 8.0 but the scene is 5.0 seconds" in check_lesson(with_items(touch=[[1, 8.0, 1]]))


def test_number_shown_at_a_touch_must_be_said():
    assert "s1 items shows 7 but the en narration does not say it" in check_lesson(with_items(touch=[[1, 1.0, 7]]))


def test_per_language_touch_times_are_resolved_and_checked():
    from lesson import scene_for
    l = with_items(touch={"en": [[1, 1.0, 1]], "hi": [[1, 1.5, 1]]})
    assert "s1 items has no 'touch' time for te" in check_lesson(l)
    assert scene_for(l["scenes"][0], "hi")["props"]["items"]["touch"] == [[1, 1.5, 1]]


def test_scene_only_for_the_short_must_be_listed_in_the_short():
    assert "s1 is only for the short but the short does not list it" in errs_after(lambda s: s.update(only="short"))


def test_unknown_only_value_is_reported():
    assert "s1 has unknown 'only' value reel" in errs_after(lambda s: s.update(only="reel"))


def test_scene_only_for_the_short_passes_when_listed():
    l = good(); l["scenes"][0]["only"] = "short"; l["short"] = ["s1"]
    assert check_lesson(l) == []


def test_a_touch_may_be_marked_stay_and_nothing_else():
    assert check_lesson(with_items(touch=[[1, 1.0, 1], [1, 1.5, 2, "stay"]])) == []
    assert "s1 items has a touch marked hop, only 'stay' is known" in check_lesson(with_items(touch=[[1, 1.0, 1, "hop"]]))


def test_clear_time_must_be_inside_the_scene_and_is_resolved_per_language():
    from lesson import scene_for
    assert "s1 items clears at 9.0 but the scene is 5.0 seconds" in check_lesson(with_items(clear=9.0))
    l = with_items(clear={"en": 2.5, "hi": 3.0, "te": 3.5})
    assert check_lesson(l) == []
    assert scene_for(l["scenes"][0], "te")["props"]["items"]["clear"] == 3.5


# ---- final review fixes ----

def test_caption_under_a_camera_that_cannot_see_it_is_refused():
    assert "s1/t1 is a caption, which the bench camera does not show" in errs_after(
        lambda s: (s.update(camera="bench"), s["texts"][0].update(at="caption")))


def test_board_text_under_a_close_up_camera_is_refused():
    assert "s1/t1 is on the board, which the left camera cuts off" in errs_after(
        lambda s: (s.update(camera="left"), s["texts"][0].update(at="board")))


def test_character_voice_needs_a_speaking_time():
    assert "s1 is voiced by anu but has no 'speak' time" in errs_after(lambda s: s.update(voice="anu"))


def test_speaking_time_must_run_forward_inside_the_scene():
    for bad in ([4, 1], [-1, 2], [1], 3):
        assert "s1 'speak' must be [start, end] with 0 <= start < end" in errs_after(lambda s: s.update(voice="anu", speak=bad))


def test_voice_at_must_be_a_time_inside_the_scene():
    for bad in (-0.5, 99, "soon"):
        assert "s1 'voice_at' must be a time from 0 to 5.0 seconds" in errs_after(lambda s: s.update(voice_at=bad))


def test_per_language_times_must_cover_every_language():
    assert "s1 has no 'voice_at' time for te" in errs_after(lambda s: s.update(voice_at={"en": 0.2, "hi": 0.2}))
    assert "s1 has no 'speak' time for te" in errs_after(lambda s: s.update(voice="anu", speak={"en": [0, 1], "hi": [0, 1]}))
    assert "s1 items has no 'from' time for te" in check_lesson(with_items(**{"from": {"en": 0, "hi": 0}}))
    assert "s1 items has no 'clear' time for te" in check_lesson(with_items(clear={"en": 1, "hi": 1}))


def test_unknown_layout_is_reported():
    assert "s1 items has unknown layout ring" in check_lesson(with_items(layout="ring"))


def test_touch_must_be_a_whole_item_at_a_time_after_the_items_appear():
    assert "s1 items has a touch that is not [item, seconds, number]" in check_lesson(with_items(touch=[[1]]))
    assert "s1 items has a touch that is not [item, seconds, number]" in check_lesson(with_items(touch=["one"]))
    assert "s1 items has a touch that is not [item, seconds, number]" in check_lesson(with_items(touch=[[1.5, 1.0, 1]]))
    assert "s1 items has a touch at 0.2 before the items appear at 0.5" in check_lesson(with_items(touch=[[1, 0.2, 1]]))


def test_malformed_lessons_give_messages_not_python_errors():
    cases = [lambda s: s.update(speak=3, voice="anu"), lambda s: s.update(props={"items": []}), lambda s: s.update(camera=["wide"]),
             lambda s: s["cast"][0].pop("who"), lambda s: s["cast"][0].pop("pose"), lambda s: s.pop("seconds"),
             lambda s: s["texts"][0].update({"from": "now"})]
    for change in cases:
        assert errs_after(change), change
    l = good(); l["short"] = 3
    assert check_lesson(l)


def test_stamp_ignores_what_does_not_change_the_picture(tmp_path):
    from lesson import scene_stamp
    s = good()["scenes"][0]
    base = scene_stamp(s, str(tmp_path), "en", 100, "eevee", 16)
    later = json.loads(json.dumps(s)); later["voice_at"] = 0.7; later["narration"]["hi"] = "कुछ और"
    assert scene_stamp(later, str(tmp_path), "en", 100, "eevee", 16) == base


def test_stamp_changes_with_the_number_pictures_and_the_drawing_code(tmp_path, monkeypatch):
    import lesson as L
    s = with_items()["scenes"][0]
    base = L.scene_stamp(s, str(tmp_path), "en", 100, "eevee", 16)
    (tmp_path / "_digits").mkdir(); (tmp_path / "_digits" / "1.png").write_bytes(b"new picture")
    with_digit = L.scene_stamp(s, str(tmp_path), "en", 100, "eevee", 16)
    assert with_digit != base
    code = tmp_path / "code.py"; code.write_text("a = 1")
    monkeypatch.setattr(L, "CODE_FILES", [str(code)])
    one = L.scene_stamp(s, str(tmp_path), "en", 100, "eevee", 16)
    code.write_text("a = 2")
    assert L.scene_stamp(s, str(tmp_path), "en", 100, "eevee", 16) != one


def test_speaking_mouth_moves_even_in_an_open_mouthed_pose():
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "blender"))
    from motion import mouth_open
    assert mouth_open(True, 1.0, None) == 1.0        # silent cheer: wide open
    assert mouth_open(False, 1.0, None) == 0.0
    assert mouth_open(True, 1.0, 0.3) == 0.3         # speaking: follows the talk, whatever the pose
    assert mouth_open(False, 1.0, 0.8) == 0.8


def test_first_number_fits_in_the_vertical_bench_shot():
    import ast
    src = open(os.path.join(os.path.dirname(__file__), "..", "..", "blender", "build_scene.py"), encoding="utf-8").read()
    vals = {n.targets[0].id: ast.literal_eval(n.value) for n in ast.parse(src).body
            if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in ("PORTRAIT", "PORTRAIT_DRIFT")}
    x, y, z, lens, tilt = vals["PORTRAIT"]["bench"]
    half_width = (abs(y) - 0.3) * 18 / lens * 9 / 16
    assert half_width - vals["PORTRAIT_DRIFT"] >= 4 * 0.27 + 0.2     # nine items and half a number badge


def test_numbers_beyond_nine_get_a_picture():
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
    from render_text import digits_needed
    l = with_items(touch=[[1, 1.0, 10]])
    assert "10" in digits_needed(l, "en") and "3" in digits_needed(l, "en")


# ---- a scene's length per language; English number words inside Hindi and Telugu ----

def test_english_number_words_count_inside_hindi_and_telugu():
    from lesson import numbers_said
    assert "7" in numbers_said("कबीर ने कहा seven!", "hi")
    assert {"1", "2"} <= numbers_said("One, two అని లెక్కపెట్టాడు.", "te")


def test_scene_length_may_differ_by_language():
    from lesson import scene_for
    l = good()
    l["scenes"][0]["seconds"] = {"en": 5.0, "hi": 7.0, "te": 6.0}
    assert check_lesson(l) == []
    assert scene_for(l["scenes"][0], "hi")["seconds"] == 7.0


def test_scene_length_missing_a_language_is_named():
    l = good()
    l["scenes"][0]["seconds"] = {"en": 5.0, "hi": 7.0}
    assert "s1 has no 'seconds' time for te" in check_lesson(l)


def test_timings_are_checked_against_their_own_language_length():
    l = good()
    l["scenes"][0]["seconds"] = {"en": 5.0, "hi": 7.0, "te": 7.0}
    l["scenes"][0]["texts"][0]["to"] = {"en": 6.5, "hi": 6.5, "te": 6.5}
    errs = check_lesson(l)
    assert "s1/t1 ends at 6.5 but the scene is 5.0 seconds (en)" in errs
    assert not any("(hi)" in e or "(te)" in e for e in errs)
