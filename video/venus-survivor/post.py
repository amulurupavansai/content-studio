# python post.py <work folder> sheet <t> [<t> ...]     check frames with text, no sound (t in seconds of the finished film)
# python post.py <work folder> sound                    only the sound mix -> loud.wav
# python post.py <work folder> full [crf]               text + sound -> final.mp4
# Needs in the work folder: fr/0000.png... or render.mp4, track.json (scene.py track), snd/ (see SOUNDS).
# The last second plays the whole fall backwards, so the end runs straight into the first frame.
import glob, json, math, os, subprocess, sys, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont
WORK,MODE,*ARGS=sys.argv[1:]; W,H,FPS=1080,1920,30
TR=json.load(open(WORK+'/track.json')); ROWS=TR['rows']; NF=len(ROWS); T0,TL,TS=TR['t0'],TR['t_land'],TR['t_ship']; REW=27
NOUT=NF+REW; ss=lambda x:(lambda v:v*v*(3-2*v))(min(1,max(0,x))); lerp=lambda a,b,u:a+(b-a)*u
def src(i):                                              # which rendered frame is shown at output frame i
    if i<NF: return i
    return max(0,round(back(i)))
back=lambda i:(NF-1)*(1-ss((i-NF+1)/REW)**.9)              # the rewind, as a position between rendered frames
F=lambda n,s: ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-%s.otf'%n,s)
HK1,HK2,TEM,PRE,NAM,STA,SUB_,SMA,BIG=F('ExtraBold',86),F('ExtraBold',84),F('ExtraBold',112),F('Bold',42),F('ExtraBold',44),F('ExtraBold',96),F('Bold',50),F('SemiBold',40),F('ExtraBold',150)
WHITE,GOLD,RED,GREEN,INK=(255,255,255),(255,214,70),(255,72,52),(120,240,130),(30,10,2)
def txt(d,xy,s,f,col,a=255,sw=6,anchor='mm'):
    if a>3: d.text(xy,s,font=f,fill=(*col,int(a)),anchor=anchor,stroke_width=sw,stroke_fill=(*INK,int(a*.92)))
def fade(t,a,b,i=.10,o=.14): return max(0,min(1,(t-a)/i,(b-t)/o))
def stamp(im,t,t0,t1,s,xy,col,rot=-6,f=STA):             # slams in: large to small with a tiny overshoot
    if not t0<=t<t1: return
    u=(t-t0)/.16; k=1+(.9 if len(s)<9 else .25)*(1-ss(u))-.06*math.exp(-((u-1.2)/.3)**2) if u<2 else 1; a=int(255*min(1,u*2.2,(t1-t)/.14)); w=int(f.getlength(s))+90; L=Image.new('RGBA',(w,170),(0,0,0,0)); q=ImageDraw.Draw(L); q.text((w/2,85),s,font=f,fill=(*col,a),anchor='mm',stroke_width=9,stroke_fill=(*INK,int(a*.95)))
    L=L.resize((max(1,int(w*k)),max(1,int(170*k))),Image.BICUBIC).rotate(rot,expand=True,resample=Image.BICUBIC); im.paste(L,(int(xy[0]-L.width/2),int(xy[1]-L.height/2)),L)
NAMES=dict(choc='CHOCOLATE',duck='PLASTIC DUCK',tin='TIN SOLDIER',lead='LEAD WEIGHT',glass='WINE GLASS'); HIT=dict(duck=.95,tin=.95,lead=.78); SAY=dict(duck=('THIS PLASTIC MELTS AT','ABOUT 130°C'),tin=('TIN MELTS AT','232°C'),lead=('LEAD MELTS AT','327°C'))
def cross(d,x,y,a,k=54):
    for c,w in((INK,24),(RED,14)): d.line((x-k,y-k,x+k,y+k),fill=(*c,a),width=w); d.line((x-k,y+k,x+k,y-k),fill=(*c,a),width=w)
def grade(im):                                           # a little more contrast and colour
    a=np.asarray(im,'f4')/255; g=a.mean(2,keepdims=True); a=np.clip(g+(a-g)*1.10,0,1); return Image.fromarray(((a*a*(3-2*a)*.30+a*.70)*255).astype('u1'))
def overlay(im,i):
    j=src(i); r=ROWS[j]; t=r['t']; rew=i>=NF; d=ImageDraw.Draw(im,'RGBA'); P=lambda n:(r[n][0]*W,r[n][1]*H)
    if not rew: a=255*fade(t,-1,3.75); txt(d,(W/2,226),'WHICH ONE SURVIVES',HK1,WHITE,a,7); txt(d,(W/2,322),'THE HEAT OF VENUS?',HK2,GOLD,a,7)
    u=float(t>2.9) if not rew else 1-ss((i-NF-REW+10)/9); y=lerp(1408,214,u); h=255*(1-ss((t-TL-.98)/.10)) if not rew else 255      # the thermometer starts low, then takes the hook's place
    if not rew: h*=1-fade(t,1.72,3.88,.12,.12)
    if u<.5 and h>3: d.rounded_rectangle((W/2-210,y-78,W/2+210,y+128),40,fill=(25,10,2,int(h*.62)))
    txt(d,(W/2,y),f"{r['c']:.0f}°C",TEM,WHITE,h,8); txt(d,(W/2,y+86),f"{r['km']:.0f} KM UP" if r['km']>.5 else 'ON THE GROUND',PRE,GOLD,h,5)
    if rew: return im
    stamp(im,t,1.05,1.80,'MELTED',(P('choc')[0]+30,P('choc')[1]-330),RED)
    for k,n in enumerate(('choc','glass','duck','tin','lead')):
        t0=2.05+.09*k; a=255*fade(t,t0,3.95); x,y=P(n); txt(d,(x,y+44-24*(1-ss((t-t0)/.14))),NAMES[n],NAM,WHITE if n!='glass' else WHITE,a,5)
    a=int(255*fade(t,2.25,3.95)); 
    if a>3: x,y=P('choc'); cross(d,x,y-58,a)
    for k in('duck','tin','lead'):
        a=255*fade(t,T0[k]-(.35 if k!='lead' else .08),T0[k]+(1.75 if k=='duck' else 1.45)); txt(d,(W/2,1312),SAY[k][0],SUB_,WHITE,a,6); txt(d,(W/2,1402),SAY[k][1],HK1,GOLD,a,7); stamp(im,t,T0[k]+HIT[k],T0[k]+dict(duck=1.9,tin=1.5,lead=1.58)[k],'MELTED',(P(k)[0]+(110 if k=='duck' else 30),P(k)[1]-dict(duck=350,tin=330,lead=330)[k]),RED)
    for a0,b0,done in((6.85,7.6,('choc','duck')),(11.6,TL+1.05,('choc','duck','tin','lead'))):
        a=int(255*fade(t,a0,b0))
        if a>3: [cross(d,P(k)[0],P(k)[1]-52,a,44) for k in done]
    if 11.95<t<TL-.05: x,y=P('glass'); txt(d,(W/2,y+128),'ONE LEFT',HK1,GOLD,255*fade(t,11.95,TL-.05),7)
    a=255*fade(t,TL+1.08,TS+.1); txt(d,(W/2,166),'VENUS: 462°C',HK2,WHITE,a,7); txt(d,(W/2,248),'GLASS STARTS TO SOFTEN',F('ExtraBold',56),GOLD,a,6); txt(d,(W/2,336),'NEAR 560°C',HK2,GOLD,a,7); stamp(im,t,TL+1.75,TS+.05,'STILL STANDING',(W/2,1440),GREEN,-4,F('ExtraBold',98))
    a=255*fade(t,TS+.35,99,.15); txt(d,(W/2,200),'A REAL SPACECRAFT WORKED FOR',F('ExtraBold',56),WHITE,a,6); a=255*fade(t,TS+.7,99,.12); txt(d,(W/2,312),'127 MINUTES',F('ExtraBold',124),GOLD,a,8); a=255*fade(t,TS+1.1,99,.2); txt(d,(W/2,410),'VENERA 13, ON VENUS, 1982',PRE,WHITE,a,5)
    return im
def picture(j):                                          # a rendered frame, with any redone areas laid over it, edges blended
    im=Image.open(f'{WORK}/fr/{j:04d}.png').convert('RGB'); im=im if im.size==(W,H) else im.resize((W,H),Image.LANCZOS)
    for p in glob.glob(f'{WORK}/redo/{j:04d}_*.png')+glob.glob(f'{WORK}/redo2/{j:04d}_*.png'):      # redo2: a second round, on top
        x0,y0,x1,y1=map(int,os.path.basename(p)[5:-4].split('_')); q=Image.open(p).convert('RGB'); assert q.size==(x1-x0,y1-y0),(p,q.size); ramp=lambda n,a,b:np.minimum(1 if a else np.arange(1,n+1)/16,1 if b else np.arange(n,0,-1)/16).clip(0,1)*np.ones(n)
        m=np.outer(ramp(y1-y0,y0==0,y1==H),ramp(x1-x0,x0==0,x1==W)); im.paste(q,(x0,y0),Image.fromarray((m*255).astype('u1')))
    return im
def blur(i,n=13,reach=2.2):                              # the rewind jumps ~22 frames at a time: average its neighbours, or it flickers
    js=[max(0,min(NF-1,round(back(i+k)))) for k in np.linspace(-reach,reach,n)]; w=np.hanning(n+2)[1:-1]; w/=w.sum()
    return Image.fromarray((sum(q*np.asarray(picture(j),'f4') for q,j in zip(w,js))+.5).astype('u1'))
def frame(i): return overlay(grade(picture(i) if i<NF else blur(i)),i)
if MODE=='sheet':
    for t in map(float,ARGS):
        i=round(t*FPS); j=src(i); q=min((int(os.path.basename(x)[:4]) for x in glob.glob(WORK+'/fr/*.png')),key=lambda k:abs(k-j)); overlay(grade(picture(q)),i).save(f'{WORK}/st_{t:05.2f}.png')
# ---------- sound ----------
SR=48000; SOUNDS=dict(wind='0146',whistle='0147',clink='1335',table='1204',broth='0492',burn='0202',bars='1776',chain='0359',creak='0616')      # bigsoundbank.com/UPLOAD/bwf-en/<id>.wav, CC0
def load(k): r=subprocess.run(['ffmpeg','-v','error','-i',f'{WORK}/snd/{SOUNDS[k]}.wav','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout; return np.frombuffer(r,'<f4').astype(float)
def band(x,a,b): f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(f/(1+(a/np.maximum(q,1e-3))**4)/(1+(q/b)**4),len(x))
def rate(x,k): return np.interp(np.arange(0,len(x)-1,k),np.arange(len(x)),x)       # k<1: slower and deeper
def sound():
    n=round(NOUT/FPS*SR); t=np.arange(n)/SR; E=NF/FPS; rng=np.random.default_rng(4); L=np.zeros(n); S=np.zeros(n)      # dry mix, reverb send
    def put(x,at,g=1,send=.25,fi=.004,fo=.05):
        x=x.copy()*g; a,b=min(len(x)//2,int(fi*SR)),min(len(x)//2,int(fo*SR)); x[:a]*=np.linspace(0,1,a); x[len(x)-b:]*=np.linspace(1,0,b); k=int(at*SR); s=max(0,-k); k=max(0,k); m=min(len(x)-s,n-k)
        if m>0: L[k:k+m]+=x[s:s+m]; S[k:k+m]+=send*x[s:s+m]
    norm=lambda x:x/abs(x).max(); cut=lambda x,a,b:norm(x[int(a*SR):int(b*SR)]); fat=lambda x,k:np.tanh(norm(x)*k); axis=lambda d:np.arange(int(SR*d))/SR
    # wind: thin and whistling in the clouds, thick and low further down, gone on the ground
    w1=norm(load('whistle')[:n+SR])[:n]; w2=norm(load('wind')[8*SR:8*SR+n]); lowish=norm(band(w2,60,420)); v=np.interp(t,[0,2.6,4,11.4,TL-.1,TL+.03,E,E+.05,E+.9],[.30,.42,.24,.30,.46,.03,.03,.26,.10]); L+=band(w1,250,6000)*v*np.interp(t,[0,3,6,E],[.9,.8,.25,.1])+lowish*v*np.interp(t,[0,3,8,E],[.4,.7,1.3,1.4])
    f0=np.interp(t,[0,4,8,11.4,TL,TL+.05,TS,TS+.7,E,E+.9],[58,55,49,44,62,36,36,49,49,58]); ph=2*np.pi*np.cumsum(f0)/SR; dr=np.sin(ph)+.5*np.sin(2.003*ph)+.28*np.sin(3.01*ph+.3)+.12*np.sin(5.02*ph); L+=.060*dr*np.interp(t,[0,.3,4.4,11.4,TL-.05,TL+.1,TL+1.5,TS,TS+.8,E,E+.9],[.5,1,1.1,1.6,2.4,1.0,.5,.4,1.9,1.4,.5])
    def boom(at,g,f=42,d=5): x=axis(1.5); put(np.sin(2*np.pi*(f*x+f*1.1*(1-np.exp(-x*14))/14))*np.exp(-x*d)+.5*norm(band(rng.normal(size=len(x)),120,900))*np.exp(-x*13),at,g*.72,.3)
    def whoosh(at,g=.2,d=.5,lo=250,hi=1800): x=np.linspace(0,1,int(SR*d)); put(norm(band(rng.normal(size=len(x)),lo,hi))*np.sin(np.pi*x**.8)**2,at-d*.55,g,.2)
    def rise(at,d,g): x=np.linspace(0,1,int(SR*d)); put(norm(band(rng.normal(size=len(x)),400,5200))*x**3+.35*np.sin(2*np.pi*np.cumsum(140+520*x**2)/SR)*x**2,at-d,g,.2,.02,.004)
    def glide(d,a,b,parts,g,at,k=2.2,send=.4,wob=0): x=axis(d); f=b+(a-b)*np.exp(-x*k); p=2*np.pi*np.cumsum(f*(1+wob*np.sin(2*np.pi*7*x)))/SR; put(sum(q*np.sin(p*m+m) for m,q in parts)*np.exp(-x*1.1),at,g,send,.01,.25)
    def slump(at,g,k=.6): br=load('broth'); put(fat(band(rate(cut(br,2+at%3,4.6+at%3),k),70,2600),3)*np.exp(-np.arange(int(2.6*SR/k)-1+2)[:len(rate(cut(br,2+at%3,4.6+at%3),k))]/SR*.8),at,g,.25,.05,.5); x=axis(.5); put(np.sin(2*np.pi*np.cumsum(70+190*np.exp(-x*9))/SR)*np.exp(-x*7),at+.05,g*.8,.2)
    def hiss(at,g,d=1.4): b=load('burn'); put(band(cut(b,20,20+d),1500,9000),at,g,.2,.03,.5)
    A=T0['choc'],T0['duck'],T0['tin'],T0['lead']
    slump(A[0]-.02,.62,.72); boom(1.05,.55)
    x=axis(1.35); f=(780*np.exp(-x*1.05)+110)*(1+.05*np.sin(2*np.pi*9*x)); p=2*np.pi*np.cumsum(f)/SR; sq=np.tanh(1.6*np.sin(p)+.8*np.sin(2*p+.5)+.4*np.sin(3*p)); put(band(sq,250,5200)*np.exp(-x*.9),A[1]+.12,.20,.35,.01,.4); slump(A[1]+.1,.55,.6); hiss(A[1],.10)          # the duck's last squeak
    glide(1.9,1500,240,((1,1),(1.51,.6),(2.76,.45),(4.07,.25)),.11,A[2]+.08,1.7,.7); glide(1.6,520,85,((1,1),(2.4,.5)),.18,A[2]+.15,1.9,.5); slump(A[2]+.2,.50,.5); hiss(A[2]+.1,.12); put(band(rate(cut(load('creak'),12.2,13.4),.5),90,1800),A[2]-.15,.20,.5,.05,.4)
    glide(1.9,300,46,((1,1),(1.5,.5),(2.98,.25)),.30,A[3]+.05,1.6,.5); slump(A[3]+.05,.75,.42); hiss(A[3]+.1,.14); put(band(rate(cut(load('creak'),3.4,4.8),.34),60,1500),A[3]-.2,.22,.6,.05,.5)
    for a,k in zip(A[1:],('duck','tin','lead')): rise(a,.75,.20); boom(a+HIT[k]+.05,.62)
    for at in(2.2,4.4,7.0,7.8,9.6,11.7,TL+1.3,TS+.35): whoosh(at,.17)
    for k in range(5): x=axis(.05); put(np.sin(2*np.pi*(560+95*k)*x)*np.exp(-x*85),2.05+.09*k,.30,.3)
    for a0,c in((6.85,2),(11.6,4)):
        for k in range(c): x=axis(.09); put(np.sin(2*np.pi*(300-25*k)*x)*np.exp(-x*40)+.4*norm(band(rng.normal(size=len(x)),300,3000))*np.exp(-x*70),a0+.07*k,.26,.2)
    at=11.5
    while at<TL-.2: u=(at-11.5)/(TL-11.5); boom(at,.28+.34*u,48,13); at+=.52-.30*u                                     # heartbeat speeding up
    boom(TL,1.35,33,2.6); put(fat(band(load('bars'),90,7000),2),TL-.02,.62,.4,.002,.6); put(fat(band(load('chain'),120,6000),2),TL+.12,.26,.4,.01,.8); x=axis(1.5); put(norm(band(rng.normal(size=len(x)),150,1300))*np.exp(-x*3.4),TL+.02,.55,.4)
    cl=norm(load('clink')); tt=TL+.14; gap=.25                                                                          # the glass rocks: taps come quicker and softer, then stop
    for k in range(9): put(rate(cl,1.0+.02*(k%2)),tt,.55*.80**k,.35,.001,.2); tt+=gap; gap*=.86
    def bell(at,f,g,d): x=axis(2.6); put(sum(q*np.sin(2*np.pi*f*m*x)*np.exp(-x*d*m**.6) for m,q in((1,1),(2.76,.45),(5.4,.2),(8.9,.08))),at,g,.7,.001,.4)
    put(cl,TL+1.75,.75,.8,.001,.2); bell(TL+1.75,1318,.13,2.2); bell(TL+1.82,1976,.07,2.2); boom(TL+1.75,.45,55,6)
    for k,f in enumerate((110,164.8,220,277.2,329.6)): x=axis(3.4); put((np.sin(2*np.pi*f*x)+.45*np.sin(4*np.pi*f*x)+.2*np.sin(6*np.pi*f*x))*np.minimum(1,x/.6)*np.exp(-x*.40),TS+.35+.05*k,.050,.7,.2,.6)
    boom(TS+.70,.95,38,3.2)
    y=np.linspace(0,1,int(SR*REW/FPS)); put(norm(band(rng.normal(size=len(y)),400,5000))*(.3+.7*y)*(.6+.4*np.sign(np.sin(2*np.pi*(14*y+16*y*y)))),E,.20,.2,.01,.03); put(np.sin(2*np.pi*np.cumsum(180+1500*y**2)/SR)*np.sin(np.pi*y),E,.09,.3)
    ir=lambda s:np.r_[0,band(np.random.default_rng(s).normal(size=int(SR*1.7)),120,2800)]*np.exp(-np.arange(int(SR*1.7)+1)/SR*3.6); N_=2**int(math.ceil(math.log2(n+SR*2))); out=[]
    for s in(1,2): k=ir(s); k/=np.sqrt((k**2).sum()); out.append(L+.8*np.fft.irfft(np.fft.rfft(S,N_)*np.fft.rfft(k,N_),N_)[:n])
    o=np.tanh(np.stack(out,1)*1.5); o*=.80/abs(o).max(); f=wave.open(WORK+'/mix.wav','wb'); f.setparams((2,2,SR,0,'NONE','')); f.writeframes((o*32767).astype('<i2').tobytes()); f.close(); g=0
    for _ in range(5):                                       # one gain to -14 LUFS into a limiter
        subprocess.run(['ffmpeg','-y','-v','error','-i',WORK+'/mix.wav','-af',f'volume={g:.2f}dB,aresample=192000,alimiter=limit=.72:attack=1.5:release=60:level=0,aresample=48000',WORK+'/loud.wav'],check=True); e=subprocess.run(['ffmpeg','-hide_banner','-i',WORK+'/loud.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary')[1]; l=float(e.split('I:')[1].split('LUFS')[0]); g+=-14-l
        if abs(-14-l)<.2: break
    print('loudness',l,'peak',e.split('Peak:')[1].split('dBFS')[0].strip())
if MODE=='sound': sound()
elif MODE=='part':                                       # output frames a..b-1 as one piece, so pieces can run side by side
    a,b=int(ARGS[0]),int(ARGS[1]); p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','12','-pix_fmt','yuv420p','-threads','2',f'{WORK}/part_{a:04d}.mp4'],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); assert p.wait()==0
elif MODE=='full':
    if not os.path.isdir(WORK+'/fr'): os.makedirs(WORK+'/fr'); subprocess.run(['ffmpeg','-v','error','-i',WORK+'/render.mp4','-start_number','0','-compression_level','1',WORK+'/fr/%04d.png'],check=True)
    [os.remove(o) for o in glob.glob(WORK+'/part_*.mp4')]; E_=[round(NOUT*k/4) for k in range(5)]; ps=[subprocess.Popen([sys.executable,__file__,WORK,'part',str(a),str(b)]) for a,b in zip(E_,E_[1:])]; sound(); assert all(p.wait()==0 for p in ps)
    open(WORK+'/parts.txt','w').write(''.join(f"file 'part_{a:04d}.mp4'\n" for a in E_[:-1])); subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',WORK+'/parts.txt','-i',WORK+'/loud.wav','-c:v','libx264','-preset','slow','-crf',ARGS[0] if ARGS else '17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','320k','-shortest','-movflags','+faststart',WORK+'/final.mp4'],check=True); print(NOUT,'frames',NOUT/FPS,'s')
