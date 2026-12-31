"""Load and check a lesson file (see ../README.md for the format)."""
import copy
import hashlib
import json
import os
import re

KNOWN_CAST = {"anu", "kabir", "meera", "shunya"}
# What the Blender code can draw today. A test keeps these in step with blender/*.py.
POSES = {"anu": {"rest", "wonder", "count", "cheer"}, "shunya": {"rest", "roll", "point", "cheer"},
         "kabir": {"rest", "boast", "oops", "think", "count", "cheer"}, "meera": {"rest", "explain", "hint", "proud"}}
CAST_PLACES = {"left", "right", "centre", "farleft", "farright"}
TEXT_PLACES = {"board", "caption"}
SETS = {"courtyard"}
BENCH_HOLDS = 8
ITEM_KINDS = {"leaf", "plate", "token"}
ITEMS_MAX = 9
CAMERAS = {"wide", "left", "right", "board", "bench"}

_EN_UNITS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
_EN_TENS = {20: "twenty", 30: "thirty", 40: "forty", 50: "fifty", 60: "sixty", 70: "seventy", 80: "eighty", 90: "ninety"}

_HI = ("शून्य एक दो तीन चार पाँच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस "
       "बीस इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस "
       "चालीस इकतालीस बयालीस तैंतालीस चौवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास पचास इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ "
       "साठ इकसठ बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उनासी "
       "अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पंचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे सौ").split()
# शून्य is the robot's name, so zero is said as ज़ीरो (and జీరో in Telugu)
_HI_ALSO = {"ज़ीरो": 0, "जीरो": 0, "पांच": 5, "छः": 6, "छे": 6, "पन्द्रह": 15, "एक सौ": 100}

_TE_UNITS = "సున్నా ఒకటి రెండు మూడు నాలుగు ఐదు ఆరు ఏడు ఎనిమిది తొమ్మిది పది పదకొండు పన్నెండు పదమూడు పద్నాలుగు పదిహేను పదహారు పదిహేడు పద్దెనిమిది పంతొమ్మిది".split()
_TE_TENS = {20: "ఇరవై", 30: "ముప్పై", 40: "నలభై", 50: "యాభై", 60: "అరవై", 70: "డెబ్బై", 80: "ఎనభై", 90: "తొంభై"}
_TE_ALSO = {"వంద": 100, "నూరు": 100, "జీరో": 0}


def _compose(units, tens):
    words = {w: n for n, w in enumerate(units)}
    for t, tw in tens.items():
        words[tw] = t
        for u in range(1, 10):
            words[f"{tw} {units[u]}"] = t + u
    return words


NUMBER_WORDS = {
    "en": {**_compose(_EN_UNITS, _EN_TENS), "hundred": 100, "one hundred": 100, "a hundred": 100},
    "hi": {**{w: n for n, w in enumerate(_HI) if n}, **_HI_ALSO},
    "te": {**_compose(_TE_UNITS, _TE_TENS), **_TE_ALSO},
}

_NUM = re.compile(r"\d+(?:\.\d+)?")
_PUNCT = re.compile(r"[\s,.;:!?।\"'()\-–—]+")


def numbers_said(text: str, lang: str) -> set[str]:
    """Numbers the narration says, as digit strings. Longest phrase wins, so
    'twenty-one' is 21 and not also 20 and 1."""
    words = NUMBER_WORDS.get(lang, {})
    tokens = [t for t in _PUNCT.split(text.lower()) if t]
    said: set[str] = set()
    i = 0
    while i < len(tokens):
        two = " ".join(tokens[i:i + 2])
        if two in words:
            said.add(str(words[two])); i += 2
        elif tokens[i] in words:
            said.add(str(words[tokens[i]])); i += 1
        else:
            said.update(_NUM.findall(tokens[i])); i += 1
    # decimals are split by the punctuation rule above, so add them whole too
    said.update(_NUM.findall(text))
    return said


def load_lesson(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _pick(value, lang):
    """A timing may be one number for every language, or a number per language."""
    return value[lang] if isinstance(value, dict) else value


def scene_for(scene: dict, lang: str) -> dict:
    """A copy of the scene with every per-language timing resolved to `lang`.

    Timings are text from/to, cast enters, and the prop's at/beats. Each language's
    narration runs at its own pace, so these may differ between languages.
    """
    out = copy.deepcopy(scene)
    for text in out.get("texts", []):
        for f in ("from", "to"):
            text[f] = _pick(text[f], lang)
    for member in out.get("cast", []):
        if "enters" in member:
            member["enters"] = _pick(member["enters"], lang)
    if "speak" in out:
        out["speak"] = _pick(out["speak"], lang)
    for prop in (out.get("props") or {}).values():
        for f in ("at", "beats", "from", "touch", "clear"):
            if f in prop:
                prop[f] = _pick(prop[f], lang)
    return out


MANGO_ACTIONS = {None, "arrive", "count", "join"}


def _check_items(sid: str, it: dict, langs: list[str], seconds: float, narration: dict) -> list[str]:
    if it.get("kind") not in ITEM_KINDS:
        return [f"{sid} items has unknown kind {it.get('kind')}"]
    count = it.get("count")
    if not isinstance(count, int) or not 1 <= count <= ITEMS_MAX:
        return [f"{sid} items needs a count from 1 to {ITEMS_MAX}"]
    errs = []
    touch = it.get("touch") or []
    if isinstance(touch, dict):
        errs.extend(f"{sid} items has no 'touch' time for {lang}" for lang in langs if lang not in touch)
    for lang in langs:
        said = numbers_said(narration.get(lang) or "", lang)
        for entry in (touch.get(lang, []) if isinstance(touch, dict) else touch):
            item, t = entry[0], float(entry[1])
            if not 1 <= item <= count:
                errs.append(f"{sid} items touches item {item} but there are only {count}")
            if t > seconds:
                errs.append(f"{sid} items has a touch at {t} but the scene is {seconds} seconds")
            if len(entry) > 3 and entry[3] != "stay":
                errs.append(f"{sid} items has a touch marked {entry[3]}, only 'stay' is known")
            if len(entry) > 2 and str(entry[2]) not in said:
                errs.append(f"{sid} items shows {entry[2]} but the {lang} narration does not say it")
    clear = it.get("clear")
    for t in (clear.values() if isinstance(clear, dict) else [clear] if clear is not None else []):
        if float(t) > seconds:
            errs.append(f"{sid} items clears at {float(t)} but the scene is {seconds} seconds")
    return list(dict.fromkeys(errs))


def _check_props(sid: str, props: dict, langs: list[str], seconds: float, narration: dict | None = None) -> list[str]:
    errs = [f"{sid} uses unknown prop {name}" for name in props if name not in ("mangoes", "items")]
    if "items" in props:
        errs.extend(_check_items(sid, props["items"], langs, seconds, narration or {}))
    m = props.get("mangoes")
    if m is None:
        return errs
    if not all(isinstance(m.get(f), int) and m[f] >= 0 for f in ("left", "right")):
        return errs + [f"{sid} mangoes needs whole numbers 'left' and 'right'"]
    total = m["left"] + m["right"]
    if total > BENCH_HOLDS:
        errs.append(f"{sid} mangoes has {total} mangoes but the bench holds {BENCH_HOLDS}")
    for lang in langs or [None]:
        at = m.get("at")
        at = at.get(lang) if isinstance(at, dict) else at
        if at is not None and float(at) > seconds:
            errs.append(f"{sid} mangoes arrives at {at} but the scene is {seconds} seconds")
        beats = m.get("beats")
        beats = beats.get(lang) if isinstance(beats, dict) else beats
        for b in beats or []:
            if float(b) > seconds:
                errs.append(f"{sid} mangoes has a beat at {b} but the scene is {seconds} seconds")
    errs = list(dict.fromkeys(errs))
    if m.get("action") not in MANGO_ACTIONS:
        errs.append(f"{sid} mangoes has unknown action {m['action']}")
    for f in ("at", "beats"):
        if isinstance(m.get(f), dict):
            errs.extend(f"{sid} mangoes has no '{f}' time for {lang}" for lang in langs if lang not in m[f])
    if "beats" in m:
        total = m["left"] + m["right"]
        per_lang = isinstance(m["beats"], dict)
        for lang in ([l for l in langs if l in m["beats"]] if per_lang else [None]):
            n = len(_pick(m["beats"], lang))
            if n != total:
                errs.append(f"{sid} mangoes has {n} beats but {total} mangoes" + (f" ({lang})" if lang else ""))
    return errs


def _check_cast(sid: str, member: dict, langs: list[str], seconds: float) -> list[str]:
    who = member["who"]
    if who not in KNOWN_CAST:
        return [f"{sid} uses unknown character {who}"]
    if who not in POSES:
        return [f"{sid} uses {who}, who has no 3D model yet"]
    errs = [f"{sid} {who} has no pose {member[f]}" for f in ("pose", "then") if f in member and member[f] not in POSES[who]]
    if member.get("at") not in CAST_PLACES:
        errs.append(f"{sid} puts {who} at unknown place {member.get('at')}")
    enters = member.get("enters")
    if isinstance(enters, dict):
        errs.extend(f"{sid} {who} has no 'enters' time for {lang}" for lang in langs if lang not in enters)
    for t in (enters.values() if isinstance(enters, dict) else [] if enters is None else [enters]):
        if float(t) > seconds:
            errs.append(f"{sid} {who} enters at {float(t)} but the scene is {seconds} seconds")
    return errs


def check_lesson(lesson: dict) -> list[str]:
    errs: list[str] = []
    langs = lesson.get("languages") or []
    if not langs:
        return ["lesson has no 'languages' list"]
    seen_scenes: set[str] = set()
    for scene in lesson.get("scenes", []):
        sid = scene["id"]
        if sid in seen_scenes:
            errs.append(f"scene id {sid} is used twice")
        seen_scenes.add(sid)
        seconds = float(scene["seconds"])
        if scene.get("set") not in SETS:
            errs.append(f"{sid} uses unknown set {scene.get('set')}")
        for member in scene.get("cast", []):
            errs.extend(_check_cast(sid, member, langs, seconds))
        narration = scene.get("narration") or {}
        errs.extend(_check_props(sid, scene.get("props") or {}, langs, seconds, narration))
        voice = scene.get("voice", "narrator")
        if voice != "narrator" and voice not in [m["who"] for m in scene.get("cast", [])]:
            errs.append(f"{sid} is voiced by {voice}, who is not in the scene")
        only = scene.get("only")
        if only is not None and only != "short":
            errs.append(f"{sid} has unknown 'only' value {only}")
        elif only == "short" and sid not in (lesson.get("short") or []):
            errs.append(f"{sid} is only for the short but the short does not list it")
        if scene.get("camera", "wide") not in CAMERAS:
            errs.append(f"{sid} uses unknown camera {scene['camera']}")
        speak = scene.get("speak")
        for window in (speak.values() if isinstance(speak, dict) else [speak] if speak else []):
            if float(window[1]) > seconds:
                errs.append(f"{sid} speaking ends at {float(window[1])} but the scene is {seconds} seconds")
        for lang in langs:
            if not (narration.get(lang) or "").strip():
                errs.append(f"{sid} has no narration for {lang}")
        seen_texts: set[str] = set()
        for text in scene.get("texts", []):
            key = f"{sid}/{text['id']}"
            if text["id"] in seen_texts:
                errs.append(f"{sid} has two texts called {text['id']}")
            seen_texts.add(text["id"])
            if text.get("at") not in TEXT_PLACES:
                errs.append(f"{key} is at unknown place {text.get('at')}")
            absent = [f"{key} has no '{f}' time" for f in ("from", "to") if f not in text]
            if absent:
                errs.extend(absent)
                continue
            missing = [f"{key} has no '{f}' time for {lang}" for f in ("from", "to")
                       if isinstance(text[f], dict) for lang in langs if lang not in text[f]]
            errs.extend(missing)
            per_lang = any(isinstance(text[f], dict) for f in ("from", "to"))
            for lang in ([] if missing else langs if per_lang else [None]):
                tag = f" ({lang})" if lang else ""
                a, b = (float(_pick(text[f], lang)) for f in ("from", "to"))
                if b > seconds:
                    errs.append(f"{key} ends at {b} but the scene is {seconds} seconds{tag}")
                if a < 0 or a >= b:
                    errs.append(f"{key} has a time window that is empty or starts before 0{tag}")
            for lang in langs:
                shown = (text.get("content") or {}).get(lang) or ""
                if not shown.strip():
                    errs.append(f"{key} has no text for {lang}")
                    continue
                said = numbers_said(narration.get(lang) or "", lang)
                for n in dict.fromkeys(_NUM.findall(shown)):
                    if n not in said:
                        errs.append(f"{key} shows {n} but the {lang} narration does not say it")
    for sid in lesson.get("short") or []:
        if sid not in seen_scenes:
            errs.append(f"short names unknown scene {sid}")
    return errs


def scene_stamp(scene: dict, text_dir: str, lang: str, scale: int, engine: str, samples: int) -> str:
    """A fingerprint of everything a scene's frames depend on, so old frames are not reused by mistake."""
    h = hashlib.sha256(json.dumps([scene_for(scene, lang), lang, scale, engine, samples],
                                  sort_keys=True, ensure_ascii=False).encode("utf-8"))
    for text in scene.get("texts", []):
        png = os.path.join(text_dir, scene["id"], text["id"] + ".png")
        if os.path.exists(png):
            with open(png, "rb") as f:
                h.update(f.read())
    return h.hexdigest()


if __name__ == "__main__":
    import sys
    problems = check_lesson(load_lesson(sys.argv[1]))
    for p in problems:
        print(p)
    sys.exit(1 if problems else 0)
