# python post.py <work folder> sheet <t> [<t> ...]     check frames with text, no sound
# python post.py <work folder> sound                    only the sound mix -> sound.wav
# python post.py <work folder> full [height]            text + sound -> final.mp4 (height defaults to 1920)
# Needs in the work folder: render.mp4 or fr/0000.png..., track.json (scene.py track), and snd/ (see SOUNDS).
# The last second plays the whole dive backwards, so the end runs straight into the first frame.
import glob, json, math, os, subprocess, sys, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont
WORK,MODE,*ARGS=sys.argv[1:]; W,H,FPS=1080,1920,30
TR=json.load(open(WORK+'/track.json')); ROWS=TR['rows']; NF=len(ROWS); TB,TS,TL,TO=TR['t_bulb'],TR['t_sub'],TR['t_land'],TR['t_open']
REW=27                                                   # rewind length in frames
PACE=[(381,429,2),(483,504,.5),(612,NF,.5)]              # rendered frames from, to, speed: hurry the empty stretch, linger on the bottom and on the last line
OUTJ=[]; j=0
while j<NF: OUTJ.append(j); j+=next((v for a,b,v in PACE if a<=j<b),1)
NB=len(OUTJ); NOUT=NB+REW; XO=np.r_[np.arange(NB)/FPS,NB/FPS,NOUT/FPS]; XS=np.r_[np.array(OUTJ)/FPS,NF/FPS,(NF+REW)/FPS]; out_t=lambda a:float(np.interp(a,XS,XO)) if a>0 else a; src_t=lambda a:np.interp(a,XO,XS)      # film time <-> rendered time
ss=lambda x:(lambda v:v*v*(3-2*v))(min(1,max(0,x))); lerp=lambda a,b,u:a+(b-a)*u
def src(i):                                              # which rendered frame is shown at output frame i
    if i<NB: return OUTJ[i]
    u=(i-NB+1)/REW; return max(0,round((NF-1)*(1-ss(u)**.9)))
F=lambda n,s: ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-%s.otf'%n,s)
HK1,HK2,DEP,PRE,NAM,STA,SUB_,SMA=F('ExtraBold',86),F('ExtraBold',64),F('ExtraBold',104),F('Bold',42),F('ExtraBold',46),F('ExtraBold',92),F('Bold',50),F('SemiBold',38); VER,REA=F('ExtraBold',58),F('Bold',47)
WHITE,GOLD,RED,GREEN,CYAN,INK=(255,255,255),(255,205,64),(255,84,66),(120,235,130),(150,228,255),(3,14,26)
def txt(d,xy,s,f,col,a=255,sw=6,anchor='mm'):
    if a>3: d.text(xy,s,font=f,fill=(*col,int(a)),anchor=anchor,stroke_width=sw,stroke_fill=(*INK,int(a*.92)))
def fade(t,a,b,i=.10,o=.14): return max(0,min(1,(t-a)/i,(b-t)/o))
def stamp(im,t,t0,t1,s,xy,col,rot=-6,f=STA):             # slams in: large to small with a tiny overshoot
    if not t0<=t<t1: return
    u=(t-t0)/.16; k=1+.9*(1-ss(u))-.06*math.exp(-((u-1.2)/.3)**2) if u<2 else 1; a=int(255*min(1,u*2.2,(t1-t)/.14))
    w=int(f.getlength(s))+90; L=Image.new('RGBA',(w,150),(0,0,0,0)); q=ImageDraw.Draw(L); q.text((w/2,75),s,font=f,fill=(*col,a),anchor='mm',stroke_width=8,stroke_fill=(*INK,int(a*.95)))
    L=L.resize((max(1,int(w*k)),max(1,int(150*k))),Image.BICUBIC).rotate(rot,expand=True,resample=Image.BICUBIC); im.paste(L,(int(xy[0]-L.width/2),int(xy[1]-L.height/2)),L)
def dash(d,pts,col,a,on=20,off=13,w=5):                  # dashed line through the points
    acc=0
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        n=math.hypot(x1-x0,y1-y0); s=0
        while s<n:
            ph=acc%(on+off); st=min(n-s,(on-ph) if ph<on else (on+off-ph))
            if ph<on: d.line((x0+(x1-x0)*s/n,y0+(y1-y0)*s/n,x0+(x1-x0)*(s+st)/n,y0+(y1-y0)*(s+st)/n),fill=(*col,a),width=w)
            s+=st; acc+=st
def t_at(m): return next(r['t'] for r in ROWS if r['depth']>=m)
MARKS=[(3800,'THE TITANIC','3,800 m'),(8849,'MOUNT EVEREST IS THIS TALL','8,849 m')]     # passed on the way down
def row(j):                                              # tracked positions, halfway between two frames where the film is slowed
    a,b=ROWS[int(j)],ROWS[min(NF-1,int(j)+1)]; u=j-int(j); return a if u==0 else {k:[lerp(p,q,u) for p,q in zip(a[k],b[k])] if isinstance(a[k],list) else lerp(a[k],b[k],u) for k in a}
def overlay(im,i):
    j=src(i); r=row(j); t=r['t']; rew=i>=NB; d=ImageDraw.Draw(im,'RGBA'); P=lambda n:(r[n][0]*W,r[n][1]*H); dep=r['depth']
    if not rew:
        a=255*fade(t,-1,3.45); txt(d,(W/2,232),'WHICH ONE SURVIVES',HK1,WHITE,a,7); txt(d,(W/2,318),'THE BOTTOM OF THE OCEAN?',HK2,GOLD,a,6)
    u=0 if rew else ss((t-3.35)/.35)                     # the depth counter starts low, then takes the hook's place
    if rew: u=1-ss((i-NB-REW+10)/9)
    y=lerp(lerp(1420,1512,0 if rew else ss((t-1.2)/.3)),222,u); h=255 if rew else 255*(1-ss((t-TO)/.3)); txt(d,(W/2,y),f'{dep:,.0f} m',DEP,WHITE,h,8); p=r['atm']; txt(d,(W/2,y+82),(f'{p:.1f}' if p<10 else f'{p:,.0f}')+'x SURFACE PRESSURE',PRE,CYAN,min(h,255*max(u,1-ss((t-1.2)/.2))) if not rew else 255,5)
    if rew: return im
    stamp(im,t,.62,1.45,'CRUSHED',(P('can')[0]+20,P('can')[1]-40),RED)
    for k,(n,s,dy) in enumerate([('can','EMPTY CAN',12),('bulb','BULB',118),('balloon','BALLOON',150),('cupbase','FOAM CUP',58),('ball','CERAMIC BALL',118)]):
        t0=1.62+.16*k; a=255*fade(t,t0,3.4)
        if a: x,y=P(n); txt(d,(x-(34 if n=='balloon' else 0),y+dy-26*(1-ss((t-t0)/.14))),s,NAM,WHITE,a,5)
    if 1.7<t<3.4: x,y=P('can'); a=int(255*fade(t,1.7,3.4)); [d.line((x-62,y-243+q,x+62,y-103-q),fill=(*INK,a),width=26) for q in(0,140)]; [d.line((x-60,y-241+q,x+60,y-105-q),fill=(*RED,a),width=15) for q in(0,136)]
    stamp(im,t,TB+.42,TB+1.25,'IMPLODED',(W/2,1230),RED)
    a=int(255*fade(t,5.85,7.35))                         # balloon: outline of its size in the first shot (4 m); the fraction is of its volume at the surface
    if a:
        x,y=P('balloon0'); q0=ROWS[0]['balloon_r']; rx=r['balloon_px']*W; ry=rx*1.22; dash(d,[(x+rx*math.sin(k/60*2*math.pi),y-ry*math.cos(k/60*2*math.pi)) for k in range(61)],GOLD,a); txt(d,(W/2,1205),'AIR SQUEEZED TO',SMA,WHITE,a,5); txt(d,(W/2,1288),f'1/{p:.0f}',STA,GOLD,a,8); txt(d,(W/2,1370),'OF ITS VOLUME',SMA,WHITE,a,5); txt(d,(x,y+ry-48),'START SIZE',SMA,GOLD,a,5)
    a=255*fade(t,TS-.75,TS+.85); txt(d,(84,1362),'DEEPEST DIVE BY A',SMA,WHITE,a,5,'lm'); txt(d,(84,1418),'COMBAT SUBMARINE',SUB_,WHITE,a,6,'lm'); txt(d,(84,1496),'1,027 m',HK2,GOLD,a,7,'lm')
    a=int(255*fade(t,10.0,12.4))                         # cup: outline of its full size
    if a: dash(d,[P('cupl'),P('cupL'),P('cupR'),P('cupr'),P('cupl')],GOLD,a); x,y=P('cupfull'); txt(d,(x,y-34),'FULL SIZE',SMA,GOLD,a,5)
    stamp(im,t,11.75,12.42,'HALF SIZE',(W/2,1500),GOLD)
    for m,n,v in MARKS:                                  # depth signs sweep up past the camera
        k=(t-t_at(m))/.75
        if -1<k<1: y=960-760*k; a=int(255*(1-abs(k)**3)*ss((y-395)/90)); d.line((0,y,96+NAM.getlength(n),y),fill=(*WHITE,int(a*.8)),width=5); txt(d,(60,y-34),n,NAM,WHITE,a,5,'lm'); txt(d,(60,y+36),v,NAM,GOLD,a,5,'lm')
    stamp(im,t,TL+.04,TL+.37,'THE BOTTOM',(W/2,1215),WHITE,0)
    for k,(n,s,dx,dy) in enumerate([('can','CRUSHED',0,14),('bulb','IMPLODED',0,60),('balloon','SQUEEZED',0,66),('cup','SHRUNK',0,-52)]): x,y=P(n); stamp(im,t,TL+.34+.05*k,TL+.95,s,(x+dx,y+dy),RED,-5,VER)      # every loser gets its verdict before the ball does
    stamp(im,t,TL+1.45,TO+.05,'SURVIVED',(W/2,1475),GREEN)
    a=255*fade(t,TO+.65,99); txt(d,(W/2,1330),"IT'S HOLLOW",STA,WHITE,a,8)
    a=255*fade(t,TO+1.0,99); txt(d,(W/2,1414),'WALL: 1.3 mm THIN',SUB_,GOLD,a,6)
    a=255*fade(t,TO+1.45,99); txt(d,(W/2,1492),'REAL ONES REACHED THE BOTTOM',REA,WHITE,a,6); txt(d,(W/2,1550),'ON A ROBOT SUB IN 2009',REA,WHITE,a,6)
    return im
def source():
    if os.path.exists(WORK+'/render.mp4'): subprocess.run(['ffmpeg','-y','-v','error','-i',WORK+'/render.mp4','-q:v','1',WORK+'/src_%04d.jpg'],check=True); fs=sorted(glob.glob(WORK+'/src_*.jpg'))
    else: fs=sorted(glob.glob(WORK+'/fr/*.png'))
    assert len(fs)>=NF,f'{len(fs)} rendered frames, {NF} needed'; return fs
def frame(fs,i):
    j=src(i); im=Image.open(fs[int(j)]).convert('RGB').resize((W,H),Image.LANCZOS)
    if j!=int(j): im=Image.blend(im,Image.open(fs[min(NF-1,int(j)+1)]).convert('RGB').resize((W,H),Image.LANCZOS),.5)
    if i>=NB:                                            # rewinding: smear neighbouring frames together
        k=max(1,abs(src(i)-src(max(0,i-1)))//3); im=Image.blend(im,Image.open(fs[min(NF-1,j+k)]).convert('RGB').resize((W,H)),.42)
    return overlay(im,i)
# ---------- sound ----------
SR=48000
SOUNDS=dict(can='0118',bulbA='2041',bulbB='2043',ice='2205',ice2='2207',creak='0616',creak2='0322',bub='1074',sonar='1920')     # bigsoundbank.com/UPLOAD/bwf-en/<id>.wav, CC0
def load(k): r=subprocess.run(['ffmpeg','-v','error','-i',f'{WORK}/snd/{SOUNDS[k]}.wav','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout; return np.frombuffer(r,'<f4').astype(float)
def band(x,lo,hi): X=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/SR); X*=1/(1+(lo/np.maximum(q,1))**4)/(1+(q/hi)**4); return np.fft.irfft(X,len(x))
def rate(x,k): return np.interp(np.arange(0,len(x)-1,k),np.arange(len(x)),x)       # k<1: slower and deeper
def sound():
    n=round(NOUT/FPS*SR); t=src_t(np.arange(n)/SR); END=(NF+REW)/FPS; rng=np.random.default_rng(4); L=np.zeros(n); S=np.zeros(n)      # dry mix, reverb send
    def put(x,at,g=1,send=.25,fi=.004,fo=.05):
        at=out_t(at); x=x.copy()*g; a,b=min(len(x)//2,int(fi*SR)),min(len(x)//2,int(fo*SR)); x[:a]*=np.linspace(0,1,a); x[len(x)-b:]*=np.linspace(1,0,b); k=int(at*SR); s=max(0,-k); k=max(0,k); m=min(len(x)-s,n-k)
        if m>0: L[k:k+m]+=x[s:s+m]; S[k:k+m]+=send*x[s:s+m]
    norm=lambda x:x/abs(x).max(); cut=lambda x,a,b:norm(x[int(a*SR):int(b*SR)]); fat=lambda x,k:np.tanh(norm(x)*k)     # fat: denser, so short cracks still carry on a phone
    dep=np.interp(np.arange(n)/SR,[i/FPS for i in range(NOUT)],[row(src(i))['depth'] for i in range(NOUT)]); lg=np.log10(dep)/4      # 0.15 shallow .. 1 at the bottom
    bed=norm(band(rng.normal(size=n),35,190)); hiss=norm(band(rng.normal(size=n),500,2600)); wind=np.interp(t,[0,1,12.6,15.9,16.02,NF/FPS,NF/FPS+.05,END],[.05,.03,.05,.20,.0,.0,.12,.02]); L+=bed*(.05+.10*lg)+hiss*wind
    f0=np.interp(t,[0,5,9,12.6,16,16.05,18,21,22],[55,49,44,41,62,33,33,41,55]); ph=2*np.pi*np.cumsum(f0)/SR; dr=np.sin(ph)+.45*np.sin(1.5*ph+.4)+.25*np.sin(2.01*ph); dr=dr+.30*np.sin(4*ph+.2)+.16*np.sin(6.02*ph)+.07*np.sin(8*ph); L+=.055*dr*np.interp(t,[0,.4,4.2,4.35,5.5,12,15.95,16.1,17.2,17.6,18.2,21,22],[.3,.7,1,.25,1,1.5,2.3,1.4,.35,.35,.9,1.0,.3])
    def boom(at,g,f=42,d=5):
        x=np.arange(int(SR*1.5))/SR; put(np.sin(2*np.pi*(f*x+f*1.1*(1-np.exp(-x*14))/14))*np.exp(-x*d)+.55*norm(band(rng.normal(size=len(x)),120,900))*np.exp(-x*13),at,g*.72,.3)
    def whoosh(at,g=.2,d=.5,lo=250,hi=1800): x=np.linspace(0,1,int(SR*d)); put(norm(band(rng.normal(size=len(x)),lo,hi))*np.sin(np.pi*x**.8)**2,at-d*.55,g,.2)
    can=norm(load('can')); w=lambda x,hi=5200:band(x,90,hi)                   # everything is heard through water
    put(fat(w(cut(can,.50,1.30),8000),5),.20,.95,.30); put(fat(w(cut(can,1.50,2.20),8000),4),.44,.70,.30); put(fat(w(cut(can,5.30,6.10),7000),3),.62,.38,.3); boom(.28,.65)
    bub=norm(load('bub')); put(w(cut(bub,19.0,21.4),6000),.42,.50,.2,.05,.9); put(w(cut(bub,10.6,13.2),6000),TB+.35,.42,.25,.1,1.2)
    for at in(1.25,3.55,5.65,7.5,9.75,12.55,16.95): whoosh(at,.15)
    for k in range(4): x=np.arange(int(SR*.05))/SR; put(np.sin(2*np.pi*(620+110*k)*x)*np.exp(-x*85),1.75+.16*k,.30,.3)
    ice=norm(load('ice')); put(w(cut(ice,.15,1.25),8000),TB-1.05,.34,.4); x=np.linspace(0,1,int(SR*.5)); put(norm(band(rng.normal(size=len(x)),300,3500))*x**3,TB-.42,.26,.2,.01,.004)
    A,B=norm(load('bulbA')),norm(load('bulbB')); put(fat(band(A,150,11000),6),TB+.02,1.05,.45); put(fat(band(rate(B,.55),120,7000),4),TB+.10,.75,.6,.004,.4); put(fat(band(rate(A,.30),200,5000),2),TB+.16,.30,.7,.01,.8); boom(TB+.10,.65,38,4)
    cr=norm(load('creak')); c2=norm(load('creak2')); put(band(rate(c2,.5),120,3500),6.0,.5,.4,.05,.3); put(band(rate(cut(cr,12.2,13.6),.32),60,1400),7.0,.13,.7,.1,.6); put(band(rate(cut(cr,9.5,10.7),.26),60,1300),10.2,.15,.7,.1,.6); put(band(rate(cut(cr,3.4,4.8),.30),60,1300),13.0,.17,.7,.1,.6)
    so=norm(load('sonar')); put(band(cut(so,0,2.6),200,5000),TS-.62,.20,.8,.004,.8)
    i2=norm(load('ice2')); put(w(rate(i2,.7),5000),11.75,.42,.5)
    at,q0,q1=out_t(12.7),out_t(12.7),out_t(TL)
    while at<q1-.22: u=(at-q0)/(q1-q0); boom(float(src_t(at)),.30+.30*u,46,13); at+=.55-.29*u             # heartbeat speeding up
    boom(TL,1.35,33,2.6); x=np.arange(int(SR*1.6))/SR; put(norm(band(rng.normal(size=len(x)),200,1500))*np.exp(-x*3.2),TL+.02,.62,.4); put(fat(band(rng.normal(size=int(SR*.35)),150,1100),2)*np.exp(-np.arange(int(SR*.35))/SR*14),TL,.75,.4)
    def bell(at,f,g,d): x=np.arange(int(SR*2.4))/SR; put(sum(k*np.sin(2*np.pi*f*q*x)*np.exp(-x*d*q**.6) for q,k in((1,1),(2.76,.45),(5.4,.2),(8.9,.08))),at,g,.7,.001,.4)
    [put(fat(w(cut(can,.50,.72),7000),3),TL+.36+.05*k,.42,.3) for k in range(4)]; bell(TL+1.45,1320,.12,3); bell(TO+.02,880,.07,2.2); whoosh(TO+.45,.10,.7,500,3000)
    for k,f in enumerate((220,277.2,329.6,440)): x=np.arange(int(SR*3.1))/SR; put(np.sin(2*np.pi*f*x+.3*np.sin(2*np.pi*f*2*x))*np.minimum(1,x/.5)*np.exp(-x*.45),TO+.30+.07*k,.040,.6,.2,.5)
    y=np.linspace(0,1,int(SR*REW/FPS)); s0=NF/FPS; put(norm(band(rng.normal(size=len(y)),400,5000))*(.3+.7*y)*(.6+.4*np.sign(np.sin(2*np.pi*(14*y+16*y*y)))),s0,.20,.2,.01,.03); put(np.sin(2*np.pi*np.cumsum(180+1500*y**2)/SR)*np.sin(np.pi*y),s0,.09,.3); put(w(cut(can,.50,1.10))[::-1],s0+REW/FPS-.55,.45,.2,.01,.01)
    ir=lambda s:np.r_[0,band(np.random.default_rng(s).normal(size=int(SR*1.7)),120,2600)]*np.exp(-np.arange(int(SR*1.7)+1)/SR*3.4); N_=2**int(math.ceil(math.log2(n+SR*2)))
    out=[]
    for s in(1,2): k=ir(s); k/=np.sqrt((k**2).sum()); out.append(L+.9*np.fft.irfft(np.fft.rfft(S,N_)*np.fft.rfft(k,N_),N_)[:n])
    o=np.tanh(np.stack(out,1)*1.5); o*=.80/abs(o).max(); f=wave.open(WORK+'/sound.wav','wb'); f.setparams((2,2,SR,0,'NONE','')); f.writeframes((o*32767).astype('<i2').tobytes()); f.close()
if MODE=='sheet':                                        # times are in the finished film
    fs=source(); ims=[frame(fs,round(float(a)*FPS)).resize((360,640),Image.LANCZOS) for a in ARGS]; c=min(7,len(ims)); S_=Image.new('RGB',(360*c,640*math.ceil(len(ims)/c)))
    for k,im in enumerate(ims): S_.paste(im,(360*(k%c),640*(k//c)))
    S_.save(WORK+'/sheet.png')
elif MODE=='sound': sound()
elif MODE=='full':
    fs=source(); sound(); h=int(ARGS[0]) if ARGS else H; w=h*9//16
    ms=lambda af:json.loads('{'+subprocess.run(['ffmpeg','-hide_banner','-i',WORK+'/sound.wav','-af',af+'loudnorm=I=-14:TP=-1.2:print_format=json','-f','null','-'],capture_output=True,text=True).stderr.rsplit('{',1)[1].split('}')[0]+'}')
    g=-14-float(ms('')['input_i'])                       # gain to -14 LUFS, then a limiter on the oversampled signal so phones never clip
    for _ in range(3): ln=f'volume={g:.2f}dB,aresample=192000,alimiter=limit=.74:attack=1.5:release=60:level=disabled,aresample=48000'; q=ms(ln+','); g+=-14-float(q['input_i'])
    print('loudness',q['input_i'],'peak',q['input_tp']); subprocess.run(['ffmpeg','-y','-v','error','-i',WORK+'/sound.wav','-af',ln,'-c:a','pcm_s24le',WORK+'/loud.wav'],check=True)
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(FPS),'-i','-','-i',WORK+'/loud.wav','-c:v','libx264','-preset','slow','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','384k','-shortest','-movflags','+faststart',WORK+'/final.mp4'],stdin=subprocess.PIPE)
    for i in range(NOUT):
        im=frame(fs,i); p.stdin.write((im if h==H else im.resize((w,h),Image.LANCZOS)).tobytes())
    p.stdin.close(); assert p.wait()==0; print(NOUT,'frames',NOUT/FPS,'s')
