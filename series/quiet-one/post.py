# python post.py PART FRAMES_DIR OUT.mp4 [join]     captions, music, sound effects, bloom, grade, final encode. Settings per part are in mixN.json.
# With "join" the end card and the part tag are left out, for the single complete video.
import sys, json, os, subprocess, shutil, numpy as np
from scipy.signal import butter, sosfilt
PART = int(sys.argv[1]); FR, OUT = sys.argv[2:4]; JOIN = len(sys.argv) > 4; OUT = os.path.abspath(OUT); here = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(f'{here}/mix{PART}.json', encoding='utf-8')); SPEED = P.get('speed', 1.1); W = [[w, round(a / SPEED, 3), round(b / SPEED, 3)] for w, a, b in P['words']]; VO = f'{here}/audio/vo{PART}.mp3'
SR, FPS = 44100, 24; CARD = P['card_at']; END = CARD if JOIN else P['end']; CUTS = P['cuts']
work = os.path.join(os.path.dirname(os.path.abspath(FR)), f'post{PART}' + ('j' if JOIN else '')); os.makedirs(work, exist_ok=True)

# ---------- captions: same style as Rank Zero ----------
def ts(t): return '%d:%02d:%05.2f' % (t // 3600, t % 3600 // 60, t % 60)
groups, g = [], []
for w in W:
    if g and (len(g) == 3 or w[1] - g[-1][2] > .25 or len(' '.join(x[0] for x in g + [w])) > 16): groups.append(g); g = []
    g.append(w)
    if w[0].rstrip('"')[-1] in '.,?!': groups.append(g); g = []
if g: groups.append(g)
clean = lambda s: s.upper().replace('"', '').replace('...', '').rstrip(',.')
ev = []
for gi, g in enumerate(groups):
    stop = min(g[-1][2] + .35, groups[gi + 1][0][1]) if gi + 1 < len(groups) else g[-1][2] + .15
    for i, w in enumerate(g):
        a, b = w[1], (g[i + 1][1] if i + 1 < len(g) else stop)
        txt = ' \\h'.join(('{\\c&H2BE0FF&\\fscx108\\fscy108}%s{\\c&HFFFFFF&\\fscx100\\fscy100}' if j == i else '%s') % clean(x[0]) for j, x in enumerate(g))
        ev.append(f'Dialogue: 1,{ts(a)},{ts(b)},Cap,,0,0,0,,{{\\pos(540,1460)}}{txt}')
if not JOIN:
    ev.append(f'Dialogue: 0,{ts(0)},{ts(END)},Tag,,0,0,0,,{{\\pos(540,150)}}{P["title"]}  ·  PART {PART}')
    ev.append(f'Dialogue: 1,{ts(CARD + .2)},{ts(END)},Cap,,0,0,0,,{{\\pos(540,1400)\\fad(150,0)}}{P["card"][0]}\\N{{\\c&H2BE0FF&}}{P["card"][1]}')
    ev.append(f'Dialogue: 1,{ts(CARD + .6)},{ts(END)},Tag,,0,0,0,,{{\\pos(540,1600)\\fad(150,0)\\fs58\\c&HFFFFFF&}}{P["card"][2]}')
open(work + '/cap.ass', 'w', encoding='utf-8').write('''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Display Black,104,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,9,3,5,40,40,40,1
Style: Tag,Inter Display ExtraBold,40,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,2,0,1,4,0,5,40,40,40,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
''' + '\n'.join(ev) + '\n')

# ---------- sound ----------
N = int(END * SR); t = np.arange(N) / SR; rng = np.random.default_rng(3)
def flt(x, f, kind): return sosfilt(butter(2, f, kind, fs=SR, output='sos'), x)
def lp(x, f): return flt(x, f, 'low')
def hp(x, f): return flt(x, f, 'high')
def put(mix, at, x, g=1.0):
    i = int(max(0, at) * SR); x = x[:max(0, N - i)]; mix[i:i + len(x)] += x * g
def tt_(dur): return np.arange(int(dur * SR)) / SR
def env(n, a=.005, d=.3): q = np.arange(n) / SR; return np.minimum(1, q / a) * np.exp(-q / d)
def noise(dur, lo, hi, d, a=.002): n = int(dur * SR); return hp(lp(rng.standard_normal(n), hi), lo) * env(n, a, d)
def thump(f=55, dur=.7, d=.18): q = tt_(dur); return np.sin(2 * np.pi * (f * q + 1.6 * (1 - np.exp(-q * 25)))) * env(len(q), .003, d)
def whoosh(dur=.35, lo=500, hi=3000): n = int(dur * SR); return hp(lp(rng.standard_normal(n), hi), lo) * np.sin(np.linspace(0, np.pi, n)) ** 2
def pluck(f, dur=.9): q = tt_(dur); return lp(sum(np.sin(2 * np.pi * f * k * q) / k ** 1.6 for k in (1, 2, 3, 4)) * env(len(q), .004, .28), 2400)
def pad(fs, dur):                                       # slow strings
    q = tt_(dur + 1.0); e = np.minimum(1, q / .5) * np.clip((dur + 1.0 - q) / 1.0, 0, 1); x = 0
    for f in fs:
        for dt in (-.6, 0, .7): x = x + sum(np.sin(2 * np.pi * (f + dt * f / 400) * k * q + k) / k for k in range(1, 7))
    return lp(x, 1500) * e / len(fs) / 3
def horn(f, dur): q = tt_(dur); v = f * (1 + .004 * np.sin(2 * np.pi * 5 * q)); return lp(sum(np.sin(2 * np.pi * v * k * q) / k ** .8 for k in range(1, 9)), 900) * np.minimum(1, q / .15) * np.clip((dur - q) / .3, 0, 1)
def shimmer(dur=2.6): q = tt_(dur); return sum(np.sin(2 * np.pi * f * q * (1 + .002 * np.sin(2 * np.pi * 5 * q))) for f in (440, 660, 880, 1320, 1760)) / 5 * np.minimum(1, q / .5) * np.exp(-np.maximum(0, q - .9) / .7)
def bell(): q = tt_(2.2); return sum(np.sin(2 * np.pi * f * q) * np.exp(-q * d) * g for f, d, g in ((220, 1.4, 1), (440, 1.8, .8), (528, 2.2, .7), (660, 2.6, .5), (880, 3.2, .5), (1310, 5, .3))) / 3
def boom(): n = tt_(1.8); return thump(38, 1.8, .5) * 1.1 + np.pad(noise(1.2, 60, 900, .25), (0, len(n) - int(1.2 * SR))) * .8
def crack(): return thump(70, .6) * .7 + np.pad(noise(.3, 1000, 9000, .05), (0, int(.6 * SR) - int(.3 * SR)))
def rumble(dur=2.5): n = int(dur * SR); return lp(rng.standard_normal(n), 110) * np.sin(np.linspace(0, np.pi, n)) ** .7 * 6
def rocks(): x = np.zeros(int(1.4 * SR)); [x.__iadd__(np.pad(noise(.12, 500 + 300 * i, 5000, .025) * (1 - i / 14), (int(i * .09 * SR), len(x) - int(i * .09 * SR) - int(.12 * SR)))) for i in range(12)]; return x
def quack(): q = tt_(.16); f = 520 - 900 * q; return np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * env(len(q), .01, .07) * .4
def quacks(): x = np.zeros(int(1.3 * SR)); [x[int(o * SR):int(o * SR) + int(.16 * SR)].__iadd__(quack()[:int(.16 * SR)]) for o in (0, .22, .55, .8, 1.02)]; return lp(x, 3200)
def pop_(): q = tt_(.12); return np.sin(2 * np.pi * (380 * q + 2600 * q * q)) * env(len(q), .002, .05)
def flame(): return noise(.7, 300, 3000, .22, .06) * .8
def puff(): return whoosh(.45, 300, 2200)
def laugh(): x = np.zeros(int(1.3 * SR)); r = np.random.default_rng(5); [put_(x, r.uniform(0, .25) + k * r.uniform(.13, .17), hah(r.uniform(150, 330))) for v in range(6) for k in range(6)]; return lp(x, 2600) * .5
def hah(f): q = tt_(.11); return sum(np.sin(2 * np.pi * f * k * q) / k * (1.6 if 500 < f * k < 1100 else .6) for k in range(1, 10)) * np.sin(np.linspace(0, np.pi, len(q)))
def put_(x, at, y): i = int(at * SR); y = y[:max(0, len(x) - i)]; x[i:i + len(y)] += y
def yell(): q = tt_(.55); f = 210 + 60 * np.sin(np.pi * q / .55); return lp(sum(np.sin(2 * np.pi * np.cumsum(f * k) / SR) / k * (1.8 if 500 < 230 * k < 1300 else .5) for k in range(1, 12)), 2600) * np.sin(np.linspace(0, np.pi, len(q))) ** .6 * .3
def hush(): n = int(.5 * SR); return hp(lp(rng.standard_normal(n), 7000), 2500) * np.sin(np.linspace(0, np.pi, n)) ** 3 * .6
def sigh(): n = int(1.1 * SR); return hp(lp(rng.standard_normal(n), 2600), 500) * np.sin(np.linspace(0, np.pi, n)) ** 2 * .7
def panes(): x = np.zeros(int(2.2 * SR)); [put_(x, i * .07 + rng.uniform(0, .04), noise(.45, 3000 + 300 * (i % 5), 15000, .06) * (1 - i / 30)) for i in range(22)]; return x
def scratch(): x = np.zeros(int(1.0 * SR)); [put_(x, o, noise(.10, 2200, 7000, .05, .02)) for o in (0, .13, .30, .42, .60, .74)]; return x * .7
SND = dict(scratch=scratch, yell=yell, hush=hush, sigh=sigh, panes=panes, hit=lambda: thump(60, .6), low=lambda: thump(40, 1.0, .3), tick=lambda: noise(.12, 3000, 12000, .02), swish=lambda: whoosh(.25), shimmer=shimmer, boom=boom, crack=crack, rumble=rumble, rocks=rocks, quacks=quacks, pop=pop_, flame=flame, puff=puff,
           laugh=laugh, bell=bell, horn=lambda: horn(98, 2.0) + horn(147, 2.0) * .6, step=lambda: thump(42, .9, .22) + np.pad(noise(.3, 100, 1500, .08), (0, int(.9 * SR) - int(.3 * SR))) * .6, slide=lambda: whoosh(.9, 200, 1200), glass=lambda: noise(.5, 3500, 14000, .07) + np.pad(noise(.3, 5000, 14000, .04), (int(.12 * SR), int(.5 * SR) - int(.42 * SR))), heart=lambda: np.concatenate([thump(48, .22, .08), thump(44, .6, .12)]))
music, fx = np.zeros(N), np.zeros(N); H = lambda s: 110 * 2 ** (s / 12)
# four chords a cycle; "tone" is warm, dark or epic for each stretch: [from, to, tone]
CH = {'warm': [(0, 7, 12, 16), (-4, 3, 8, 12), (3, 7, 10, 15), (-2, 5, 10, 14)], 'dark': [(0, 7, 12, 15), (-4, 3, 8, 12), (1, 8, 13, 17), (-5, 2, 7, 11)], 'epic': [(0, 7, 12, 15), (-4, 3, 8, 12), (3, 10, 15, 19), (-2, 5, 10, 14)], 'soft': [(-4, 3, 8, 12), (3, 7, 10, 15)]}
CH['warm'] = [(3, 10, 15, 19), (-2, 5, 10, 14), (0, 7, 12, 15), (-4, 3, 8, 12)]
beat = 60 / 112
for a, b, tone in P['music']:
    x, k = a, 0
    while x < min(b, END) - .05:
        c = CH[tone][(k // 8) % len(CH[tone])]
        if k % 8 == 0: put(music, x, pad([H(s) for s in c], min(b - x, beat * 4)), {'warm': .22, 'soft': .4, 'dark': .32, 'epic': .75}[tone])
        if tone in ('warm', 'dark', 'epic'): put(music, x, pluck(H(c[(0, 2, 1, 3, 2, 3, 1, 2)[k % 8]] + 12)), {'warm': .5, 'dark': .34, 'epic': .42}[tone])
        if tone == 'soft' and k % 2 == 0: put(music, x, pluck(H(c[(k // 2) % 4] + 12), 1.4), .42)
        if tone == 'epic' and k % 4 in (0, 3): put(music, x, thump(50, .5, .16), .9)
        if tone == 'epic' and k % 8 == 4: put(music, x, noise(.25, 180, 2500, .08), .5)
        if tone == 'dark' and k % 8 == 0: put(music, x, thump(42, .8, .25), .7)
        k += 1; x += beat / 2
for a, b in P.get('riser', []): q = np.clip((t - a) / (b - a), 0, 1) ** 2 * (t < b) * (t >= a); music += hp(lp(rng.standard_normal(N), 4000), 900) * q * .3
for at in CUTS[1:]:
    if at < CARD: put(fx, at - .12, whoosh(), .10)
for at, kind, gn in P['fx']: put(fx, at, SND[kind](), gn)
if not JOIN: put(fx, CARD, thump(38, 1.4, .4), .9)
v = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', VO, '-af', f'atempo={SPEED}', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, 'f4').astype('f8')
voice = np.zeros(N); voice[:min(N, len(v))] = v[:N]; rms = lambda z: np.sqrt((z ** 2).mean()); voice *= .12 / (np.sqrt((voice[np.abs(voice) > 1e-4] ** 2).mean()) + 1e-9)
music *= .030 / rms(music); fx = np.tanh(fx * .6) * .75
talk = lp(np.abs(voice), 6); duck = 1 - .42 * np.clip(talk / (talk.max() * .25), 0, 1)
L_, R_ = music * duck, np.roll(music, 420) * duck; mix = np.stack([voice + fx + L_, voice + fx + R_], 1); mix *= (np.clip((END - t) / .25, 0, 1) if not JOIN else np.clip((END - t) / .03, 0, 1))[:, None]
mix.astype('f4').tofile(work + '/mix.f32'); print('voice', round(20 * np.log10(rms(voice)), 1), 'music', round(20 * np.log10(rms(music)), 1), 'fx peak', round(20 * np.log10(np.abs(fx).max()), 1), 'peak', round(float(np.abs(mix).max()), 2))
shutil.rmtree(work + '/fonts', ignore_errors=True); shutil.copytree(here + '/fonts', work + '/fonts')
# soft bloom, a light grade and vignette; captions last so they stay crisp
vf = ("scale=1080:1920:flags=lanczos,split[a][b];[b]colorlevels=rimin=0.72:gimin=0.72:bimin=0.72,gblur=sigma=22[g];[a][g]blend=all_mode=screen:all_opacity=0.38,format=yuv444p,"
      "eq=contrast=1.06:saturation=1.12:gamma=1.04,unsharp=5:5:0.35:5:5:0,vignette=PI/7,subtitles=cap.ass:fontsdir=fonts,fps=30,format=yuv420p")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', os.path.abspath(FR) + '/%04d.jpg', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', 'mix.f32', '-filter_complex', vf, '-af', 'alimiter=limit=0.6:attack=3:release=60:level=disabled,loudnorm=I=-13.5:TP=-1.2:LRA=11', '-ar', '48000',
                '-c:v', 'libx264', '-crf', '16', '-preset', os.environ.get('PRESET', 'slow'), '-c:a', 'aac', '-b:a', '192k', '-t', str(END), '-movflags', '+faststart', OUT], check=True, cwd=work)
