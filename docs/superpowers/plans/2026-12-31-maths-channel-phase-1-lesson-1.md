# Maths Story Channel, Phase 1 Part A (Pilot Lesson 1, English) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Deliver the first full lesson of the channel in English, with its Short, thumbnail and upload text, so the owner can judge the format before the other four pilot lessons are made.

**Architecture:** Same pipeline as Phase 0: one lesson JSON, checked by `tools/lesson.py`, text drawn to PNGs, scenes rendered by `blender/build_scene.py` on the owner's laptop, joined by `blender/assemble.py`. This plan adds what a real lesson needs and the test did not: the other two characters, a speaking mouth, countable props other than mangoes, one voice per scene, and a vertical cut for the Short.

**Tech Stack:** Python 3 with pytest (cloud), Playwright Chromium (text PNGs), bpy 5.3.1 for cloud previews (Cycles CPU), Blender 5.3 EEVEE on the RTX 4050 (laptop), ffmpeg, ElevenLabs connector (voice).

**Spec:** `docs/superpowers/specs/2026-12-30-maths-story-channel-design.md`

Phase 1 Part B (lessons 2 to 5, and Hindi and Telugu for lesson 1) gets its own plan after the owner has seen lesson 1 and its cost.

## Global Constraints

- Channel name: Ganit Katha (owner approved at the Phase 0 gate).
- Pilot chapter: Joyful Mathematics Class 1, chapter 3, "Mango Treat (Numbers 1 to 9)". Pilot lessons are map rows `c1-number-01` to `c1-number-05`. This plan makes `c1-number-01` only.
- Lesson 1 is English only. Nothing is voiced in Hindi or Telugu until the owner says to continue (spec: stepped spending).
- Lesson length 3 to 5 minutes, 16:9, 1920x1080, 24 fps. One Short of 30 to 50 seconds, 1080x1920, from the hook and the idea, ending by pointing to the full lesson.
- Lesson format: hook, try and fail (Kabir makes the map row's usual mistake), the idea (a picture, not a rule), worked example with a reason for each step, three-line recap and one challenge.
- Narrator-led with short character lines. Limited animation: poses, gestures, a simple open-and-close mouth while a character speaks. No lip sync.
- All on-screen numbers and words are real text. Every number shown is said. Text uses only characters the bundled fonts cover.
- No copyrighted characters, no living people.
- Nothing is posted. Files go to `D:\Claude\Videos to post\maths-channel\lesson-001\` on the laptop.
- Laptop work stays in `D:\Claude\maths-channel-work`; code reaches it only by the git route (fetch, show the commit id and both diff outputs, apply only after the owner then asks).
- Voice generations are never repeated to retry. Estimate first; report the real cost at the gate.
- Rendered video and frames are never committed. Quality first, one thing at a time.

## Review Focus

1. **A scene whose voice is a character not in that scene's cast.** Expect the lesson check to refuse it, not a mouth that never moves.
2. **A countable prop with a count the set cannot hold, or a highlight beat for an item that does not exist.** Expect the check to name the scene and the prop.
3. **The Short cropping a character or the board out of frame.** Expect vertical framing to be a camera choice per scene that the check knows, viewed in stills before the render.
4. **A character line whose audio is longer than its scene.** Expect assembly to stop with both lengths (already pinned; must still hold with one voice per scene).
5. **Counting on screen that disagrees with the spoken count** (the lesson is about exactly this). Expect each highlight to land on its spoken number, checked from the voice timestamps and viewed in stills.

## File Structure

```
maths-channel/
  lessons/c1-number-01/lesson.json     the lesson
  lessons/c1-number-01/script.md       the script as prose, with the maths check record
  lessons/c1-number-01/text/en/        text PNGs
  lessons/c1-number-01/audio/en/       one mp3 per scene
  lessons/c1-number-01/upload/en.md    title, description, tags
  blender/characters.py                + kabir, meera, mouth movement
  blender/props.py                     countable props (leaf, plate, generic token)
  blender/build_scene.py               + items prop, speaking, portrait camera
  blender/thumbnail.py                 one still plus title text
  tools/lesson.py                      + voice, items, portrait checks
```

---

### Task 1: Lesson format for a real lesson

**Files:** Modify `maths-channel/tools/lesson.py`, `maths-channel/tools/tests/test_lesson.py`, `maths-channel/README.md`.

**Interfaces — Produces:**
- Scene field `voice`: `"narrator"` (default) or a cast name. `check_lesson` error: `"<sid> is voiced by <who>, who is not in the scene"`.
- Scene prop `items`: `{"kind": <name in ITEM_KINDS>, "count": 1..ITEMS_MAX, "layout": "row"|"pile", "from": <seconds, number or per-language>, "touch": [seconds per item, number list or per-language], "skip": [item numbers left untouched], "twice": [item numbers touched twice]}`. `ITEM_KINDS = {"leaf", "plate", "token"}`, `ITEMS_MAX = 9`. Errors: `"<sid> items has unknown kind <k>"`, `"<sid> items needs a count from 1 to 9"`, `"<sid> items touches item <n> but there are only <count>"`, `"<sid> items has a touch at <t> but the scene is <seconds> seconds"`.
- Scene field `camera`: `"wide"` (default), `"left"`, `"right"`, `"board"`, `"bench"`. Error: `"<sid> uses unknown camera <c>"`.
- Lesson field `short`: list of scene ids used for the Short. Error: `"short names unknown scene <sid>"`.
- `scene_for` resolves per-language `items.from` and `items.touch`; `scene_stamp` already covers them.

- [ ] **Step 1:** Write failing tests in `test_lesson.py`, one per error above plus `test_scene_with_items_voice_and_camera_passes`.
- [ ] **Step 2:** Run `python3 -m pytest maths-channel/tools/tests -q`. Expected: the new tests fail, the 55 existing pass.
- [ ] **Step 3:** Implement in `lesson.py`. Add `kabir` and `meera` poses to `POSES` only in Task 2, when the models exist.
- [ ] **Step 4:** Run the suite. Expected: all pass.
- [ ] **Step 5:** Add the new fields to the README's format section. Commit.

### Task 2: Kabir, Meera, a speaking mouth, items and cameras in Blender

**Files:** Modify `maths-channel/blender/characters.py`, `build_scene.py`; create `maths-channel/blender/props.py`; modify `tools/lesson.py` (`POSES`), tests.

**Interfaces — Consumes:** Task 1's fields. **Produces:** `BUILDERS` gains `kabir`, `meera` built to `characters/kabir.md` and `meera.md` (poses `rest` plus the three named in each brief); `pose()` opens and closes the mouth of the scene's `voice` character at about 6 Hz between the first and last word time (`speak`: `[from, to]` on the scene, per-language allowed); `props.build_items(kind, count, layout)` and per-frame highlight (a touched item lifts and glows, a finger marker points at it); `CAMERAS` dict with the five names, plus `--portrait` giving 1080x1920 with per-camera framing.

- [ ] **Step 1:** Extend `test_lists_of_models_poses_places_and_sets_match_the_blender_code` to cover `ITEM_KINDS` and cameras; run, expect fail.
- [ ] **Step 2:** Build Kabir and Meera; render one cloud still of all four on the set (`--engine cycles --scale 50`) and view it against the sheets.
- [ ] **Step 3:** Implement mouth, items, cameras, portrait. Render cloud stills: each camera in landscape and portrait, items mid-count with a skipped and a twice-touched item. View each.
- [ ] **Step 4:** Run the suite. Expected: all pass. Commit.

### Task 3: Script and maths check for `c1-number-01`

**Files:** Create `maths-channel/lessons/c1-number-01/script.md`, `lesson.json` (without timings).

- [ ] **Step 1:** Write the script from the map row: concept "Counting up to 9 things by saying one number for each thing"; mistake "says the numbers faster than the finger moves, so counts one twice or skips one"; story: bring exactly 7 banana leaves for the guests' lunch. Cast: Anu (asked to fetch), Kabir (counts fast and wrong), Meera didi (asks what went wrong, does not give the answer), Shunya (shows touch-and-say). About 420 to 520 spoken words. Worked example with a different count and object (plates). Recap in three lines; challenge: count something at home by touch-and-say.
- [ ] **Step 2:** Maths and book check by a fresh reviewer given the script and `ncert/txt/aejm103.txt`: every count on screen and spoken is right; the method matches how the chapter teaches counting; nothing uses a number or idea beyond the chapter; language suits a 6-year-old. Fix what it finds; record the check in `script.md`.
- [ ] **Step 3:** Write `lesson.json` scenes from the script (texts, cast, items, voice, camera, `short`), timings as placeholders that pass the check. Run `python3 maths-channel/tools/lesson.py <lesson.json>`. Expected: no output. Commit.

### Task 4: Voice and timing

- [ ] **Step 1:** Pick voices with `creative_list_voices`: the Phase 0 narrator; one child voice each for Anu and Kabir, a teen voice for Meera, a light robotic voice for Shunya. Estimate every scene with `estimate_only`; stop and tell the owner if the total passes 4,000 credits.
- [ ] **Step 2:** Generate one take per scene (`generations_count` 1, `eleven_v4`); download to `audio/en/<scene>.mp3`. Never regenerate to retry.
- [ ] **Step 3:** Set each scene's `seconds` to its audio length plus 0.6, and `speak`, `touch` and text times from the word timestamps. Run the lesson check and `assemble`'s length rule in a dry pass. Commit audio and lesson.

### Task 5: Render, assemble, Short, thumbnail, upload text, delivery

- [ ] **Step 1:** Cloud stills at `--scale 25` for the first, middle and last frame of every scene, landscape; and of every Short scene in portrait. View all. Fix framing or timing before any laptop render.
- [ ] **Step 2:** Git route to the laptop (show commit id and both diffs; apply after the owner asks). Render landscape and portrait with EEVEE, detached, logged; record wall time.
- [ ] **Step 3:** Assemble `lesson-001-en.mp4` and `lesson-001-en-short.mp4`. Expected by ffprobe: 1920x1080 and 1080x1920, 24 fps, one audio stream, durations equal to the scene totals.
- [ ] **Step 4:** Final check: extract a frame at each counted number and at each text change; compare every on-screen number with the script.
- [ ] **Step 5:** Thumbnail (1280x720) from one rendered still plus title text; `upload/en.md` with title, description and tags after keyword research on the vidIQ connector.
- [ ] **Step 6:** Copy all to `D:\Claude\Videos to post\maths-channel\lesson-001\`. Commit the lesson files (not video).

### Task 6: Gate report

- [ ] Report to the owner: where the files are, credits spent, hours of render and of work, what is weaker than intended, and ask whether to continue with lessons 2 to 5 and with Hindi and Telugu for lesson 1.
