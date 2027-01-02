# One-shot stories

Complete stories in one video, planned on 2 January 2027 after the first numbers came in.

**Why this format:** on YouTube the two Part 1s passed 700 views and every later part stayed under 10. On the first Part 1, about a third of viewers had left by 6 seconds and more than half by 16, while it was still explaining its rules; after that almost everyone stayed. It is one video with 155 recorded views, so treat it as a lead. The biggest hits found in this niche also tell the whole story in one video.

**Rules for these scripts**
- Something goes wrong in the first 2 seconds. The world's rule comes after that, in one line.
- No "Part N" on screen, in the title or on the cover.
- One running joke, planted early, pays off in the last line.
- The rule has a loophole, and someone in the family needs it.
- At most three sets and one huge thing, to keep rendering short.

**Checked for copies:** YouTube Shorts search, 2 January 2027. Small versions of the bed and forgotten-things rules exist, up to about 7,300 views. People turning into furniture also exists, with no view counts shown. The plots here are our own.

Make one first and compare its numbers with the full Sleeping Giant before making the others.

## Length
About one minute, cut on 2 January 2027 at the owner's request. Pauses are written into each script so the big sounds have room.

## Sound
In the earlier series every effect and all the music was generated in `post.py` from tones and filtered noise. These stories replace that:
1. **Real sounds.** Recorded effects with a licence that allows commercial use, source and licence noted per file. Generated effects only where no recording fits.
2. **Real music**, cleared for monetised videos, one track per story with a quiet and a full version.
3. **Three layers on every big hit:** a low body, a mid crack or splash, a fine tail of grit, drips or debris.
4. **Silence is a sound.** Everything drops out just before or after the biggest hit, and music stops for jokes.
5. **Place.** Effects sit left or right with the picture, with street, room or stone echo to match.
6. **No repeats.** Rotate three takes of anything heard more than once.
7. **Mix.** Voice first, music about 15 dB under it, hits 3 to 6 dB over the music. Aim for -14 LUFS with peaks under -1 dB, and check it on phone-like speakers with no low bass.
8. **Timing.** Each hit lands on its frame or one frame after, never before.

## Effects
One clear effect per shot, caused by something in the story: chips, dust, spray, steam, glow. Camera kicks only on real impacts, two or three in a video. No flashing faster than three times a second.

## My Dad Is A Wall: files and credits
`wall/wall.py` holds the scenes, `wall/timeline.py` the clock, `wall/mix.py` the sound mix, `finish.py` the captions and grade, `render.ps1` the queue on the PC. `../kit.py` is the shared kit.
- **Music:** "Sneaky Adventure", "Heroic Age" and "Evening Fall (Piano)" by Kevin MacLeod (incompetech.com), licensed under Creative Commons Attribution 4.0. **The credit must be in every description.**
- **Recorded sounds:** Joseph Sardin, BigSoundBank.com, free for commercial use (waves, splashes, stone, ice cracks, thunder, rain, wind, gulls, bell, snore, cork, creaks).
- **Generated sounds** from vidIQ's library: heartbeat, body thuds, stone fracture and drag, grit, riser, low hit, spring.
- The crowd shout is the narrator's own line, layered 26 times.
The sound files themselves are not in this repository; only the finished mix is.
