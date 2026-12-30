# python post.py FRAMES_DIR VOICE.mp3 OUT.mp4      adds word-by-word captions, a synthesised music bed and sound effects
import sys, json, os, subprocess, numpy as np
from scipy.signal import butter, sosfilt
FR, VO, OUT = sys.argv[1:4]; OUT = os.path.abspath(OUT); here = os.path.dirname(os.path.abspath(__file__)); W = json.load(open(here + '/words.json'))
SR, END, FPS = 44100, 37.0, 24
work = os.path.dirname(os.path.abspath(OUT))

# ---------- captions ----------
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
ev.append(f'Dialogue: 0,{ts(0)},{ts(END)},Tag,,0,0,0,,{{\\pos(540,150)}}RANK ZERO  ·  PART 1')
ev.append(f'Dialogue: 1,{ts(35.0)},{ts(END)},Cap,,0,0,0,,{{\\pos(540,1400)\\fad(150,0)}}WHAT IS HIS\\N{{\\c&H2BE0FF&}}REAL NUMBER?')
ev.append(f'Dialogue: 1,{ts(35.5)},{ts(END)},Tag,,0,0,0,,{{\\pos(540,1600)\\fad(150,0)\\fs58\\c&HFFFFFF&}}FOLLOW FOR PART 2')
ass = work + '/cap.ass'
open(ass, 'w', encoding='utf-8').write('''[Script Info]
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
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def hp(x, f): return sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
def put(mix, at, x, g=1.0):
    i = int(at * SR); x = x[:max(0, N - i)]; mix[i:i + len(x)] += x * g
def env(n, a=.005, d=.3): tt = np.arange(n) / SR; return np.minimum(1, tt / a) * np.exp(-tt / d)
def pluck(f, dur=.9):                                   # soft plucked string
    n = int(dur * SR); tt = np.arange(n) / SR
    return lp(sum(np.sin(2 * np.pi * f * k * tt) / k ** 1.6 for k in (1, 2, 3, 4)) * env(n, .004, .28), 2400)
def thump(f=55, dur=.7): n = int(dur * SR); tt = np.arange(n) / SR; return np.sin(2 * np.pi * (f + 40 * np.exp(-tt * 25)) * tt) * env(n, .003, .18)
def noise(dur, lo, hi, d): n = int(dur * SR); return hp(lp(rng.standard_normal(n), hi), lo) * env(n, .002, d)
def whoosh(dur=.35): n = int(dur * SR); e = np.sin(np.linspace(0, np.pi, n)) ** 2; return hp(lp(rng.standard_normal(n), 3000), 500) * e
def clang(): n = int(1.2 * SR); tt = np.arange(n) / SR; return sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt * dd) for f, dd in ((311, 4), (523, 6), (797, 8), (1318, 11), (2113, 15))) / 5 + noise(1.2, 800, 6000, .03)[:n] * .5
def shimmer(dur=2.6):
    n = int(dur * SR); tt = np.arange(n) / SR; e = np.minimum(1, tt / .5) * np.exp(-np.maximum(0, tt - .9) / .7)
    return sum(np.sin(2 * np.pi * f * tt * (1 + .002 * np.sin(2 * np.pi * 5 * tt))) for f in (440, 660, 880, 1320, 1760)) / 5 * e

music = np.zeros(N); fx = np.zeros(N)
A = {'A2': 110, 'C3': 130.81, 'E3': 164.81, 'G3': 196, 'A3': 220, 'C4': 261.63, 'D3': 146.83, 'F3': 174.61, 'E4': 329.63, 'B3': 246.94}
beat = 60 / 104
day = ['A3', 'E3', 'C4', 'E3', 'A3', 'E3', 'B3', 'E3']; night = ['A2', 'E3', 'A3', 'C4', 'F3', 'C4', 'E3', 'A3']
k = 0; x = 0.0
while x < END - .5:
    pat = day if x < 15.95 else night
    quiet = 23.15 <= x < 25.3 or x >= 34.8
    if not quiet: put(music, x, pluck(A[pat[k % 8]]), .55 if x < 15.95 else .7)
    if k % 4 == 0 and x >= 15.95 and not quiet: put(music, x, thump(48, .6), .5)
    k += 1; x += beat / 2
drone = lp(np.sign(np.sin(2 * np.pi * 55 * t)) * .5 + np.sin(2 * np.pi * 82.4 * t) * .5, 260)
music += drone * (.10 + .22 * np.clip((t - 15.9) / 2, 0, 1)) * (1 - .6 * np.clip((t - 34.8) / .4, 0, 1))
riser = hp(lp(rng.standard_normal(N), 4000), 900) * np.clip((t - 23.3) / 1.7, 0, 1) ** 2 * (t < 25.05); music += riser * .25
for at in (3.30, 5.50, 7.35, 8.33, 9.55, 12.05, 15.95, 19.85, 22.05, 23.15, 28.45, 30.7, 32.3): put(fx, at - .12, whoosh(), .18)
put(fx, 3.44, thump(60, .6), .6)                          # "Mine... is zero"
put(fx, 10.72, clang(), .55); put(fx, 10.72, thump(50, .5), .6)
put(fx, 12.5, whoosh(.25), .3)
put(fx, 17.68, noise(.25, 1200, 9000, .04), .9); put(fx, 17.68, thump(70, .5), .7)
put(fx, 21.3, thump(45, .9), 1.0); put(fx, 21.3, noise(.2, 300, 3000, .05), .5)
put(fx, 25.05, noise(.1, 3000, 12000, .02), .4); put(fx, 25.4, shimmer(), .5); put(fx, 25.4, thump(40, 1.0), .7)
put(fx, 28.2, noise(.12, 3000, 12000, .02), .3)
put(fx, 34.8, thump(38, 1.4), 1.0); put(fx, 36.0, shimmer(1.0), .35)
v = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', VO, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, 'f4').astype('f8')
voice = np.zeros(N); voice[:min(N, len(v))] = v[:N]; voice *= .5 / (np.sqrt((voice[voice != 0] ** 2).mean()) * 3.2 + 1e-9) * 3.2 * .25 / .5
rms = lambda z: np.sqrt((z ** 2).mean())
music *= rms(voice) * .16 / rms(music); fx *= rms(voice) * 3.2 / np.abs(fx).max() * .55
talk = lp(np.abs(voice), 6) ; duck = 1 - .45 * np.clip(talk / (talk.max() * .25), 0, 1)
mix = voice + music * duck + fx; mix *= np.clip((END - t) / .25, 0, 1)
mix = np.stack([mix, mix], 1); mix[:, 0] += np.roll(music * duck, 300) * .3; mix[:, 1] += np.roll(music * duck, -300) * .3
wav = work + '/mix.f32'; mix.astype('f4').tofile(wav)
print('voice rms dB', 20 * np.log10(rms(voice)), 'music', 20 * np.log10(rms(music)), 'fx peak', 20 * np.log10(np.abs(fx).max()))
import shutil
if os.path.isdir(work + '/fonts'): shutil.rmtree(work + '/fonts')
shutil.copytree(here + '/fonts', work + '/fonts')
# bloom on the bright parts, a colour grade and a vignette; captions go on last so they stay crisp
vf = ("scale=1080:1920:flags=lanczos,split[a][b];[b]colorlevels=rimin=0.70:gimin=0.70:bimin=0.70,gblur=sigma=24[g];"
      "[a][g]blend=all_mode=screen:all_opacity=0.5,eq=contrast=1.07:saturation=1.2,"
      "curves=r='0/0 0.5/0.53 1/1':g='0/0 0.5/0.5 1/1':b='0/0.035 0.5/0.49 1/0.96',vignette=PI/5.5,"
      "subtitles=cap.ass:fontsdir=fonts,fps=30,format=yuv420p")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', os.path.abspath(FR) + '/%04d.jpg', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', 'mix.f32',
                '-filter_complex', vf, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:v', 'libx264', '-crf', '16', '-preset', os.environ.get('PRESET', 'slow'),
                '-c:a', 'aac', '-b:a', '192k', '-t', str(END), '-movflags', '+faststart', os.path.abspath(OUT)], check=True, cwd=work)
