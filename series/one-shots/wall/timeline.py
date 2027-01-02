# Clock for the Wall story. Narration times (seconds in voice.mp3) become film times: a little faster, with pauses opened for sound.
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
SPEED = 1.08
PAUSES = [(26.70, .45), (50.95, 1.0), (52.55, .25), (60.75, .45)]            # (where in the voice, extra seconds of silence)
def T(raw): return round(raw / SPEED + sum(p for at, p in PAUSES if raw > at), 3)
WORDS = [[w, T(a), T(b)] for w, a, b in json.load(open(os.path.join(HERE, 'words.json'), encoding='utf-8'))]
RAW = [0, 4.72, 8.78, 11.88, 15.46, 19.42, 21.28, 26.10, 26.92, 32.46, 36.42, 40.08, 43.34, 46.34, 47.42, 48.64, 50.30, 51.30, 52.92, 56.14, 58.80, 61.08, 65.08]
CUTS = [0] + [T(x) for x in RAW[1:]]
END = T(66.2) + 1.5
CUTS.append(END + 1)
