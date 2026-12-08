"""Re-listen to the voice that the cut dropped: VAD regions outside the kept pieces (src 380-16400 s), from the DeepFilter-cleaned
mic, Whisper large-v3 task=translate -> English, so jokes and side remarks can be found. -> transcript/dropped_en.txt"""
import json, os, site, sys
from pathlib import Path
import numpy as np, wave
for base in site.getsitepackages():
    for b in (Path(base) / "nvidia").glob("*/bin"): os.add_dll_directory(str(b)); os.environ["PATH"] = str(b) + os.pathsep + os.environ["PATH"]
from faster_whisper import WhisperModel
P = json.load(open('pieces.json')); V = json.load(open('transcript/vad.json'))['regions']
K = [(p['a'], p['b']) for p in P if p['kind'] in ('src', 'hold') and not p.get('cold')]
def kept(s, e): return sum(max(0, min(e, b) - max(s, a)) for a, b in K) > 0.5 * (e - s)
R = [[s, e] for s, e in V if 380 < s < 16400 and not kept(s, e)]
ch = []
for s, e in R:
    if ch and s - ch[-1][1] < 1.5 and e - ch[-1][0] <= 28: ch[-1][1] = e
    else: ch.append([s, e])
ch = [c for c in ch if c[1] - c[0] >= 1.2]
print(len(ch), 'chunks', round(sum(e - s for s, e in ch)), 's', flush=True)
m = WhisperModel('large-v3', device='cuda', compute_type='float16')
w = wave.open('audio/mic_clean16.wav'); sr = 16000
out = open('transcript/dropped_en.txt', 'w', encoding='utf-8')
for k, (s, e) in enumerate(ch):
    w.setpos(int(s * sr)); x = np.frombuffer(w.readframes(int((e - s) * sr)), np.int16).astype(np.float32) / 32768
    res, _ = m.transcribe(x, language='hi', task='translate', vad_filter=False, beam_size=5, condition_on_previous_text=False)
    t = ' '.join(r.text.strip() for r in res if not (r.no_speech_prob > 0.8 and r.avg_logprob < -1.0))
    if t: out.write(f'{s:8.1f}-{e:8.1f} {t}\n'); out.flush()
    if k % 50 == 0: print(k, flush=True)
print('RETX_DONE', flush=True)
