"""Shorts acceptance: loudness / true peak, size / fps / streams, A-V length match, PANNs music scan (RMS-normalised, the first 3 s and last 4 s are the
brand panel and end card), frame sheets. -> checks_shorts.json, chk/sheet_N.jpg"""
import glob, json, os, re, subprocess, numpy as np
ROOT=r"%USERPROFILE%\Videos\pipeline\GTA6-Ep1"; F=sorted(glob.glob(ROOT+r"\shorts\Short_0*.mp4")); R={}
from panns_inference import AudioTagging, labels
at=AudioTagging(checkpoint_path=None,device='cpu'); iM,iS=labels.index('Music'),labels.index('Singing')
def run(a): return subprocess.run(a,capture_output=True,text=True)
for p in F:
    n=os.path.basename(p); o=run(['ffmpeg','-hide_banner','-nostats','-i',p,'-vn','-af','ebur128=peak=true','-f','null','-']).stderr
    I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1]); pk=float(re.findall(r'Peak:\s+(-?[\d.]+|-inf) dBFS',o)[-1])
    s=json.loads(run(['ffprobe','-v','error','-show_entries','stream=codec_type,codec_name,width,height,r_frame_rate,duration','-of','json',p]).stdout)['streams']
    v=[x for x in s if x['codec_type']=='video'][0]; a=[x for x in s if x['codec_type']=='audio'][0]
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-vn','-ac','1','-ar','32000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    W=96000; st=list(range(0,len(x)-W,32000)); ws=[]
    for q in st:
        w=x[q:q+W]; d=20*np.log10(np.sqrt((w**2).mean())+1e-9); ws.append(w*(10**((-20-d)/20)) if d>-50 else w*0)
    pr=np.concatenate([at.inference(np.stack(ws[i:i+64]).astype(np.float32))[0] for i in range(0,len(ws),64)])
    dur=len(x)/32000; T=[q/32000+1.5 for q in st]; hits=[(round(t,1),round(float(m),2),round(float(g),2)) for t,m,g in zip(T,pr[:,iM],pr[:,iS]) if m>0.5 and 3<t<dur-4.5]
    sing=sum(1 for t,g in zip(T,pr[:,iS]) if g>0.3 and 3<t<dur-4.5)
    R[n]=dict(I=I,peak=pk,w=v['width'],h=v['height'],fps=v['r_frame_rate'],v=float(v['duration']),a=float(a['duration']),music_over_0_5=len(hits),singing_over_0_3=sing,hits=hits)
    print(n,f"{float(v['duration']):.1f}s I {I} peak {pk} {v['width']}x{v['height']} {v['r_frame_rate']} a-v {float(a['duration'])-float(v['duration']):+.3f}s music>0.5: {len(hits)} windows, singing>0.3: {sing}",flush=True)
    subprocess.run(['ffmpeg','-hide_banner','-v','error','-y','-i',p,'-vf','fps=1/9,scale=160:-1,tile=15x1,format=yuvj420p','-frames:v','1',f'chk/sheet_{n[6:8]}.jpg'])
json.dump(R,open('checks_shorts.json','w'),indent=1); print('SHORTS_CHECKED',flush=True)
