# Handoff: blocky-character story reels

Read this first in a new session. It says what the channel makes, how one series was built end to end, and what went wrong along the way.

## What the channel is

- **Niche:** multi-part story Shorts/Reels with blocky toy-like characters, in the format of the viral blocky-game story series: a first-person narrator, a rule of the world stated in the first line, fast cuts, word-by-word captions and a cliffhanger at the end of every part.
- **Platforms:** YouTube Shorts and Instagram Reels, same file on both.
- **Everything is original.** Stories borrow the *feel* of popular anime (hidden power, rival, ranking system, tournament, betrayal) but no plot, character, name or line from a real anime, and the characters are not copies of any game's avatars or look. Keep it that way.
- **Language:** English.
- **Owner's rules:** quality over speed (research, test, then render; no rushed low-quality videos); cost-efficient, free and open software first; the owner wants to spend very little time, so do the work and ask only when a decision is really theirs; show Part 1 of a new series and get a yes before making the rest.
- **What the owner asked to change (1 January 2027):** match the graphics of the breakout blocky-story Shorts (reference: youtube.com/shorts/lusudkbC_9U) while keeping the voice and caption style. Series 2 is built to that level; use it as the new baseline.

## First series: Rank Zero (finished, all 5 parts posted)

Town of Numa, a rank number floats above every head. Kip (narrator) is the only 0. The counter stops at 99 and wraps to 0, so a 0 may be the strongest. Vessa (rival, 91, painted on), Old Tamsin (hooded lamp keeper, also a 0), the Warden (99, drains ranks). Ends with everyone "unranked" and a far town still glowing (hook for a sequel).

Files, all in `series/rank-zero/`:

| File | What it is |
|---|---|
| `story.md` | 5-part plan |
| `part1-script.md` | Part 1 narration and shot list |
| `lib.py` | Shared Blender code: materials, character class `Fig`, props, sets, camera, render loop |
| `film.py` | Part 1 (older, self-contained) |
| `part2.py` … `part5.py` | One file per part: `PART, END, SETS, CUTS`, then `pose(t)` and `run(pose)` |
| `post.py` | Captions, music, sound effects, bloom, grade, final encode. Per-part settings in the `P` table |
| `wordsN.json`, `audio/voN.mp3` | Word timings `[word, start, end]` and narration per part |
| `fonts/` | Caption fonts |

## Recipe for one part (30–42 s)

1. **Script:** 75–100 words, first line states the hook, last line is the cliffhanger. Short sentences; each sentence is one shot.
2. **Narration:** ElevenLabs connector, voice "Liam" (`TX3LPaxmHKxFdv7VOQHJ`), model `eleven_v4`, one take. The status result already contains word timings (`media[].words`), so no separate transcription is needed. Cost is about 12 credits a second (Parts 2–5: 1,892 credits). Never call generate twice for the same text: it charges again.
3. **Shots:** write `partN.py`. `CUTS` are the shot start times taken from the word timings. `pose(t)` places every character and the camera from the time alone.
4. **Test:** render about 16 frames at 30 % size and 6 samples, tile them into a contact sheet, look, fix, repeat. Count `Traceback` in the log: an error inside `pose` does not stop the render, it only leaves frames empty.
5. **Full render:** Cycles on the GPU, 1080x1920, 24 fps, 20 samples, 100 %. About 9–13 s a frame, so 2.5–3.5 hours a part.
6. **Finish:** `python post.py N FRAMES_DIR OUT.mp4` (needs numpy, scipy, ffmpeg). Output is 30 fps, x264 crf 16, loudness −14 LUFS target.
7. **Check:** ffprobe (size, fps, length), loudness, flash check (`flash.py`), one still per second on a sheet. Say plainly what was not checked (motion, listening).
8. **Deliver:** copy to the owner's posting folder, give title, description and caption for each platform.

Commands:

```
blender -b --factory-startup --python partN.py -- OUTDIR FIRST LAST [STEP] [SAMPLES] [PERCENT] [FRAMES_FILE]
python post.py N FRAMES_DIR OUT.mp4
```

## Look (approved by the owner; keep for this style)

Bright saturated toy town, PBR materials with bump, instanced props, emissive number plates and neon, rain with wet reflective ground at night, light beams, motion blur, bloom, colour grade, vignette. Captions: Inter Display Black, white with the spoken word in yellow, at most 3 words, lower third. Small tag "SERIES · PART N" at the top, end card with a question and "FOLLOW FOR PART N+1".

## Where things run

- **Owner's Windows laptop** (attached to the session as a computer; folder `D:\Claude`): RTX 4050 6 GB, Blender 5.3 at `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`. Repo clone at `D:\Claude\content-studio`. Tools at `D:\Claude\tools` (Python venv with numpy/scipy/pillow, portable ffmpeg). Work files at `D:\Claude\rank-zero-work` (`sheet.py`, `flash.py`, `awake.ps1`, `queue.ps1`, `finish.ps1`). Finished videos go to `D:\Claude\Videos to post`.
- **Cloud container:** no GPU. Good for writing code and small test frames only (Blender has to be downloaded there each session).
- Code moves cloud → laptop through git (push, then `git pull` on the laptop).

## Lessons that cost time

- **Laptop sleep kills renders.** Keep it plugged in with the lid open, and run a keep-awake helper next to every render (`awake.ps1`, or `queue.ps1`, which also renders several parts one after another).
- **Long waits:** start renders as hidden background processes with a log file; let `finish.ps1` run `post.py` automatically when a part's frames are done. A session cannot wake itself later, so tell the owner when to come back.
- **`box()` bakes its position into the mesh.** For anything that will be moved or rotated later, create it at the origin and then set `location`.
- **Do not reuse the names of colour constants** (`RED`, `BLUE`, `GOLD`) for lights or anything else in a part file.
- **Facing:** rotation 0 faces the camera side (−y), π faces away, positive turns toward +x. Check close-ups for a head or door blocking the lens.
- **Brightness:** indoor lamps and flash lights blow out pale faces quickly; night scenes go black without a fill light. Always test these shots.
- **Props exist only in the sets a part loads** (`SETS`). A missing one raises a NameError inside `pose`.
- **Windows:** write caption files as UTF-8; ffmpeg via winget failed, the portable zip works.

## Publishing

- **Instagram:** Buffer connector can schedule reels automatically (mark as AI-generated).
- **YouTube:** Buffer's free plan no longer auto-publishes to YouTube, so the owner uploads there by hand. Use one playlist per series and tick "altered or synthetic content".
- One part a day. Give the owner a title, description and caption per part.
- Ask before spending 20 or more vidIQ credits in one call.

## Second series: The Sleeping Giant (5 parts)

In this valley, the bigger the promise you keep, the bigger your giant. Oren has none; it turns out the hill under the village is his. Files in `series/sleeping-giant/`:

| File | What it is |
|---|---|
| `story.md`, `part1-script.md`, `posting.md` | 5-part plan, first script, titles and captions to paste |
| `lib.py` | New shared library: drawn faces that change expression (`FACES`, `Toon.f('shock')`), jointed characters (`Toon`), boulder giants that can turn to stone (`Giant.petrify`), the hill with a face in its cliff, a full village, moods (`day gold sunset dusk night storm dead dawn`), haze, rim and key lights, dust and rubble (`burst`) |
| `lib2.py` | Extra cast for Parts 2 to 5: the Collector, the Hoard, the cage, ropes, more lanterns, and `stand(d)`, which makes the hill stand up by lowering the valley |
| `part1.py` … `part5.py` | Shots per part: `CUTS`, then `pose(t)` |
| `mixN.json` | Word timings, music mood per stretch, sound effects, end card |
| `post.py`, `join.py` | Finish one part; join all five into one video under 3 minutes |

What made the difference to the look: faces that react, one huge thing in most shots, low cameras, a cut every 1 to 2 seconds, rim light on every character, deep blue skies, and knitted, stitched and cracked materials.

Things that went wrong and the fix:
- **Giants below the village rendered grey.** The stone effect climbs with world height, so anything standing at negative z counts as stone. `hoard` and `titan` override `petrify` for this.
- **Lights showed up as white balls.** `light()` now sets `visible_camera = False`.
- **The lantern post at (0, -17.6) blocks any camera south of it.** Stage talking scenes near y = -9.
- **Looking towards -y, screen right is -x.**
- **Anything whose scale or colour is changed in one shot stays changed** unless `reset` puts it back.
- **Fast time-lapses flash.** Run `flash.py` on every finished video, the joined one included: more than six swings in a second is over the three-flashes limit for photosensitive viewers. Speeding a video up counts too.
- **Motion blur blended the first frame after every cut** until the shutter was set to start at the frame.
- **Renders started from a session die when the Claude app on the laptop closes, restarts or reconnects.** Restarting the same script carries on from the last finished frame.
- Test here with the `bpy` package from PyPI (same Blender version, processor only): one frame a shot at 25 % size takes about 5 minutes for a whole part with three processes.

Speed on the laptop: about 7 seconds a frame at full size, 20 samples, so about 2 hours a part.

Numbers behind the format: on the reference channel the biggest videos are complete 2.5 to 3 minute stories with an "In This Place, The X, The Y" title, and its one "Part 2" did far worse. So keep all five parts joined under 3 minutes and post the full story as well.

## Third series: The Quiet One (Part 1 done, shown to the owner for a yes)

Target set by the owner on 1 January 2027: two Shorts a day for the month, each with a cover picture. The story list is `series/month-plan.md` (9 stories, 54 videos, plus the 6 of The Sleeping Giant).

| File | What it is |
|---|---|
| `series/kit.py` | Shared by every story from now on: materials, faces, characters, giants, effects, moods, camera, render loop |
| `series/thumbs.py` | Covers from caption-free frames; settings in each story's `covers.json` |
| `series/quiet-one/` | `story.md` (5-part plan), `city.py` (place, cast, voice rings), `partN.py`, `mixN.json`, `post.py`, `posting.md` |

On the laptop it renders in `D:\Claude\next-series-work\quiet` (`queue.ps1 -Parts '1'`); finished files go to `D:\Claude\Videos to post\quiet-one`.

Learned here: large bright rings sweeping the picture flash badly (19 swings in a second). Keep voice rings to two or three, spaced out, fading as they grow (`al=` in `wave`). Fast camera runs past walls in daylight flash too; dusk light fixed it. Test flashing on a 25 % size, 6 sample render first: 95 frames take about 2 minutes.

## The Quiet One, Parts 2 to 5: state on 2 January 2027
- Voice recorded (2,221 credits), word timings and mixN.json done; every scene checked on a still sheet with the real timing; the full sound of each part builds at about -13 to -14 LUFS. NOT rendered yet: the laptop was offline.
- Next, on the laptop: copy series/quiet-one (and kit.py) into D:\Claude\next-series-work\quiet\src, flash test Parts 2 to 5 at 25 % size, then render (about 3,670 frames, roughly 5 to 7 hours).
- Then: flash and loudness check, covers (add to covers.json), join.py for the full story (runs at about 1.05x to stay under 3 minutes), copy to "Videos to post".
- Check for settings that leak from one shot to the next: anything a shot hides or scales must be reset in _r1 (city.py) or _r2 (set2.py).
- The owner wants around 10,000 ElevenLabs credits kept free. Count narration use before each new story.
