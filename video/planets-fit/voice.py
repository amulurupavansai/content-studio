import json, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D=sys.argv[1]; k=Kokoro(D+'/kokoro.onnx', D+'/voices.bin')
# (scene key, spoken, caption, pause after)
L=[
("hook","They say every planet fits between Earth and the Moon. Let's check.",None,.2),
("small","Mercury. Venus. Mars. Barely a dent.",None,.2),
("jupiter","Jupiter. More than a third of the gap, gone.",None,.2),
("rest","Saturn. Uranus. And Neptune...",None,.1),
("short","doesn't fit. We're about three thousand seven hundred kilometres short.","doesn't fit. We're about 3,700 kilometres short.",.3),
("why","That famous distance is measured from centre to centre. Not from ground to ground.",None,.3),
("orbit","But the Moon doesn't sit still. About once a month, it drifts out to four hundred and five thousand kilometres.","But the Moon doesn't sit still. About once a month, it drifts out to 405,000 kilometres.",.3),
("fit","Now they all fit. With room for one more Earth.",None,.3),
("loop","So it's true. Just once a month. And that's why...",None,.12),
]
out=[]; t=0; meta=[]
for key,sp,cap,p in L:
    a,sr=k.create(sp,voice='am_michael',speed=1.1,lang='en-us')
    nz=np.where(np.abs(a)>.01)[0]; a=a[max(0,nz[0]-400):nz[-1]+1200]
    meta.append(dict(key=key,text=cap or sp,start=t,end=t+len(a)/sr)); out+=[a,np.zeros(int(p*sr),dtype=a.dtype)]; t+=len(a)/sr+p
sf.write('voice.wav',np.concatenate(out),sr); json.dump(dict(dur=t,lines=meta),open('timing.json','w'),indent=1)
for m in meta: print(f"{m['start']:.2f}-{m['end']:.2f} {m['key']}")
print('total',round(t,2))
