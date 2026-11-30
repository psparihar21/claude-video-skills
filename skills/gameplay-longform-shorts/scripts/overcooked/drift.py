# phone_time = game_time + X at several points; checks phone clock drift. usage: drift.py game.wav phone.wav
import sys, subprocess, numpy as np
def load(p, ss, t, sr=4000):
    r = subprocess.run(["ffmpeg","-v","error","-ss",str(ss),"-t",str(t),"-i",p,"-ac","1","-ar",str(sr),"-f","f32le","-"],capture_output=True).stdout
    a = np.frombuffer(r, dtype=np.float32).astype(float); return a - a.mean()
def xc(a, b, sr=4000):
    n = 1 << int(np.ceil(np.log2(len(a)+len(b))))
    c = np.fft.irfft(np.fft.rfft(a, n)*np.conj(np.fft.rfft(b, n)), n); k = int(np.argmax(c))
    pk = c[k]/ (np.std(c)+1e-9); return (k if k < n//2 else k-n)/sr, pk
for pt in [120, 600, 1200, 1800, 2400, 2550]:
    ph = load(sys.argv[2], pt, 30); g = load(sys.argv[1], max(0, pt-300), 600)
    lag, pk = xc(g, ph)  # game window index where phone chunk matches
    gt = max(0, pt-300) + lag
    print(f"phone {pt}s = game {gt:.3f}s  X={pt-gt:+.3f}  peak/std={pk:.1f}")
