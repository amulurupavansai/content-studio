import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "blender"))
from lesson import check_lesson, scene_for
from motion import item_start
from retime import retime


def lesson(**items):
    base = {"kind": "plate", "count": 7, "layout": "row", "from": 0.0, "touch": [[6, 2.0, 6], [7, 6.0, 7]], "arrive": [[7, 4.0]]}
    base.update(items)
    return {"id": "t", "languages": ["en"], "fps": 24, "scenes": [{
        "id": "s1", "seconds": 8.0, "set": "courtyard", "cast": [{"who": "anu", "pose": "count", "at": "left"}],
        "narration": {"en": "These are six. One more plate. Seven!"}, "props": {"items": base}}]}


def test_item_that_arrives_later_is_accepted():
    assert check_lesson(lesson()) == []


def test_arrival_of_an_item_that_does_not_exist_is_reported():
    assert "s1 items has item 8 arriving but there are only 7" in check_lesson(lesson(arrive=[[8, 4.0]]))


def test_arrival_after_the_scene_ends_is_reported():
    assert "s1 items has an arrival at 9.0 but the scene is 8.0 seconds" in check_lesson(lesson(arrive=[[7, 9.0]]))


def test_touching_an_item_before_it_arrives_is_reported():
    assert "s1 items touches item 7 at 6.0 before it arrives at 7.0" in check_lesson(lesson(arrive=[[7, 7.0]]))


def test_malformed_arrival_is_reported():
    assert "s1 items has an arrival that is not [item, seconds]" in check_lesson(lesson(arrive=[[7]]))
    assert "s1 items has an arrival that is not [item, seconds]" in check_lesson(lesson(arrive="soon"))


def test_arrival_may_be_given_per_language():
    l = lesson(arrive={"en": [[7, 4.0]], "hi": [[7, 5.0]]})
    assert check_lesson(l) == []
    assert scene_for(l["scenes"][0], "en")["props"]["items"]["arrive"] == [[7, 4.0]]


def test_item_start_is_its_arrival_or_its_place_in_the_row():
    assert item_start(0.0, 6, [[7, 4.0]]) == 4.0          # item 7 (index 6) waits for its arrival
    assert abs(item_start(1.0, 2, [[7, 4.0]]) - 1.16) < 1e-9   # the others pop in one after another
    assert item_start(0.0, 0, None) == 0.0


def test_retime_sets_an_arrival_from_its_anchor_word():
    words = {"s1": {"seconds": 6.0, "words": [["These", 0.1, 0.3], ["are", 0.4, 0.5], ["six.", 0.6, 1.0], ["One", 1.8, 2.0],
                                               ["more", 2.1, 2.4], ["plate.", 2.5, 3.0], ["Seven!", 4.0, 4.6]]}}
    out = retime(lesson(), "en", words, {"s1/arrive/7": ["more", 1]})
    it = out["scenes"][0]["props"]["items"]
    assert it["arrive"] == {"en": [[7, 2.4]]}
    assert it["touch"] == {"en": [[6, 0.9, 6], [7, 4.3, 7]]}


def test_retime_refuses_an_arrival_without_an_anchor():
    words = {"s1": {"seconds": 6.0, "words": [["six.", 0.6, 1.0], ["Seven!", 4.0, 4.6]]}}
    try:
        retime(lesson(), "en", words, {})
    except ValueError as e:
        assert "s1/arrive/7: no anchor word is given" in str(e)
    else:
        raise AssertionError("expected an error")
