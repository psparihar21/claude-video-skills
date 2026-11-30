"""Join two OBS recordings of the same session when the second one replays what the first already shows
(the user restarted a cutscene or a chapter).
usage: find_join.py first_game.wav second_game.wav [--b-start 20 --b-end 400 --b-step 40]
Both wavs are the game track (16 kHz mono is fine). Prints, for several 40 s windows of the second file,
where it sits in the first file: lag = first_time - second_time. A stable lag with score > 0.8 is the overlap.
Windows with game silence score 0 and are not evidence. Then:
  * join point: pick a time in the first file where the picture has no menu overlay, second_time = first_time - lag
  * ALWAYS confirm by pulling 4 frames from each file at lag-matched times (menus, subtitles, faces).
Learned 2026-11-11 (TLOU2): lag 958.91 s; first file ran into the Skip Cinematic menu at ~1065 s, so the join was
first 1052 s = second 93.09 s. Use cumsum for the local energy, np.convolve with a 160k kernel takes 10+ minutes."""
import argparse, subprocess, numpy as np


def load(p, ss, t, sr=4000):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-t", str(t), "-i", p, "-ac", "1", "-ar", str(sr),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.float32).astype(float)
    return a - a.mean()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("first"); ap.add_argument("second")
    ap.add_argument("--first-secs", type=float, default=1200)
    ap.add_argument("--b-start", type=float, default=20); ap.add_argument("--b-end", type=float, default=400)
    ap.add_argument("--b-step", type=float, default=40); ap.add_argument("--win", type=float, default=40)
    a = ap.parse_args()
    sr = 4000
    A = load(a.first, 0, a.first_secs, sr)
    cs = np.concatenate([[0], np.cumsum(A ** 2)])
    t = a.b_start
    while t < a.b_end:
        B = load(a.second, t, a.win, sr)
        if len(B) < sr:
            break
        n = 1 << int(np.ceil(np.log2(len(A) + len(B))))
        c = np.fft.irfft(np.fft.rfft(A, n) * np.conj(np.fft.rfft(B, n)), n)[:len(A) - len(B) + 1]
        e = np.sqrt(cs[len(B):] - cs[:-len(B)] + 1e-9)
        c = c / e / (np.linalg.norm(B) + 1e-9)
        i = int(np.argmax(c))
        print(f"second {t:7.1f}s -> first {i / sr:8.2f}s  lag {i / sr - t:8.2f}  score {c[i]:.3f}")
        t += a.b_step


if __name__ == "__main__":
    main()
