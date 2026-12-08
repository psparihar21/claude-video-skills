"""Find each Short's last-myth end R (final time) in the OBS recording: OBS time = final time + offset."""
import sys, json, subprocess, numpy as np
sys.path.insert(0, r"%USERPROFILE%\.claude\skills\video-edit\scripts\myth-shorts")
from plan import M, SHORTS
FINAL=r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\UPLOAD\GTA6-Myths-final-4K.mp4"; SRC=r"%USERPROFILE%\Videos\PS5 Recordings\PS5 2026-11-30 22-52-21.mp4"
W=r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\work-tailfix"
def pcm(p,a,d,sr,tr='0:a:0'):
    r=subprocess.run(["ffmpeg","-nostdin","-v","error","-ss",str(a),"-t",str(d),"-i",p,"-map",tr,"-ac","1","-ar",str(sr),"-f","f32le","-"],capture_output=True).stdout
    x=np.frombuffer(r,np.float32).astype(np.float64); return x-x.mean()
def xc(q,s):
    n=1<<int(np.ceil(np.log2(len(s)+len(q)))); c=np.fft.irfft(np.fft.rfft(s,n)*np.conj(np.fft.rfft(q,n)),n)[:len(s)-len(q)]
    cs=np.concatenate(([0.],np.cumsum(s**2))); e=np.sqrt(np.maximum(cs[len(q):len(q)+len(c)]-cs[:len(c)],0))*np.sqrt((q**2).sum())+1e-9
    c=c/e; i=int(c.argmax()); return i,float(c[i])
import os
LO=1000
if not os.path.exists(W+r"\obs_1k.npy"):
    np.save(W+r"\obs_1k.npy", pcm(SRC,0,99999,LO).astype(np.float32))
S=np.load(W+r"\obs_1k.npy").astype(np.float64); print('obs s', len(S)/LO, flush=True)
out={}
for sid,_,keys,_,_ in SHORTS:
    k=keys[-1]; R=M[k][3][-1][1]
    q=pcm(FINAL,R-4.5,3.3,LO); i,c=xc(q,S); coarse=i/LO-(R-4.5)
    # refine at 8 kHz in +-3 s, two halves to catch an edit cut
    res=[]
    for a in (R-4.5,R-2.7):
        q8=pcm(FINAL,a,1.6,8000); s8=pcm(SRC,a+coarse-3,7.6,8000); j,c8=xc(q8,s8); res.append((a+coarse-3+j/8000-a,c8))
    out[sid]=dict(k=k,R=R,off=res[1][0],off1=res[0][0],r=[round(c,2),round(res[0][1],2),round(res[1][1],2)])
    print(sid,k,R,f"coarse {coarse:.2f} r{c:.2f} fine {res[0][0]:.3f}/{res[1][0]:.3f} r {res[0][1]:.2f}/{res[1][1]:.2f}",flush=True)
json.dump(out,open(W+r"\offsets.json","w"),indent=1)
