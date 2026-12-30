"""Draw a lesson's on-screen text to transparent PNGs, one per text item.

Usage: python render_text.py <lesson.json> <lang> <out dir>
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def render_texts(lesson: dict, lang: str, out_dir: str, size: int = 120) -> dict[str, str]:
    out: dict[str, str] = {}
    items = []
    for scene in lesson["scenes"]:
        for text in scene.get("texts", []):
            key = f"{scene['id']}/{text['id']}"
            path = os.path.join(os.path.abspath(out_dir), scene["id"], text["id"] + ".png")
            out[key] = path
            items.append({"text": text["content"][lang], "color": text.get("color", "#ffffff"), "out": path})
    if not items:
        return out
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
