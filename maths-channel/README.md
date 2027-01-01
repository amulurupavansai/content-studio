# Maths story channel

Story-led maths lessons for CBSE students, Class 1 upward, in English, Hindi and Telugu.
Design: `docs/superpowers/specs/2026-12-30-maths-story-channel-design.md`.

## What is where

| Path | What it is |
|---|---|
| `channel/names.md` | Channel name options |
| `curriculum/` | The lesson map (one row per lesson) and what its columns mean |
| `characters/` | A brief and a design sheet per character |
| `lessons/<id>/lesson.json` | One lesson: scenes, cast, narration and on-screen text per language |
| `lessons/<id>/text/<lang>/` | On-screen text drawn to PNG |
| `lessons/<id>/audio/<lang>/` | Narration, one file per scene |
| `tools/` | Checks and the text drawer (run anywhere with Python and Node) |
| `blender/` | Scene builder and assembler (run on the laptop with Blender and ffmpeg) |

Rendered frames and videos are not kept in this repository.

## Making a lesson, in order

```bash
python maths-channel/tools/validate_map.py maths-channel/curriculum/classes-1-5.csv
```

```bash
python maths-channel/tools/lesson.py maths-channel/lessons/p0-test/lesson.json
```

```bash
python maths-channel/tools/render_text.py maths-channel/lessons/p0-test/lesson.json hi maths-channel/lessons/p0-test/text/hi
```

```bash
blender -b -P maths-channel/blender/build_scene.py -- --lesson maths-channel/lessons/p0-test/lesson.json --lang hi --texts maths-channel/lessons/p0-test/text/hi --out frames/hi
```

```bash
python maths-channel/blender/assemble.py --frames frames/hi --lesson maths-channel/lessons/p0-test/lesson.json --audio maths-channel/lessons/p0-test/audio/hi --lang hi --out p0-test-hi.mp4
```

The two checks print nothing when all is well. The render skips frames that already exist, so a stopped render can be started again and carries on.

## Rules that the tools enforce

- Every number shown on screen must be said in that language's narration.
- Every text item and every scene's narration must exist in every language the lesson lists.
- Narration longer than its scene stops the assembly.
- A text picture is not drawn, and a scene is not rendered, while the lesson check reports a problem.
- A character, pose, place, set or prop the Blender code cannot draw is reported by the check, not found in the render.
- On-screen text may only use characters the bundled fonts can draw (`⅓` is not one; write `1/3`).
- Frames are only reused when the lesson, text pictures, language and render settings are unchanged. Otherwise the render stops and asks for the folder to be deleted. `--still` writes `still-<frame>.png`, which never goes into the video.
- A scene that has narration text must have its audio file, unless `--allow-silent` is given.
- A map row may only depend on rows above it, and its id must agree with its class and strand.

## Rules for the writer (no tool checks these)

- Hindi and Telugu explain in that language but keep maths words in English.
- शून्य is the robot's name. For the number, the narration says ज़ीरो (Hindi) or జీరో (Telugu); the check does not count शून्य as zero.
- Numbers above 100 are written as digits in the narration text.

## Tests

```bash
python -m pytest maths-channel/tools/tests -q
```

## Lesson fields added for full lessons

- `voice` on a scene: `narrator` (default) or the name of a character in that scene. That character's mouth moves during `speak`: `[from, to]` seconds.
- `camera` on a scene: `wide` (default), `left`, `right`, `board` or `bench`.
- `props.items`: things to count. `kind` (`leaf`, `plate`, `token`), `count` 1 to 9, `layout` (`row` or `pile`), `from` (when they appear), and `touch`: a list of `[item, seconds, number]`. Each touch lifts that item and shows the number above it; the number must be said in the narration. Touching an item twice, or leaving one out, is how a wrong count is shown.
- `short` on the lesson: the scene ids that make the vertical Short.
- `speak`, `from` and `touch` may be given per language, like the other timings.
- `only: "short"` on a scene keeps it out of the main video; it must be in the lesson's `short` list.
- The Short: render with `--portrait` (only the `short` scenes, 1080x1920, into its own frames folder) and join with `assemble.py --short`.
- `voice_at` on a scene: seconds into the scene at which its voice file starts (default 0). The voice must still end inside the scene.
- A touch may be `[item, seconds, number, "stay"]`: the number changes but the finger does not tap again. `clear` (seconds) on `items` wipes the numbers shown so far, for a recount.

## Free voices and timing from the voice

- `channel/voices.json` lists the free voices (Microsoft Edge read-aloud voices) for each language and each speaker.
- `python tools/voice.py <lesson.json> <lang> <audio dir>` records every scene's line and writes, beside each
  `.mp3`, a `.words.json` with the time each word is spoken. It needs the `edge-tts` package and a direct internet
  connection, so it runs on the laptop, not in the cloud session. Lines already recorded and unchanged are skipped.
- `python tools/retime.py <lesson.json> <lang> <audio dir> --anchors <anchors.json>` then sets that language's
  scene lengths, counting touches and text times from those word times, and adds the language to the lesson.
  `anchors.json` names the spoken word that brings each text on.
- An item can join a row during a scene: `"arrive": [[7, 4.0]]` in `props.items` brings item 7 on at 4.0 seconds
  (the others stay where they are). For timing from the voice, give its word in `anchors.json` as `"s03/arrive/7": ["more", 1]`.
