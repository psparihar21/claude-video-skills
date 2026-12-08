"""osheet.py K T0 T1 STEP NAME [W C R] : overview contact sheets from proxy_K.mp4 (keyframes only, fps=1/STEP), labelled 'K mm:ss' source time."""
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
k=int(sys.argv[1]); t0,t1,st=map(float,sys.argv[2:5]); name=sys.argv[5]
W=int(sys.argv[6]) if len(sys.argv)>6 else 192; C=int(sys.argv[7]) if len(sys.argv)>7 else 10; R=int(sys.argv[8]) if len(sys.argv)>8 else 8; H=W*9//16
r=subprocess.run(['ffmpeg','-v','error','-skip_frame','nokey','-ss',str(t0),'-t',str(t1-t0),'-i',f'proxy_{k}.mp4','-vf',f'fps=1/{st}:round=down,scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
F=np.frombuffer(r,np.uint8).reshape(-1,H,W,3); f=ImageFont.truetype('arialbd.ttf',max(11,W//13))
for s in range(0,len(F),C*R):
    im=Image.new('RGB',(C*W,R*H)); d=ImageDraw.Draw(im)
    for j,fr in enumerate(F[s:s+C*R]):
        x,y=j%C*W,j//C*H; im.paste(Image.fromarray(fr),(x,y)); t=t0+(s+j)*st
        d.text((x+3,y+2),f"{k} {int(t//3600)}:{int(t%3600//60):02d}:{int(t%60):02d}" if t>=3600 else f"{k} {int(t//60)}:{int(t%60):02d}",fill='yellow',font=f,stroke_width=2,stroke_fill='black')
    im.save(f'sheets/{name}_{s//(C*R):02d}.jpg',quality=82)
print(name,len(F),'frames')
