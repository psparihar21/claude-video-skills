import subprocess, re, sys
W = sys.argv[1]
def sil(path, a, b):
    out = subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",path,"-af","silencedetect=noise=-38dB:d=1.2","-f","null","-"],capture_output=True,text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
    return [(s, e) for s, e in zip(st, en) if e > a and s < b]
def keeps(path, a, b, cuts=()):
    drop = [(s + 0.3, e - 0.3) for s, e in sil(path, a, b)] + list(cuts)
    drop = sorted((max(a, s), min(b, e)) for s, e in drop if e > a and s < b)
    out, t = [], a
    for s, e in drop:
        if s - t >= 0.8: out.append((t, s))
        t = max(t, e)
    if b - t >= 0.8: out.append((t, b))
    return out
OFF = 120.0
Z = "1280:720:320:60"
rows = [(2, 45.55, 48.3, "-"), (1, 92.4, 94.6, "1280:720:280:90"), (2, 84.3, 85.9, Z)]      # hook: download pressed, 240.1 GB delete, 210 GB size
hook = sum(e - s for _, s, e, _ in rows)
rows += [(1, s, e, "-") for s, e in keeps(W + "/mic1b.wav", 2.2, 97.45)]
rows += [(1, 107.6, 109.6, "-")]
rows += [(2, s, e, Z if 75 < s < 90 else "-") for s, e in keeps(W + "/mic2b.wav", 6.8, 325.9, cuts=[(175.55, 184.8)])]
A = lambda v, t: t + (OFF if v == 2 else 0)
open(W + "/long.seg", "w").write("\n".join("%d %.3f %.3f %s" % r for r in rows))
open(W + "/long.aseg", "w").write("\n".join("%.3f %.3f" % (A(v, s), A(v, e)) for v, s, e, _ in rows))
srt = [(2, 84.3, 85.9, "z"), (2, 26.4, 41.1, "w"), (2, 42.1, 48.2, "w"), (2, 75.5, 83.3, "z"), (2, 84.2, 94.5, "z"), (2, 70.0, 73.5, "w")]
open(W + "/short.seg", "w").write("\n".join("%d %.3f %.3f %s" % r for r in srt))
open(W + "/short.aseg", "w").write("\n".join("%.3f %.3f" % (s + OFF, e + OFF) for v, s, e, _ in srt))
t, cuts = 0, []
for v, s, e, _ in rows:
    if (v, round(s, 1)) in ((2, 6.8), (2, 95.8), (2, 173.7), (2, 257.0)): cuts.append("%.2f" % t)
    t += e - s
print("hook %.2f cuts %s total %.2f short %.2f" % (hook, ",".join(cuts), t, sum(e - s for _, s, e, _ in srt)))