"""align.py FINAL_A FINAL_B SRC_A SRC_B -> source time of FINAL_A (audio cross-correlation of the long video against the
original OBS recording's mix track). Prints the offset for two halves so a cut inside the window shows as a mismatch."""
import subprocess, sys
import numpy as np
FINAL = r"%USERPROFILE%\Videos\pipeline\GTA6-Myths\UPLOAD\GTA6-Myths-final-4K.mp4"
SRC = r"%USERPROFILE%\Videos\PS5 Recordings\PS5 2026-11-30 22-52-21.mp4"
SR = 8000

def pcm(path, a, b, track='0:a:0'):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", path, "-map", track, "-ac", "1", "-ar", str(SR),
                        "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(r, np.float32).astype(np.float64); return x - x.mean()

def find(fa, fb, sa, sb, track):
    q, s = pcm(FINAL, fa, fb), pcm(SRC, sa, sb, track)
    n = 1 << int(np.ceil(np.log2(len(s) + len(q))))
    c = np.fft.irfft(np.fft.rfft(s, n) * np.conj(np.fft.rfft(q, n)), n)[:len(s) - len(q)]
    cs = np.concatenate(([0.0], np.cumsum(s ** 2)))  # running window energy (np.convolve here was O(N*M): minutes per call)
    e = np.sqrt(np.maximum(cs[len(q):len(q) + len(c)] - cs[:len(c)], 0)) * np.sqrt((q ** 2).sum()) + 1e-9
    c = c / e; i = int(c.argmax()); return sa + i / SR, float(c[i])

if __name__ == '__main__':
    fa, fb, sa, sb = map(float, sys.argv[1:5]); h = (fa + fb) / 2
    for tr in ('0:a:2', '0:a:0'):  # mic track, then the mix
        t1, c1 = find(fa, h, sa, sb, tr); t2, c2 = find(h, fb, sa, sb, tr)
        print(tr, f"first half {fa}->{t1:.3f} (r {c1:.2f})  second half {h}->{t2:.3f} (r {c2:.2f})  offset diff {(t2 - t1) - (h - fa):+.3f}")
