"""Music removal, second attempt, on the voice-free game track (game_only.wav). CPU only.
1 sections  : music_scan3.csv windows with Music > 0.5, or > 0.35 next to another > 0.35 (windows below -50 dBFS ignored), merged (gap <= 3 s),
              only where the episode keeps the footage.
2 separation: htdemucs, keep the dialogue ('vocals') stem -> sep3/NNN.wav
3 rescan    : every 3 s window of the stem, RMS-normalised; Music > 0.3 or Singing > 0.3 -> game audio muted there (+-1 s)
Writes music_plan.json (sections, muted windows, verdict). Resumable: finished stems are kept."""
import csv, json, os, subprocess, sys, numpy as np, soundfile as sf, torch
SR = 48000
def rms_db(x): return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)

def sections():
    r = list(csv.DictReader(open('music_scan3.csv'))); t = np.array([float(x['t']) for x in r]); m = np.array([float(x['Music']) for x in r]); db = np.array([float(x['dBFS']) for x in r])
    hi = m > 0.35; nb = np.r_[hi[1:], False] | np.r_[False, hi[:-1]]
    on = ((m > 0.5) | (hi & nb)) & (db > -50)
    keep = json.load(open('plan.json'))['keep']
    segs = []
    for i in np.where(on)[0]:
        a, b = t[i] - 1.5, t[i] + 1.5
        if segs and a - segs[-1][1] <= 3: segs[-1][1] = max(segs[-1][1], b); segs[-1][2] = max(segs[-1][2], m[i])
        else: segs.append([a, b, m[i]])
    out = [[round(max(0, a - 0.5), 2), round(b + 0.5, 2), round(float(p), 2)] for a, b, p in segs
           if b - a >= 2 and any(min(b, y) - max(a, x) > 0.5 for x, y in keep)]
    return out

def main():
    from demucs.pretrained import get_model
    from demucs.apply import apply_model
    from panns_inference import AudioTagging, labels
    import librosa
    S = sections(); os.makedirs('sep3', exist_ok=True)
    print(len(S), 'sections', round(sum(b - a for a, b, _ in S) / 60, 1), 'min', flush=True)
    model = get_model('htdemucs').cpu().eval(); torch.set_num_threads(16)
    for i, (a, b, p) in enumerate(S):
        out = f'sep3/{i:03d}.wav'
        if os.path.exists(out): continue
        pcm = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(b - a), '-i', 'game_only.wav', '-ar', '44100', '-ac', '2', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
        x = torch.from_numpy(np.frombuffer(pcm, np.float32).reshape(-1, 2).T.copy()); ref = x.mean(0); mu, sd = ref.mean(), ref.std() + 1e-8
        with torch.no_grad(): y = apply_model(model, ((x - mu) / sd)[None], shifts=0, split=True, overlap=0.1, progress=False)[0] * sd + mu
        sf.write(out + '.tmp.wav', y[model.sources.index('vocals')].numpy().T, 44100)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out + '.tmp.wav', '-ar', '48000', out], check=True); os.remove(out + '.tmp.wav')
        if i % 10 == 0: print('demucs', i, '/', len(S), flush=True)
    at = AudioTagging(checkpoint_path=None, device='cpu'); iM, iS = labels.index('Music'), labels.index('Singing'); plan = []
    for i, (a, b, p) in enumerate(S):
        v, _ = sf.read(f'sep3/{i:03d}.wav', dtype='float32'); x = librosa.resample(v.mean(1), orig_sr=SR, target_sr=32000); W = 96000
        st = list(range(0, max(1, len(x) - W + 1), 32000)) or [0]; ws, dbs = [], []
        for s in st:
            w = x[s:s + W]; w = np.pad(w, (0, W - len(w))) if len(w) < W else w; d = rms_db(w); dbs.append(d)
            ws.append(w * (10 ** ((-20 - d) / 20)) if d > -50 else w * 0)
        pr, _ = at.inference(np.stack(ws).astype(np.float32)); mut = []
        for s, q, d in zip(st, pr, dbs):
            if d > -50 and (q[iM] > 0.3 or q[iS] > 0.3):
                m0, m1 = max(a, a + s / 32000 - 1.0), min(b, a + s / 32000 + 4.0)
                if mut and m0 <= mut[-1][1]: mut[-1][1] = max(mut[-1][1], m1)
                else: mut.append([m0, m1])
        mut = [[round(x0, 2), round(x1, 2)] for x0, x1 in mut]
        left = sum(x1 - x0 for x0, x1 in mut)
        plan.append(dict(start=a, end=b, peak_source=p, stem=f'sep3/{i:03d}.wav', muted=mut, verdict='clean' if not mut else ('mostly muted' if left > 0.6 * (b - a) else 'partly muted'),
                         method='htdemucs dialogue stem kept, music stems dropped' + ('; game audio muted where music or singing was still detected' if mut else '')))
        if i % 20 == 0: print('rescan', i, '/', len(S), flush=True)
    json.dump(plan, open('music_plan.json', 'w'), indent=1)
    print('MUSIC_PLAN_DONE', len(plan), 'sections;', round(sum(x['end'] - x['start'] for x in plan) / 60, 1), 'min; muted', round(sum(b - a for x in plan for a, b in x['muted']) / 60, 1), 'min', flush=True)

if __name__ == '__main__':
    main()
