"""Join rendered frames and narration into one video with ffmpeg.

Usage: python assemble.py --frames <dir> --lesson <lesson.json> --audio <dir> --out <mp4>

Frames are <frames>/<scene id>/<frame:05d>.png, narration is <audio>/<scene id>.mp3.
Each scene's narration starts with its scene. A scene whose lesson has no narration text is silent.
"""
import argparse
import json
import os
import subprocess
import tempfile


def _duration(path: str) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def assemble(lesson_path: str, frames_dir: str, audio_dir: str, out_path: str,
             lang: str | None = None, allow_silent: bool = False, short: bool = False) -> None:
    """short=True joins only the scenes the lesson lists for its Short, in that order;
    otherwise every scene except those marked only for the Short."""
    with open(lesson_path, encoding="utf-8") as f:
        lesson = json.load(f)
    fps = int(lesson.get("fps", 24))
    plan = []
    if short:
        if not lesson.get("short"):
            raise ValueError("lesson lists no scenes for a short")
        by_id = {sc["id"]: sc for sc in lesson["scenes"]}
        chosen = [by_id[sid] for sid in lesson["short"]]
    else:
        chosen = [sc for sc in lesson["scenes"] if sc.get("only") != "short"]
    for scene in chosen:
        sid, seconds = scene["id"], scene["seconds"]
        if isinstance(seconds, dict):
            if lang is None:
                raise ValueError("%s length is given per language, pass --lang" % sid)
            seconds = seconds[lang]
        seconds = float(seconds)
        for n in range(1, round(seconds * fps) + 1):
            if not os.path.exists(os.path.join(frames_dir, sid, "%05d.png" % n)):
                raise ValueError("%s is missing frame %05d" % (sid, n))
        stamp = os.path.join(frames_dir, sid, "render.json")
        if lang and os.path.exists(stamp):
            with open(stamp, encoding="utf-8") as f:
                made_for = json.load(f).get("lang")
            if made_for != lang:
                raise ValueError("%s frames were rendered for %s, not %s" % (sid, made_for, lang))
        audio = os.path.join(audio_dir, sid + ".mp3")
        has_words = any((v or "").strip() for v in (scene.get("narration") or {}).values())
        if has_words and not os.path.exists(audio) and not allow_silent:
            raise ValueError("%s has narration but there is no %s.mp3 in %s" % (sid, sid, audio_dir))
        at = scene.get("voice_at", 0)
        if isinstance(at, dict):
            if lang is None:
                raise ValueError("%s voice_at is given per language, pass --lang" % sid)
            if lang not in at:
                raise ValueError("%s has no voice_at time for %s" % (sid, lang))
            at = at[lang]
        at = float(at)
        if os.path.exists(audio):
            length = _duration(audio)
            if at and length + at > seconds:
                raise ValueError("%s narration is %.2f seconds and starts at %.1f but the scene is %.1f" % (sid, length, at, seconds))
            if length > seconds:
                raise ValueError("%s narration is %.2f seconds but the scene is %.1f" % (sid, length, seconds))
        else:
            audio = None
        plan.append((sid, seconds, audio, at))

    with tempfile.TemporaryDirectory() as tmp:
        parts = []
        for sid, seconds, audio, at in plan:
            part = os.path.join(tmp, sid + ".mp4")
            sound = ["-i", audio] if audio else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
            subprocess.run(
                ["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-i", os.path.join(frames_dir, sid, "%05d.png"),
                 *sound, "-af", ("adelay=%d:all=1," % round(at * 1000) if at else "") + "apad", "-t", "%.3f" % seconds,
                 "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-r", str(fps),
                 "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2", part], check=True)
            parts.append(part)
        listing = os.path.join(tmp, "parts.txt")
        with open(listing, "w", encoding="utf-8") as f:
            for p in parts:
                f.write("file '%s'\n" % p.replace("\\", "/"))
        os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", listing,
                        "-c", "copy", "-movflags", "+faststart", out_path], check=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", required=True)
    ap.add_argument("--lesson", required=True)
    ap.add_argument("--lang", help="stops if the frames were rendered for another language")
    ap.add_argument("--allow-silent", action="store_true", help="let a scene with narration text have no audio file")
    ap.add_argument("--short", action="store_true", help="join only the lesson's Short scenes")
    ap.add_argument("--audio", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    assemble(a.lesson, a.frames, a.audio, a.out, lang=a.lang, allow_silent=a.allow_silent, short=a.short)
    print("wrote", a.out, "%.2f seconds" % _duration(a.out))
