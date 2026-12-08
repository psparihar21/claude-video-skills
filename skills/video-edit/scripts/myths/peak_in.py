import numpy as np, soundfile as sf
SR=48000
for name,a,b in [('gas',2140,2187),('fire',10800,10850),('train',12955,12992),('windshield',1500,1535),('atm',8950,9010)]:
    with sf.SoundFile('audio/game.wav') as f:
        f.seek(int(a*SR)); x=f.read(int((b-a)*SR),dtype='float32').mean(1)
    n=len(x)//4800; d=20*np.log10(np.sqrt((x[:n*4800].reshape(n,4800)**2).mean(1))+1e-9)
    print(name, round(a+int(np.argmax(d))/10,1), round(float(d.max()),1))
