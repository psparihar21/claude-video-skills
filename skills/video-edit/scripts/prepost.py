"""Measure a finished Short or video before it is posted: cuts, stills, sound, contact sheets.

Run with the vtc tool's Python (needs numpy):
  & "$env:APPDATA\\uv\\tools\\video-timeline-copilot\\Scripts\\python.exe" -I prepost.py VIDEO OUT_DIR
  ... prepost.py --selftest

Writes measures.json, open.jpg (first 4 s), body.jpg (whole video), end.jpg (last 4 s).
It measures only. The scores come from looking at the sheets (references/prepost-check.md).
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

FPS, W, H = 10, 64, 64
CUT = 25.0    # mean grey difference (0-255) that counts as a cut
STILL = 0.4   # below this nothing is visibly moving


def run(*cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(f"{cmd[0]} failed:\n{r.stderr[-1500:]}")
    return r


def motion(video):
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-hwaccel", "auto", "-i", str(video), "-an",
                          "-vf", f"fps={FPS},scale={W}:{H},format=gray", "-f", "rawvideo", "-"],
                         stdout=subprocess.PIPE)
    prev, out = None, []
    # frame by frame, so a 2 h recording never sits in memory
    while len(buf := p.stdout.read(W * H)) == W * H:
        f = np.frombuffer(buf, np.uint8).astype(np.int16)
        if prev is not None:
            out.append(float(np.abs(f - prev).mean()))
        prev = f
    if p.wait():
        sys.exit("ffmpeg could not decode the video")
    return out


def cuts_and_stills(diffs, min_still=1.5):
    cuts, stills, start = [], [], None
    for i, d in enumerate(diffs + [STILL + 1]):
        t = (i + 1) / FPS
        if i < len(diffs) and d >= CUT and (not cuts or t - cuts[-1] > 0.25):
            cuts.append(round(t, 1))
        if d < STILL:
            start = i / FPS if start is None else start
        elif start is not None:
            if i / FPS - start >= min_still:
                stills.append([round(start, 1), round(i / FPS, 1)])
            start = None
    return cuts, stills


def sheet(video, out, start, length, n, cols, width):
    run("ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", max(0, start), "-t", length, "-i", video, "-vf",
        f"fps={n / length:.6f},scale={width}:-2,tile={cols}x{-(-n // cols)}", "-frames:v", 1, "-q:v", 3, out)


def selftest():
    diffs = [5.0] * 10 + [60.0] + [0.1] * 20 + [5.0] * 5
    cuts, stills = cuts_and_stills(diffs)
    assert cuts == [1.1], cuts
    assert stills == [[1.1, 3.1]], stills
    assert cuts_and_stills([0.1] * 20) == ([], [[0.0, 2.0]])  # a still that runs to the last frame
    print("ok")


def main():
    if sys.argv[1:] == ["--selftest"]:
        return selftest()
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    video, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)

    info = json.loads(run("ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", video).stdout)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    has_audio = any(s["codec_type"] == "audio" for s in info["streams"])
    dur = float(info["format"]["duration"])

    diffs = motion(video)
    cuts, stills = cuts_and_stills(diffs)
    edges = [0.0, *cuts, dur]
    shots = sorted(((b - a, a) for a, b in zip(edges, edges[1:])), reverse=True)
    m = {
        "file": str(video), "duration": round(dur, 2), "size": f'{v["width"]}x{v["height"]}', "fps": v["r_frame_rate"],
        "cuts": len(cuts), "first_cut": cuts[0] if cuts else None, "avg_shot": round(dur / (len(cuts) + 1), 2),
        "longest_shots": [{"at": round(a, 1), "seconds": round(l, 1)} for l, a in shots[:5]],
        "stills": stills,
        "motion_first_2s": round(float(np.mean(diffs[:2 * FPS])), 2) if diffs else 0,
        "motion_whole": round(float(np.mean(diffs)), 2) if diffs else 0,
        "cut_times": cuts,
    }
    if has_audio:
        log = run("ffmpeg", "-nostdin", "-hide_banner", "-i", video, "-vn", "-af",
                  "silencedetect=n=-35dB:d=0.6,ebur128=peak=true", "-f", "null", "-").stderr
        starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", log)]
        ends = [float(x) for x in re.findall(r"silence_end: (-?[\d.]+)", log)]
        ends += [dur] * (len(starts) - len(ends))
        m["quiet"] = [[round(max(0, a), 2), round(b, 2)] for a, b in zip(starts, ends)]
        summary = log[log.rfind("Summary:"):]
        m["lufs"] = float(re.search(r"I:\s+(-?[\d.]+|-inf|nan)", summary)[1])
        m["true_peak"] = float(re.search(r"Peak:\s+(-?[\d.]+|-inf|nan)", summary)[1])
    else:
        m["audio"] = "none"

    (out / "measures.json").write_text(json.dumps(m, indent=1), encoding="utf-8")
    w = 270 if v["height"] > v["width"] else 480
    head = min(4.0, dur)
    sheet(video, out / "open.jpg", 0, head, 12, 6, w)
    sheet(video, out / "body.jpg", 0, dur, 24, 6, w)
    sheet(video, out / "end.jpg", dur - head, head, 12, 6, w)
    print(json.dumps({k: x for k, x in m.items() if k != "cut_times"}, indent=1))


main()
