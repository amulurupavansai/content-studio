import json, math, re, subprocess, sys, numpy as np
from multiprocessing import Process
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1080,1920,30; BASE=1330
T=json.load(open('timing.json')); L={l['key']:l for l in T['lines']}; DUR=T['dur']; NF=int(round(DUR*FPS))
M=json.load(open('sprites/meta.json')); SP={k:Image.open(f'sprites/{k}.png').convert('RGBA') for k in M}
_b=SP['burj_ns']; _r,_g,_bl,_al=_b.split(); SP['burj_ns']=Image.merge('RGBA',(_r.point(lambda v:min(255,int(v*1.15))),_g.point(lambda v:int(v*.80)),_bl.point(lambda v:int(v*.25)),_al))
I='/usr/share/fonts/opentype/inter/Inter-%s.otf'; font=lambda n,s: ImageFont.truetype(I%n,s)
FC,FL,FN,FT,FS=font('ExtraBold',72),font('Bold',44),font('ExtraBold',104),font('SemiBold',30),font('Medium' if False else 'SemiBold',28)
ss=lambda x:(lambda v:v*v*(3-2*v))(min(1,max(0,x))); lerp=lambda a,b,u:a+(b-a)*u; mixc=lambda a,b,u:tuple(lerp(p,q,u) for p,q in zip(a,b))
st=lambda k:L[k]['start']; en=lambda k:L[k]['end']
def at(key,frag):   # time a phrase is spoken, estimated from its position in the line
    l=L[key]; i=l['text'].index(frag); return lerp(l['start'],l['end'],i/len(l['text']))
bj=(1480,480)
V=[(0,*bj),(en('burj0')-.45,1390,480),(st('qutub')+.8,172,-95),(en('qutub'),162,-95),(st('eiffel')+.8,740,70),(en('eiffel'),710,70),(st('burj')+1,1840,340),(en('burj')-.1,1780,340),
   (st('everest')+2.2,21000,2600),(en('everest')+.1,20300,2600),(st('olympus')+3,53000,8300),(en('olympus'),51000,8300),(DUR-1.15,46000,7600),(DUR,*bj)]
def view(t):
    for (a,h0,x0),(b,h1,x1) in zip(V,V[1:]):
        if t<=b:
            u=ss((t-a)/(b-a)) if b>a else 1; h=math.exp(lerp(math.log(h0),math.log(h1),u))
            return h, (lerp(x0,x1,(h-h0)/(h1-h0)) if abs(h1/h0-1)>.3 else lerp(x0,x1,u))
    return V[-1][1:]
def pop(t,t0,d=.75):
    u=(t-t0)/d
    if u<=0: return 0
    if u>=1: return 1
    return 1-math.exp(-6*u)*math.cos(9*u)*(1-u)
gone=lambda t:1-ss((t-(DUR-1.1))/.55)
tQ=at('burj','Stack eleven'); tB=at('everest',"That's more"); tO=st('olympus')+1.6; tE=st('everest')+.9; tS=st('speck')+.5
yy=np.linspace(0,1,H)[:,None]
def bgimg(t,h):
    m=ss((t-st('olympus'))/1.5)*gone(t); hz=BASE-.055*H
    a=np.array(mixc((26,86,172),(58,26,28),m)); b=np.array(mixc((196,224,242),(222,158,116),m)); c=np.array(mixc((112,146,92),(166,88,54),m)); d=np.array(mixc((58,92,58),(92,42,28),m))
    y=yy*H; s=a+(b-a)*np.clip(y/hz,0,1)**1.3; g=c+(d-c)*np.clip((y-hz)/(H-hz),0,1)
    k=np.clip((y-hz)/3+.5,0,1); return Image.fromarray(np.repeat((s*(1-k)+g*k)[:,None,:],W,1).astype(np.uint8))
def draw(im,k,h,x,sy=1,X=None,z=0,fade=1):
    if sy<=.002: return
    m=M[k]; s=H/h; X=m['x'] if X is None else X; sp=SP[k]
    x0=(X-m['l']-x)*s+W/2; x1=(X+m['r']-x)*s+W/2; y0=BASE-(m['yoff']+z+m['u']*sy)*s; y1=BASE-(m['yoff']+z-m['d']*sy)*s
    if x1-x0<2 or y1-y0<2: return
    a0,b0=max(0,math.floor(x0)),max(0,math.floor(y0)); a1,b1=min(W,math.ceil(x1)),min(H,math.ceil(y1))
    if a1<=a0 or b1<=b0: return
    fx,fy=sp.width/(x1-x0),sp.height/(y1-y0); bx=[(a0-x0)*fx,(b0-y0)*fy,(a1-x0)*fx,(b1-y0)*fy]
    bx=[max(0,bx[0]),max(0,bx[1]),min(sp.width,bx[2]),min(sp.height,bx[3])]
    if bx[2]-bx[0]<.5 or bx[3]-bx[1]<.5: return
    r=sp.resize((a1-a0,b1-b0),Image.BILINEAR,box=bx)
    if fade<1: r.putalpha(r.getchannel('A').point(lambda v:int(v*fade)))
    im.paste(r,(a0,b0),r)
def txt(d,xy,s,f,fill,sw=0,anchor='mm',sc=(10,18,34)): d.text(xy,s,font=f,fill=fill,anchor=anchor,stroke_width=sw,stroke_fill=sc)
caps=[]
for l in T['lines']:
    ch=[];cur=[]
    for w in l['text'].split():
        cur.append(w)
        if len(cur)>=4 or re.search(r'[.,:?!]$',w) or len(' '.join(cur))>17: ch.append(' '.join(cur));cur=[]
    if cur: ch.append(' '.join(cur))
    wt=[len(c)+(5 if c[-1] in '.?!' else 2) for c in ch]; tot=sum(wt); t=l['start']
    for c,wv in zip(ch,wt): e=t+(l['end']-l['start'])*wv/tot; caps.append((t,e,c)); t=e
LAB=[('qutub','QUTUB MINAR',72.5,-95,0,st('qutub')+.7,en('qutub')+.1),('eiffel','EIFFEL TOWER',330,150,0,st('eiffel')+.5,en('eiffel')+.1),('burj','BURJ KHALIFA',828,480,0,st('burj')+.6,en('burj')+.1),
     ('everest','MOUNT EVEREST',8849,2600,0,tE+.7,en('everest')+.1),('olympus','OLYMPUS MONS, MARS',21900,9000,0,tO+.8,en('olympus')+.1)]
def fmt(k,v): return f'{v:.1f} m' if k=='qutub' else (f'{v/1000:.1f} km' if k=='olympus' else f'{int(round(v)):,} m')
def frame(i):
    t=i/FPS; h,x=view(t); s=H/h; im=bgimg(t,h); g=gone(t)
    draw(im,'olympus',h,x,pop(t,tO,1.3)*g); draw(im,'everest',h,x,pop(t,tE,1.1)*g)
    draw(im,'eiffel',h,x,pop(t,st('eiffel')+.05)*g); draw(im,'qutub',h,x)
    n=0
    if tQ<t<st('everest')+.7:
        for j in range(11):
            p=pop(t,tQ+j*.13,.3)
            if p>0: draw(im,'qutub_ns',h,x,min(p,1),X=318,z=72.5*j)
    draw(im,'burj',h,x)
    if tB<t<st('olympus')+1.2:
        for j in range(1,10):
            if t>tB+j*.13: draw(im,'burj_ns',h,x,min(1,pop(t,tB+j*.13,.3)),z=828*j)
    d=ImageDraw.Draw(im,'RGBA')
    # height ruler on the left edge
    raw=h/5.2; e=10**math.floor(math.log10(raw)); step=min((q*e for q in(1,2,5,10)),key=lambda q:abs(math.log(q/raw)))
    for j in range(1,12):
        y=BASE-step*j*s
        if y<150: break
        v=step*j; d.line((0,y,34,y),fill=(255,255,255,190),width=4); txt(d,(46,y),f'{v/1000:g} km' if v>=1000 else f'{v:g} m',FT,(255,255,255,215),2,'lm',(10,18,34,120))
    for k,name,val,X,_,a,b in LAB:
        if a<=t<=b:
            u=ss((t-a)/.6); al=int(255*min(1,(t-a)/.2,(b-t)/.15+.01)); px=min(W-300,max(330,(X-x)*s+W/2)); py=max(250,BASE-(M[k]['yoff']+val)*s-120)
            txt(d,(px,py-62),name,FL,(255,255,255,al),4,sc=(10,18,34,al)); txt(d,(px,py+20),fmt(k,val*u),FN,(255,205,64,al),6,sc=(10,18,34,al))
    if tS<t<DUR-.9:
        px,py=(480-x)*s+W/2,BASE-414*s; r=62+10*math.sin((t-tS)*7); d.ellipse((px-r,py-r,px+r,py+r),outline=(255,205,64,255),width=8)
        txt(d,(px+20,py-150),'Burj Khalifa',FL,(255,205,64),4); d.line((px,py-r,px+10,py-122),fill=(255,205,64,255),width=5)
    if st('everest')+1.6<t<DUR-1: txt(d,(W/2,1712),'Heights to scale. Mountain widths are not.',FS,(255,255,255,200),2,sc=(10,18,34,140))
    for a,b,c in caps:
        if a<=t<b:
            k=.86+.14*min(1,(t-a)/.09); f=FC if k>.99 else font('ExtraBold',int(72*k)); hot=bool(re.search(r'\d|eleven|ten |tallest|speck',c)); txt(d,(W/2,1540),c,f,(255,205,64) if hot else (255,255,255),8)
    return im
def work(a,b,n):
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',f'part{n}.mp4'],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); sys.exit(p.wait())
def sound():
    import soundfile as sf
    sr=48000; N=int(DUR*sr); t=np.arange(N)/sr; rng=np.random.default_rng(3); o=np.zeros(N)
    ch=[(110,164.8,220,261.6),(87.3,174.6,220,261.6),(130.8,196,261.6,329.6),(98,146.8,196,246.9)]; bar=DUR/8
    for i in range(8):
        a=int(i*bar*sr); b=min(N,int((i+1.15)*bar*sr)); tt=t[a:b]-t[a]; env=np.minimum(1,tt/.5)*np.minimum(1,(tt[-1]-tt)/.6)
        for j,f in enumerate(ch[i%4]): o[a:b]+=env*.10*(np.sin(2*np.pi*f*tt)+.35*np.sin(2*np.pi*f*2.003*tt)+.12*np.sin(2*np.pi*3*f*tt))/(1+.3*j)
    beat=bar/4 if bar/4<.9 else bar/8
    for i in range(int(DUR/beat)):
        a=int(i*beat*sr); n=min(N-a,int(.3*sr)); tt=np.arange(n)/sr; f=ch[int(i*beat/bar)%4][(i*3)%4]*2; o[a:a+n]+=.09*np.exp(-tt*13)*np.sin(2*np.pi*f*tt)
    def whoosh(t0,d,g):
        a=int(t0*sr); n=min(N-a,int(d*sr)); w=rng.normal(size=n); w=np.convolve(w,np.ones(40)/40,'same'); u=np.linspace(0,1,n); o[a:a+n]+=g*w*np.sin(np.pi*u)**2
    def thud(t0,g):
        a=int(t0*sr); n=min(N-a,int(.35*sr)); tt=np.arange(n)/sr; o[a:a+n]+=g*np.exp(-tt*14)*np.sin(2*np.pi*(95*tt-90*tt**2))
    for a in ('qutub','eiffel','burj','everest','olympus'): whoosh(st(a)-.1,1.1,.9)
    whoosh(DUR-1.15,1.1,1.1)
    for a in (st('eiffel')+.1,tE+.1,tO+.1): thud(a,.5)
    for j in range(11): thud(tQ+j*.13,.16)
    for j in range(1,10): thud(tB+j*.13,.16)
    sf.write('bed.wav',o/np.abs(o).max()*.7,sr)
if __name__=='__main__':
    if sys.argv[1]=='sheet':
        im=Image.new('RGB',(5*324,2*576))
        for j,t in enumerate(map(float,sys.argv[2:])): im.paste(frame(int(t*FPS)).resize((324,576)),((j%5)*324,(j//5)*576))
        im.save('sheet3.png')
    else:
        sound(); q=[round(NF*j/4) for j in range(5)]; ps=[Process(target=work,args=(q[j],q[j+1],j)) for j in range(4)]
        [p.start() for p in ps]; [p.join() for p in ps]; assert all(p.exitcode==0 for p in ps)
        open('parts.txt','w').write(''.join(f"file 'part{j}.mp4'\n" for j in range(4)))
        subprocess.check_call(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i','parts.txt','-i','voice.wav','-i','bed.wav','-filter_complex',
          '[1:a]aresample=48000,volume=1.6,asplit[v][k];[2:a]volume=.30[b];[b][k]sidechaincompress=threshold=.03:ratio=5:attack=20:release=300[d];[v][d]amix=2:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=11,volume=2.6dB,alimiter=limit=0.84:level=0,aformat=channel_layouts=stereo[a]',
          '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-t',f'{DUR:.3f}','-movflags','+faststart','tallest.mp4'])
