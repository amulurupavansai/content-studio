# What club and venue reels do, and the demo built from it (23 December 2026)

## What the breakout reels have in common

Two vidIQ searches returned 20 Indian club and venue reels that beat their account's usual views. They were judged from written descriptions; two were read shot by shot. Nobody here has the venues' own analytics.

| Reel | Views | Times the account's usual |
|---|---|---|
| [toyboyblr](https://www.instagram.com/reel/DeLyyLKSRiP) | 196K | 956 |
| [shift_hsrlayout](https://www.instagram.com/reel/DdvqsEHt43c) | 261K | 226 |
| [rootslounge_kol](https://www.instagram.com/reel/DeRgmR7iieJ) | 230K | 68.6 |
| [mosaic_adventures_nagpur](https://www.instagram.com/reel/DgFkfQnzCqB), a 31 December promo | 130K | 39 |
| [ordered.that](https://www.instagram.com/reel/DdqAd0HOlU_), Pune | 174K | 32 |
| [xlive.india](https://www.instagram.com/reel/Df13yBgBnh7) | 52K | 32 |
| [soshal.in](https://www.instagram.com/reel/DgrlJPIy-JM) | 269K | 10.5 |

- All are real footage. None is an animated club. 3D shows up only as a branded opening.
- Cuts every 1.3 to 1.4 seconds in the two read closely, on the beat, with music and no voice.
- A line of text in the first three seconds. "Why go there when it is here" lines did well: [Goa against Thailand](https://www.instagram.com/reel/DfH9xOjO2F_) reached 810K.
- Event, date and booking come at the end. Neither reel read closely shows a drink.

## What changed in the demo

The first version was five slow shots of an animated club with faceless figures. It matched nothing above, so it was dropped (`scene.py`, still in the git history). The new one is `post.py`: stock club clips cut on the beat, with a 3D neon sign (`sign.py`) carrying the venue's name on the music's drop.

| Check | Result |
|---|---|
| Length and size | 18 seconds, 1080x1920, 30 frames a second |
| Hook | "Still driving to KP for a party?" from the first frame |
| Loudness | -14.1 LUFS, peak -1.8 dB. Measured, not heard |
| Flashing | At most three flashes in any second, the accessibility limit, by our own estimate |
| Drinks | None seen in the frames checked. Two shots were moved because an ice bucket was in view |
| First reviewer, shown frames only | Offer unclear, one recognisable face, festival-sized crowds, no food. All changed |
| Second reviewer, shown frames only | "No fault serious enough to stop you sending it." The offer comes late, and a real club name on the sign would help most. The opening and one shot were changed after this |

No venue has seen it, so whether it wins work is unknown.

## Rules we follow

- **No alcohol.** We read section 24 of the Maharashtra Prohibition Act as barring drink advertising. So no drinks, bottles, brands, happy hours or drink prices. This is our reading, not legal advice.
- **Say it is a sample.** The label "Sample reel · stock clips" stays on screen throughout, so stock footage never passes as a real venue.
- **Only claim what the venue's own listing says.** A New Year sample had fireworks its listing never mentioned; a reviewer caught it and they were removed. Where listings disagree on a time, leave the time out.
- **A sample with a real venue's name is marked "Unofficial sample"** and goes only to that venue.
- **A venue's own version uses its own footage,** with its name on the sign.

## Sources of the material

- Clips: Mixkit 341, 350, 351, 830, 833, 14105, 33899 and 49231, each checked as [Stock Video Free License](https://mixkit.co/license/#videoFree): commercial use and online ads allowed, no credit needed.
- Extra clips for New Year versions: Mixkit 4152 (fireworks), 48506 (crowd) and 49079 (disco balls, recoloured), same licence.
- Music: Mixkit 129, "House Vibes", [Stock Music Free License](https://mixkit.co/license/#musicFree): social media and online ads allowed; not TV or radio.
- Sign lettering: Quicksand, SIL Open Font License, modified and renamed (`neon-OFL.txt`).
