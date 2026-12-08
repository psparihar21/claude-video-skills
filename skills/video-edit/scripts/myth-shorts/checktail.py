import sys, subprocess, io, json, numpy as np; from PIL import Image, ImageDraw
from pathlib import Path
W=Path(r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\work-tailfix"); old=Path(r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\UPLOAD\Shorts")
ids=sys.argv[2].split(','); rows=[]
for sid in ids:
    F=next((W/'out').glob(f"short-{sid}-*.mp4")); tj=json.load(open(W/'gfx'/f'{sid}_tail.json')); t0=tj['t_pic']-0.6; row=[]
    ts=[t0+0.3*i for i in range(int((tj['N']-t0)/0.3))][:20]
    for t in ts:
        r=subprocess.run(["ffmpeg","-nostdin","-v","error","-ss",f"{t:.3f}","-i",str(F),"-frames:v","1","-vf","scale=108:192","-f","image2pipe","-vcodec","png","-"],capture_output=True).stdout
        im=Image.open(io.BytesIO(r)).convert('RGB'); d=ImageDraw.Draw(im); d.rectangle((0,0,60,10),fill=0); d.text((1,0),f"{sid} {t-tj['t_pic']:+.1f}",fill=(255,255,0)); row.append(im)
    rows.append(row)
    # loudness envelope around the join (50 ms RMS, dBFS): old vs new
    def env(p,a):
        x=np.frombuffer(subprocess.run(["ffmpeg","-nostdin","-v","error","-ss",f"{a:.3f}","-t","2.0","-i",str(p),"-ac","1","-ar","8000","-f","f32le","-"],capture_output=True).stdout,np.float32)
        return ' '.join(f"{20*np.log10(np.sqrt((x[i:i+400]**2).mean())+1e-9):.0f}" for i in range(0,len(x)-400,400))
    a=tj['t_s']-0.5; Fo=next(old.glob(f"short-{sid}-*.mp4")); print(sid,'join at +0.5s\n old',env(Fo,a),'\n new',env(F,a))
s=Image.new('RGB',(20*108,len(rows)*192))
for y,row in enumerate(rows):
    for x,im in enumerate(row): s.paste(im,(x*108,y*192))
s.save(sys.argv[1])
