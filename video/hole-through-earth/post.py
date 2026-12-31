# python post.py <work folder> full | sheet <t> [<t> ...]
# Lays the live time/speed/depth/gravity panel, labels, captions, voice and sound over the Blender render (render.mp4).
import json, math, re, subprocess, sys, numpy as np
from multiprocessing import Process
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
WORK=sys.argv[1]; W,H,FPS=1080,1920,30
T=json.load(open(WORK+'/timing.json')); L={l['key']:l for l in T['lines']}; DUR=T['dur']; TK=json.load(open(WORK+'/track.json')); TR=TK['rows']; NF=len(TR); JUMP,FLIP,STOP=TK['jump'],TK['flip'],TK['stop']
I='/usr/share/fonts/opentype/inter/Inter-%s.otf'; font=lambda n,s: ImageFont.truetype(I%n,s)
FC,FL,FT,FV,FB,FS,FH=font('ExtraBold',74),font('ExtraBold',42),font('ExtraBold',124),font('ExtraBold',56),font('SemiBold',34),font('SemiBold',27),font('ExtraBold',72)
GOLD,WHITE,RED,GREEN,INK,CYAN,GREY=(255,205,64),(255,255,255),(255,72,60),(96,232,140),(6,10,24),(120,226,255),(190,204,226)
ss=lambda x:(lambda v:v*v*(3-2*v))(min(1,max(0,x))); lerp=lambda a,b,u:a+(b-a)*u
st=lambda k:L[k]['start']; en=lambda k:L[k]['end']
def at(key,frag): l=L[key]; return l['start']+(l['end']-l['start'])*l['text'].index(frag)/len(l['text'])
LAYERS=[(24.4,'CRUST',(226,196,170)),(670,'UPPER MANTLE',(255,140,96)),(2891,'LOWER MANTLE',(255,128,56)),(5149.5,'LIQUID OUTER CORE',(255,186,70)),(6372,'SOLID INNER CORE',(255,232,164))]
layer=lambda d: next((n,c) for lim,n,c in LAYERS if d<=lim)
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
def bloom(im):                                    # soft glow around the brightest parts
    s=im.resize((135,240),Image.BILINEAR).point([max(0,int((v-150)*1.15)) for v in range(256)]*3).filter(ImageFilter.GaussianBlur(7)).resize((W,H),Image.BICUBIC); return ImageChops.screen(im,s.point([int(v*.42) for v in range(256)]*3))
def panel(d,r,a):
    q=lambda c,k=1:(*c,int(a*k)); d.rounded_rectangle((32,176,1048,438),26,fill=(*INK,int(a*.78)),outline=(120,226,255,int(a*.35)),width=2); put=lambda x,y,s,f,c,an,k=1: d.text((x,y),s,font=f,fill=q(c,k),anchor=an)
    m=round(r['tau']); name,col=layer(r['depth']) if r['depth']>=.05 else ('SURFACE',GREEN)
    for x,an,lab,val,sub in ((62,'lm','TIME',f'{m//60:02d}:{m%60:02d}','min : sec'),(530,'mm','SPEED',f"{r['speed']:,.0f} km/h",f"{r['speed']/1.609344:,.0f} mph"),(1018,'rm','DEPTH',f"{r['depth']:,.1f} km" if r['depth']<100 else f"{r['depth']:,.0f} km",f"{r['depth']/1.609344:,.1f} miles" if r['depth']<100 else f"{r['depth']/1.609344:,.0f} miles")):
        put(x,205,lab,FS,CYAN,an); put(x,252,val,FV,WHITE,an); put(x,299,sub,FS,GREY,an)
    d.line((62,328,1018,328),fill=q(CYAN,.3),width=2); put(62,360,name,FB,col,'lm'); g=round(r['g']*100); put(1018,360,f'GRAVITY {g}% of surface',FB,GOLD if g>100 else (CYAN if g<=1 else WHITE),'rm')
    put(540,408,'Assumes no air and a pole-to-pole tunnel. Capsule not to scale.',FS,GREY,'mm')
def overlay(im,i):
    t=i/FPS; r=TR[i]; im=bloom(im); s=H/r['h']; d=ImageDraw.Draw(im,'RGBA'); cx,cy=r['cap']
    # hook
    a=int(255*max(0,min(1,(JUMP+.55-t)/.15)))
    if a: k=1+.05*math.sin(min(1,t/.35)*math.pi); f=font('ExtraBold',int(116*k)); txt(d,(W/2,238),'WHAT IF YOU',f,WHITE,9,a=a); txt(d,(W/2,358),'JUMPED IN?',f,GOLD,9,a=a)
    a=int(255*fade(t,JUMP+.6,DUR-.45,.25,.25))
    if a: panel(d,r,a)
    # how deep people have drilled
    k0=at('kola',"you're")-.55; a=int(255*fade(t,k0,en('kola')+.2))
    if a:
        x=cx+104; y0=max(r['north'][1],446); y1=lerp(y0,r['kola'][1],ss((t-k0)/.5)); d.line((x,y0,x,y1),fill=(*INK,a),width=17); d.line((x,y0,x,y1),fill=(*GOLD,a),width=9); d.polygon([(x-15,y1-4),(x+15,y1-4),(x,y1+24)],fill=(*GOLD,a),outline=(*INK,a))
        if t>k0+.35: txt(d,(x+32,y1-50),'12,262 m',FL,GOLD,a=a,anchor='lm'); txt(d,(x+32,y1-4),'KOLA BOREHOLE',FB,WHITE,4,'lm',a); txt(d,(x+32,y1+36),'deepest ever drilled',FS,WHITE,4,'lm',a)
    # layer boundaries as they pass
    if en('kola')<t<FLIP:
        for n,dy,l1,l2 in (('tz',70,'LOWER MANTLE','from 670 km down'),('cmb',112,'LIQUID OUTER CORE','from 2,891 km down'),('icb',150,'SOLID INNER CORE','from 5,150 km down')):
            y=r[n][1]+dy; a=int(255*max(0,min(1,(y-480)/50,(1440-y)/60)))
            if a and r['h']<6000: txt(d,(cx-64,y),l1,FL,WHITE,a=a,anchor='rm'); txt(d,(cx-64,y+44),l2,FB,WHITE,5,'rm',a)
    # callouts
    def call(t0,t1,l1,l2,col,y=1235):
        a=int(255*fade(t,t0,t1,.12))
        if a: k=.8+.2*ss((t-t0)/.14); txt(d,(W/2,y),l1,font('ExtraBold',int(72*k)),col,8,a=a); txt(d,(W/2,y+66),l2,FB,WHITE,5,a=a)
    call(at('outer','gravity'),en('outer')+.1,'STRONGER GRAVITY','up to 9% more than on the ground',GOLD)
    call(at('centre','Gravity'),at('centre','but')+.1,'ZERO GRAVITY','the pull cancels out on every side',CYAN)
    call(at('centre','35,000'),FLIP+.1,'35,700 km/h','faster than the Space Station (28,000)',GOLD)
    # why only pole to pole
    a=int(255*fade(t,st('wall')+.2,st('out')-.05))
    if a: txt(d,(640,max(472,r['south'][1]-30)),'SOUTH POLE',FB,WHITE,5,'lm',a); txt(d,(640,min(1452,r['north'][1]-6)),'NORTH POLE',FB,WHITE,5,'lm',a)
    t2=at('wall','Anywhere')-.1; a=int(255*fade(t,t2,st('out')+.05))
    if a:
        ex,ey=r['centre']; R=6371*s; u=ss((t-t2)/.45); x0=ex-R; x1=lerp(x0,ex+R,u); hw=27; d.rectangle((x0,ey-hw,x1,ey+hw),fill=(*INK,int(a*.82)))
        for q in (-hw,hw): d.line((x0,ey+q,x1,ey+q),fill=(*WHITE,a),width=5)
        v=min(1,max(0,(t-t2-.45)/1.5)); bx=x0+R*.5*v**1.6; by=ey-(hw-13)*v**2.4; hit=v>=1
        for j in range(12): w=v*j/12; d.ellipse((x0+R*.5*w**1.6-4,ey-(hw-13)*w**2.4-4,x0+R*.5*w**1.6+4,ey-(hw-13)*w**2.4+4),fill=(*RED,int(a*.8)))
        d.ellipse((bx-14,by-14,bx+14,by+14),fill=(*(RED if hit else WHITE),a),outline=(*INK,a),width=3)
        if hit:
            q=26+10*math.sin((t-t2)*16)
            for j in range(8): c,z=math.cos(j*math.pi/4),math.sin(j*math.pi/4); d.line((bx+c*q*.7,by-10+z*q*.7,bx+c*q*1.35,by-10+z*q*1.35),fill=(*RED,a),width=7)
        txt(d,(W/2,ey+82),'ANY OTHER TUNNEL',FL,WHITE,6,a=a); txt(d,(W/2,ey+128),"Earth's spin drives you into the wall",FB,GOLD,5,a=a)
    # the far side
    a=int(255*fade(t,STOP-.25,DUR-.75))
    if a: txt(d,(W/2,cy-150),'SOUTH POLE',FH,WHITE,8,a=a); txt(d,(W/2,cy-88),'speed: zero',FB,GOLD,5,a=a)
    for p,q,c in caps:
        if p<=t<q:
            k=.86+.14*min(1,(t-p)/.09); f=FC if k>.99 else font('ExtraBold',int(74*k)); hot=bool(re.search(r"\d|Jump in|deeper|stronger|zero|pole to pole|the wall|South Pole",c)); txt(d,(W/2,1545),c,f,GOLD if hot else WHITE,9)
    return im
def work(a,b,n):
    r=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{a/FPS:.6f}','-i',WORK+'/render.mp4','-frames:v',str(b-a),'-f','rawvideo','-pix_fmt','rgb24','-threads','1','-'],stdout=subprocess.PIPE)
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',f'{WORK}/post{n}.mp4'],stdin=subprocess.PIPE)
    for i in range(a,b): q=r.stdout.read(W*H*3); assert len(q)==W*H*3,i; p.stdin.write(overlay(Image.frombytes('RGB',(W,H),q),i).tobytes())
    p.stdin.close(); sys.exit(p.wait())
def sound():
    import soundfile as sf
    sr=48000; N=int(DUR*sr); t=np.arange(N)/sr; rng=np.random.default_rng(7); o=np.zeros(N)
    ch=[(55,164.8,220,261.6),(65.4,164.8,196,246.9),(49,146.8,196,246.9),(58.3,146.8,220,293.7)]; bar=DUR/8
    for i in range(8):
        a=int(i*bar*sr); b=min(N,int((i+1.2)*bar*sr)); tt=t[a:b]-t[a]; env=np.minimum(1,tt/.7)*np.minimum(1,(tt[-1]-tt)/.8)
        for j,f in enumerate(ch[i%4]): o[a:b]+=env*.10*(np.sin(2*np.pi*f*tt+.6*np.sin(2*np.pi*.21*tt))+.3*np.sin(2*np.pi*f*2.004*tt)+.1*np.sin(2*np.pi*3*f*tt))/(1+.25*j)
    sp=np.interp(t,np.arange(NF)/FPS,[r['speed'] for r in TR])/35708; beat=bar/8   # pulse and wind both follow the capsule's real speed
    for i in range(int(DUR/beat)):
        a=int(i*beat*sr); n=min(N-a,int(.4*sr)); tt=np.arange(n)/sr; f=ch[int(i*beat/bar)%4][(i*3)%4]*2; o[a:a+n]+=(.04+.05*sp[a])*np.exp(-tt*10)*np.sin(2*np.pi*f*tt)
    nz=rng.normal(size=N); lo=np.convolve(nz,np.ones(160)/160,'same')*12.6; hi=np.convolve(nz,np.ones(24)/24,'same')*4.9; o+=.045*sp*lo+.03*sp**2*hi; o+=.10*sp*np.sin(2*np.pi*np.cumsum(38+34*sp)/sr)
    def put(t0,x): a=max(0,int(t0*sr)); n=min(N-a,len(x)); o[a:a+n]+=x[:n]
    def whoosh(t0,d,g): n=int(d*sr); w=np.convolve(rng.normal(size=n),np.ones(40)/40,'same'); put(t0,g*w*np.sin(np.pi*np.linspace(0,1,n))**2)
    def thud(t0,g,f=95): tt=np.arange(int(.4*sr))/sr; put(t0,g*np.exp(-tt*12)*np.sin(2*np.pi*(f*tt-80*tt**2)))
    def bell(t0,f,g): tt=np.arange(int(1.2*sr))/sr; put(t0,g*np.exp(-tt*4)*(np.sin(2*np.pi*f*tt)+.4*np.sin(2*np.pi*2.01*f*tt)))
    first=lambda d: next(i for i,r in enumerate(TR) if r['depth']>=d)/FPS
    whoosh(0,.7,.5); whoosh(JUMP-.55,1.5,1.2); thud(JUMP,.5); thud(first(12.262),.45); bell(first(12.262),880,.10); whoosh(st('mantle')-.1,1.4,.9)
    for q in (670,2891,5149.5): thud(first(q),.6,70); whoosh(first(q)-.3,.7,.6)
    for j,f in enumerate((523.3,659.3,784)): bell(at('centre','The centre')+.2+j*.11,f,.12)
    bell(at('centre','Gravity'),1046.5,.08); whoosh(FLIP-.1,1.6,1.1); whoosh(st('wall')-.2,.8,.5); thud(at('wall','Anywhere')+1.85,.7,110); whoosh(st('out')-.3,1.1,.7)
    for j,f in enumerate((784,659.3,523.3)): bell(STOP+j*.11,f,.11)
    whoosh(DUR-1.3,1.3,1.1); sf.write(WORK+'/bed.wav',o/np.abs(o).max()*.7,sr)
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
