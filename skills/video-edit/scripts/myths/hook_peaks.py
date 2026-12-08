import json, numpy as np, soundfile as sf
SR=48000; T=json.load(open('timeline.json'))
def db(a,b):
    with sf.SoundFile('audio/game.wav') as f:
        f.seek(int(a*SR)); x=f.read(int((b-a)*SR),dtype='float32').mean(1)
    n=len(x)//4800; return 20*np.log10(np.sqrt((x[:n*4800].reshape(n,4800)**2).mean(1))+1e-9)
res=[]
for s in T['body']:
    if s['myth'] in (0,100,99): continue
    d=db(s['a'],s['b']); 
    if len(d)<5: continue
    i=int(np.argmax(d)); rise=d[i]-np.median(d[max(0,i-30):i+1])
    res.append((round(float(d[i]),1), round(float(rise),1), s['myth'], round(s['a']+i/10,1)))
res.sort(key=lambda r:-(r[0]+0.5*r[1]))
best={}
for r in res:
    if r[2] not in best: best[r[2]]=r
for r in list(best.values())[:14]: print('peak dB %s rise %s myth %s src %s'%r)
