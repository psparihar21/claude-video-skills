"""Find speech segments where the TV's music bleeds into the mic (PANNs Music, RMS-normalised, 2 s windows) and replace those segments of mic.wav
with the htdemucs vocal stem -> mic_iso.wav (only those segments differ; 30 ms crossfades). CPU."""
import json, subprocess, sys, os, numpy as np, soundfile as sf, torch, librosa
SR=48000
from panns_inference import AudioTagging, labels
def main():
    at=AudioTagging(checkpoint_path=None,device='cpu'); iM,iS=labels.index('Music'),labels.index('Singing')
    mic,_=sf.read('mic.wav',dtype='float32')
    seg=[[s['start'],s['end']] for s in json.load(open('tr/segments.json',encoding='utf-8'))]
    R=[]
    for a,b in seg:
        c=[]; t=a
        while t<b:
            w=mic[int(t*SR):int((t+2)*SR)]; w=np.pad(w,(0,2*SR-len(w))) if len(w)<2*SR else w
            x=librosa.resample(w,orig_sr=SR,target_sr=32000).astype(np.float32); d=20*np.log10(np.sqrt((x**2).mean())+1e-9)
            x=np.pad(x,(0,96000-len(x))) if len(x)<96000 else x
            q=at.inference((x*(10**((-20-d)/20)) if d>-55 else x*0)[None,:96000])[0][0]; c.append(max(float(q[iM]),float(q[iS]))); t+=2
        R.append((a,b,max(c)))
    bad=[[a-0.5,b+2.2,m] for a,b,m in R if m>0.3]; print(len(R),'segments; music bleed >0.3 in',len(bad),'->',[(round(a),round(m,2)) for a,_,m in bad],flush=True)
    from demucs.pretrained import get_model; from demucs.apply import apply_model
    model=get_model('htdemucs').cpu().eval(); torch.set_num_threads(16); out=mic.copy()
    merged=[]
    for a,b,m in sorted(bad):
        if merged and a<=merged[-1][1]+1: merged[-1][1]=max(merged[-1][1],b)
        else: merged.append([max(0,a),b])
    for a,b in merged:
        x=mic[int(a*SR):int(b*SR)]; y=librosa.resample(x,orig_sr=SR,target_sr=44100); t=torch.from_numpy(np.stack([y,y])); mu,sd=t.mean(),t.std()+1e-8
        with torch.no_grad(): v=apply_model(model,((t-mu)/sd)[None],shifts=0,split=True,overlap=0.25,progress=False)[0][model.sources.index('vocals')]*sd+mu
        v=librosa.resample(v.mean(0).numpy(),orig_sr=44100,target_sr=SR)[:len(x)]; v=np.pad(v,(0,len(x)-len(v)))
        f=int(0.03*SR); w=np.ones(len(x),np.float32); w[:f]=np.linspace(0,1,f); w[-f:]=np.linspace(1,0,f)
        out[int(a*SR):int(a*SR)+len(x)]=x*(1-w)+v*w
        print('isolated',round(a,1),round(b,1),'level change',round(20*np.log10((np.sqrt((v**2).mean())+1e-9)/(np.sqrt((x**2).mean())+1e-9)),1),'dB',flush=True)
    sf.write('mic_iso.wav',out,SR,subtype='PCM_24'); json.dump(merged,open('mic_iso_segments.json','w')); print('MIC_ISO_DONE',len(merged),flush=True)
if __name__=='__main__': main()
