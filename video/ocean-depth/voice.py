import json, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D=sys.argv[1]; k=Kokoro(D+'/kokoro.onnx', D+'/voices.bin')
# (scene key, spoken, caption, pause after); "|" splits both into the same caption chunks
L=[
("hook","The Titanic is|only a third|of the way down.",None,.15),
("scuba","The deepest|scuba dive ever.|Three hundred and thirty-two metres.","The deepest|scuba dive ever.|332 metres.",.2),
("burj","The Burj Khalifa,|upside down.|Eight hundred and twenty-eight metres.","The Burj Khalifa,|upside down.|828 metres.",.2),
("dark","Below one thousand metres,|sunlight is gone.","Below 1,000 metres,|sunlight is gone.",.25),
("whale","A beaked whale|swam down here.|Almost three kilometres,|on one breath.",None,.25),
("titanic","And there's the Titanic.|Barely deeper than|the average ocean floor.",None,.25),
("fish","Eight kilometres down,|the deepest fish|ever filmed.",None,.25),
("everest","Everest upside down,|ends here.|And there are still|two kilometres to go.",None,.35),
("bottom","Challenger Deep.|Ten thousand, nine hundred and thirty-five metres.","Challenger Deep.|10,935 metres.",.3),
("loop","Which means...",None,.2),
]
wt=lambda s:len(s)+12*s.count('. ')+6*s.count(', ')             # speaking time of a stretch of text, pauses included (checked against a transcript)
TAIL={'everest':8}                                             # lines whose last words are drawn out
out=[]; t=0; meta=[]
for key,sp,cap,p in L:
    full=sp.replace('|',' '); a,sr=k.create(full,voice='am_michael',speed=1.14,lang='en-us')
    nz=np.where(np.abs(a)>.01)[0]; a=a[max(0,nz[0]-400):nz[-1]+1200]; d=len(a)/sr; ch=[]; done=''; tot=wt(full)+TAIL.get(key,0)
    for s_,c in zip(sp.split('|'),(cap or sp).split('|')): t0=t+d*wt(done)/tot; done+=s_+' '; ch.append([t0,t+d*(1 if done.rstrip()==full else wt(done)/tot),c])
    meta.append(dict(key=key,text=full,start=t,end=t+d,weight=tot,chunks=ch)); out+=[a,np.zeros(int(p*sr),dtype=a.dtype)]; t+=d+p
sf.write('voice.wav',np.concatenate(out),sr); json.dump(dict(dur=t,lines=meta),open('timing.json','w'),indent=1)
for m in meta: print(f"{m['start']:.2f}-{m['end']:.2f} {m['key']:8}",' '.join(f'{c}@{x:.2f}' for x,_,c in m['chunks']))
print('total',round(t,2))
