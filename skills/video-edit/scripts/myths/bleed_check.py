import json, numpy as np, soundfile as sf
SR=48000
r=json.load(open(r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\work\transcript\vad.json"))["regions"]
r=[x for x in r if x[1]-x[0]>4][:: max(1,len(r)//40)][:12]
for a,b in r:
    with sf.SoundFile(r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\work\audio\game.wav") as g, sf.SoundFile(r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\work\audio\mic.wav") as m:
        g.seek(int(a*SR)); m.seek(int(a*SR)); G=g.read(int((b-a)*SR),dtype='float64').mean(1); M=m.read(int((b-a)*SR),dtype='float64')
    gain=(G@M)/(M@M+1e-12); res=G-gain*M
    db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-12)
    corr=(G@M)/np.sqrt((G@G)*(M@M)+1e-12)
    print(f"{a/60:6.1f}min corr {corr:+.2f} gain {gain:.3f} game {db(G):6.1f} mic {db(M):6.1f} game-minus-mic {db(res):6.1f}")
