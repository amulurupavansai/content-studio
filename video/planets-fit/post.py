# python post.py <work folder> full | sheet <t> [<t> ...]
# Lays labels, the "gap left" counter, captions, voice and sound over the Blender render (render.mp4).
import json, math, re, subprocess, sys, numpy as np
from multiprocessing import Process
from PIL import Image, ImageDraw, ImageFont
WORK=sys.argv[1]; W,H,FPS=1080,1920,30
T=json.load(open(WORK+'/timing.json')); L={l['key']:l for l in T['lines']}; DUR=T['dur']; TR=json.load(open(WORK+'/track.json')); NF=len(TR)
I='/usr/share/fonts/opentype/inter/Inter-%s.otf'; font=lambda n,s: ImageFont.truetype(I%n,s)
FC,FL,FN,FB,FS=font('ExtraBold',74),font('Bold',40),font('ExtraBold',84),font('SemiBold',34),font('SemiBold',26)
GOLD,WHITE,RED,GREEN,INK,CYAN=(255,205,64),(255,255,255),(255,84,72),(96,232,140),(6,10,24),(120,220,255)
ss=lambda x:(lambda v:v*v*(3-2*v))(min(1,max(0,x))); lerp=lambda a,b,u:a+(b-a)*u
st=lambda k:L[k]['start']; en=lambda k:L[k]['end']
def at(key,frag): l=L[key]; return l['start']+(l['end']-l['start'])*l['text'].index(frag)/len(l['text'])
D=dict(mercury=4879.4,venus=12103.6,mars=6779,jupiter=139822,saturn=116464,uranus=50724,neptune=49244); ORDER=list(D)
GAP=384400-(12742+3474.8)/2; FAR=405000-(12742+3474.8)/2
LAND={'mercury':st('small')+.3,'venus':at('small','Venus')+.3,'mars':at('small','Mars')+.3,'jupiter':st('jupiter')+.25,'saturn':st('rest')+.3,'uranus':at('rest','Uranus')+.3,'neptune':at('rest','Neptune')+.35}
E2=at('fit','one more')+.3; DRIFT=at('orbit','it drifts'); OUT=DUR-1.05
def gap(t):
    if t>=DRIFT:
        g=lerp(GAP,FAR,ss((t-DRIFT)/(en('orbit')-DRIFT-.1)))-sum(D.values()); return g-12742*ss((t-E2)/.35)
    return GAP-sum(d*ss((t-LAND[n])/.35) for n,d in D.items())
def txt(d,xy,s,f,fill,sw=5,anchor='mm',a=255): d.text(xy,s,font=f,fill=(*fill,a),anchor=anchor,stroke_width=sw,stroke_fill=(*INK,a))
def fade(t,a,b,i=.2,o=.15): return max(0,min(1,(t-a)/i,(b-t)/o))
caps=[]
for l in T['lines']:
    ch=[];cur=[]
    for w in l['text'].split():
        if cur and len(' '.join(cur+[w]))>21: ch.append(' '.join(cur));cur=[]
        cur.append(w)
        if len(cur)>=4 or re.search(r'[.,:?!]$',w) or len(' '.join(cur))>17: ch.append(' '.join(cur));cur=[]
    if cur: ch.append(' '.join(cur))
    wt=[len(c)+(5 if c[-1] in '.?!' else 2) for c in ch]; tot=sum(wt); t=l['start']
    for c,wv in zip(ch,wt): e=t+(l['end']-l['start'])*wv/tot; caps.append((t,e,c)); t=e
def dash(d,x,y0,y1,col,a,on=16,off=12,w=5):
    y=min(y0,y1)
    while y<max(y0,y1): d.line((x,y,x,min(y+on,max(y0,y1))),fill=(*col,a),width=w); y+=on+off
def bracket(d,x,y0,y1,col,a):
    d.line((x,y0,x,y1),fill=(*col,a),width=6)
    for y in (y0,y1): d.line((x-18,y,x+18,y),fill=(*col,a),width=6)
def overlay(im,i):
    t=i/FPS; r=TR[i]; s=H/r['h']; d=ImageDraw.Draw(im,'RGBA'); P=lambda n: r[n][:2]
    # hook: where the Moon is, and how far
    hs=at('hook','between')+1.25
    a=int(255*fade(t,hs,st('small')+.1))
    if a:
        ex,ey=P('earth'); mx,my=P('moon'); dash(d,ex,my+34,lerp(my+34,ey-36,ss((t-hs)/.5)),WHITE,int(a*.65)); d.ellipse((mx-26,my-26,mx+26,my+26),outline=(*GOLD,a),width=5)
        txt(d,(mx+46,my),'MOON',FL,WHITE,a=a,anchor='lm'); txt(d,(ex+46,ey),'EARTH',FL,WHITE,a=a,anchor='lm'); txt(d,(W/2,(ey+my)/2),'384,400 km',FN,GOLD,12,a=a)
    # planet names as they arrive
    ends=dict(mercury=st('jupiter'),venus=st('jupiter'),mars=st('jupiter'),jupiter=st('rest')+.1,saturn=at('rest','Uranus')+.1,uranus=at('rest','Neptune')+.1,neptune=st('short')+.1)
    for n in ORDER:
        a=int(255*fade(t,LAND[n]-.05,ends[n]))
        if not a: continue
        x,y=P(n); R=D[n]/2*s
        if n in('jupiter','saturn'): txt(d,(W/2,y-22),n.upper(),FN,WHITE,6,a=a); txt(d,(W/2,y+48),f'{D[n]:,.0f} km wide',FL,GOLD,a=a)
        else: x1=x+R+24; txt(d,(x1,y-20),n.upper(),FL,WHITE,a=a,anchor='lm'); txt(d,(x1,y+20),f'{D[n]:,.0f} km',FB,GOLD,4,'lm',a)
    # counter
    a=int(255*fade(t,st('small')-.1,OUT)*(1-fade(t,st('why')+.6,DRIFT,.2,.2)))   # hidden while the two measuring lines are up
    if a:
        g=gap(t); col=RED if g<0 else (GREEN if t>=DRIFT else WHITE); txt(d,(56,262),'GAP LEFT' if g>=0 else 'TOO LONG BY',FB,WHITE,4,'lm',a); txt(d,(56,328),f'{abs(g):,.0f} km' if t<st('short') or t>=DRIFT else '3,724 km',font('ExtraBold',64),col,6,'lm',a)
    # the clash
    a=int(255*fade(t,st('short')+.35,en('short')+.25))
    if a:
        x,y=P('moon'); R=max(40,1737*s*1.5)*(1+.06*math.sin(t*14)); d.ellipse((x-R,y-R,x+R,y+R),outline=(*RED,a),width=9); txt(d,(x+R+22,y-6),'MOON',FL,WHITE,a=a,anchor='lm')
        if t<st('short')+1.6: txt(d,(W/2,1300),"DOESN'T FIT",font('ExtraBold',120),RED,9,a=a)
    # centre to centre, ground to ground
    ey=P('earth')[1]; my=P('moon')[1]; gy=P('ground')[1]; fy=P('moonface')[1]
    a=int(255*fade(t,st('why')+.8,DRIFT))
    if a: u=ss((t-st('why')-.8)/.6); bracket(d,120,ey,lerp(ey,my,u),GOLD,a); txt(d,(56,ey+44),'384,400 km',FL,GOLD,a=a,anchor='lm'); txt(d,(56,ey+88),'centre to centre',FB,WHITE,4,'lm',a)
    t2=at('why','Not from'); a=int(255*fade(t,t2,DRIFT))
    if a: u=ss((t-t2)/.5); bracket(d,960,gy,lerp(gy,fy,u),CYAN,a); txt(d,(1024,ey+44),'376,292 km',FL,CYAN,a=a,anchor='rm'); txt(d,(1024,ey+88),'ground to ground',FB,WHITE,4,'rm',a)
    # the Moon drifts out
    a=int(255*fade(t,DRIFT-.1,st('fit')+.5))
    if a: x,y=P('moon'); d.ellipse((x-26,y-26,x+26,y+26),outline=(*GOLD,a),width=5); txt(d,(x+44,y-14),'MOON',FL,WHITE,a=a,anchor='lm'); txt(d,(x+44,y+32),f"{r['moon_km']:,.0f} km",FL,GOLD,a=a,anchor='lm')
    a=int(255*fade(t,E2-.05,at('loop','Just once')+.1))
    if a: x,y=P('earth2'); R=6371*s; txt(d,(x+R+26,y-20),'SPARE EARTH',FL,WHITE,a=a,anchor='lm'); txt(d,(x+R+26,y+24),'still fits',FB,GREEN,4,'lm',a)
    if st('small')<t<DUR-1: txt(d,(W/2,1650),'Sizes and distances to scale. Average diameters.',FS,WHITE,2,a=170)
    for p,q,c in caps:
        if p<=t<q:
            k=.86+.14*min(1,(t-p)/.09); f=FC if k>.99 else font('ExtraBold',int(74*k)); hot=bool(re.search(r"\d|doesn't fit|all fit|one more|once a month",c)); txt(d,(W/2,1545),c,f,GOLD if hot else WHITE,8)
    return im
def work(a,b,n):
    r=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{a/FPS:.6f}','-i',WORK+'/render.mp4','-frames:v',str(b-a),'-f','rawvideo','-pix_fmt','rgb24','-threads','1','-'],stdout=subprocess.PIPE)
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',f'{WORK}/post{n}.mp4'],stdin=subprocess.PIPE)
    for i in range(a,b): q=r.stdout.read(W*H*3); assert len(q)==W*H*3,i; p.stdin.write(overlay(Image.frombytes('RGB',(W,H),q),i).tobytes())
    p.stdin.close(); sys.exit(p.wait())
def sound():
    import soundfile as sf
    sr=48000; N=int(DUR*sr); t=np.arange(N)/sr; rng=np.random.default_rng(5); o=np.zeros(N)
    ch=[(73.4,146.8,220,293.7),(58.3,174.6,233.1,293.7),(65.4,164.8,196,261.6),(55,164.8,220,277.2)]; bar=DUR/8
    for i in range(8):
        a=int(i*bar*sr); b=min(N,int((i+1.2)*bar*sr)); tt=t[a:b]-t[a]; env=np.minimum(1,tt/.7)*np.minimum(1,(tt[-1]-tt)/.8)
        for j,f in enumerate(ch[i%4]): o[a:b]+=env*.10*(np.sin(2*np.pi*f*tt+.6*np.sin(2*np.pi*.23*tt))+.3*np.sin(2*np.pi*f*2.004*tt)+.1*np.sin(2*np.pi*3*f*tt))/(1+.25*j)
    beat=bar/8
    for i in range(int(DUR/beat)):
        a=int(i*beat*sr); n=min(N-a,int(.4*sr)); tt=np.arange(n)/sr; f=ch[int(i*beat/bar)%4][(i*3)%4]*2; o[a:a+n]+=.06*np.exp(-tt*10)*np.sin(2*np.pi*f*tt)
    def put(t0,x): a=max(0,int(t0*sr)); n=min(N-a,len(x)); o[a:a+n]+=x[:n]
    def whoosh(t0,d,g): n=int(d*sr); w=np.convolve(rng.normal(size=n),np.ones(40)/40,'same'); put(t0,g*w*np.sin(np.pi*np.linspace(0,1,n))**2)
    def thud(t0,g,f=95): tt=np.arange(int(.4*sr))/sr; put(t0,g*np.exp(-tt*12)*np.sin(2*np.pi*(f*tt-80*tt**2)))
    def bell(t0,f,g): tt=np.arange(int(1.2*sr))/sr; put(t0,g*np.exp(-tt*4)*(np.sin(2*np.pi*f*tt)+.4*np.sin(2*np.pi*2.01*f*tt)))
    whoosh(at('hook','between')-.1,1.6,1.1)
    for n in ORDER: whoosh(LAND[n]-.4,.5,.7); thud(LAND[n]-.05,.22 if D[n]<20000 else .55)
    whoosh(st('short'),.7,.9); tt=np.arange(int(.55*sr))/sr; put(st('short')+.1,.22*np.sign(np.sin(2*np.pi*98*tt))*np.exp(-tt*5)); thud(st('short')+.1,.6,70)
    whoosh(st('why'),.9,.8); whoosh(DRIFT,1.6,.6)
    for j,f in enumerate((523.3,659.3,784)): bell(st('fit')+.15+j*.11,f,.13)
    whoosh(E2-.4,.5,.7); thud(E2-.05,.35); bell(E2,1046.5,.12); whoosh(DUR-1.1,1.05,1.2)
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
