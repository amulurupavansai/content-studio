# python finish.py STORY FRAMES_DIR OUT.mp4     captions, bloom, grade and the finished sound mix (STORY/mix.m4a) on the rendered frames.
import sys, os, subprocess, shutil
here = os.path.dirname(os.path.abspath(__file__)); ST, FR, OUT = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3]); sys.path.insert(0, os.path.join(here, ST))
from timeline import WORDS, END
n = int(END * 24) + 1; miss = [i for i in range(n) if not os.path.exists(f'{FR}/{i:04d}.jpg')]
if miss: sys.exit(f'{len(miss)} of {n} frames are missing, first {miss[0]}')
work = FR + '_post'; os.makedirs(work, exist_ok=True); shutil.rmtree(work + '/fonts', ignore_errors=True); shutil.copytree(here + '/fonts', work + '/fonts')
def ts(t): return '%d:%02d:%05.2f' % (t // 3600, t % 3600 // 60, t % 60)
G, g = [], []
for w in WORDS:
    if g and (len(g) == 3 or w[1] - g[-1][2] > .25 or len(' '.join(x[0] for x in g + [w])) > 16): G.append(g); g = []
    g.append(w)
    if w[0][-1] in '.,?!': G.append(g); g = []
if g: G.append(g)
clean = lambda s: s.upper().rstrip(',.'); ev = []
for k, g in enumerate(G):
    stop = min(g[-1][2] + .35, G[k + 1][0][1]) if k + 1 < len(G) else g[-1][2] + .2
    for i, w in enumerate(g):
        b = g[i + 1][1] if i + 1 < len(g) else stop
        ev.append(f'Dialogue: 1,{ts(w[1])},{ts(b)},Cap,,0,0,0,,{{\\pos(540,1400)}}' + ' \\h'.join(('{\\c&H2BE0FF&\\fscx108\\fscy108}%s{\\c&HFFFFFF&\\fscx100\\fscy100}' if j == i else '%s') % clean(x[0]) for j, x in enumerate(g)))
open(work + '/cap.ass', 'w', encoding='utf-8').write('''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Display Black,104,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,9,3,5,40,40,40,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
''' + '\n'.join(ev) + '\n')
vf = ("scale=1080:1920:flags=lanczos,split[a][b];[b]colorlevels=rimin=0.72:gimin=0.72:bimin=0.72,gblur=sigma=22[g];[a][g]blend=all_mode=screen:all_opacity=0.38,format=yuv444p,"
      "eq=contrast=1.06:saturation=1.14:gamma=1.04,unsharp=5:5:0.35:5:5:0,vignette=PI/7,subtitles=cap.ass:fontsdir=fonts,fps=30,format=yuv420p")
ff = os.environ.get('FFMPEG', 'ffmpeg')
subprocess.run([ff, '-v', 'error', '-y', '-framerate', '24', '-i', FR + '/%04d.jpg', '-i', os.path.join(here, ST, 'mix.m4a'), '-filter_complex', '[0:v]' + vf + '[v]', '-map', '[v]', '-map', '1:a', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-c:a', 'copy', '-t', str(END), '-movflags', '+faststart', OUT], check=True, cwd=work)
print('done', OUT)
