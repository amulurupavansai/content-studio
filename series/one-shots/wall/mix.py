import sys,subprocess,numpy as np; sys.path.insert(0,'/home/user/content-studio/series/one-shots/wall')
from scipy.signal import butter,sosfilt,fftconvolve
from timeline import *
SR=48000; N=int((END+.05)*SR); rng=np.random.default_rng(4)
def rd(f,a=0,d=None,af=None):
    c=['ffmpeg','-v','error','-ss',str(a)]+(['-t',str(d)] if d else [])+['-i',f]+(['-af',af] if af else [])+['-ac','2','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(c,capture_output=True,check=True).stdout,'f4').reshape(-1,2).astype('f8')
def flt(x,f,k): return sosfilt(butter(2,f,k,fs=SR,output='sos'),x,axis=0)
lp=lambda x,f:flt(x,f,'low'); hp=lambda x,f:flt(x,f,'high')
def fade(x,i=.005,o=.05):
    x=x.copy(); a,b=int(i*SR),int(o*SR)
    if a: x[:a]*=np.linspace(0,1,a)[:,None]
    if b: x[-b:]*=np.linspace(1,0,b)[:,None]
    return x
def norm(x,pk=1): return x*pk/(np.abs(x).max()+1e-9)
def pan(x,p): m=x.mean(1); th=(p+1)*np.pi/4; return np.stack([m*np.cos(th),m*np.sin(th)],1)*1.3*.55+x*.45
def rate(x,r): i=np.arange(0,len(x)-1,r); j=i.astype(int); k=(i-j)[:,None]; return x[j]*(1-k)+x[j+1]*k
bus={k:np.zeros((N,2)) for k in('fx','amb','mus')}
def put(x,at,g=1,p=None,b='fx'):
    if p is not None: x=pan(x,p)
    i=int(at*SR); 
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,N-i)]; bus[b][i:i+len(x)]+=x*g
def ir(sec,lo,hi,seed): r=np.random.default_rng(seed); n=int(sec*SR); return hp(lp(r.standard_normal((n,2)),hi),lo)*np.exp(-np.arange(n)/SR/(sec/5))[:,None]
def verb(x,irr,wet): y=np.stack([fftconvolve(x[:,c],irr[:,c]) for c in(0,1)],1); y*=np.abs(x).max()/(np.abs(y).max()+1e-9); z=np.zeros_like(y); z[:len(x)]=x; return z*(1-wet*.4)+y*wet
STREET=ir(.9,250,5000,1); BIG=ir(2.6,120,3500,2); STONE=ir(1.6,200,2600,3)
S=lambda n:'/root/wall/sfx/%s.wav'%n; R=lambda n:'/root/wall/real/%s.mp3'%n
# ---- building blocks: every big hit has a low body, a sharp middle and a tail of debris ----
ice=[norm(rd(R('ice1'),.55,.9)),norm(rd(R('ice1'),1.05,.9)),norm(rd(R('ice2'),.24,1.0)),norm(rd(R('ice3'),.1,.7))]; rockf=norm(rd(R('rock'),4.6,1.5)); rocks2=norm(rd(R('rock'),13.2,1.7)); grit=norm(rd(S('gravel'),.2,2.6)); boom=norm(rate(rd(R('dist'),0,4),.8)); frac=norm(rd(S('fracture')))
def crack(at,g=1,big=0,p=0,k=0):
    put(verb(fade(rate(ice[k%4],.72 if big else .9)),STREET,.3),at,.85*g,p); put(fade(frac),at,.55*g,p); put(fade(rockf,.002,.3),at+.03,.5*g,-p)
    put(hp(fade(grit,.05,1.2),900),at+.12,.22*g,p*.5)
    if big: put(verb(fade(lp(boom,300),.002,1),BIG,.3),at,1.1*g); put(fade(rocks2,.01,.5),at+.1,.6*g,.3)
def thud(at,g=1,p=0,r=1): put(verb(fade(rate(norm(rd(S('thud1' if int(at*7)%2 else 'thud2'))),r)),STREET,.25),at,.8*g,p); put(fade(lp(rate(boom,1.5),220),.002,.6)[:int(.7*SR)],at,.5*g,p)
def stonecreep(at,d,g=1,p=0): put(fade(hp(rate(norm(rd(R('rock'),15.0,min(6,d*1.3))),1.25),300),.15,.3)[:int(d*SR)],at,.42*g,p); [put(fade(rate(ice[i%4],1.3+.1*i)),at+d*(i+.3)/4,.25*g,p) for i in range(4)]
C=dict(zip('open town pete flash slam ever storm crack ear six back feet baker mayor every shout hit stop pop arms tall save work'.split(),CUTS))
w=lambda s,n=1:[a for x,a,b in WORDS if x.lower().strip('.,?!')==s][n-1]
# ---- ambience ----
def amb(f,a,t0,t1,g,af=None,i=.4,o=.4,f0=None): x=norm(rd(R(f),a,t1-t0,af)); put(fade(x,i,o),t0,g,None,'amb')
amb('sea',20,0,C['flash'],.10); amb('gulls',2,C['town'],C['flash'],.10); amb('rain',30,C['flash'],C['ever'],.16,None,.05,.5); amb('sea',60,C['ever'],C['storm'],.14)
amb('wind',20,C['storm']-.2,C['crack']+.15,.26,None,.3,.02); amb('rain',5,C['storm'],C['crack']+.15,.30,None,.3,.02); amb('cliff',290,C['storm'],C['crack']+.15,.30,None,1.5,.02)
amb('wind',30,C['ear'],C['back'],.16,'lowpass=f=260',.3,.1); amb('cliff',200,C['ear'],C['back'],.16,'lowpass=f=220',.3,.1)
amb('wind',32,C['back']-.05,C['hit'],.24,None,.08,.05); amb('rain',34,C['back'],C['hit'],.28,None,.08,.05); amb('cliff',288,C['back'],C['hit'],.34,None,3,.05)
amb('drops',0,C['stop']+.1,C['tall'],.30,None,.1,.6); amb('sea',100,C['pop'],END-1.9,.10,None,1,.3); amb('gulls',50,C['tall'],C['work'],.09,None,.5,.3)
# ---- opening: starts on the crack, no music ----
crack(.04,.95,1,-.2,0); put(fade(norm(rd(R('splash1'),.28,1.4)),.002,.5),w('cracked')+.02,.35,.2); crack(w('cracked'),.9,0,.25,2)
j=norm(rd(R('jet'),2,1.6)); put(fade(hp(j,500),.03,.35),w('cracked')+.05,.55,.1); put(fade(norm(rd(R('splash3'),.3,1.3)),.002,.6),w('cracked')+.35,.3,-.4)
put(fade(norm(rd(R('cork'),.94,.3)),.001,.1),w('cracked')+.04,.5,0)
# ---- Uncle Pete ----
put(fade(norm(rd(S('spring'),.3,1.1)),.02,.3),C['pete']+.25,.25,-.3); put(fade(norm(rd(R('purr'),1.1,2.6)),.2,.3),C['pete']+.5,.30,.45)
# ---- flashback ----
wv=norm(rd(R('splash2'),.05,3)); put(fade(norm(rd(S('braam'))),.01,.8),w('sea'),.45); crack(w('broke'),.8,1,.2,1); put(verb(fade(wv,.002,.8),BIG,.25),w('broke')+.05,.9,0); put(fade(norm(rd(R('bell'),2.0,1.9)),.001,.5),w('six'),.14,-.6); put(fade(norm(rd(R('bell'),4.0,1.9)),.001,.5),w('sea',1)+.1,.14,-.6)
thud(w('hole'),1.1,0,.85); put(fade(norm(rd(R('jet'),8,1.3)),.02,.9),C['slam'],.3,.1); stonecreep(w('said')+.2,2.0,.9,0)
put(fade(norm(rd(R('gulls'),51.4,1.1)),.03,.3),C['ever']+.75,.35,.35)
# ---- storm ----
put(fade(norm(rd(R('thunder1'),1.25,4.2)),.005,1),C['storm']+.35,.75,.3); put(verb(fade(norm(rd(R('bell'),6.0,1.9)),.001,.6),BIG,.4),w('church')-.1,.34,-.5); put(verb(fade(norm(rd(R('bell'),8.0,1.9)),.001,.6),BIG,.4),w('church')+.45,.28,-.5)
put(fade(norm(rd(S('riser'))),.3,.03),C['crack']-1.9,.22)
crack(w('crack'),1.25,1,0,3)
cutoff=w('crack')+.62
# ---- ear on the stone ----
hb=norm(rd(S('heart'),0,3.6)); [put(fade(lp(hb,160),.02,.2),t,.95,None) for t in np.arange(C['ear']+.3,C['back']-3.0,3.6)]
put(verb(fade(norm(rd(R('drops'),1.58,.5)),.001,.2),STONE,.7),w('heard')+.35,.30,.5)
# ---- back to back ----
put(fade(norm(rd(S('drag'))),.01,.2),C['back']+.35,.30,-.2); thud(w('next'),.55,.15,1.15); put(fade(norm(rd(R('thunder2'),3.3,1.8)),.01,.7),C['back']+.05,.5,-.4)
stonecreep(w('feet'),1.3,1.1,-.15); stonecreep(w('knees'),1.1,1.3,.15)
thud(w('came',2)-.05,1.0,-.5,1.0); thud(w('mayor')+.1,1.05,.5,.92); e=w('everybody'); [thud(e+i*.155,.8+.07*i,p,1-.03*i) for i,p in enumerate((-.7,.6,-.4,.3,-.15,.1,0))]
# ---- the town shouts: the narrator's own shout, layered into a crowd ----
raw=rd('/home/user/content-studio/series/one-shots/wall/voice.mp3',48.62,1.45); shout=np.zeros((int(2.2*SR),2))
for i in range(26):
    r=rng.uniform(.74,1.42); y=fade(rate(raw,r),.01,.1)[:int(1.9*SR)]; o=int(rng.uniform(0,.11)*SR); y=pan(y,rng.uniform(-.95,.95)); shout[o:o+len(y)]+=y[:len(shout)-o]
put(verb(fade(hp(norm(shout),140),.005,.2),BIG,.35),C['shout']-.0,.80)
# ---- the hit, then nothing ----
H=w('hit'); put(fade(norm(rd(R('cliff'),294.0,1.6)),.3,.05),H-1.5,.5); put(verb(fade(lp(boom,260),.002,1),BIG,.3),H,1.5); put(fade(wv,.002,1.0),H,1.25,-.15); put(fade(norm(rd(R('splash1'),.28,2.6)),.002,1),H+.05,.9,.35); put(fade(norm(rd(R('splash3'),.3,3)),.002,1),H+.16,.8,-.4); crack(H+.02,.6,0,.3,1); put(fade(norm(rd(S('boom'))),.001,.1),H,.8)
SIL=(H+.80,C['stop']-.02)
# ---- Dad comes loose ----
put(fade(norm(rd(R('cork'),.94,.4)),.001,.15),w('pop')+.02,.85,0); [put(fade(rate(ice[i%4],1.5+.15*i)),w('pop')+.25+.2*i,.22,(-.4,.4,0,.3)[i%4]) for i in range(5)]
put(fade(rockf,.002,.5),w('button')+.05,.45,-.2); put(fade(rocks2,.005,.6),w('brown')+.02,.55,.25); put(hp(fade(grit,.03,1.3),700),w('coat')+.1,.3)
put(fade(norm(rd(R('door'),3.25,1.1)),.03,.3),w('stiff')-.05,.22,-.3); put(fade(norm(rd(R('bones'),6.95,.9)),.005,.3),w('arms')+.02,.35,.3)
put(fade(norm(rd(S('spring'),2.4,1.0)),.02,.3),w('up')+.05,.28,.0)
sn=norm(rd(R('snore'),4.6,2.2)); put(fade(sn,.05,.5),w('working')+.55,.60)
# ---- music: recorded-sounding tracks, cut dead for jokes and for the crack ----
def mus(f,a,t0,t1,g,i=.02,o=.25): x=rd(f'/root/wall/music/{f}.mp3',a,t1-t0); put(fade(x,i,o),t0,g,None,'mus')
mus('Sneaky_Adventure',0,C['town'],C['flash']-.55,.62,.01,.05); mus('Evening_Fall_Piano',0,C['slam']+.6,C['storm'],.62,.3,.5)
mus('Heroic_Age',11.0,C['storm'],w('crack')-.02,.60,.25,.01); mus('Evening_Fall_Piano',24,C['ear']+1.2,C['back'],.60,.6,.15)
B=C['back']; mus('Heroic_Age',53.0-(H-B),B,H+.02,.80,.1,.01); mus('Evening_Fall_Piano',68,w('brown'),C['save'],.72,.8,.35); mus('Sneaky_Adventure',26.3,C['save'],w('working')-.0,.60,.01,.03)
# ---- voice ----
v=np.zeros((N,2)); raw=rd('/home/user/content-studio/series/one-shots/wall/voice.mp3'); edges=[0]+[p for p,_ in PAUSES]+[len(raw)/SR]
for a,b in zip(edges,edges[1:]):
    x=rd('/home/user/content-studio/series/one-shots/wall/voice.mp3',a,b-a,f'atempo={SPEED}'); x=fade(x,.004 if a else 0,.01); i=int(T(a+1e-6)*SR); x=x[:N-i]; v[i:i+len(x)]+=x
v=hp(v,75); act=np.abs(v.mean(1))>.01; v*=.13/np.sqrt((v[act]**2).mean())
q0,q1=[int(x*SR) for x in(T(31.15),T(32.3))]; inner=v[q0:q1].copy(); v[q0:q1]*=.35; iv=verb(fade(lp(hp(rate(inner,.86),180),1700),.01,.05),STONE,.85); iv=iv[:N-q0]; v[q0:q0+len(iv)]+=iv*1.7      # Dad, from inside the stone
# ---- balance ----
for x in(bus['fx'],bus['amb']): 
    a,b=int(cutoff*SR),int((C['ear']+.02)*SR); n=int(.06*SR); x[a:a+n]*=np.linspace(1,0,n)[:,None]; x[a+n:b]=0
    a,b=[int(s*SR) for s in SIL]; n=int(.18*SR); x[a:a+n]*=np.linspace(1,0,n)[:,None]; x[a+n:b]=0
talk=lp(np.abs(v).mean(1,keepdims=True),5)[:,0]; d=np.clip(talk/(talk.max()*.22),0,1)[:,None]
mix=v*1.0+bus['fx']*.36*(1-.22*d)+bus['amb']*.42*(1-.25*d)+bus['mus']*.36*(1-.45*d)
rms=lambda z:round(20*np.log10(np.sqrt((z**2).mean())+1e-9),1); print('voice',rms(v[act]),'music',rms(bus['mus'][bus['mus'].any(1)]*.36),'amb',rms(bus['amb']*.42),'fx peak',round(20*np.log10(np.abs(bus['fx']*.36).max()),1),'peak',round(np.abs(mix).max(),2),'end',round(END,2))
mix.astype('f4').tofile('/root/wall/mix.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','/root/wall/mix.f32','-af','alimiter=limit=0.75:attack=2:release=60:level=disabled,loudnorm=I=-14:TP=-1.5:LRA=14','-ar','48000','-c:a','aac','-b:a','256k','/home/user/content-studio/series/one-shots/wall/mix.m4a'],check=True)
