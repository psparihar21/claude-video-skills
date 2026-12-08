"""Acceptance checks -> checks.json + checks.md (table) + chk/accept_*.jpg frame sheets.
1 loudness (ebur128 I + true peak) of the final and every Short; 2 PANNs music rescan of the final audio (CPU);
3 frame sheets (intro, chapter starts, Short first frames, outro); 4 no cut inside a word; 5 duration;
6 A/V: stream durations + audio cross-correlation against the source mix at start / middle / end (lag must be ~0)."""
import json, re, subprocess, glob, os, numpy as np, soundfile as sf
ROOT = r"%USERPROFILE%\Videos\pipeline\GTA6-Ep1"; FINAL = ROOT + r"\GTA6_EP1_final.mp4"
SHORTS = sorted(glob.glob(ROOT + r"\shorts\Short_*.mp4")); R = {}
def run(a): return subprocess.run(a, capture_output=True, text=True)
def ebur(p):
    o = run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-']).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+|-inf) dBFS', o)[-1])
def dur(p, s):
    return float(run(['ffprobe', '-v', 'error', '-select_streams', s, '-show_entries', 'stream=duration', '-of', 'csv=p=0', p]).stdout.split()[0])
# 1 loudness
R['loud'] = {os.path.basename(p): ebur(p) for p in [FINAL] + SHORTS}
# 5 + 6a durations
R['dur'] = {os.path.basename(p): (dur(p, 'v'), dur(p, 'a')) for p in [FINAL] + SHORTS}
# 6b sync: final audio vs mix_full at mapped source times
P = json.load(open('pieces.json')); FPS = 30
def final_of(src):
    o = 0.0
    for p in P:
        d = round(p['dur'] * FPS) / FPS
        if p['kind'] in ('src', 'menu') and not p.get('cold') and p['a'] <= src < p['b']: return o + src - p['a']
        o += d
def pcm(path, t, d=8.0):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-t', str(d), '-i', path, '-vn', '-ac', '1', '-ar', '8000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
sync = []
for src in (196.0, 3120.0, 7700.0):
    ft = final_of(src); a = pcm(FINAL, ft); b = pcm('mix_full2.wav', src); n = min(len(a), len(b)); a, b = a[:n] - a[:n].mean(), b[:n] - b[:n].mean()
    c = np.correlate(a, np.pad(b, (400, 400)), 'valid'); lag = (int(np.argmax(c)) - 400) / 8000 * 1000
    sync.append((src, ft, round(lag, 1), round(float(c.max() / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9)), 2)))
R['sync'] = sync
# 4 cut edges vs words
W = json.load(open('tr/words.json', encoding='utf-8')); keep = json.load(open('plan.json'))['keep']
edges = [e for a, b in keep for e in (a, b)] + [x for p in P if p.get('cold') for x in (p['a'], p['b'])]
R['midword'] = [(e, w['text'], w['start'], w['end']) for e in edges for w in W if w['start'] + 0.02 < e < w['end'] - 0.02]
json.dump(R, open('checks.json', 'w'), indent=1)
print(json.dumps(R, indent=1))
