"""htdemucs on each music section of game.wav; writes sep/<i>_vocals.wav (dialogue stem) at 48 kHz stereo."""
import json, subprocess, sys, numpy as np, torch, soundfile as sf
from demucs.pretrained import get_model
from demucs.apply import apply_model
secs = json.load(open(sys.argv[2])); out = sys.argv[3]
import os; os.makedirs(out, exist_ok=True)
model = get_model("htdemucs").cuda().eval()
for i,(s,e,*_) in enumerate(secs):
    p = f"{out}/{i:02d}_vocals.wav"
    if os.path.exists(p): continue
    pcm = subprocess.run(["ffmpeg","-v","error","-ss",str(s),"-t",str(e-s),"-i",sys.argv[1],"-ar","44100","-ac","2","-f","f32le","-"],capture_output=True,check=True).stdout
    x = torch.from_numpy(np.frombuffer(pcm,np.float32).reshape(-1,2).T.copy())
    ref = x.mean(0); mu, sd = ref.mean(), ref.std()+1e-8
    with torch.no_grad():
        y = apply_model(model, ((x-mu)/sd)[None].cuda(), shifts=1, split=True, overlap=0.25, progress=False)[0]
    y = y*sd+mu
    voc = y[model.sources.index("vocals")].cpu().numpy().T
    sf.write(f"{out}/tmp.wav", voc, 44100)
    subprocess.run(["ffmpeg","-v","error","-y","-i",f"{out}/tmp.wav","-ar","48000",p],check=True)
    print(i, s, e, flush=True)
print("DEMUCS_DONE")
