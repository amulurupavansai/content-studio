# python join.py WORK_DIR OUT.mp4     all five parts as one video without end cards, sped up just enough (at most 1.055) to stay under 3 minutes.
# WORK_DIR holds the frame folders p1 to p5; run after all five are rendered.
import sys, os, json, subprocess
W, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); here = os.path.dirname(os.path.abspath(__file__))
total = sum(json.load(open(f'{here}/mix{n}.json', encoding='utf-8'))['card_at'] for n in range(1, 6)); K = max(1, total / 178.5); print('total', round(total, 1), 's, speed', round(K, 3))
if K > 1.055: sys.exit('too long even at 1.055: shorten the pauses or the script')
P = []
for n in range(1, 6):
    p = f'{W}/join{n}.mp4'; P.append(p)
    if not os.path.exists(p): subprocess.run([sys.executable, f'{here}/post.py', str(n), f'{W}/p{n}', p, 'join'], check=True)
A = [x for p in P for x in ('-i', p)]
F = ''.join(f'[{i}:v]setpts=(PTS-STARTPTS)/{K}[v{i}];[{i}:a]atempo={K},asetpts=PTS-STARTPTS[a{i}];' for i in range(5)) + ''.join(f'[v{i}][a{i}]' for i in range(5)) + 'concat=n=5:v=1:a=1[v][a];[v]fps=30[o]'
subprocess.run(['ffmpeg', '-v', 'error', '-y', *A, '-filter_complex', F, '-map', '[o]', '-map', '[a]', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', OUT], check=True)
