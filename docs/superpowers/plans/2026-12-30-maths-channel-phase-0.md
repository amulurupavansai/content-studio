# Maths Story Channel, Phase 0 (Foundation) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Deliver what the owner must approve before any lesson is made: three channel-name options, character design sheets, the Class 1 to 5 curriculum map, and a 20-second test video that proves the pipeline end to end.

**Architecture:** A lesson is one JSON file (scenes, narration and on-screen text per language). Small Python tools in the cloud checkout validate the map and the lesson file and draw every piece of on-screen text to a transparent PNG. Blender on the owner's laptop builds and renders the scenes from that JSON, using the PNGs as image planes, and ffmpeg on the laptop joins frames and audio.

**Tech Stack:** Python 3 with pytest (cloud), Playwright Chromium (cloud, text PNGs), Blender 5.3 with EEVEE on the RTX 4050 (laptop), ffmpeg (laptop, to be installed), ElevenLabs connector (voice, images).

**Spec:** `docs/superpowers/specs/2026-12-30-maths-story-channel-design.md`

This plan covers Phase 0 only. Phase 1 (the five-lesson pilot) gets its own plan after the owner passes the Phase 0 gate.

## Global Constraints

- Nothing is posted. Finished files go to `D:\Claude\Videos to post\maths-channel\` on the laptop.
- No copyrighted characters, no real living people. Guests are long-dead or folklore figures only.
- All on-screen numbers, equations and words are real text, never generated imagery.
- Voice and on-screen text are separate layers per language: `en`, `hi`, `te`.
- Hindi and Telugu explain in that language but keep maths words in English (addition, triangle, equals), spoken and on screen.
- Video is 16:9, 1920x1080, 24 fps. Shorts are 1080x1920.
- Character animation is limited: poses, gestures, simple mouth movement. No full lip sync.
- Narrator-led, with short character lines.
- Rendered video and frames are never committed.
- Paid connector use in this phase is limited to Task 3 (character sheets) and Task 6 (one English narration of about 50 words, estimated at under 300 credits from the rate on the existing channel). The real cost is reported at the gate.
- Laptop work is done in a separate folder, `D:\Claude\maths-channel-work`, never in `D:\Claude\content-studio`, which is on another branch with other work. Code reaches the laptop only by the git route in the session rules: fetch, show the owner the commit id and both diff outputs, and add the worktree only when they ask.
- One thing at a time, quality first (the owner's standing instruction).

## Review Focus

1. **Hindi or Telugu text with conjuncts.** Blender's own text objects do not shape these scripts, so letters come out broken. Expect correctly joined text; pinned in Task 4.
2. **A map row that depends on a later lesson, or on itself through a chain.** Expect the validator to refuse it; pinned in Task 1.
3. **A number on screen that the narration never says, or says differently.** Expect the lesson check to flag it; pinned in Task 4.
4. **A lesson file missing one language for one text item.** Expect a clear error naming the scene and language, not a blank spot in the render; pinned in Task 4.
5. **The laptop going offline mid-render.** Expect the render to resume from the last finished frame, not start over; pinned in Task 5.

## File Structure

```
maths-channel/
  README.md                      how the pieces fit, how to run each tool
  channel/names.md               three name options with reasons
  curriculum/columns.md          what each column means
  curriculum/classes-1-5.csv     the map
  curriculum/outline-6-plus.md   strands and dependencies only
  characters/<name>.md           design brief per character
  characters/sheets/<name>.png   approved 2D sheet
  lessons/p0-test/lesson.json    the 20-second test
  tools/validate_map.py
  tools/lesson.py                load and check a lesson file
  tools/render_text.py           text to PNG
  tools/tests/                   pytest
  blender/build_scene.py         runs inside Blender
  blender/assets/                .blend character files
  blender/assemble.py            ffmpeg wrapper
```

---

### Task 1: Curriculum map format and validator

**Files:**
- Create: `maths-channel/curriculum/columns.md`, `maths-channel/tools/validate_map.py`
- Test: `maths-channel/tools/tests/test_validate_map.py`

**Interfaces:**
- Produces: CSV columns, in this order: `id, class, strand, concept, ncert_book, ncert_chapter, depends_on, usual_mistake, story_problem, status`. `id` is `c<class>-<strand>-<nn>`, for example `c1-number-03`. `depends_on` is ids separated by `;` or empty. `status` is one of `planned, scripted, checked, voiced, rendered, delivered`.
- Produces: `validate_map(path: str) -> list[str]` returning one message per problem, empty when clean. `python validate_map.py <csv>` prints them and exits 1 if any.

- [ ] **Step 1: Write the failing tests**, each building a small CSV in `tmp_path`:

```python
def test_clean_map_has_no_errors(): assert validate_map(p) == []
def test_duplicate_id_is_reported(): assert any("duplicate id c1-number-01" in e for e in errs)
def test_unknown_dependency_is_reported(): assert any("c1-number-02 depends on unknown c1-number-99" in e for e in errs)
def test_dependency_on_later_class_is_reported(): assert any("c1-number-02 depends on later class c2-number-01" in e for e in errs)
def test_cycle_is_reported(): assert any("cycle" in e for e in errs)
def test_empty_required_field_is_reported(): assert any("c1-number-01 has empty story_problem" in e for e in errs)
def test_bad_status_is_reported(): assert any("c1-number-01 has unknown status done" in e for e in errs)
```

Required non-empty fields: every column except `depends_on`.

- [ ] **Step 2: Run** `pytest maths-channel/tools/tests/test_validate_map.py -v`. Expected: fails, `validate_map` not defined.
- [ ] **Step 3: Implement `validate_map`** and write `columns.md` describing each column in one line.
- [ ] **Step 4: Run the tests.** Expected: 7 passed.
- [ ] **Step 5: Commit** `maths-channel/curriculum/columns.md maths-channel/tools`.

### Task 2: The Class 1 to 5 map and the outline above it

**Files:**
- Create: `maths-channel/curriculum/classes-1-5.csv`, `maths-channel/curriculum/outline-6-plus.md`

**Interfaces:**
- Consumes: the column format and `validate_map` from Task 1.

- [ ] **Step 1: Get the current NCERT maths books for Classes 1 to 5** from ncert.nic.in (contents pages and chapters). If the cloud workspace's network refuses the site, stop and tell the owner it is blocked; do not use third-party chapter lists, which disagree with each other.
- [ ] **Step 2: Write one row per lesson.** One concept per row. A chapter becomes as many rows as it has distinct ideas. `usual_mistake` is the specific error children make on that concept. `story_problem` is one sentence set in an Indian child's life and is not reused across rows.
- [ ] **Step 3: Run** `python maths-channel/tools/validate_map.py maths-channel/curriculum/classes-1-5.csv`. Expected: no output, exit 0.
- [ ] **Step 4: Second-pass check by a fresh reviewer** given only the CSV and the NCERT contents pages: every chapter is covered, no concept is taught before something it needs, no two story problems are the same idea. Fix what it finds and rerun Step 3.
- [ ] **Step 5: Write `outline-6-plus.md`**: for Classes 6 to 12 and engineering maths, the strands, the main concepts under each, and which earlier strand each builds on. Mark Classes 10 to 12 as provisional until the 2027-28 books are out. Record the real lesson count for Classes 1 to 5 and a revised estimate for the rest.
- [ ] **Step 6: Commit.**

### Task 3: Channel names and character design sheets

**Files:**
- Create: `maths-channel/channel/names.md`, `maths-channel/characters/{anu,kabir,meera,shunya}.md`, `maths-channel/characters/sheets/*.png`

- [ ] **Step 1: Write `names.md`** with three name options. Each must be easy to say in English, Hindi and Telugu, and not already a channel of note (search YouTube for each and record what was found).
- [ ] **Step 2: Write a brief per character**: age stage (Classes 1 to 5 version only in this phase), build, clothes, colours, three signature poses, how they speak. Shunya is a small round zero-shaped robot. Shapes must be simple enough to model in Blender: large heads, simple hands, flat colours.
- [ ] **Step 3: Generate one design sheet per character** (front, side, three-quarter, the three poses) with the ElevenLabs image tool, one image each, all four in one consistent style. Look at each image; regenerate only a sheet that fails its brief, and count the retakes.
- [ ] **Step 4: Put the four sheets side by side in one image** to check they look like one cast.
- [ ] **Step 5: Commit** briefs, names and sheets.

### Task 4: Lesson file, its checks, and on-screen text

**Files:**
- Create: `maths-channel/tools/lesson.py`, `maths-channel/tools/render_text.py`, `maths-channel/lessons/p0-test/lesson.json`
- Test: `maths-channel/tools/tests/test_lesson.py`, `maths-channel/tools/tests/test_render_text.py`

**Interfaces:**
- Produces: the lesson file:

```json
{"id": "p0-test", "languages": ["en", "hi", "te"], "fps": 24,
 "scenes": [{"id": "s1", "seconds": 5.0, "set": "courtyard",
   "cast": [{"who": "anu", "pose": "wonder", "at": "left"}],
   "narration": {"en": "...", "hi": "...", "te": "..."},
   "texts": [{"id": "t1", "at": "board", "from": 1.0, "to": 5.0,
              "content": {"en": "3 + 2 = 5", "hi": "3 + 2 = 5", "te": "3 + 2 = 5"}}]}]}
```

- Produces: `load_lesson(path: str) -> dict`, `check_lesson(lesson: dict) -> list[str]`, and `render_texts(lesson: dict, lang: str, out_dir: str) -> dict[str, str]` mapping `"<scene id>/<text id>"` to a PNG path. PNGs are transparent, text in Noto Sans, Noto Sans Devanagari or Noto Sans Telugu by language.

- [ ] **Step 1: Write the failing tests:**

```python
def test_clean_lesson_has_no_errors(): assert check_lesson(lesson) == []
def test_missing_language_names_scene_and_language():
    assert "s1/t1 has no text for te" in errs
def test_missing_narration_language_is_reported():
    assert "s1 has no narration for hi" in errs
def test_number_on_screen_not_in_narration_is_reported():
    # text "3 + 2 = 6", narration says three plus two is five
    assert any("s1/t1 shows 6 but the en narration does not say it" in e for e in errs)
def test_text_window_outside_scene_is_reported():
    assert "s1/t1 ends at 6.0 but the scene is 5.0 seconds" in errs
def test_unknown_cast_member_is_reported():
    assert "s1 uses unknown character raju" in errs
def test_png_is_made_for_each_text(): assert set(out) == {"s1/t1"} and os.path.getsize(out["s1/t1"]) > 0
def test_telugu_and_hindi_pngs_have_ink():  # alpha channel not all zero
```

Numbers in narration count whether written as digits or as number words in that language; `lesson.py` holds the word lists for 0 to 100 in the three languages.

- [ ] **Step 2: Run** `pytest maths-channel/tools/tests -v`. Expected: the new tests fail.
- [ ] **Step 3: Implement** `lesson.py` and `render_text.py`. Text is drawn by headless Chromium (already installed; fonts loaded from files under `maths-channel/tools/fonts/`), because it shapes Devanagari and Telugu correctly and Blender's text objects do not.
- [ ] **Step 4: Run the tests.** Expected: all pass.
- [ ] **Step 5: Look at one Hindi and one Telugu PNG** containing conjuncts ("क्ष", "త్ర") and confirm by eye that the letters join.
- [ ] **Step 6: Write `lessons/p0-test/lesson.json`**: 20 seconds, three scenes, Anu and Shunya, one sum on the board, all three languages for text, narration of about 50 words. Run `check_lesson` on it. Expected: empty list.
- [ ] **Step 7: Commit.**

### Task 5: Blender scene builder on the laptop

**Files:**
- Create: `maths-channel/blender/build_scene.py`, `maths-channel/blender/assets/anu.blend`, `maths-channel/blender/assets/shunya.blend`, `maths-channel/blender/assets/courtyard.blend`

**Interfaces:**
- Consumes: the lesson file and the PNG map from Task 4.
- Produces: `blender -b -P build_scene.py -- --lesson <lesson.json> --lang <en|hi|te> --texts <dir> --out <frames dir> [--scene <id>] [--still <frame>]`. Writes `<out>/<scene id>/<frame:05d>.png`. A frame file that already exists is skipped.

- [ ] **Step 1: Bring the branch to the laptop** by the git route: push from the cloud, fetch on the laptop, show the owner the commit id and both diff outputs, and add the worktree at `D:\Claude\maths-channel-work` when they ask.
- [ ] **Step 2: Model Anu and Shunya from their approved sheets**, each with the three poses from the brief stored as named poses and a two-shape mouth (open, closed). Model the courtyard set with a board that takes an image plane.
- [ ] **Step 3: Render one still per character per pose** and read each image. Expected: recognisably the sheet's character, no broken geometry.
- [ ] **Step 4: Implement `build_scene.py`**: EEVEE, 1920x1080, 24 fps, device set to the RTX 4050. It places the set, the cast in their poses, the text PNGs as image planes for their time windows, and a slow camera move per scene.
- [ ] **Step 5: Render scene `s1` with `--still 1`** in `en`, `hi` and `te`. Expected: three images identical except for the board text.
- [ ] **Step 6: Resume check.** Start the full render of `s1`, stop it after about 30 frames, start it again. Expected: it continues from the first missing frame and the earlier files' timestamps are unchanged.
- [ ] **Step 7: Render all three scenes in `en`** and record the seconds per frame.
- [ ] **Step 8: Commit** the script and the .blend assets from the laptop worktree, and push.

### Task 6: Voice, assembly and delivery of the test video

**Files:**
- Create: `maths-channel/blender/assemble.py`, `maths-channel/README.md`

**Interfaces:**
- Produces: `python assemble.py --frames <dir> --lesson <lesson.json> --lang <lang> --audio <dir> --out <mp4>`. Joins scenes in order at 24 fps, lays each scene's narration at its start, encodes H.264 with AAC.

- [ ] **Step 1: Install ffmpeg on the laptop** with `winget install Gyan.FFmpeg`, and confirm `ffmpeg -version` runs.
- [ ] **Step 2: Generate the English narration**, one audio file per scene, with one voice chosen from the connector's list. Record the voice id and the credits spent. Hindi and Telugu are not voiced in this phase.
- [ ] **Step 3: Implement `assemble.py`.** If a scene's narration is longer than its `seconds`, it stops with an error naming the scene and both lengths.
- [ ] **Step 4: Assemble `phase0-test-en.mp4`.** Check with ffprobe. Expected: 1920x1080, 24 fps, 20 seconds within half a second, one audio stream.
- [ ] **Step 5: Assemble the Hindi and Telugu picture versions** with the English audio, to show the swappable text layer.
- [ ] **Step 6: Watch the result**: pull six frames spread across the English file and read them; confirm the board shows the sum the narration says.
- [ ] **Step 7: Copy the three files** to `D:\Claude\Videos to post\maths-channel\`.
- [ ] **Step 8: Write `README.md`** (how to run each tool, in order) and commit.

### Task 7: The gate

- [ ] **Step 1: Report to the owner**, in one message: the three names, the four character sheets, the lesson count for Classes 1 to 5, where the test video is, the credits spent, the render time per second of video and what that implies per lesson, and anything that did not work.
- [ ] **Step 2: Ask for their decision** on the name, the characters and the look. Phase 1 is not started until they answer.
