"""track2 (game.wav) = game + mic, gain 1.000, lag 0 -> game_only = track2 - mic, sample exact, streamed. Asserts the voice is really gone."""
import numpy as np, soundfile as sf
SR=48000; B=30*SR
with sf.SoundFile('game.wav') as g, sf.SoundFile('mic.wav') as m, sf.SoundFile('game_only.wav','w',SR,2,'PCM_24') as o:
    while True:
        a=g.read(B,dtype='float64')
        if not len(a): break
        b=m.read(len(a),dtype='float64'); b=np.pad(b,(0,len(a)-len(b))) if len(b)<len(a) else b
        o.write(a-b[:,None])
def rd(p,t,d):
    with sf.SoundFile(p) as f:
        f.seek(int(t*SR)); x=f.read(int(d*SR),dtype='float32'); return x.mean(1) if x.ndim>1 else x
db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
worst=-200
for t,d in ((189,12),(203,14),(302,12),(708,12),(1019,11)):   # speech with (almost) no game sound: what is left must be far below the voice
    r=db(rd('game_only.wav',t,d)); v=db(rd('mic.wav',t,d)); print(t,'voice',round(v,1),'left in game_only',round(r,1)); worst=max(worst,r-v)
assert worst<-25,'voice is still in game_only'
print('GAME_ONLY_OK worst residual',round(worst,1),'dB below the voice')
