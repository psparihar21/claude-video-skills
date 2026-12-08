import sys, json, subprocess, numpy as np
sys.path.insert(0, r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\work-tailfix")
from tailfix import pcm, FINAL, TIM
from pathlib import Path
W=Path(r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\work-tailfix")
for sid in ('01','02'):
    tj=json.load(open(W/'gfx'/f'{sid}_tail.json')); F=next((W/'out').glob(f"short-{sid}-*.mp4"))
    a=tj['t_s']-0.5; d=TIM[sid]['d']
    x=pcm(F,a,2.0,8000); best=None
    for dd in np.arange(-0.06,0.06,1/8000*4):
        y=pcm(FINAL,a-d+dd,2.0,8000) if best is None else None
        break
    # correlation lag of new output vs final over the extension only
    s=pcm(F,tj['t_s']+0.05,0.8,8000); q=pcm(FINAL,tj['t_s']+0.05-d-0.06,0.92,8000)
    cc=[np.corrcoef(s,q[i:i+len(s)])[0,1] for i in range(len(q)-len(s))]; j=int(np.argmax(cc))
    s2=pcm(F,tj['t_s']-0.8,0.75,8000); q2=pcm(FINAL,tj['t_s']-0.8-d-0.06,0.87,8000)
    c2=[np.corrcoef(s2,q2[i:i+len(s2)])[0,1] for i in range(len(q2)-len(s2))]; j2=int(np.argmax(c2))
    fe=pcm(FINAL,a-d,2.0,8000)
    print(sid,f"after join: lag {(j/8000-0.06)*1000:+.1f} ms r {cc[j]:.2f} | before join: lag {(j2/8000-0.06)*1000:+.1f} ms r {c2[j2]:.2f}")
    print(' final env', ' '.join(f"{20*np.log10(np.sqrt((fe[i:i+400]**2).mean())+1e-9):.0f}" for i in range(0,len(fe)-400,400)))
