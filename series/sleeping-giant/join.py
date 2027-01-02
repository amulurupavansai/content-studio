# python join.py WORK_DIR OUT.mp4     all five parts as one video without end cards. Parts 2, 3 and 5 run a touch faster so it stays under 3 minutes;
# Parts 1 and 4 keep their speed, because their time-lapse shots would flash more than three times a second.
# WORK_DIR holds the frame folders p1 to p5; run after all five are rendered.
import sys, os, subprocess
W, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); here = os.path.dirname(os.path.abspath(__file__)); K = [1, 1.04, 1.04, 1, 1.04]
P = []
for n in range(1, 6):
    p = f'{W}/join{n}.mp4'; P.append(p)
    if not os.path.exists(p): subprocess.run([sys.executable, f'{here}/post.py', str(n), f'{W}/p{n}', p, 'join'], check=True)
A = [x for p in P for x in ('-i', p)]
F = ''.join(f'[{i}:v]setpts=(PTS-STARTPTS)/{K[i]}[v{i}];[{i}:a]atempo={K[i]},asetpts=PTS-STARTPTS[a{i}];' for i in range(5)) + ''.join(f'[v{i}][a{i}]' for i in range(5)) + 'concat=n=5:v=1:a=1[v][a];[v]fps=30[o]'
subprocess.run(['ffmpeg', '-v', 'error', '-y', *A, '-filter_complex', F, '-map', '[o]', '-map', '[a]', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', OUT], check=True)
