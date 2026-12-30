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
python maths-channel/blender/assemble.py --frames frames/hi --lesson maths-channel/lessons/p0-test/lesson.json --audio maths-channel/lessons/p0-test/audio/en --out p0-test-hi.mp4
```

The two checks print nothing when all is well. The render skips frames that already exist, so a stopped render can be started again and carries on.

## Rules that the tools enforce

- Every number shown on screen must be said in that language's narration.
- Every text item and every scene's narration must exist in every language the lesson lists.
- Narration longer than its scene stops the assembly.
- Hindi and Telugu explain in that language but keep maths words in English.

## Tests

```bash
python -m pytest maths-channel/tools/tests -q
```
