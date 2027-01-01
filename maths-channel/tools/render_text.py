"""Draw a lesson's on-screen text to transparent PNGs, one per text item.

Usage: python render_text.py <lesson.json> <lang> <out dir>
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def uncovered(text: str) -> list[str]:
    """Characters the bundled fonts cannot draw (a different machine would draw them in some other font)."""
    with open(os.path.join(HERE, "fonts", "coverage.json"), encoding="utf-8") as f:
        ranges = json.load(f)["ranges"]
    return [c for c in dict.fromkeys(text) if not c.isspace() and not any(a <= ord(c) <= b for a, b in ranges)]


def digits_needed(lesson: dict, lang: str) -> set[str]:
    """Every number a counted item can show: 0 to 9, and any larger one the lesson uses."""
    need = {str(n) for n in range(10)}
    for scene in lesson.get("scenes", []):
        touch = ((scene.get("props") or {}).get("items") or {}).get("touch") or []
        for entry in (touch.get(lang, []) if isinstance(touch, dict) else touch):
            if len(entry) > 2:
                need.add(str(entry[2]))
    return need


def render_texts(lesson: dict, lang: str, out_dir: str, size: int = 120) -> dict[str, str]:
    sys.path.insert(0, HERE)
    from lesson import check_lesson
    problems = check_lesson(lesson)
    for scene in lesson["scenes"]:
        for text in scene.get("texts", []):
            for c in uncovered((text.get("content") or {}).get(lang) or ""):
                problems.append(f"{scene['id']}/{text['id']} uses {c}, which the bundled fonts cannot draw")
    if problems:
        raise ValueError("lesson has problems, nothing drawn:\n" + "\n".join(problems))
    out: dict[str, str] = {}
    items = []
    for scene in lesson["scenes"]:
        for text in scene.get("texts", []):
            key = f"{scene['id']}/{text['id']}"
            path = os.path.join(os.path.abspath(out_dir), scene["id"], text["id"] + ".png")
            out[key] = path
            items.append({"text": text["content"][lang], "color": text.get("color", "#ffffff"), "out": path})
    # the numbers shown above counted things
    items.extend({"text": n, "color": "#b23a1e", "out": os.path.join(os.path.abspath(out_dir), "_digits", "%s.png" % n)}
                 for n in sorted(digits_needed(lesson, lang), key=int))
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump({"size": size, "items": items}, f, ensure_ascii=False)
    try:
        subprocess.run(["node", os.path.join(HERE, "render_text.cjs"), f.name], check=True)
    finally:
        os.unlink(f.name)
    return out


if __name__ == "__main__":
    from lesson import load_lesson
    made = render_texts(load_lesson(sys.argv[1]), sys.argv[2], sys.argv[3])
    for key, path in made.items():
        print(key, path)
