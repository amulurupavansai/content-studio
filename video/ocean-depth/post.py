# python post.py <work folder> full | sheet <t> [<t> ...]
# Lays labels, the live depth counter, captions, voice and sound over the Blender render (render.mp4).
import json, math, re, subprocess, sys, numpy as np
from multiprocessing import Process
from PIL import Image, ImageDraw, ImageFont
WORK=sys.argv[1]; W,H,FPS=1080,1920,30
T=json.load(open(WORK+'/timing.json')); L={l['key']:l for l in T['lines']}; DUR=T['dur']; TR=json.load(open(WORK+'/track.json')); NF=len(TR)
I='/usr/share/fonts/opentype/inter/Inter-%s.otf'; font=lambda n,s: ImageFont.truetype(I%n,s)
FC,FD,FU,FL,FN,FB,FZ,FS=font('ExtraBold',74),font('ExtraBold',112),font('Bold',60),font('Bold',42),font('ExtraBold',72),font('SemiBold',34),font('Bold',40),font('SemiBold',26)
GOLD,WHITE,RED,INK,CYAN=(255,205,64),(255,255,255),(255,96,80),(4,12,28),(120,220,255)
ss=lambda x:(lambda v:v*v*(3-2*v))(min(1,max(0,x))); lerp=lambda a,b,u:a+(b-a)*u
st=lambda k:L[k]['start']; en=lambda k:L[k]['end']
say=lambda s:len(s)+12*s.count('. ')+6*s.count(', ')     # same speaking-time estimate as voice.py
def at(key,frag): l=L[key]; return l['start']+(l['end']-l['start'])*say(l['text'][:l['text'].index(frag)])/l['weight']
BOTTOM=10935; OUT=st('loop')+.05; TOUCH=next(i for i,r in enumerate(TR) if r['depth']>=BOTTOM-.5)/FPS
ZONES=[(200,'SUNLIGHT ZONE',CYAN),(1000,'TWILIGHT ZONE',CYAN),(4000,'MIDNIGHT ZONE',CYAN),(6000,'THE ABYSS',CYAN),(1e9,'HADAL ZONE',CYAN)]
def txt(d,xy,s,f,fill,sw=5,anchor='mm',a=255):
    if a>0: d.text(xy,s,font=f,fill=(*fill,a),anchor=anchor,stroke_width=sw,stroke_fill=(*INK,a))
def fade(t,a,b,i=.2,o=.15): return max(0,min(1,(t-a)/i,(b-t)/o))
caps=[c for l in T['lines'] for c in l['chunks']]
def dash(d,x0,x1,y,col,a,on=22,off=14,w=5):
    x=x0
    while x<x1: d.line((x,y,min(x+on,x1),y),fill=(*col,a),width=w); x+=on+off
def tag(d,x,y,name,val,a,anchor='m',col=GOLD):          # name over value, kept inside the safe area
    wd=max(d.textlength(name,font=FL),d.textlength(val,font=FN)); off={'m':wd/2,'l':0,'r':wd}[anchor]; hi=1040 if y<940 else 915
    x=min(max(x,48+off),hi-(wd-off)); y=min(max(y,430),1390); txt(d,(x,y),name,FL,WHITE,5,anchor+'m',a); txt(d,(x,y+62),val,FN,col,6,anchor+'m',a)
RX,R0,R1=1022,440,975                                   # depth gauge, clear of the Shorts buttons
MARKS=[(332,'scuba',at('scuba','Three')),(828,'burj',at('burj','Eight')),(2992,'whale',at('whale','kilometres')),(3800,'titanic',at('titanic','average')),(8336,'fish',at('fish','ever')),(8849,'everest',at('everest','here'))]
def pill(d,y,a): d.rounded_rectangle((RX-262,y-52,RX-24,y+54),18,fill=(*INK,int(a*.55)))
def gauge(d,t,dep):
    Y=lambda m:lerp(R0,R1,m/BOTTOM); a=235; d.line((RX,R0,RX,R1),fill=(*INK,150),width=16); d.line((RX,R0,RX,R1),fill=(*WHITE,120),width=8); d.line((RX,R0,RX,Y(dep)),fill=(*CYAN,a),width=8)
    for m,_,tm in MARKS:
        if tm<=t<OUT+.6: d.line((RX-15,Y(m),RX+15,Y(m)),fill=(*WHITE,220),width=5)
    h=int(255*fade(t,.15,en('hook')+.25))
    if h:                                               # the hook, drawn on the gauge
        u=ss((t-.15)/.7); d.line((RX,R0,RX,lerp(R0,Y(3800),u)),fill=(*GOLD,h),width=14); d.line((RX-24,Y(3800),RX+24,Y(3800)),fill=(*GOLD,h),width=9); pill(d,Y(3800),h); txt(d,(RX-38,Y(3800)-22),'TITANIC',FL,WHITE,5,'rm',h); txt(d,(RX-38,Y(3800)+26),'3,800 m',FL,GOLD,5,'rm',h)
        h2=int(h*fade(t,at('hook','third'),99)); d.line((RX-24,R1,RX+24,R1),fill=(*RED,h2),width=9); pill(d,R1-24,h2); txt(d,(RX-38,R1-46),'BOTTOM',FL,WHITE,5,'rm',h2); txt(d,(RX-38,R1+2),'10,935 m',FL,RED,5,'rm',h2)
    y=Y(dep); d.polygon([(RX-14,y),(RX-40,y-17),(RX-40,y+17)],fill=(*(GOLD if not h else CYAN),255),outline=(*INK,255))
def overlay(im,i):
    t=i/FPS; r=TR[i]; dep=r['depth']; d=ImageDraw.Draw(im,'RGBA'); P=lambda n: r[n]
    a=int(255*fade(t,at('scuba','deepest'),st('burj')+.15))
    if a: x,y=P('feet'); tag(d,min(x,700),y+52,'DEEPEST SCUBA DIVE','332 m',a)
    a=int(255*fade(t,st('burj')+.15,st('dark')+.35))
    if a: x,y=P('burj'); tag(d,x+62,y-28,'BURJ KHALIFA','828 m',a,'l')
    a=int(255*fade(t,st('dark')+.35,en('dark')+.25))
    if a: y=P('dark')[1]; a=int(a*max(0,min(1,(y-450)/70))); dash(d,60,930 if y>940 else 960,y,CYAN,int(a*.8)); txt(d,(500,y+46),'NO SUNLIGHT BELOW 1,000 m',FL,CYAN,5,a=a)
    a=int(255*fade(t,st('whale')+.55,en('whale')+.2))
    if a: x,y=P('whale'); tag(d,x,y+165,"CUVIER'S BEAKED WHALE",'2,992 m',a)
    a=int(255*fade(t,at('titanic','the Titanic'),en('titanic')+.3))
    if a: x,y=P('wreck'); tag(d,x,y+70,'TITANIC','3,800 m',a)
    a=int(255*fade(t,at('titanic','deeper'),en('titanic')+.3))
    if a: y=P('average')[1]; u=ss((t-at('titanic','deeper'))/.5); dash(d,60,lerp(60,960,u),y,CYAN,a); txt(d,(950,y-84),'AVERAGE OCEAN FLOOR',FB,WHITE,4,'rm',a); txt(d,(950,y-38),'3,682 m',FL,CYAN,5,'rm',a)
    a=int(255*fade(t,at('fish','deepest')+.3,st('everest')+.1))
    if a: x,y=P('fish'); tag(d,x,y+190,'DEEPEST FISH FILMED','8,336 m',a)
    a=int(255*fade(t,st('everest')+.2,at('everest','two')))
    if a: x,y=P('everest'); tag(d,x,y+52,'EVEREST, UPSIDE DOWN','8,849 m',a)
    a=int(255*fade(t,TOUCH-.3,OUT+.15))
    if a: k=lerp(1.1,1,ss((t-TOUCH+.3)/.25)); txt(d,(W/2-20,552),'CHALLENGER DEEP',font('ExtraBold',int(82*k)),GOLD,8,a=a); txt(d,(W/2-20,622),'the deepest place in the ocean',FB,WHITE,4,a=a)
    # counter
    gauge(d,t,dep); zone,zc=next((n,c) for lim,n,c in ZONES if dep<lim); num=f'{dep:,.0f}'; wn,wu=d.textlength(num,font=FD),d.textlength('m',font=FU); x=W/2-(wn+18+wu)/2; hit=t>=TOUCH and t<OUT
    txt(d,(W/2,208),zone,FZ,zc,4); txt(d,(x,326),num,FD,GOLD if hit else WHITE,8,'ls'); txt(d,(x+wn+18,326),'m',FU,GOLD if hit else WHITE,6,'ls')
    a=int(255*fade(t,at('everest','two'),TOUCH-.3))
    if a: txt(d,(W/2,380),f'{BOTTOM-dep:,.0f} m to go',FL,RED,5,a=a)
    if st('scuba')<t<DUR-.6: txt(d,(W/2,1626),'Depths to scale. Models are simplified and most are enlarged.',FS,WHITE,2,a=175)
    for p,q,c in caps:
        if p<=t<q:
            k=.86+.14*min(1,(t-p)/.09); f=FC if k>.99 else font('ExtraBold',int(74*k)); hot=bool(re.search(r"\d|only a third|kilometres|Barely|ever filmed|is gone|ends here|Which means",c)); txt(d,(W/2,1545),c,f,GOLD if hot else WHITE,8)
    return im
def work(a,b,n):
    r=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{a/FPS:.6f}','-i',WORK+'/render.mp4','-frames:v',str(b-a),'-f','rawvideo','-pix_fmt','rgb24','-threads','1','-'],stdout=subprocess.PIPE)
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',f'{WORK}/post{n}.mp4'],stdin=subprocess.PIPE)
    for i in range(a,b): q=r.stdout.read(W*H*3); assert len(q)==W*H*3,i; p.stdin.write(overlay(Image.frombytes('RGB',(W,H),q),i).tobytes())
    p.stdin.close(); sys.exit(p.wait())
def sound():
    import soundfile as sf
    sr=48000; N=int(DUR*sr); t=np.arange(N)/sr; rng=np.random.default_rng(5); o=np.zeros(N); dep=np.interp(t,np.arange(NF)/FPS,[r['depth'] for r in TR])/BOTTOM
    def low(x,k): return np.convolve(x,np.ones(k)/k,'same')
    # pads: bright at the surface, darker and lower with depth
    ch=[(110,220,277.2,329.6),(98,196,246.9,293.7),(87.3,174.6,220,261.6),(73.4,146.8,220,261.6),(65.4,130.8,196,233.1),(55,110,164.8,207.7),(55,110,164.8,196),(82.4,164.8,207.7,246.9)]; bar=DUR/8
    for i in range(8):
        a=int(i*bar*sr); b=min(N,int((i+1.2)*bar*sr)); tt=t[a:b]-t[a]; env=np.minimum(1,tt/.6)*np.minimum(1,(tt[-1]-tt)/.7); br=1-.75*dep[a:b]
        for j,f in enumerate(ch[i]): o[a:b]+=env*.10*(np.sin(2*np.pi*f*tt+.6*np.sin(2*np.pi*.21*tt))+.3*br*np.sin(2*np.pi*f*2.004*tt)+.12*br*np.sin(2*np.pi*3*f*tt))/(1+.25*j)
    beat=bar/8
    for i in range(int(DUR/beat)):                      # soft pulse
        a=int(i*beat*sr); n=min(N-a,int(.45*sr)); tt=np.arange(n)/sr; f=ch[min(7,int(i/8))][(i*3)%4]*2; o[a:a+n]+=.055*np.exp(-tt*9)*np.sin(2*np.pi*f*tt)
        if i%2==0: o[a:a+n]+=.16*np.exp(-tt*11)*np.sin(2*np.pi*(58*tt-22*tt**2))
    rum=low(low(rng.normal(size=N),260),260); o+=rum/np.abs(rum).max()*(.05+.30*dep)      # pressure rumble grows with depth
    def put(t0,x): a=max(0,int(t0*sr)); n=min(N-a,len(x)); o[a:a+n]+=x[:n]
    def whoosh(t0,d,g,k=40): n=int(d*sr); w=low(rng.normal(size=n),k); put(t0,g*w*np.sin(np.pi*np.linspace(0,1,n))**2)
    def thud(t0,g,f=95): tt=np.arange(int(.6*sr))/sr; put(t0,g*np.exp(-tt*9)*np.sin(2*np.pi*(f*tt-60*tt**2*np.exp(-tt*2))))
    def ping(t0,g,f=1180):                              # sonar ping with echoes
        tt=np.arange(int(1.5*sr))/sr
        for q in range(3): put(t0+q*.34,g*.45**q*np.exp(-tt*5)*np.sin(2*np.pi*f*tt)*np.minimum(1,tt/.004))
    def bubble(t0,g): f=rng.uniform(380,1100); tt=np.arange(int(.09*sr))/sr; put(t0,g*np.sin(np.pi*np.minimum(1,tt/.09))**2*np.sin(2*np.pi*(f*tt+f*4*tt**2)))
    whoosh(-.05,1.1,1.6,14); thud(.02,.5,80)            # splash
    for q in np.sort(rng.uniform(.05,3.2,46)): bubble(q,.07*(1-q/4.5))
    for q in np.sort(rng.uniform(3.0,7.0,26)): bubble(q,.03)
    for k,fr in(('scuba','Three'),('burj','Eight'),('whale','three'),('titanic','the Titanic'),('fish','ever'),('everest','ends')): ping(at(k,fr),.11,1180 if k!='whale' else 940)
    whoosh(st('whale')-.25,1.5,.9,70); tt=np.arange(int(1.3*sr))/sr; put(en('whale')-.2,.07*np.sin(2*np.pi*(210*tt+60*np.sin(2*np.pi*.7*tt)/(2*np.pi*.7)))*np.sin(np.pi*tt/1.3)**2)      # low whale-like call
    whoosh(st('titanic')-.1,1.0,.6,80); tt=np.arange(int(.9*sr))/sr; put(at('titanic','Barely'),.10*np.sin(2*np.pi*(74*tt+9*np.sin(2*np.pi*5*tt)/10))*np.sin(np.pi*tt/.9)**2)
    whoosh(st('fish')-.15,2.0,1.6,30); whoosh(at('everest','still')-.1,2.4,1.1,60); thud(TOUCH,1.0,62); whoosh(TOUCH,1.6,.5,90); ping(TOUCH+.1,.12,784)
    whoosh(OUT-.1,DUR-OUT+.05,1.8,22)                   # the rush back to the surface
    sf.write(WORK+'/bed.wav',o/np.abs(o).max()*.7,sr)
if sys.argv[2]=='sheet':
    ts=list(map(float,sys.argv[3:])); im=Image.new('RGB',(6*324,math.ceil(len(ts)/6)*576))
    for j,t in enumerate(ts):
        q=subprocess.check_output(['ffmpeg','-v','error','-ss',f'{int(t*FPS)/FPS:.6f}','-i',WORK+'/render.mp4','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-']); im.paste(overlay(Image.frombytes('RGB',(W,H),q),int(t*FPS)).resize((324,576)),((j%6)*324,(j//6)*576))
    im.save(WORK+'/sheet.png')
else:
    sound(); q=[round(NF*j/4) for j in range(5)]; ps=[Process(target=work,args=(q[j],q[j+1],j)) for j in range(4)]
    [p.start() for p in ps]; [p.join() for p in ps]; assert all(p.exitcode==0 for p in ps)
    open(WORK+'/post.txt','w').write(''.join(f"file 'post{j}.mp4'\n" for j in range(4)))
    subprocess.check_call(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',WORK+'/post.txt','-i',WORK+'/voice.wav','-i',WORK+'/bed.wav','-filter_complex',
      '[1:a]aresample=48000,volume=1.6,asplit[v][k];[2:a]volume=.32[b];[b][k]sidechaincompress=threshold=.03:ratio=5:attack=20:release=300[d];[v][d]amix=2:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=11,volume=2.6dB,alimiter=limit=0.84:level=0,aformat=channel_layouts=stereo[a]',
      '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-t',f'{DUR:.3f}','-movflags','+faststart',WORK+'/final.mp4'])
