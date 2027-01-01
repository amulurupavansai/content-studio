"""Record a lesson's lines with the free voices, and note when each word is spoken.

Usage: python voice.py <lesson.json> <lang> <out_dir> [--only s04,s05]

Writes <out_dir>/<scene>.mp3 and <out_dir>/<scene>.words.json for each scene. A scene whose
line and voice have not changed since it was recorded is left alone. Needs the edge-tts
package and ffprobe, and a direct internet connection.
"""
import argparse
import asyncio
import hashlib
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
VOICES = os.path.join(HERE, "..", "channel", "voices.json")


def plan(lesson: dict, lang: str, voices: dict) -> list[dict]:
    """One entry per scene: what to say and in which voice."""
    if lang not in voices["base"]:
        raise ValueError(f"no voices are set for {lang}")
    out = []
    for scene in lesson["scenes"]:
        text = ((scene.get("narration") or {}).get(lang) or "").strip()
        if not text:
            raise ValueError(f"{scene['id']} has no narration for {lang}")
        who = scene.get("voice", "narrator")
        if who not in voices["speakers"]:
            raise ValueError(f"{scene['id']} is voiced by {who}, who has no voice set")
        sp = voices["speakers"][who]
        entry = {"id": scene["id"], "text": text, "voice": voices["base"][lang][sp["base"]],
                 "pitch": sp["pitch"], "rate": sp["rate"]}
        entry["key"] = hashlib.sha256(json.dumps(entry, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:16]
        out.append(entry)
    return out


async def _say(entry: dict, mp3: str) -> list:
    import edge_tts
    talk = edge_tts.Communicate(entry["text"], entry["voice"], pitch=entry["pitch"], rate=entry["rate"], boundary="WordBoundary")
    words = []
    with open(mp3, "wb") as f:
        async for piece in talk.stream():
            if piece["type"] == "audio":
                f.write(piece["data"])
            elif piece["type"] == "WordBoundary":
                start = piece["offset"] / 1e7
                words.append([piece["text"], round(start, 3), round(start + piece["duration"] / 1e7, 3)])
    return words


def _length(mp3: str) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3],
                         capture_output=True, text=True, check=True).stdout
    return round(float(out.strip()), 3)


def record(lesson: dict, lang: str, out_dir: str, voices: dict, only: set | None = None, tries: int = 4) -> list[str]:
    os.makedirs(out_dir, exist_ok=True)
    made = []
    for entry in plan(lesson, lang, voices):
        if only and entry["id"] not in only:
            continue
        mp3 = os.path.join(out_dir, entry["id"] + ".mp3")
        note = os.path.join(out_dir, entry["id"] + ".words.json")
        if os.path.exists(mp3) and os.path.exists(note):
            with open(note, encoding="utf-8") as f:
                if json.load(f).get("key") == entry["key"]:
                    continue
        last = None
        for _ in range(tries):     # the service sometimes drops a request; asking again is free
            try:
                words = asyncio.run(_say(entry, mp3))
                if words and os.path.getsize(mp3) > 0:
                    break
            except Exception as e:  # noqa: BLE001
                last = e
        else:
            raise RuntimeError(f"{entry['id']} could not be recorded after {tries} tries: {last}")
        with open(note, "w", encoding="utf-8") as f:
            json.dump({"key": entry["key"], "voice": entry["voice"], "seconds": _length(mp3), "words": words}, f, ensure_ascii=False)
        made.append(entry["id"])
    return made


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("lesson"); ap.add_argument("lang"); ap.add_argument("out")
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    with open(a.lesson, encoding="utf-8") as f:
        lesson = json.load(f)
    with open(VOICES, encoding="utf-8") as f:
        voices = json.load(f)
    made = record(lesson, a.lang, a.out, voices, set(a.only.split(",")) if a.only else None)
    print("recorded", len(made), "scenes:", " ".join(made))
