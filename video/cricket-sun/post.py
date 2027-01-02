# python post.py <work folder> full | sheet <t> [<t> ...]
# Lays magnifier circles, arrows, labels, the "distance from the ball" counter, captions, voice and sound over the Blender render (render.mp4).
import json, math, re, subprocess, sys, numpy as np
from multiprocessing import Process
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
WORK=sys.argv[1]; W,H,FPS=1080,1920,30
T=json.load(open(WORK+'/timing.json')); L={l['key']:l for l in T['lines']}; DUR=T['dur']; TR=json.load(open(WORK+'/track.json')); NF=len(TR)
I='/usr/share/fonts/opentype/inter/Inter-%s.otf'; font=lambda n,s: ImageFont.truetype(I%n,s)
FC,FL,FN,FB,FS=font('ExtraBold',74),font('Bold',40),font('ExtraBold',84),font('SemiBold',34),font('SemiBold',26)
GOLD,WHITE,RED,GREEN,INK,CYAN=(255,205,64),(255,255,255),(255,104,72),(96,232,140),(6,10,24),(120,220,255)
ss=lambda x:(lambda v:v*v*(3-2*v))(min(1,max(0,x))); lerp=lambda a,b,u:a+(b-a)*u
st=lambda k:L[k]['start']; en=lambda k:L[k]['end']
def at(key,frag): l=L[key]; return l['start']+(l['end']-l['start'])*l['text'].index(frag)/len(l['text'])
K=.072/1391400                                      # metres of model per real kilometre: a 7.2 cm ball for a 1,391,400 km Sun
PL=dict(mercury=(4879,57.9e6),venus=(12104,108.2e6),earth=(12756,149.6e6),mars=(6792,228.0e6),jupiter=(142984,778.5e6),saturn=(120536,1432.0e6),uranus=(51118,2867.0e6),neptune=(49528,4515.0e6))
MM={n:d*K*1000 for n,(d,_) in PL.items()}; M={n:a*K for n,(_,a) in PL.items()}; STAR=4.24*9.4607304725808e12*K
TIMES=dict(mercury=2000,venus=2000,earth=2000,mars=2000,jupiter=200,uranus=12000,neptune=12000)
GO=at('hook','Earth')-.2; NEAR=at('earth','And nearly'); INNER={n:at('inner',n.capitalize()) for n in('mercury','venus','earth','mars')}; HALF=at('jupiter','and half'); NEP=at('outer','Neptune'); STARS=at('city','that star'); KM=at('city','2,000'); CUT=st('city')-.12; BACK=st('loop')+.62
CNT=[(GO,0,0),(GO+.95,0,M['earth']),(st('inner')-.05,M['earth'],M['earth']),(st('inner')+.25,M['earth'],M['mercury']),(INNER['venus']+.2,0,M['venus']),(INNER['earth']+.2,0,M['earth']),(INNER['mars']+.3,0,M['mars']),(st('jupiter')-.1,0,M['mars']),(st('jupiter')+.8,0,M['jupiter']),(st('saturn')-.05,0,M['jupiter']),(st('saturn')+.7,0,M['saturn']),(st('outer')+.15,0,M['saturn']),(st('outer')+1.0,0,M['uranus']),(NEP-.2,0,M['uranus']),(NEP+.55,0,M['neptune']),(st('star')+.5,0,M['neptune']),(CUT-.02,0,5000),(CUT,0,0),(STARS-.05,0,0),(at('city','Kochi')+.25,0,STAR),(BACK-.35,0,STAR),(DUR-.45,0,0)]
def dist(t):                                        # what the counter shows, in metres
    if STARS<=t<BACK-.35: v=min(1,(t-STARS)/(at('city','Kochi')-STARS+.15)); return STAR*v*v*v*(v*(6*v-15)+10)      # follows the tip of the line on the globe
    for a,b in zip(CNT,CNT[1:]):
        if t<=b[0]:
            u=ss((t-a[0])/(b[0]-a[0])) if t>a[0] else 0; x,y=a[2],b[2]
            return x if x==y else math.exp(lerp(math.log(max(x,.05)),math.log(max(y,.05)),u)) if max(x,y)>50*max(min(x,y),.05) else lerp(x,y,u)
    return 0
def show(m): return ('0.00','m') if m<.055 else (f'{m:.2f}','m') if m<100 else (f'{m:,.0f}','m') if m<1000 else (f'{m/1000:.1f}','km') if m<1e5 else (f'{m/1000:,.0f}','km')
def txt(d,xy,s,f,fill,sw=5,anchor='mm',a=255): d.text(xy,s,font=f,fill=(*fill,a),anchor=anchor,stroke_width=sw,stroke_fill=(*INK,a))
def fade(t,a,b,i=.2,o=.15): return max(0,min(1,(t-a)/i,(b-t)/o))
caps=[]
for l in T['lines']:
    ch=[];cur=[]
    for w in l['text'].split():
        cur.append(w)
        if len(cur)>=4 or re.search(r'[.,:?!]$',w) or len(' '.join(cur))>17: ch.append(' '.join(cur));cur=[]
    if cur: ch.append(' '.join(cur))
    wt=[len(c)+(5 if c[-1] in '.?!' else 2) for c in ch]; tot=sum(wt); t=l['start']
    for c,wv in zip(ch,wt): e=t+(l['end']-l['start'])*wv/tot; caps.append((t,e,c)); t=e
def arrow(d,p,q,col,a,w=6,head=22):                 # from p to q
    x,y=q[0]-p[0],q[1]-p[1]; n=math.hypot(x,y) or 1; x,y=x/n,y/n; e=(q[0]-x*head*.7,q[1]-y*head*.7)
    for c,k in ((INK,6),(col,0)):
        d.line((*p,*e),fill=(*c,a),width=w+k); h=head+k*.6; d.polygon([(q[0]+x*k*.6,q[1]+y*k*.6),(q[0]-x*h-y*h*.6,q[1]-y*h+x*h*.6),(q[0]-x*h+y*h*.6,q[1]-y*h-x*h*.6)],fill=(*c,a))
def circle(d,x,y,r,col,a,w=6):
    if r>1200 or not -r<x<W+r or not -r<y<H+r: return    # off screen, or the camera is flying past it
    d.ellipse((x-r-3,y-r-3,x+r+3,y+r+3),outline=(*INK,int(a*.8)),width=w+6); d.ellipse((x-r,y-r,x+r,y+r),outline=(*col,a),width=w)
def lens(d,r,n,a,label='l',size=True,pad=1.22):     # magnifier circle round the enlarged copy, arrow to where the real speck sits
    if 'mag_'+n not in r or not a: return
    x,y,z,R=r['mag_'+n]; tx,ty=r[n][:2]
    if not z or R>420 or not (0<x<W and 0<y<H and abs(tx)<4000 and abs(ty)<4000): return
    Rr=max(R*pad,34); circle(d,x,y,Rr,GOLD,a); q=math.atan2(ty-y,tx-x); L0=math.hypot(tx-x,ty-y)
    if L0>Rr+30: arrow(d,(x+math.cos(q)*Rr,y+math.sin(q)*Rr),(tx-math.cos(q)*9,ty-math.sin(q)*9),GOLD,a,5,18)
    d.ellipse((tx-5,ty-5,tx+5,ty+5),fill=(*WHITE,a),outline=(*INK,a))
    if label=='l': lx,an=x-Rr-14,'rm'
    elif label=='r': lx,an=x+Rr+14,'lm'
    else: lx,an=x,'mm'
    ly=y if label in 'lr' else y-Rr-64
    txt(d,(lx,ly-20),n.upper(),FL,WHITE,a=a,anchor=an); txt(d,(lx,ly+22),f'{MM[n]:.2f} mm' if MM[n]<3 else f'{MM[n]:.1f} mm',FB,GOLD,4,an,a)
YY,XX=np.mgrid[0:H//4,0:W//4]; VIG=Image.fromarray((255*np.clip(1.08-.42*(((XX/(W/4)-.5)/.78)**2+((YY/(H/4)-.5)/.72)**2),.35,1)).astype(np.uint8)).resize((W,H),Image.BICUBIC).convert('RGB')
SHD=Image.fromarray((np.clip(1-np.abs(YY*4-1545)/190,0,1)**1.3*105).astype(np.uint8)).resize((W,H)); TOP=Image.fromarray((np.clip(1-np.maximum(0,YY*4-250)/210,0,1)*np.clip(1-(XX*4)/980,0,1)*95).astype(np.uint8)).resize((W,H))
rng0=np.random.default_rng(3); CL=Image.fromarray((sum(np.asarray(Image.fromarray((rng0.random((h,w))*255).astype(np.uint8)).resize((W//4,H//4),Image.BICUBIC),float)*g for h,w,g in((7,4,.5),(15,8,.3),(40,22,.2)))).clip(0,255).astype(np.uint8)).resize((W,H),Image.BICUBIC)
CLOUD=Image.merge('RGB',[CL.point(lambda v,c=c:int(min(255,c*(.62+.55*v/255)))) for c in(188,204,228)])
def grade(im,t):                                    # soft bloom, vignette, and cloud over the cuts between stadium and globe
    s=im.resize((W//4,H//4),Image.BILINEAR); b=s.point(lambda v:max(0,(v-176)*2.6)); b=ImageChops.add(b.filter(ImageFilter.GaussianBlur(5)).point(lambda v:v*.42),b.filter(ImageFilter.GaussianBlur(22)).point(lambda v:v*.5)); im=ImageChops.multiply(ImageChops.screen(im,b.resize((W,H),Image.BICUBIC)),VIG)
    for c in (CUT,BACK):
        k=max(0,1-abs(t-c-.02)/(.26))
        if k>0: im=Image.composite(CLOUD,im,CL.point(lambda v:max(0,min(238,(v-128)*2.4+k*600-190))))
    return im
def overlay(im,i):
    t=i/FPS; r=TR[i]; im=grade(im,t); im.paste(INK,(0,0),SHD)
    if t>GO: im.paste(INK,(0,0),TOP.point(lambda v:int(v*min(1,(t-GO)/.3)*min(1,max(0,(DUR-.35-t)/.2)))))
    d=ImageDraw.Draw(im,'RGBA')
    # hook: name the ball
    a=int(255*max(fade(t,-1,.72),fade(t,DUR-.42,DUR+1,.12)))
    if a: x,y=r['ball'][:2]; txt(d,(W/2,r['ball'][1]-r['ball'][3]-70),'THE SUN',FN,GOLD,7,a=a)
    a=int(255*fade(t,1.0,GO+.12))
    if a: x,y,_,R=r['ball']; txt(d,(W/2,y-R-70),'7.2 cm wide',FN,WHITE,7,a=a)
    # Earth, life size
    a=int(255*fade(t,GO+1.0,NEAR-.02))
    if a:
        x,y,_,R=r['earth']; circle(d,x,y,R*1.12,CYAN,int(a*.9),5); txt(d,(x,y-R*1.12-128),'EARTH',FN,WHITE,6,a=a); txt(d,(x,y-R*1.12-54),'at true scale',FB,WHITE,4,a=a)
        b=int(255*fade(t,st('earth')-.05,NEAR-.02))
        if b:
            yy=y+R*1.12+62; d.line((x-R,yy,x+R,yy),fill=(*INK,b),width=12)
            d.line((x-R,yy,x+R,yy),fill=(*GOLD,b),width=6)
            for q in(-R,R): d.line((x+q,yy-22,x+q,yy+22),fill=(*GOLD,b),width=6)
            txt(d,(x,yy+66),f"{MM['earth']:.2f} mm",FN,GOLD,6,a=b)
    # down the pitch
    e4=en('inner')+.12; a=int(255*fade(t,NEAR+.6,e4))
    if a and not r['globe']:
        x,y,_,R=r['ball']; circle(d,x,y,34,RED,a,6); txt(d,(x+48,y-2),'SUN',FL,WHITE,a=a,anchor='lm')
        b=int(a*fade(t,NEAR+.7,st('inner')+.25)); ex,ey=r['earth'][:2]
        if b: u=ss((t-NEAR-.7)/.5); arrow(d,(x,y-36),(lerp(x,ex,u),lerp(y-36,ey+8,u)),CYAN,b); txt(d,((x+ex)/2+30,(y+ey)/2),f"{M['earth']:.2f} m",FN,CYAN,6,'lm',b)
        for n,sd in(('mercury','l'),('venus','r'),('earth','l'),('mars','r')): lens(d,r,n,a,sd)
        b=int(a*fade(t,st('inner')+.3,e4)); 
        if b: txt(d,(W/2,1626),'Planets enlarged 2,000 times. Arrows show where they really sit.',FS,WHITE,2,a=int(b*.85))
        b=int(a*fade(t,at('inner','All four'),e4))
        if b and r['stumps'][2]: x,y=r['stumps'][:2]; txt(d,(W/2,y-118),'PITCH: 20.12 m',FL,CYAN,a=b)
    # Jupiter
    a=int(255*fade(t,st('jupiter')+.7,HALF+.05))
    if a: x,y,_,R=r['jupiter']; circle(d,x,y,R*1.1,CYAN,int(a*.8),5); txt(d,(x,y-R*1.1-128),'JUPITER',FN,WHITE,6,a=a); txt(d,(x,y-R*1.1-54),f"{MM['jupiter']:.1f} mm wide",FL,GOLD,a=a)
    a=int(255*fade(t,HALF+.45,st('saturn')+.12))
    if a and 'mag_jupiter' in r:
        lens(d,r,'jupiter',a,'t'); x,y=r['rope'][:2]; txt(d,(150,y+54),'THE ROPE',FL,CYAN,a=a); arrow(d,(150,y+28),(150,y+4),CYAN,a,5,16); txt(d,(W/2,1626),'Jupiter enlarged 200 times',FS,WHITE,2,a=int(a*.85))
    # Saturn
    a=int(255*fade(t,st('saturn')+.6,st('outer')+.15))
    if a: x,y,_,R=r['saturn']; circle(d,x,y,R*2.62,CYAN,int(a*.8),5); txt(d,(x,y-R*2.62-104),'SATURN',FN,WHITE,6,a=a); txt(d,(x,y-R*2.62-38),f"{MM['saturn']:.1f} mm wide",FL,GOLD,a=a); txt(d,(W/2,1626),'Boundary rope 66 m from the middle of the pitch',FS,WHITE,2,a=int(a*.85))
    # from the air
    a=int(255*fade(t,st('outer')+.95,st('star')+.5))
    if a:
        x,y=r['ball'][:2]; circle(d,x,y,24,RED,a,6); txt(d,(x+36,y),'SUN',FL,WHITE,a=a,anchor='lm')
        for n,b in(('jupiter',0),('saturn',0)): X,Y=r[n][:2]; d.ellipse((X-9,Y-9,X+9,Y+9),fill=(*GOLD,a),outline=(*INK,a),width=2); txt(d,(X+22,Y),n.upper(),FB,WHITE,4,'lm',a)
        lens(d,r,'uranus',a,'r'); lens(d,r,'neptune',a,'l'); txt(d,(W/2,1626),'Uranus and Neptune enlarged 12,000 times',FS,WHITE,2,a=int(a*.85))
    # the next star
    a=int(255*fade(t,at('star','Not in'),CUT-.05))
    if a and not r['globe']: x,y=r['ball'][:2]; R=math.hypot(r['neptune'][0]-x,r['neptune'][1]-y)*1.06; circle(d,x,y,R,RED,a,6); txt(d,(x,y-R-40),'ALL EIGHT PLANETS',FL,WHITE,a=a)
    if r['globe']:
        a=int(255*fade(t,CUT+.25,BACK-.3)); x,y=r['delhi'][:2]; R=r['delhi_r']
        if a: txt(d,(x+R+26,y-22),'DELHI',FL,WHITE,a=a,anchor='lm'); txt(d,(x+R+26,y+22),'the ball',FB,RED,4,'lm',a)
        a=int(255*fade(t,at('city','Kochi')+.1,BACK-.3))
        if a:
            x,y=r['kochi'][:2]; R=r['kochi_r']; circle(d,x,y,max(R*1.7,36)*(1+.06*math.sin(t*9)),GOLD,a,5); txt(d,(x-60,y-22),'KOCHI',FL,WHITE,a=a,anchor='rm'); txt(d,(x-60,y+22),'the next star',FB,GOLD,4,'rm',a)
        b=int(a*fade(t,KM,BACK-.3)) if a else 0
        if b: txt(d,(W/2,1392),f'{STAR/1000:,.0f} km',font('ExtraBold',108),GOLD,8,a=b)
        if a: txt(d,(W/2,1626),'Proxima Centauri at 4.24 light-years. Markers not to scale.',FS,WHITE,2,a=int(a*.9))
    # counter
    a=int(255*fade(t,GO,DUR-.12,.2,.2))
    if a:
        v,u=show(dist(t)); f=font('ExtraBold',92); txt(d,(56,262),'DISTANCE FROM THE BALL',FB,WHITE,4,'lm',a); txt(d,(56,342),v,f,GOLD if dist(t)>1e5 else WHITE,7,'lm',a); txt(d,(56+d.textlength(v,font=f)+18,352),u,font('ExtraBold',60),GOLD if dist(t)>1e5 else WHITE,6,'lm',a)
    for p,q,c in caps:
        if p<=t<q:
            k=.86+.14*min(1,(t-p)/.09); f=FC if k>.99 else font('ExtraBold',int(74*k)); hot=bool(re.search(r"\d|grain of sand|boundary|fit on the|next star|this city|millimetre|Kochi",c)); txt(d,(W/2,1545),c,f,GOLD if hot else WHITE,8)
    return im
def work(a,b,n):
    r=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{a/FPS:.6f}','-i',WORK+'/render.mp4','-frames:v',str(b-a),'-f','rawvideo','-pix_fmt','rgb24','-threads','1','-'],stdout=subprocess.PIPE)
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',f'{WORK}/post{n}.mp4'],stdin=subprocess.PIPE)
    for i in range(a,b): q=r.stdout.read(W*H*3); assert len(q)==W*H*3,i; p.stdin.write(overlay(Image.frombytes('RGB',(W,H),q),i).tobytes())
    p.stdin.close(); sys.exit(p.wait())
def sound():
    import soundfile as sf
    sr=48000; N=int(DUR*sr); t=np.arange(N)/sr; rng=np.random.default_rng(5); o=np.zeros(N)
    ch=[(65.4,130.8,196,311.1),(51.9,155.6,207.7,261.6),(77.8,155.6,233.1,293.7),(58.3,146.8,233.1,349.2)]; bar=DUR/8
    for i in range(8):
        a=int(i*bar*sr); b=min(N,int((i+1.2)*bar*sr)); tt=t[a:b]-t[a]; env=np.minimum(1,tt/.6)*np.minimum(1,(tt[-1]-tt)/.8)
        for j,f in enumerate(ch[i%4]): o[a:b]+=env*.10*(np.sin(2*np.pi*f*tt+.6*np.sin(2*np.pi*.23*tt))+.3*np.sin(2*np.pi*f*2.004*tt)+.1*np.sin(2*np.pi*3*f*tt))/(1+.25*j)
    beat=bar/8
    for i in range(int(round(DUR/beat))):
        a=int(i*beat*sr); n=min(N-a,int(.4*sr)); tt=np.arange(n)/sr; f=ch[min(7,int(i*beat/bar))%4][(i*3)%4]*2; o[a:a+n]+=.06*np.exp(-tt*10)*np.sin(2*np.pi*f*tt)
        if i%2==0 and i>=16: o[a:a+n]+=.10*np.exp(-tt*16)*np.sin(2*np.pi*(62*tt-38*tt**2))
    cr=np.convolve(rng.normal(size=N),np.ones(28)/28,'same'); cr-=np.convolve(cr,np.ones(240)/240,'same'); e=np.interp(t,[0,NEAR,NEAR+1,st('jupiter'),st('jupiter')+.8,HALF,HALF+.8,st('outer'),st('outer')+1,st('star')+1,CUT,BACK,DUR],[.5,.35,1,1,.35,.35,1,.8,.6,.1,0,0,.5]); o+=cr*e*.16*(1+.3*np.sin(2*np.pi*.4*t)+.2*np.sin(2*np.pi*.9*t+1))   # crowd murmur
    def put(t0,x): a=max(0,int(t0*sr)); n=min(N-a,len(x)); o[a:a+n]+=x[:n]
    def whoosh(t0,d,g): n=int(d*sr); w=np.convolve(rng.normal(size=n),np.ones(40)/40,'same'); put(t0,g*w*np.sin(np.pi*np.linspace(0,1,n))**2)
    def thud(t0,g,f=95): tt=np.arange(int(.4*sr))/sr; put(t0,g*np.exp(-tt*12)*np.sin(2*np.pi*(f*tt-80*tt**2)))
    def bell(t0,f,g): tt=np.arange(int(1.2*sr))/sr; put(t0,g*np.exp(-tt*4)*(np.sin(2*np.pi*f*tt)+.4*np.sin(2*np.pi*2.01*f*tt)))
    def fire(t0,d,g): n=int(d*sr); w=np.cumsum(rng.normal(size=n)); w-=np.convolve(w,np.ones(900)/900,'same'); w/=np.abs(w).max(); put(t0,g*w*np.sin(np.pi*np.linspace(.02,1,n))**.7+g*.7*(rng.random(n)>.9993)*rng.normal(size=n))
    def crack(t0,g): tt=np.arange(int(.16*sr))/sr; put(t0,g*(np.exp(-tt*60)*np.sin(2*np.pi*930*tt)+.7*np.exp(-tt*45)*np.sin(2*np.pi*410*tt)+.4*np.exp(-tt*160)*rng.normal(size=len(tt))))   # bat on ball
    fire(0,1.25,.5); crack(1.12,.5); whoosh(GO-.1,1.1,1.0); thud(GO+.85,.35); whoosh(NEAR-.05,1.1,.9)
    for j,n in enumerate(('earth','mercury','venus','mars')): bell({'earth':NEAR+.5}.get(n,INNER[n]+.05),(523.3,587.3,659.3,784)[j],.12)
    whoosh(st('jupiter')-.1,1.0,1.1); thud(st('jupiter')+.75,.5); whoosh(HALF-.05,.9,.8); whoosh(st('saturn')-.1,.9,1.0); thud(st('saturn')+.65,.5)
    whoosh(st('outer')-.05,1.5,1.3); bell(st('outer')+.8,659.3,.12); bell(NEP,784,.12); whoosh(st('star')+.4,CUT-st('star')-.3,1.1); whoosh(CUT-.25,.7,1.5); thud(CUT+.05,.45,70)
    tt=np.arange(int(1.4*sr))/sr; put(STARS,.07*np.sin(2*np.pi*(300*tt+260*tt**2))*np.minimum(1,tt/.1)*np.minimum(1,(1.4-tt)/.2))
    thud(at('city','Kochi')+.02,.6,80)
    for j,f in enumerate((523.3,622.3,784)): bell(KM+j*.1,f,.13)
    whoosh(BACK-.45,1.4,1.5); fire(DUR-.75,.75,.45)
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
