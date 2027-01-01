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
LAYOUTS = {"row", "pile"}
# The text places each camera can show whole, in both frame shapes. Captions hang high and
# the close-ups are narrow, so a text outside this table would be cut off or not seen at all.
CAMERA_SHOWS = {"wide": {"board", "caption"}, "board": {"board", "caption"}, "bench": {"board"},
                "left": set(), "right": set()}
# the drawing code: frames made by an older version of it are not reused
CODE_FILES = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "blender", name)
              for name in ("build_scene.py", "characters.py", "props.py", "motion.py")]


def _is_num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _times(value, langs: list[str], owner: str, field: str) -> tuple[list[str], list]:
    """A timing may be one value or one per language: the problems, and the values given."""
    if not isinstance(value, dict):
        return [], [value]
    return ([f"{owner} has no '{field}' time for {lang}" for lang in langs if lang not in value],
            [value[lang] for lang in langs if lang in value])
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
    # number words are often said in English inside a Hindi or Telugu sentence
    words = {**NUMBER_WORDS["en"], **NUMBER_WORDS.get(lang, {})}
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
    for f in ("seconds", "voice_at"):
        if f in out:
            out[f] = _pick(out[f], lang)
    for text in out.get("texts", []):
        for f in ("from", "to"):
            text[f] = _pick(text[f], lang)
    for member in out.get("cast", []):
        if "enters" in member:
            member["enters"] = _pick(member["enters"], lang)
    if "speak" in out:
        out["speak"] = _pick(out["speak"], lang)
    for prop in (out.get("props") or {}).values():
        for f in ("at", "beats", "from", "touch", "clear", "arrive"):
            if f in prop:
                prop[f] = _pick(prop[f], lang)
    return out


MANGO_ACTIONS = {None, "arrive", "count", "join"}


def _check_items(sid: str, it: dict, langs: list[str], seconds: float, narration: dict) -> list[str]:
    if not isinstance(it, dict):
        return [f"{sid} items must be a set of fields"]
    kind = it.get("kind")
    if not isinstance(kind, str) or kind not in ITEM_KINDS:
        return [f"{sid} items has unknown kind {kind}"]
    count = it.get("count")
    if not isinstance(count, int) or isinstance(count, bool) or not 1 <= count <= ITEMS_MAX:
        return [f"{sid} items needs a count from 1 to {ITEMS_MAX}"]
    errs = []
    layout = it.get("layout", "row")
    if not isinstance(layout, str) or layout not in LAYOUTS:
        errs.append(f"{sid} items has unknown layout {layout}")
    for f, verb in (("from", "appears"), ("clear", "clears")):
        if it.get(f) is None:
            continue
        missing, values = _times(it[f], langs, f"{sid} items", f)
        errs.extend(missing)
        for t in values:
            if not _is_num(t) or t < 0:
                errs.append(f"{sid} items '{f}' must be a time in seconds")
            elif t > seconds:
                errs.append(f"{sid} items {verb} at {float(t)} but the scene is {seconds} seconds")
    touch = it.get("touch") or []
    if isinstance(touch, dict):
        errs.extend(f"{sid} items has no 'touch' time for {lang}" for lang in langs if lang not in touch)
    arrive = it.get("arrive") or []
    if isinstance(arrive, dict):
        errs.extend(f"{sid} items has no 'arrive' time for {lang}" for lang in langs if lang not in arrive)
    for lang in langs:
        said = numbers_said(narration.get(lang) or "", lang)
        born = {}
        arrivals = arrive.get(lang, []) if isinstance(arrive, dict) else arrive
        for entry in (arrivals if isinstance(arrivals, list) else [arrivals]):
            if not (isinstance(entry, list) and len(entry) == 2 and isinstance(entry[0], int) and not isinstance(entry[0], bool)
                    and _is_num(entry[1]) and entry[1] >= 0):
                errs.append(f"{sid} items has an arrival that is not [item, seconds]")
                continue
            if not 1 <= entry[0] <= count:
                errs.append(f"{sid} items has item {entry[0]} arriving but there are only {count}")
            if entry[1] > seconds:
                errs.append(f"{sid} items has an arrival at {float(entry[1])} but the scene is {seconds} seconds")
            born[entry[0]] = float(entry[1])
        start = it.get("from", 0)
        start = start.get(lang) if isinstance(start, dict) else start
        start = float(start) if _is_num(start) else 0.0
        entries = touch.get(lang, []) if isinstance(touch, dict) else touch
        for entry in (entries if isinstance(entries, list) else [entries]):
            if not (isinstance(entry, list) and 2 <= len(entry) <= 4
                    and isinstance(entry[0], int) and not isinstance(entry[0], bool)
                    and _is_num(entry[1]) and entry[1] >= 0
                    and (len(entry) < 3 or (isinstance(entry[2], int) and not isinstance(entry[2], bool) and entry[2] >= 0))):
                errs.append(f"{sid} items has a touch that is not [item, seconds, number]")
                continue
            item, t = entry[0], float(entry[1])
            if not 1 <= item <= count:
                errs.append(f"{sid} items touches item {item} but there are only {count}")
            if t > seconds:
                errs.append(f"{sid} items has a touch at {t} but the scene is {seconds} seconds")
            if t < start:
                errs.append(f"{sid} items has a touch at {t} before the items appear at {start}")
            if item in born and t < born[item]:
                errs.append(f"{sid} items touches item {item} at {t} before it arrives at {born[item]}")
            if len(entry) > 3 and entry[3] != "stay":
                errs.append(f"{sid} items has a touch marked {entry[3]}, only 'stay' is known")
            if len(entry) > 2 and str(entry[2]) not in said:
                errs.append(f"{sid} items shows {entry[2]} but the {lang} narration does not say it")
    return list(dict.fromkeys(errs))


def _check_props(sid: str, props: dict, langs: list[str], seconds: float, narration: dict | None = None) -> list[str]:
    if not isinstance(props, dict):
        return [f"{sid} 'props' must be a set of props"]
    errs = [f"{sid} uses unknown prop {name}" for name in props if name not in ("mangoes", "items")]
    if "items" in props and "mangoes" in props:
        errs.append(f"{sid} has both mangoes and items, and they share the bench")
    if "items" in props:
        errs.extend(_check_items(sid, props["items"], langs, seconds, narration or {}))
    m = props.get("mangoes")
    if m is None:
        return errs
    if not isinstance(m, dict):
        return errs + [f"{sid} mangoes must be a set of fields"]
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
    who = member.get("who") if isinstance(member, dict) else None
    if not isinstance(who, str) or who not in KNOWN_CAST:
        return [f"{sid} uses unknown character {who}"]
    if who not in POSES:
        return [f"{sid} uses {who}, who has no 3D model yet"]
    if "pose" not in member:
        return [f"{sid} {who} needs a 'pose'"]
    errs = [f"{sid} {who} has no pose {member[f]}" for f in ("pose", "then")
            if f in member and (not isinstance(member[f], str) or member[f] not in POSES[who])]
    if not isinstance(member.get("at"), str) or member["at"] not in CAST_PLACES:
        errs.append(f"{sid} puts {who} at unknown place {member.get('at')}")
    if member.get("enters") is not None:
        missing, values = _times(member["enters"], langs, f"{sid} {who}", "enters")
        errs.extend(missing)
        for t in values:
            if not _is_num(t) or t < 0:
                errs.append(f"{sid} {who} 'enters' must be a time in seconds")
            elif t > seconds:
                errs.append(f"{sid} {who} enters at {float(t)} but the scene is {seconds} seconds")
    return errs


def check_lesson(lesson: dict) -> list[str]:
    """Every problem in the lesson, as sentences. An empty list means it can be drawn."""
    scenes = lesson.get("scenes") if isinstance(lesson, dict) else None
    langs = lesson.get("languages") or [] if isinstance(lesson, dict) else []
    per_lang = [s for s in scenes if isinstance(s, dict) and isinstance(s.get("seconds"), dict)] if isinstance(scenes, list) else []
    if not per_lang or not langs:
        return _check(lesson)
    # A scene may be a different length in each language. Check the shape once against
    # the longest, then each language's timings against its own length.
    errs = []
    for s in per_lang:
        errs.extend(f"{s.get('id')} has no 'seconds' time for {lang}" for lang in langs if lang not in s["seconds"])
        if not all(_is_num(v) and v > 0 for v in s["seconds"].values()):
            errs.append(f"{s.get('id')} needs 'seconds', a number above 0")
    if errs:
        return errs
    loose = copy.deepcopy(lesson)
    for s in loose["scenes"]:
        if isinstance(s, dict) and isinstance(s.get("seconds"), dict):
            s["seconds"] = max(s["seconds"].values())
    errs = _check(loose)
    if errs:
        return errs
    for lang in langs:
        one = dict(lesson, languages=[lang], scenes=[scene_for(s, lang) for s in lesson["scenes"]])
        errs.extend(e if e.endswith(f"({lang})") else f"{e} ({lang})" for e in _check(one))
    return list(dict.fromkeys(errs))


def _check(lesson: dict) -> list[str]:
    errs: list[str] = []
    langs = lesson.get("languages") or []
    if not langs:
        return ["lesson has no 'languages' list"]
    seen_scenes: set[str] = set()
    short = lesson.get("short") or []
    if not isinstance(short, list):
        errs.append("lesson 'short' must be a list of scene ids")
        short = []
    scenes = lesson.get("scenes")
    if not isinstance(scenes, list):
        return errs + ["lesson has no 'scenes' list"]
    for scene in scenes:
        sid = scene.get("id") if isinstance(scene, dict) else None
        if not isinstance(sid, str) or not sid:
            errs.append("a scene has no 'id'")
            continue
        if sid in seen_scenes:
            errs.append(f"scene id {sid} is used twice")
        seen_scenes.add(sid)
        if not _is_num(scene.get("seconds")) or scene["seconds"] <= 0:
            errs.append(f"{sid} needs 'seconds', a number above 0")
            continue
        seconds = float(scene["seconds"])
        if scene.get("set") not in SETS:
            errs.append(f"{sid} uses unknown set {scene.get('set')}")
        cast = scene.get("cast") or []
        cast = cast if isinstance(cast, list) else [cast]
        for member in cast:
            errs.extend(_check_cast(sid, member, langs, seconds))
        narration = scene.get("narration") if isinstance(scene.get("narration"), dict) else {}
        errs.extend(_check_props(sid, scene.get("props") or {}, langs, seconds, narration))
        voice = scene.get("voice", "narrator")
        if voice != "narrator" and voice not in [m.get("who") for m in cast if isinstance(m, dict)]:
            errs.append(f"{sid} is voiced by {voice}, who is not in the scene")
        only = scene.get("only")
        if only is not None and only != "short":
            errs.append(f"{sid} has unknown 'only' value {only}")
        elif only == "short" and sid not in short:
            errs.append(f"{sid} is only for the short but the short does not list it")
        camera = scene.get("camera", "wide")
        if not isinstance(camera, str) or camera not in CAMERAS:
            errs.append(f"{sid} uses unknown camera {camera}")
            camera = None
        speak = scene.get("speak")
        if speak is None and voice != "narrator":
            errs.append(f"{sid} is voiced by {voice} but has no 'speak' time")
        if speak is not None:
            missing, windows = _times(speak, langs, sid, "speak")
            errs.extend(missing)
            for w in windows:
                if not (isinstance(w, list) and len(w) == 2 and all(_is_num(x) for x in w) and 0 <= w[0] < w[1]):
                    errs.append(f"{sid} 'speak' must be [start, end] with 0 <= start < end")
                elif w[1] > seconds:
                    errs.append(f"{sid} speaking ends at {float(w[1])} but the scene is {seconds} seconds")
        if scene.get("voice_at") is not None:
            missing, values = _times(scene["voice_at"], langs, sid, "voice_at")
            errs.extend(missing)
            if any(not _is_num(v) or not 0 <= v <= seconds for v in values):
                errs.append(f"{sid} 'voice_at' must be a time from 0 to {seconds} seconds")
        for lang in langs:
            if not (narration.get(lang) or "").strip():
                errs.append(f"{sid} has no narration for {lang}")
        seen_texts: set[str] = set()
        for text in scene.get("texts") or []:
            if not isinstance(text, dict) or not isinstance(text.get("id"), str):
                errs.append(f"{sid} has a text with no 'id'")
                continue
            key = f"{sid}/{text['id']}"
            if text["id"] in seen_texts:
                errs.append(f"{sid} has two texts called {text['id']}")
            seen_texts.add(text["id"])
            place = text.get("at")
            if not isinstance(place, str) or place not in TEXT_PLACES:
                errs.append(f"{key} is at unknown place {place}")
            elif camera and place not in CAMERA_SHOWS[camera]:
                errs.append(f"{key} is a caption, which the {camera} camera does not show" if place == "caption"
                            else f"{key} is on the board, which the {camera} camera cuts off")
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
                a, b = (_pick(text[f], lang) for f in ("from", "to"))
                if not (_is_num(a) and _is_num(b)):
                    errs.append(f"{key} has a time that is not a number{tag}")
                    continue
                a, b = float(a), float(b)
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
    for sid in short:
        if sid not in seen_scenes:
            errs.append(f"short names unknown scene {sid}")
    return errs


def scene_stamp(scene: dict, text_dir: str, lang: str, scale: int, engine: str, samples: int) -> str:
    """A fingerprint of everything a scene's frames depend on, so old frames are not reused by mistake.

    It covers what is drawn for `lang` (not the narration, the voice start or the other
    languages, which change no frame), the text and number pictures, and the drawing code.
    """
    drawn = scene_for(scene, lang)
    for f in ("narration", "voice_at"):
        drawn.pop(f, None)
    pngs = []
    for text in drawn.get("texts", []):
        text["content"] = (text.get("content") or {}).get(lang)
        pngs.append(os.path.join(text_dir, scene["id"], text["id"] + ".png"))
    for entry in ((drawn.get("props") or {}).get("items") or {}).get("touch") or []:
        if len(entry) > 2:
            pngs.append(os.path.join(text_dir, "_digits", "%s.png" % entry[2]))
    h = hashlib.sha256(json.dumps([drawn, lang, scale, engine, samples], sort_keys=True, ensure_ascii=False).encode("utf-8"))
    for path in pngs + CODE_FILES:
        if os.path.exists(path):
            with open(path, "rb") as f:
                h.update(f.read())
    return h.hexdigest()


if __name__ == "__main__":
    import sys
    problems = check_lesson(load_lesson(sys.argv[1]))
    for p in problems:
        print(p)
    sys.exit(1 if problems else 0)
