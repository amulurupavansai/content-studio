import json, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D=sys.argv[1]; k=Kokoro(D+'/kokoro.onnx', D+'/voices.bin')
# (scene key, spoken, caption, pause after)
L=[
("hook","If the Sun were a cricket ball, Earth would be a grain of sand.",None,.2),
("earth","Under a millimetre wide. And nearly eight metres away.",None,.25),
("inner","Mercury, Venus, Earth and Mars. All four fit on the pitch.",None,.25),
("jupiter","Jupiter? Seven millimetres wide, and halfway to the rope.","Jupiter? 7 millimetres wide, and halfway to the rope.",.2),
("saturn","Saturn is right at the boundary.",None,.2),
("outer","Uranus is outside the stadium. And Neptune is two hundred and thirty-four metres away.","Uranus is outside the stadium. And Neptune is 234 metres away.",.3),
("star","So where's the next star? Not in this city.",None,.25),
("city","Leave the ball in Delhi, and that star is in Kochi. Two thousand kilometres away.","Leave the ball in Delhi, and that star is in Kochi. 2,000 kilometres away.",.25),
("loop","That's how empty space would feel...",None,.12),
]
out=[]; t=0; meta=[]
for key,sp,cap,p in L:
    a,sr=k.create(sp,voice='am_michael',speed=1.1,lang='en-us')
    nz=np.where(np.abs(a)>.01)[0]; a=a[max(0,nz[0]-400):nz[-1]+1200]
    meta.append(dict(key=key,text=cap or sp,start=t,end=t+len(a)/sr)); out+=[a,np.zeros(int(p*sr),dtype=a.dtype)]; t+=len(a)/sr+p
sf.write('voice.wav',np.concatenate(out),sr); json.dump(dict(dur=t,lines=meta),open('timing.json','w'),indent=1)
for m in meta: print(f"{m['start']:.2f}-{m['end']:.2f} {m['key']}")
print('total',round(t,2))
