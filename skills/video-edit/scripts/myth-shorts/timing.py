"""For each finished Short: d (Short time = final time + d) near its end, t_cut = R-1+d, music alignment check and gain."""
import sys, json, subprocess, numpy as np
sys.path.insert(0, r"%USERPROFILE%\.claude\skills\video-edit\scripts\myth-shorts")
from plan import M, SHORTS, MUSIC
from pathlib import Path
FINAL=r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\UPLOAD\GTA6-Myths-final-4K.mp4"
W=Path(r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\work-tailfix"); SH=Path(r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\UPLOAD\Shorts")
SR=8000
def pcm(p,a,d,sr=SR,tr='0:a:0'):
    r=subprocess.run(["ffmpeg","-nostdin","-v","error","-ss",f"{a:.4f}","-t",f"{d:.4f}","-i",str(p),"-map",tr,"-ac","1","-ar",str(sr),"-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(r,np.float32).astype(np.float64)
def xc(q,s):
    q=q-q.mean(); s=s-s.mean(); n=1<<int(np.ceil(np.log2(len(s)+len(q)))); c=np.fft.irfft(np.fft.rfft(s,n)*np.conj(np.fft.rfft(q,n)),n)[:len(s)-len(q)]
    cs=np.concatenate(([0.],np.cumsum(s**2))); e=np.sqrt(np.maximum(cs[len(q):len(q)+len(c)]-cs[:len(c)],0))*np.sqrt((q**2).sum())+1e-9
    c=c/e; i=int(c.argmax()); return i,float(c[i])
off=json.load(open(W/'offsets.json')); out={}
for sid,slug,keys,mus,_ in SHORTS:
    F=next(SH.glob(f"short-{sid}-*.mp4")); D=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(F)],capture_output=True,text=True).stdout)
    R=off[sid]['R']; q=pcm(FINAL,R-3.6,2.3); s0=max(0,D-25); s=pcm(F,s0,25); i,c=xc(q,s); d=s0+i/SR-(R-3.6)
    tcut=R-1.0+d
    mf,moff=MUSIC[mus]; a0=tcut+0.6; a1=D-1.8
    fm=pcm(F,a0,a1-a0); mm=pcm(W/'music'/mf,moff+a0-0.5,a1-a0+1.0); j,cm=xc(fm,mm); mshift=(moff+a0-0.5+j/SR)-(moff+a0)
    out[sid]=dict(D=round(D,3),R=R,d=round(d,4),r=round(c,2),tcut=round(tcut,3),end_ov=round(D-3.65,3),hold=round(D-3.65-tcut,2),mshift=round(mshift,4),rm=round(cm,2),music=mf,moff=moff)
    print(sid,out[sid],flush=True)
json.dump(out,open(W/'timing.json','w'),indent=1)
