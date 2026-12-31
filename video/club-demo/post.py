# Cuts the club demo: licensed club clips on the beat, the neon sign on the drop, details, sign again. 18 s, 1080x1920, 30 fps.
# python post.py <work folder> sheet <t> [<t> ...]   check frames
# python post.py <work folder> full [crf]            final.mp4 (join [crf]: only the sound and the last encode again)
# Work folder: hi/<id>.mp4 (Mixkit clips, see CLIPS), mu/129.mp3, sg/0000.png... (sign.py), anton.ttf, inter.ttf
# A venue's own version: its name on the sign (sign.py), and <work folder>/venue.json with {"words": {any of WORDS}, "clips": [the 14 beats between the two signs]}.
import glob, json, math, os, subprocess, sys, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
WORK,MODE,*ARGS=sys.argv[1:]; W,H,FPS=1080,1920,30; BEAT=15          # 120 beats a minute = 15 frames
DROP=8*BEAT; MUSIC_DROP=16.14                                         # the track's drop, in seconds of the track
WORDS=dict(hook=['STILL DRIVING','TO KP FOR','A PARTY?'],big=[('THIS FRIDAY',5),('LIVE DJ',4),('HOT FOOD',2),('DOORS 9 PM',3)],      # words, beats
           end=['FRIDAY · 9 PM','BOOK YOUR TABLE'],owner=['YOUR NAME. YOUR CLIPS.','REPLY TO GET YOURS'],tag='SAMPLE REEL · STOCK CLIPS')
# clip, start (s), beats, horizontal centre of the crop 0..1, zoom from, zoom to, and a tone from TONES if wanted; the sign takes its first frame
CLIPS=[('33899',1.75,2,.45,1.00,1.10),('830',.4,2,.50,1.12,1.02),('350',1.0,2,.48,1.02,1.12),('341',.25,1,.36,1.12,1.04),('351',3.0,1,.80,1.02,1.08),
       ('SIGN',0,5),
       ('351',.2,2,.18,1.00,1.08),('33899',5.3,1,.42,1.04,1.12),('351',4.0,2,.84,1.08,1.00),('833',5.0,2,.30,1.02,1.12),('14105',.3,2,.42,1.10,1.02),('49231',5.4,2,.52,1.00,1.08),('350',7.9,1,.45,1.10,1.02),('341',.50,2,.74,1.02,1.12),
       ('SIGN',75,9)]
if os.path.exists(WORK+'/venue.json'):
    V=json.load(open(WORK+'/venue.json')); WORDS.update(V.get('words',{})); CLIPS[6:-1]=V.get('clips',CLIPS[6:-1])
assert sum(c[2] for c in CLIPS[6:-1])==sum(l for _,l in WORDS['big'])==14,'the middle must be 14 beats'
TURN=(sum(c[2] for c in CLIPS)-5)*BEAT                                # the last five beats speak to the club's owner
CUTS=[]; f=0
for c in CLIPS: CUTS.append((f,f+c[2]*BEAT,c)); f+=c[2]*BEAT
NF=f
ss=lambda x:(lambda v:v*v*(3-2*v))(min(1,max(0,x)))
A=lambda s:ImageFont.truetype(WORK+'/anton.ttf',s); I=lambda s:ImageFont.truetype(WORK+'/inter.ttf',s)
WHITE,PINK,CYAN,INK=(255,255,255),(232,26,112),(120,225,255),(6,4,12)
def grab(clip,t0,n,cx,z):                                            # n source frames from t0, cropped to 9:16 at the wanted size
    p=f'{WORK}/hi/{clip}.mp4'; w,h=map(int,subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0:s=x',p],capture_output=True,text=True).stdout.strip().split('x')[:2])
    k=max(H*z/h,W*z/w); sw,sh=int(math.ceil(w*k/2)*2),int(math.ceil(h*k/2)*2); cw,ch=int(W*z/2)*2,int(H*z/2)*2; x=int(min(max(0,sw*cx-cw/2),sw-cw)); y=(sh-ch)//2
    r=subprocess.run(['ffmpeg','-v','error','-ss',f'{t0:.3f}','-i',p,'-vf',f'fps={FPS},scale={sw}:{sh}:flags=lanczos,crop={cw}:{ch}:{x}:{y}','-frames:v',str(n),'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True)
    a=np.frombuffer(r.stdout,'u1').reshape(-1,ch,cw,3); assert len(a)>=n,(clip,t0,len(a),n,r.stderr[-200:]); return a
CACHE={}
def calm(a):                                                         # club lights strobe: even out the brightness so no shot flashes hard or drops to black
    m=a[:,::16,::16].mean((1,2,3))+4; q=np.pad(m,5,'edge'); s=np.array([q[i:i+11].mean() for i in range(len(m))]); g=np.clip((s/m)**.7,.55,1.9); g*=np.clip(62/(m*g),1,1.45)
    return [np.clip(255*(1-(1-x/255.)**k) if k>1 else x*k,0,255).astype('u1') for x,k in zip(a,g)]
def shot(i):
    a,b,c=next(q for q in CUTS if q[0]<=i<q[1]); clip,t0=c[:2]; j=i-a; n=b-a
    if clip=='SIGN':
        im=Image.open(f'{WORK}/sg/{int(t0)+j:04d}.png').convert('RGB'); return bloom(im,.55)
    cx,z0,z1=c[3:6]; zm=max(z0,z1)
    if (a,) not in CACHE: CACHE.clear(); CACHE[(a,)]=calm(grab(clip,t0,n,cx,zm))
    q=Image.fromarray(CACHE[(a,)][j]); z=z0+(z1-z0)*j/(n-1); w,h=q.width/z,q.height/z; x,y=(q.width-w)/2,(q.height-h)/2      # the window shrinks as the zoom grows
    q=q.resize((W,H),Image.BICUBIC,box=(x,y,x+w,y+h)); return grade(tone(q,c[6]) if len(c)>6 else q)
TONES=dict(gold=((.05,.01,.09),(.78,.30,.08),(1,.90,.62)),pink=((.05,.01,.12),(.80,.10,.45),(1,.80,.88)))
def tone(im,k):                                                      # recolours a dull clip: dark, middle and bright tones
    v=np.asarray(im.convert('L'),'f4')/255; v=np.clip((v-.22)/.70,0,1)**1.5; T=np.array(TONES[k]); return Image.fromarray((np.stack([np.interp(v,(0,.5,1),T[:,i]) for i in range(3)],2)*255).astype('u1'))
def grade(im):                                                       # one look for all clips: deeper blacks, a little more colour
    a=np.asarray(im,'f4')/255; g=a.mean(2,keepdims=True); a=g+(a-g)*1.12; a=np.clip(a,0,1); a=a*a*(3-2*a)*.45+a*.55; return Image.fromarray((np.clip(a,0,1)*255).astype('u1'))
def bloom(im,k):
    s=im.resize((W//4,H//4),Image.BILINEAR); a=np.asarray(s,'f4'); m=np.clip((a.max(2,keepdims=True)-120)/135,0,1); s=Image.fromarray((a*m).astype('u1')); g=np.asarray(s.filter(ImageFilter.GaussianBlur(7)).resize((W,H),Image.BICUBIC),'f4')*.6+np.asarray(s.filter(ImageFilter.GaussianBlur(28)).resize((W,H),Image.BICUBIC),'f4')*.9; b=np.asarray(im,'f4')
    return Image.fromarray((255-(255-b)*(1-np.clip(g*k,0,255)/255)).astype('u1'))
def shade(im,y,k,sg=330):                                           # darkens softly around the words, too wide to show an edge
    m=1-k*np.exp(-((np.arange(H)-y)/sg)**2); return Image.fromarray((np.asarray(im,'f4')*m[:,None,None]).astype('u1'))
def tag(im):
    f=I(36); s=WORDS['tag']; w=f.getlength(s); L=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(L); d.rounded_rectangle((W/2-w/2-30,217,W/2+w/2+30,283),33,fill=(0,0,0,150)); d.text((W/2,250),s,font=f,fill=(255,255,255,235),anchor='mm'); im.paste(L,(0,0),L)
def word(im,s,y,size,col,a=1,k=1,track=2,font=A):
    f=font(size); w=sum(f.getlength(c)+track for c in s)-track
    if w>W-120: return word(im,s,y,int(size*(W-120)/w),col,a,k,track,font)
    L=Image.new('RGBA',(int(w)+80,int(size*1.7)),(0,0,0,0)); d=ImageDraw.Draw(L); S=Image.new('L',L.size,0); e=ImageDraw.Draw(S); x=40
    for c in s: d.text((x,L.height/2),c,font=f,fill=(*col,255),anchor='lm'); e.text((x,L.height/2+4),c,font=f,fill=255,anchor='lm'); x+=f.getlength(c)+track
    S=S.filter(ImageFilter.GaussianBlur(12)).point(lambda v:min(255,int(v*1.5))); B=Image.new('RGBA',L.size,(*INK,0)); B.putalpha(S); B.alpha_composite(L)
    if k!=1: B=B.resize((max(1,int(B.width*k)),max(1,int(B.height*k))),Image.BICUBIC)
    if a<1: B.putalpha(B.getchannel('A').point(lambda v:int(v*a)))
    im.paste(B,(int(W/2-B.width/2),int(y-B.height/2)),B)
def box(im,y,size,s,a=1):                                            # pink label behind a line
    f=A(size); w=sum(f.getlength(c)+2 for c in s); h=size*1.16; L=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(L).rounded_rectangle((W/2-w/2-34,y-h/2,W/2+w/2+34,y+h/2),16,fill=(*PINK,int(240*a))); im.paste(L,(0,0),L)
def pop(j): return 1+.16*(1-ss(j/4)) if j<4 else 1                   # words land on the beat, slightly large
def frame(i):
    im=shot(i); a,b,c=next(q for q in CUTS if q[0]<=i<q[1])
    if DROP-4<=i<DROP: im=Image.fromarray((np.asarray(im,'f4')*0).astype('u1'))         # a breath of black, then the drop
    if i<DROP-4:
        im=shade(im,900,.48,420)
        box(im,735+2*176,168,WORDS['hook'][2]); [word(im,s,735+n*(170 if n<2 else 176),168,WHITE,1,1.05-.05*ss(i/8)) for n,s in enumerate(WORDS['hook'])]
    if c[0]!='SIGN' and i>DROP:
        t=(i-CUTS[6][0])/BEAT; n=0
        for s,l in WORDS['big']:
            if n<=t<n+l: im=shade(im,960,.35); word(im,s,960,190,WHITE,1,pop((t-n)*BEAT))
            n+=l
    if i>=CUTS[-1][0]:
        own=i>=TURN; j=i-(TURN if own else CUTS[-1][0]); E=WORDS['owner' if own else 'end']
        if own and j<5 and j!=2: im=Image.fromarray((np.asarray(im,'f4')*(.45,.75,1,.3,.85)[j]).astype('u1'))                         # the sign stutters as the message changes
        if own: box(im,1470,104,E[1],ss((j-7)/3))
        for n,(y,z,at) in enumerate(((1330,124,3),(1452,92,15)) if not own else ((1330,98,0),(1470,104,7))):
            if j>=at: word(im,E[n],y,z,WHITE if own or n==0 else CYAN,ss((j-at+1)/3),pop(j-at))
    tag(im)
    if i in(DROP,DROP+1): im=Image.fromarray((np.asarray(im,'f4')*(1-.45*(DROP+2-i)/2)+255*.45*(DROP+2-i)/2).astype('u1'))
    return im
def sound():
    sr=48000; n=int(NF/FPS*sr); t0=MUSIC_DROP-DROP/FPS
    m=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',f'{t0:.4f}','-t',f'{NF/FPS+.5:.3f}','-i',WORK+'/mu/129.mp3','-ac','2','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2)[:n].copy(); rng=np.random.default_rng(3); t=np.arange(n)/sr; D=DROP/FPS
    out=m*.9
    u=np.clip((t-(D-1.6))/1.45,0,1)*(t<D-.13); nz=rng.standard_normal(n); hp=np.diff(nz,prepend=0); out+=(hp*u**3*.10)[:,None]     # riser into the drop
    out*=np.where((t>D-.13)&(t<D-.004),.04,1)[:,None]                # the music catches its breath
    x=t-D; hit=np.where(x>=0,np.sin(2*np.pi*(48*x+9*(1-np.exp(-x*18))))*np.exp(-x*4.2),0)*.55; out+=hit[:,None]                  # weight under the sign lighting up
    z=np.zeros(n)
    for f0,g in((0,1),(4,.7),(7,.8),(15,.5)): y=x-f0/FPS; z+=np.where((y>=0)&(y<.10),np.sign(np.sin(2*np.pi*100*y))*rng.standard_normal(n)*np.exp(-np.maximum(y,0)*38),0)*g*.20
    for f0,g in((0,.8),(3,.6)): y=t-(TURN+f0)/FPS; z+=np.where((y>=0)&(y<.10),np.sign(np.sin(2*np.pi*100*y))*rng.standard_normal(n)*np.exp(-np.maximum(y,0)*38),0)*g*.20
    hum=np.where((x>=0)&(x<2.5),.012,0)*np.sin(2*np.pi*100*t); out+=(z+hum)[:,None]
    fo=np.clip((NF/FPS-t)/.9,0,1); out*=fo[:,None]**.7; pk=np.abs(out).max(); out=out/pk*.95
    w=wave.open(WORK+'/mix.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out*32767).astype('<i2').tobytes()); w.close()
    g=0                                                              # one fixed gain into a limiter, so the build-up stays quieter than the drop
    for _ in range(4):
        subprocess.run(['ffmpeg','-y','-v','error','-i',WORK+'/mix.wav','-af',f'volume={g:.2f}dB,aresample=192000,alimiter=limit=.72:attack=2:release=60:level=0,aresample=48000',WORK+'/loud.wav'],check=True)
        e=subprocess.run(['ffmpeg','-hide_banner','-i',WORK+'/loud.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr; l=float(e.split('Summary')[1].split('I:')[1].split('LUFS')[0]); g+=-14-l
        if abs(-14-l)<.2: break
    print('loudness',l)
if MODE=='sheet':
    for t in map(float,ARGS): frame(min(NF-1,round(t*FPS))).save(f'{WORK}/st_{t:05.2f}.png')
elif MODE=='part':                                                   # frames a..b-1 as one piece, so pieces can run side by side
    a,b=int(ARGS[0]),int(ARGS[1]); p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','14','-pix_fmt','yuv420p','-threads','2',f'{WORK}/part_{a:04d}.mp4'],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); assert p.wait()==0; print('part',a,b)
elif MODE in('full','join'):                                          # join: new sound or size, same pictures
    CRF=ARGS[0] if ARGS else '20'; E=[0,DROP,CUTS[6][0],CUTS[10][0],CUTS[-1][0],NF]
    if MODE=='full': [os.remove(o) for o in glob.glob(WORK+'/part_*.mp4')]
    ps=[subprocess.Popen([sys.executable,__file__,WORK,'part',str(a),str(b)]) for a,b in zip(E,E[1:]) if MODE=='full']; sound(); assert all(p.wait()==0 for p in ps)
    open(WORK+'/parts.txt','w').write(''.join(f"file 'part_{a:04d}.mp4'\n" for a in E[:-1])); subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',WORK+'/parts.txt','-i',WORK+'/loud.wav','-c:v','libx264','-preset','medium','-crf',CRF,'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','320k','-shortest','-movflags','+faststart',WORK+'/final.mp4'],check=True); print('done',NF,'frames',NF/FPS,'s')
elif MODE=='sound': sound()
