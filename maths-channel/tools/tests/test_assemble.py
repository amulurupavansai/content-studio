import json, os, subprocess, sys
import pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "blender"))
from PIL import Image
from assemble import assemble


def make(tmp_path, audio_seconds=(0.5, 0.5), skip_frame=None):
    lesson = {"id": "t", "fps": 24, "scenes": [{"id": "s1", "seconds": 1.0}, {"id": "s2", "seconds": 1.0}]}
    lp = tmp_path / "lesson.json"; lp.write_text(json.dumps(lesson))
    for i, sc in enumerate(lesson["scenes"]):
        d = tmp_path / "frames" / sc["id"]; d.mkdir(parents=True)
        for f in range(1, 25):
            if (sc["id"], f) == skip_frame:
                continue
            Image.new("RGB", (320, 180), (200 * i, 80, 80)).save(d / f"{f:05d}.png")
        a = tmp_path / "audio"; a.mkdir(exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"sine=frequency=440:duration={audio_seconds[i]}",
                        str(a / f"{sc['id']}.mp3")], check=True)
    return str(lp), str(tmp_path / "frames"), str(tmp_path / "audio"), str(tmp_path / "out.mp4")


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,r_frame_rate,width,height:format=duration",
                          "-of", "json", path], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def test_video_has_picture_sound_and_the_scenes_total_length(tmp_path):
    lp, frames, audio, out = make(tmp_path)
    assemble(lp, frames, audio, out)
    info = probe(out)
    kinds = sorted(s["codec_type"] for s in info["streams"])
    video = next(s for s in info["streams"] if s["codec_type"] == "video")
    assert kinds == ["audio", "video"]
    assert video["r_frame_rate"] == "24/1" and (video["width"], video["height"]) == (320, 180)
    assert abs(float(info["format"]["duration"]) - 2.0) < 0.15


def test_narration_longer_than_its_scene_stops_with_both_lengths(tmp_path):
    lp, frames, audio, out = make(tmp_path, audio_seconds=(0.5, 1.8))
    with pytest.raises(ValueError, match=r"s2 narration is 1\.8\d* seconds but the scene is 1\.0"):
        assemble(lp, frames, audio, out)
    assert not os.path.exists(out)


def test_missing_frame_is_named(tmp_path):
    lp, frames, audio, out = make(tmp_path, skip_frame=("s2", 7))
    with pytest.raises(ValueError, match=r"s2 is missing frame 00007"):
        assemble(lp, frames, audio, out)


def test_scene_with_narration_text_but_no_audio_file_stops(tmp_path):
    lp, frames, audio, out = make(tmp_path)
    lesson = json.loads(open(lp).read()); lesson["scenes"][1]["narration"] = {"en": "Two."}
    open(lp, "w").write(json.dumps(lesson)); os.remove(os.path.join(audio, "s2.mp3"))
    with pytest.raises(ValueError, match="s2 has narration but there is no s2.mp3"):
        assemble(lp, frames, audio, out)


def test_frames_rendered_for_another_language_stop(tmp_path):
    lp, frames, audio, out = make(tmp_path)
    open(os.path.join(frames, "s1", "render.json"), "w").write(json.dumps({"stamp": "x", "lang": "hi"}))
    with pytest.raises(ValueError, match="s1 frames were rendered for hi, not te"):
        assemble(lp, frames, audio, out, lang="te")


def make_with_short(tmp_path):
    lp, frames, audio, out = make(tmp_path)
    lesson = json.loads(open(lp).read())
    lesson["scenes"][1]["only"] = "short"
    lesson["short"] = ["s2"]
    open(lp, "w").write(json.dumps(lesson))
    return lp, frames, audio, out


def test_main_video_leaves_out_scenes_that_are_only_for_the_short(tmp_path):
    lp, frames, audio, out = make_with_short(tmp_path)
    assemble(lp, frames, audio, out)
    assert abs(float(probe(out)["format"]["duration"]) - 1.0) < 0.15


def test_short_holds_only_the_scenes_the_lesson_lists(tmp_path):
    lp, frames, audio, out = make_with_short(tmp_path)
    assemble(lp, frames, audio, out, short=True)
    assert abs(float(probe(out)["format"]["duration"]) - 1.0) < 0.15
    import shutil
    shutil.rmtree(os.path.join(frames, "s1"))      # the Short must not need the other scenes' frames
    assemble(lp, frames, audio, out, short=True)


def test_short_of_a_lesson_with_no_short_list_stops(tmp_path):
    lp, frames, audio, out = make(tmp_path)
    with pytest.raises(ValueError, match="lesson lists no scenes for a short"):
        assemble(lp, frames, audio, out, short=True)


def test_voice_can_start_later_than_its_scene(tmp_path):
    lp, frames, audio, out = make(tmp_path, audio_seconds=(0.5, 0.5))
    lesson = json.loads(open(lp).read()); lesson["scenes"][0]["voice_at"] = 0.4
    open(lp, "w").write(json.dumps(lesson))
    assemble(lp, frames, audio, out)
    found = subprocess.run(["ffmpeg", "-v", "info", "-i", out, "-vn", "-af", "silencedetect=noise=-50dB:d=0.05", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
    first_sound = float(found.split("silence_end: ")[1].split()[0])
    assert abs(first_sound - 0.4) < 0.06


def test_late_voice_that_runs_past_the_scene_stops(tmp_path):
    lp, frames, audio, out = make(tmp_path, audio_seconds=(0.8, 0.5))
    lesson = json.loads(open(lp).read()); lesson["scenes"][0]["voice_at"] = 0.4
    open(lp, "w").write(json.dumps(lesson))
    with pytest.raises(ValueError, match=r"s1 narration is 0\.8\d* seconds and starts at 0\.4 but the scene is 1\.0"):
        assemble(lp, frames, audio, out)


def test_per_language_voice_start_needs_the_language(tmp_path):
    lp, frames, audio, out = make(tmp_path)
    lesson = json.loads(open(lp).read()); lesson["scenes"][0]["voice_at"] = {"en": 0.1}
    open(lp, "w").write(json.dumps(lesson))
    with pytest.raises(ValueError, match="s1 voice_at is given per language, pass --lang"):
        assemble(lp, frames, audio, out)


def test_scene_length_for_the_language_is_used(tmp_path):
    lp, frames, audio, out = make(tmp_path)
    lesson = json.loads(open(lp).read()); lesson["scenes"][0]["seconds"] = {"en": 1.0, "hi": 5.0}
    open(lp, "w").write(json.dumps(lesson))
    assemble(lp, frames, audio, out, lang="en")
    with pytest.raises(ValueError, match="s1 is missing frame"):
        assemble(lp, frames, audio, out, lang="hi")
    with pytest.raises(ValueError, match="s1 length is given per language, pass --lang"):
        assemble(lp, frames, audio, out)
