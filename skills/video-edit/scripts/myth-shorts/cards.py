"""cards.py -> cards.json {myth key: seconds the long video's own burned-in myth title card stays on screen at the start of the myth}.
The card ("MYTH" volt chip + big #NN + white name bar) sits where the Short's question title goes; render_short.py starts the title
after it. Detected on the cached first piece (2160x3840, no overlays): volt pixels in the chip area, sampled every 0.1 s."""
import json, subprocess, sys; sys.path.insert(0, __import__("os").path.dirname(__file__))
import numpy as np
from plan import M
from render_short import clean, piece, W

def card_end(p):
    w, h, fps = 400, 180, 10  # chip area x 300-1300, y 1380-1830 of the Short, downscaled
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-t", "6", "-i", str(p), "-vf", f"fps={fps},crop=1000:450:300:1380,scale={w}:{h}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3).astype(int)
    volt = ((f[..., 0] > 170) & (f[..., 1] > 215) & (f[..., 2] < 110)).sum(axis=(1, 2))
    on = volt > 150
    if not on[:15].any(): return 0.0  # no card in the first 1.5 s
    return (np.nonzero(on)[0].max() + 1) / fps

if __name__ == '__main__':
    out = {}
    for k, (_, _, _, rs) in M.items():
        a, b = clean(rs)[0]; p, _ = piece(a, b, False)
        out[k] = card_end(p); print(k, out[k])
    json.dump(out, open(W / 'cards.json', 'w'), indent=1)
