import subprocess,numpy as np,torch,soundfile as sf,librosa,time
from demucs.pretrained import get_model
from demucs.apply import apply_model
from panns_inference import AudioTagging, labels
torch.set_num_threads(16); M=get_model('htdemucs').cpu().eval(); at=AudioTagging(checkpoint_path=None,device='cpu'); L={k:labels.index(k) for k in('Music','Singing','Gunshot, gunfire','Vehicle','Speech','Explosion')}
def tag(x):
    y=librosa.resample(x.mean(0),orig_sr=44100,target_sr=32000); n=len(y)//96000; w=np.stack([y[i*96000:(i+1)*96000] for i in range(n)])
    r=np.sqrt((w**2).mean(1,keepdims=True))+1e-9; w=np.where(20*np.log10(r)>-60,w/r*0.1,0); p,_=at.inference(w.astype(np.float32)); return {k:round(float(p[:,i].mean()),2) for k,i in L.items()}
db=lambda x:round(float(20*np.log10(np.sqrt((x**2).mean())+1e-9)),1)
for name,a in (('shootout',2820),('shootout2',2960),('boat1846',1880),('chase7318',7400),('free5718',5740),('cut326',400)):
    d=45; t=time.time()
    pcm=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(d),'-i','game_only.wav','-ar','44100','-ac','2','-f','f32le','-'],capture_output=True).stdout
    x=np.frombuffer(pcm,np.float32).reshape(-1,2).T.copy(); ref=x.mean(0); mu,sd=ref.mean(),ref.std()+1e-8
    with torch.no_grad(): y=(apply_model(M,torch.from_numpy((x-mu)/sd)[None].float(),shifts=0,split=True,overlap=0.1,progress=False)[0]*sd+mu).numpy()
    s=dict(zip(M.sources,y)); sec=time.time()-t
    mixes={'orig':x,'voc':s['vocals'],'voc+drums':s['vocals']+s['drums'],'voc+drums+other-12':s['vocals']+s['drums']+0.25*s['other'],'drums':s['drums'],'bass':s['bass'],'other':s['other']}
    print(name,a,f'{sec:.0f}s')
    for k,v in mixes.items(): print('   ',k.ljust(20),db(v),tag(v),flush=True)
    np.savez(f'snd/{name}.npz',**{k:s[k].astype(np.float32) for k in s},orig=x)
