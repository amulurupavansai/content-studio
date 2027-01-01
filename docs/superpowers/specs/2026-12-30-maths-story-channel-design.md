# Maths story channel: design

Date: 2026-12-30. Status: awaiting the owner's approval. Nothing is built until then.

## Intent

A new YouTube channel that teaches mathematics to CBSE students in India, from Class 1 through Class 12 and on into engineering mathematics, one video per topic, more than 1,000 videos over time. Every lesson is a story with recurring characters, not a lecture.

The why, as the owner put it: lessons that are useful to many people. My reading (not stated by the owner): a searchable library students return to, which also earns over the long run.

## Decided by the owner

- A completely new channel, separate from the existing one.
- Audience: CBSE students in India, in English, Hindi and Telugu.
- No copyrighted characters and no real living people.
- Cast: an original recurring cast, plus famous public-domain figures as guest teachers.
- Order: Class 1 upward, in order of difficulty. As the classes rise, lessons connect back to earlier topics and explain the logic behind problems and solutions, not only the steps.
- The five-beat lesson format, the curriculum map and one Short per lesson.
- The owner uploads the videos. Claude does not post.
- Blender is to be used, on the owner's computer and its graphics card. DaVinci Resolve may be installed if needed.

## Goals

1. A complete curriculum map before production starts on a class.
2. A lesson format a child follows without an adult, with the maths correct.
3. Each lesson delivered in three languages.
4. A production pipeline that makes one finished lesson repeatably, with quality checked at fixed points.

## Non-goals

- Posting, scheduling, community management.
- Subjects other than mathematics.
- Exam-paper solving or homework answers as a format.
- Monetisation by the existing channel's February 2027 date. This channel is a long-term track.

## Anti-goals

- Videos that look mass-produced. YouTube's inauthentic-content policy (clarified July 2026) refuses monetisation to generic or repetitive videos and judges the channel as a whole. A fixed lesson shape is fine; identical scenes, jokes and wording with only the numbers swapped is not. Each lesson needs its own story problem.
- A wrong fact or wrong working in a published lesson.
- Any likeness of a real living person, or of a character someone owns.
- Rushing several lessons at once at the cost of quality (the owner's standing instruction for this repository).

## Constraints and facts checked on 2026-12-30

- **Pace.** YouTube through Buffer accepted one post a day on the existing channel. At one upload a day, 1,000 lessons is about three years. The owner uploads by hand, so the plan must not assume more than that.
- **Languages on YouTube.** Multi-language audio tracks are given to "a subset of creators" with advanced features and are being widened gradually. A new channel may not have them. Checked in the channel's YouTube Studio once it exists.
- **Syllabus.** NCERT is replacing its maths textbooks class by class. New books are in use for Classes 1 to 9 as of 2026-27; Classes 10 to 12 are expected to change from 2027-28. Third-party chapter lists disagree with each other, so the map is built from the books on ncert.nic.in, and each topic is keyed by concept, with the chapter as a reference that can change.
- **Young-audience rules.** Lessons for the junior classes will almost certainly have to be marked "made for kids", which turns off comments and personalised ads. Not re-verified today; to be confirmed before the first upload.
- **Machines.** The owner's Windows laptop (RTX 4050 with 6 GB, 20 cores, 16 GB memory, Blender 5.3 installed, about 260 GB free, no ffmpeg, no DaVinci Resolve) is reachable from a Claude session only while its Claude desktop app runs with Remote Control on. The cloud workspace has ffmpeg, 4 cores, no graphics card, and is wiped between sessions.
- **Paid tools.** Narration through the ElevenLabs connector spends the owner's credits (about 470 credits for 35 seconds on the existing channel). Cost per lesson in three languages is unknown until the pilot measures it.

## Approaches considered

### Cast

| Option | Trade-off |
|---|---|
| A. Original cast only | Fully owned, no built-in recognition |
| B. Original cast plus public-domain figures as guests | Names Indian students already know; the mathematicians fit the subject |
| C. Lessons set inside public-domain story worlds | Suits junior classes, strained for senior maths |

The owner picked **B**. Their first idea, existing famous cartoon characters and then famous creators, was dropped because both bring takedowns and a channel that cannot be monetised.

### How a lesson is animated (Claude's call; the owner asked for Blender and left the rest)

| Option | Trade-off |
|---|---|
| 1. Blender for everything: stylised characters and maths visuals rendered on the owner's graphics card, assembled with ffmpeg | One tool, one look, uses the hardware the owner offered. Needs the laptop online to render |
| 2. Code-drawn 2D animation in the cloud workspace | Runs without the laptop, exact text and numbers, but ignores the owner's request and looks flatter |
| 3. AI-generated video clips | Fast, but characters drift between shots, on-screen maths comes out wrong, and it costs credits per second |

Picked: **1**, with characters built as simple stylised 3D models from 2D design sheets approved first. All on-screen numbers, equations and words are real text objects, never generated imagery, so they are exact and can be swapped per language.

### Three languages

| Option | Trade-off |
|---|---|
| X. One channel, three audio tracks per video | One upload per lesson, views pooled. Depends on a feature the new channel may not have. On-screen text stays in one language |
| Y. Three channels, fully localised videos | Best for Hindi and Telugu search, fully localised text. Triples the owner's uploads |
| Z. One channel, three separate uploads per lesson | No feature needed, but the channel looks repetitive and triples uploads |

Claude's call: build every lesson so the voice and the on-screen text are separate layers, and render all three versions. Launch with English. If the channel has audio tracks, use **X** with language-neutral visuals (numerals and symbols, minimal words). If it does not, go to **Y** for Hindi and Telugu once the English pilot has proved the format. The owner has not chosen between X and Y.

## The design

### Cast (names are Claude's proposals)

- **Anu**, about 9, curious, asks the question the viewer has.
- **Kabir**, her friend, confident and often wrong in an instructive way. He carries the common mistake in each lesson.
- **Meera didi**, an older student who guides without giving the answer away.
- **Shunya**, a small round zero-shaped robot, the comic sidekick. He draws the diagrams.

The cast ages with the classes: the same four, drawn older in three stages (Classes 1 to 5, 6 to 10, 11 and beyond).

Guest teachers, only people long dead or figures of folklore: Aryabhata, Brahmagupta, Bhaskara II, Ramanujan, Euclid, Pythagoras, Euler, Gauss, Newton; Birbal and Tenali Rama for logic and puzzles. Drawn stylised and treated respectfully. A guest appears where the topic is theirs. Anything said about them as history must be true; the story meeting itself is openly make-believe.

### Lesson format

1. **Hook.** A character hits a real problem from an Indian child's life (sharing laddoos, a cricket score, bus fare).
2. **Try and fail.** Kabir's wrong approach, which is the usual student mistake.
3. **The idea.** Revealed with a picture, not a rule.
4. **Worked example.** Solved step by step, each step with its reason.
5. **Recap and challenge.** Three lines of recap and one question to try.

From Class 6 upward two beats are added: "you already know this" at the start, linking to the earlier lesson by name, and "why this works" after the example.

Length is Claude's call: 3 to 5 minutes for Classes 1 to 5, 5 to 8 for Classes 6 to 10, up to 12 after that. Landscape 16:9 at 1080p. Each lesson also gives one vertical Short of 30 to 50 seconds built from its hook and idea, ending by pointing to the full lesson.

### Curriculum map

One table, one row per lesson: class, strand (number, geometry, algebra, data, measurement, and later calculus and so on), concept, NCERT book and chapter, the lessons it depends on, the usual mistake, the story problem, status. Rough size (an estimate, to be replaced by the real count): about 600 to 700 lessons for Classes 1 to 12 and 300 or more for engineering maths.

It is built in detail one stage at a time: Classes 1 to 5 in full first, the rest as an outline of strands and dependencies that is filled in before each stage starts.

### How one lesson is made

1. Script in English from its map row.
2. Maths check: a separate reviewer pass solves every example independently and checks the script against the NCERT text. A lesson does not go on until it passes.
3. Hindi and Telugu scripts, written as natural speech, not word-for-word translation. The explanation is in Hindi or Telugu, but maths words stay in English (addition, triangle, equals, fraction), spoken and on screen. This is the owner's instruction: no pure Hindi or Telugu maths terms.
4. Narration and character voices in three languages.
5. Animation in Blender on the owner's laptop.
6. Assembly, colour and sound with ffmpeg. DaVinci Resolve is not needed for this and is left uninstalled unless the pilot shows a gap.
7. Final check: watch the finished file, compare every on-screen number with the script.
8. Delivery: finished files, with title, description, tags and thumbnail for each language, go to the owner's "Videos to post" folder on the laptop, in a subfolder for this channel.

Scripts, the map, character sheets and project files live in this repository under `maths-channel/`. Rendered video is not committed.

### Phases and gates

- **Phase 0, foundation.** Three channel-name options, character design sheets, the Class 1 to 5 map, the pipeline working end to end on a 20-second test. Gate: the owner approves name, characters and look.
- **Phase 1, pilot.** Five lessons from one Class 1 chapter, in English, with Hindi and Telugu for the first one. The first lesson is shown to the owner before the other four are made. Gate: owner approval, then two to three weeks of retention data after upload. The pilot also reports cost and time per lesson.
- **Phase 2 onward.** Class by class, in order. The format is reviewed at the end of each class against the retention data.

### Settled after review (Claude's calls)

- **Rate.** No fixed number of lessons per week is promised. The pilot measures hours per lesson on the laptop, and the rate is set from that. Renders run only while the laptop is on and connected. To keep render time sane, character animation is limited: poses, gestures and a simple mouth movement, no full lip sync. Hindi and Telugu versions of a lesson are renders of the same scenes with the text and audio layers swapped, not new animation.
- **Voices and cost.** Lessons are narrator-led, with short spoken lines for the characters, which keeps the script portable across languages and the credit cost down. Spending is stepped: pilot lesson 1 is made in English only, its real credit cost and time are reported to the owner, and nothing further is voiced until the owner says to continue.
- **Retention gate.** Retention is read from the channel's analytics, through the vidIQ connector if the owner connects the new channel, otherwise from what the owner shares. If a pilot lesson has under about 100 views after three weeks the numbers are treated as too thin, and the owner's own judgement of the lessons decides. Work on the curriculum map continues during the wait; no new lessons are animated.

## What is left to the builder

- Blender scene structure, rig style, render settings and how renders are batched on a 6 GB card.
- The exact file layout under `maths-channel/`.
- Which voices, after testing Hindi and Telugu quality.
- Thumbnail and title style, after keyword research.

## Open, for the owner

1. Languages: audio tracks on one channel, or separate Hindi and Telugu channels (decided after the Studio check).
2. Budget for narration credits, once pilot lesson 1 has measured the cost.
3. Who checks that the Hindi and Telugu scripts and voices sound natural. The maths has a reviewer; the languages need a fluent person.
