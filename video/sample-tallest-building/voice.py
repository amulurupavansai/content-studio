import json, numpy as np, soundfile as sf, sys
from kokoro_onnx import Kokoro
D=sys.argv[1]
k=Kokoro(D+'/kokoro.onnx', D+'/voices.bin')
# (spoken, caption, scene key, pause after)
L=[
("This is the tallest building on Earth. Watch it disappear.","This is the tallest building on Earth. Watch it disappear.","burj0",.25),
("Start small. The Qutub Minar. Seventy two metres.","Start small. The Qutub Minar: 72 metres.","qutub",.2),
("The Eiffel Tower. Three hundred and thirty.","The Eiffel Tower: 330.","eiffel",.2),
("And the Burj Khalifa. Eight hundred and twenty eight. Stack eleven Qutub Minars, and you still can't reach the top.","And the Burj Khalifa: 828. Stack eleven Qutub Minars, and you still can't reach the top.","burj",.3),
("Now, zoom out. Mount Everest. Almost nine kilometres high. That's more than ten Burj Khalifas.","Now, zoom out. Mount Everest: almost 9 kilometres high. That's more than ten Burj Khalifas.","everest",.3),
("But on Mars, Everest would be a foothill. Olympus Mons. Nearly twenty two kilometres. The tallest volcano we know of.","But on Mars, Everest would be a foothill. Olympus Mons: nearly 22 kilometres. The tallest volcano we know of.","olympus",.3),
("And the Burj Khalifa? It's that tiny speck, right there. Which is funny, because...","And the Burj Khalifa? It's that tiny speck, right there. Which is funny, because...","speck",.15),
]
def ph(x):   # exact pronunciation for Indian and Arabic names
    p=k.tokenizer.phonemize(x,'en-us')
    for a,b in (('kwətˈʌb mˈaɪnɑːɹ','kˈʊtʊb mˈiːnɑːɹ'),('bˈɜːdʒ kˈɑːlɪfə','bˈʊɹdʒ kəlˈiːfə')): p=p.replace(a,b)
    assert 'kwət' not in p and 'bˈɜːdʒ' not in p, p
    return p
sr=24000; out=[]; t=0; meta=[]
for sp,cap,key,p in L:
    a,sr=k.create(ph(sp),voice='am_michael',speed=1.08,is_phonemes=True)
    nz=np.where(np.abs(a)>.01)[0]; a=a[max(0,nz[0]-400):nz[-1]+1200]
    meta.append(dict(key=key,text=cap,start=t,end=t+len(a)/sr)); out+= [a,np.zeros(int(p*sr),dtype=a.dtype)]; t+=len(a)/sr+p
sf.write('voice.wav',np.concatenate(out),sr); json.dump(dict(dur=t,lines=meta),open('timing.json','w'),indent=1)
for m in meta: print(f"{m['start']:.2f}-{m['end']:.2f} {m['key']}")
print('total',round(t,2))
