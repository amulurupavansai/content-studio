"""Set one language's timings in a lesson from its recorded voice.

Usage: python retime.py <lesson.json> <lang> <audio_dir> [--anchors anchors.json]

Reads <audio_dir>/<scene>.words.json (written by voice.py) and sets, for that language only:
each scene's length, the speaking window, when each counted item is touched (at the moment
its number is spoken), when counted numbers are cleared, and when each text appears. The
other languages' timings are kept. `anchors` says which spoken word brings each text on:
{"s05/t1": ["five", 2]} means the second "five"; a value may also be given per language.
"""
import argparse
import copy
import json
import os
import re

LEAD_DEFAULT, TAIL = 0.3, 0.6
NUMBER = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
          "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty"]
_EDGE = re.compile(r"^[\s,.;:!?।\"'()\-–—]+|[\s,.;:!?।\"'()\-–—]+$")


def _norm(word: str) -> str:
    return _EDGE.sub("", word).lower()


def _per_lang(old, lang: str, new, langs: list[str]):
    """Keep every other language's value and set this one."""
    out = dict(old) if isinstance(old, dict) else {l: copy.deepcopy(old) for l in langs if l != lang}
    out[lang] = new
    return out


def _base(old, lang: str, langs: list[str]):
    """The value to start from: another language's if there is one, else this language's own."""
    if not isinstance(old, dict):
        return old
    for l in langs:
        if l != lang and l in old:
            return old[l]
    return old[lang]


def _find(words: list, target: str, start: int) -> int:
    for i in range(start, len(words)):
        if _norm(words[i][0]) == target:
            return i
    return -1


def retime(lesson: dict, lang: str, words_by_scene: dict, anchors: dict) -> dict:
    out = copy.deepcopy(lesson)
    if lang not in out["languages"]:
        out["languages"] = out["languages"] + [lang]
    langs = out["languages"]
    for scene in out["scenes"]:
        sid = scene["id"]
        if sid not in words_by_scene:
            raise ValueError(f"{sid}: no recorded words for {lang}")
        rec = words_by_scene[sid]
        words, length = rec["words"], float(rec["seconds"])
        lead = scene.get("voice_at", LEAD_DEFAULT)
        lead = float(lead.get(lang, LEAD_DEFAULT) if isinstance(lead, dict) else lead)
        seconds = round(lead + length + TAIL, 1)
        old_seconds = scene["seconds"]
        scene["seconds"] = _per_lang(old_seconds, lang, seconds, langs)
        if scene.get("speak") is not None:
            scene["speak"] = _per_lang(scene["speak"], lang, [round(lead + 0.05, 2), round(lead + length, 2)], langs)
        items = (scene.get("props") or {}).get("items")
        if items and items.get("touch"):
            old = items["touch"]
            base = _base(old, lang, langs)
            new, at = [], 0
            for n, entry in enumerate(base, 1):
                if len(entry) < 3:
                    raise ValueError(f"{sid}: touch {n} shows no number, so it cannot be timed from the voice")
                i = _find(words, NUMBER[entry[2]], at)
                if i < 0:
                    raise ValueError(f"{sid}: cannot find '{NUMBER[entry[2]]}' for touch {n} in the {lang} recording")
                at = i + 1
                new.append([entry[0], round(lead + words[i][1], 2), *entry[2:]])
            items["touch"] = _per_lang(old, lang, new, langs)
            if items.get("clear") is not None:
                old_clear = items["clear"]
                base_clear = _base(old_clear, lang, langs)
                k = next((i for i, e in enumerate(base) if e[1] > base_clear), len(base))
                if 0 < k < len(base):
                    clear = round(max(new[k][1] - 1.5, new[k - 1][1] + 0.8), 2)
                else:
                    clear = round(min(seconds, base_clear), 2)
                items["clear"] = _per_lang(old_clear, lang, clear, langs)
        if items and items.get("arrive"):
            old_arrive = items["arrive"]
            new_arrive = []
            for item, _ in _base(old_arrive, lang, langs):
                key = f"{sid}/arrive/{item}"
                anchor = anchors.get(key)
                if isinstance(anchor, dict):
                    anchor = anchor.get(lang)
                if not anchor:
                    raise ValueError(f"{key}: no anchor word is given, so the arrival cannot be timed from the voice")
                i = -1
                for _n in range(int(anchor[1])):
                    i = _find(words, anchor[0].lower(), i + 1)
                    if i < 0:
                        raise ValueError(f"{key}: the {lang} recording does not say '{anchor[0]}' {anchor[1]} time(s)")
                new_arrive.append([item, round(lead + words[i][1], 2)])
            items["arrive"] = _per_lang(old_arrive, lang, new_arrive, langs)
        for text in scene.get("texts", []):
            key = f"{sid}/{text['id']}"
            anchor = anchors.get(key)
            if isinstance(anchor, dict):
                anchor = anchor.get(lang)
            if anchor:
                word, nth = anchor[0].lower(), int(anchor[1])
                i = -1
                for _ in range(nth):
                    i = _find(words, word, i + 1)
                    if i < 0:
                        raise ValueError(f"{key}: the {lang} recording does not say '{anchor[0]}' {nth} time(s)")
                start = round(lead + words[i][1], 2)
            else:       # no anchor: keep the time this text already has, inside the new length
                start = _base(text["from"], lang, langs)
                start = min(float(start), max(0.0, seconds - 1.0))
            text["from"] = _per_lang(text["from"], lang, start, langs)
            text["to"] = _per_lang(text["to"], lang, seconds, langs)
        for member in scene.get("cast", []):
            if member.get("enters") is not None:
                e = member["enters"]
                base_e = _base(e, lang, langs)
                base_len = _base(old_seconds, lang, langs)
                member["enters"] = _per_lang(e, lang, round(float(base_e) / float(base_len) * seconds, 2), langs)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("lesson"); ap.add_argument("lang"); ap.add_argument("audio")
    ap.add_argument("--anchors")
    a = ap.parse_args()
    with open(a.lesson, encoding="utf-8") as f:
        lesson = json.load(f)
    anchors = {}
    if a.anchors:
        with open(a.anchors, encoding="utf-8") as f:
            anchors = json.load(f)
    words = {}
    for scene in lesson["scenes"]:
        p = os.path.join(a.audio, scene["id"] + ".words.json")
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                words[scene["id"]] = json.load(f)
    new = retime(lesson, a.lang, words, anchors)
    with open(a.lesson, "w", encoding="utf-8") as f:
        json.dump(new, f, ensure_ascii=False, indent=1)
    print("retimed", a.lang, "total %.1f seconds" % sum(s["seconds"][a.lang] for s in new["scenes"] if s.get("only") != "short"))
