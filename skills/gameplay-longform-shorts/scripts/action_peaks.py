"""List the loudest, most sudden moments of a gameplay recording (fights, explosions, jump scares) for a hook or a Short.
usage: action_peaks.py game.wav [--n 30] [--gap 14] [--skip-start 100] [--skip-end 30]
game.wav = the game audio track (16 kHz mono is fine). Prints times in seconds, sorted.
Then LOOK: tile 4 frames (t-3.5, -2, -0.5, +1) per time and keep only real action (not menus, not a quiet cutscene).
Score = 3 s loudness + 0.7 x the jump over the previous 6 s. TLOU2 (2026-11-11): 28 candidates gave about 12 real
fights; the best Short clips started 2-3 s BEFORE the peak and ran 3-4 s."""
import argparse, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from keep_list import rms_db, W


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("game"); ap.add_argument("--n", type=int, default=30); ap.add_argument("--gap", type=float, default=14)
    ap.add_argument("--skip-start", type=float, default=100); ap.add_argument("--skip-end", type=float, default=30)
    a = ap.parse_args()
    g = rms_db(a.game)
    gs = np.convolve(g, np.ones(6) / 6, "same")
    prev = np.convolve(g, np.ones(12) / 12, "full")[:len(g)]
    sc = gs + (gs - np.roll(prev, 12)) * 0.7
    end = len(g) * W - a.skip_end
    picked = []
    for i in np.argsort(-sc):
        t = i * W
        if t < a.skip_start or t > end:
            continue
        if all(abs(t - p) > a.gap for p in picked):
            picked.append(t)
        if len(picked) >= a.n:
            break
    print(" ".join(str(int(t)) for t in sorted(picked)))


if __name__ == "__main__":
    main()
