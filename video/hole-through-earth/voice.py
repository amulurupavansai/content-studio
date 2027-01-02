import json, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D=sys.argv[1]; k=Kokoro(D+'/kokoro.onnx', D+'/voices.bin')
# (scene key, spoken, caption, pause after)
L=[
("hook","A hole, straight through the Earth. Jump in.",None,.25),
("kola","Fifty seconds in, you're already deeper than anyone has ever drilled.","50 seconds in, you're already deeper than anyone has ever drilled.",.25),
("mantle","Next, eleven minutes of hot rock. And you keep getting faster.","Next, 11 minutes of hot rock. And you keep getting faster.",.25),
("outer","Then the rock ends. This is liquid metal, and gravity here is stronger than at the surface.",None,.3),
("centre","Nineteen minutes. The centre. Gravity is zero, but you're doing over thirty-five thousand kilometres an hour.","19 minutes. The centre. Gravity is zero, but you're doing over 35,000 kilometres an hour.",.2),
("up","So you shoot up the far side, slowing all the way.",None,.25),
("wall","It only works pole to pole. Anywhere else, Earth's spin pushes you into the wall.",None,.25),
("out","Thirty-eight minutes. You stop at the South Pole, and fall right back into...","38 minutes. You stop at the South Pole, and fall right back into...",.1),
]
out=[]; t=0; meta=[]
for key,sp,cap,p in L:
    a,sr=k.create(sp,voice='am_michael',speed=1.1,lang='en-us')
    nz=np.where(np.abs(a)>.01)[0]; a=a[max(0,nz[0]-400):nz[-1]+1200]
    meta.append(dict(key=key,text=cap or sp,start=t,end=t+len(a)/sr)); out+=[a,np.zeros(int(p*sr),dtype=a.dtype)]; t+=len(a)/sr+p
sf.write('voice.wav',np.concatenate(out),sr); json.dump(dict(dur=t,lines=meta),open('timing.json','w'),indent=1)
for m in meta: print(f"{m['start']:.2f}-{m['end']:.2f} {m['key']}")
print('total',round(t,2))
