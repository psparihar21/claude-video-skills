"""Full-timeline audio, streamed in 30 s blocks (low RAM).
# 2026-11-20: CPU only. All three blue screens (HYPERVISOR_ERROR 0x20001, identical params) hit minutes after a torch-CUDA job started.
v1 loaded the whole 2 h track several times (~25 GB) and used an O(N*k) convolution (never finished). It was blamed for two session
losses at the time, but the Windows log shows blue screens (HYPERVISOR_ERROR) instead; the cause is unproven. Streaming keeps memory low.
Pass 1: game with music sections replaced by the htdemucs dialogue stem, leftover-music windows muted -> game_clean.wav
Pass 2: voice chain (ffmpeg) + game levelled to -21 LUFS, ducked -10 dB under speech with linear ramps -> mix_full.wav
Writes music_log.json (every music removal with timestamps and method)."""
import json, re, subprocess, numpy as np, soundfile as sf
SR = 48000; BLK = 30 * SR

def I(path):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1])

def env(intervals, t0, n, depth, att, rel):
    """per-sample gain for samples t0..t0+n: 1 outside intervals, `depth` inside, linear ramps att before / rel after."""
    t = (t0 + np.arange(n)) / SR
    g = np.ones(n, np.float32)
    for a, b in intervals:
        if b + rel < t[0] or a - att > t[-1]: continue
        x = np.where(t < a, np.clip((a - t) / att, 0, 1), 0.0)
        x = np.where(t > b, np.clip((t - b) / rel, 0, 1), x)
        g = np.minimum(g, (depth + (1 - depth) * x).astype(np.float32))
    return g

def main():
    secs = json.load(open('music_sections.json')); res = json.load(open('music_rescan.json'))
    from panns_inference import AudioTagging, labels
    import librosa
    at = AudioTagging(checkpoint_path=None, device='cpu'); iM = labels.index('Music')
    mutes, log = [], []
    for k, ((s, e, *_), r) in enumerate(zip(secs, res)):
        entry = {'start': s, 'end': e, 'method': 'htdemucs dialogue stem kept, music stems (drums/bass/other) dropped', 'verdict': r['verdict'], 'muted': []}
        if r['verdict'] == 'music-left':
            entry['muted'] = [[s, e]]; entry['method'] += '; game audio muted for the whole section (sung vocals left in stem)'
        elif r['verdict'] == 'residual':
            voc, _ = sf.read(f'sep/{k:02d}_vocals.wav', dtype='float32')
            x = librosa.resample(voc.mean(1), orig_sr=SR, target_sr=32000); W = 96000
            st = list(range(0, max(1, len(x) - W), 16000))
            p, _ = at.inference(np.stack([x[q:q + W] for q in st]))
            m = []
            for q, pm in zip(st, p[:, iM]):
                if pm > 0.3:
                    a, b = s + q / 32000 - 1.0, s + q / 32000 + 4.0
                    if m and a <= m[-1][1]: m[-1][1] = max(m[-1][1], b)
                    else: m.append([a, b])
            entry['muted'] = [[round(a, 1), round(b, 1)] for a, b in m]
            entry['method'] += '; game muted where music was still detected after separation'
        mutes += entry['muted']; log.append(entry)
    json.dump(log, open('music_log.json', 'w'), indent=1)
    del at
    print('music plan done', len(mutes), 'muted windows', flush=True)

    # pass 1: game_clean.wav
    stems = [(s, e, sf.SoundFile(f'sep/{k:02d}_vocals.wav')) for k, (s, e, *_) in enumerate(secs)]
    with sf.SoundFile('game.wav') as gin, sf.SoundFile('game_clean.wav', 'w', SR, 2, 'FLOAT') as gout:
        N = gin.frames; t0 = 0
        while t0 < N:
            g = gin.read(BLK, dtype='float32'); n = len(g)
            ta, tb = t0 / SR, (t0 + n) / SR
            for s, e, fh in stems:
                if e <= ta or s >= tb: continue
                i0 = max(t0, int(s * SR)); i1 = min(t0 + n, int(e * SR))
                fh.seek(i0 - int(s * SR)); v = fh.read(i1 - i0, dtype='float32')
                if len(v) < i1 - i0: v = np.pad(v, ((0, i1 - i0 - len(v)), (0, 0)))
                tt = np.arange(i0, i1) / SR
                w = np.clip(np.minimum(tt - s, e - tt) / 0.25, 0, 1).astype(np.float32)[:, None]   # 0.25 s crossfade at the section edges
                g[i0 - t0:i1 - t0] = g[i0 - t0:i1 - t0] * (1 - w) + v * w
            g *= env(mutes, t0, n, 0.0, 0.3, 0.3)[:, None]
            gout.write(g); t0 += n
    print('pass1 done', flush=True)

    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'mic.wav', '-af',
                    'highpass=f=80,equalizer=f=250:t=o:w=1:g=-2,equalizer=f=3000:t=o:w=1.2:g=2.5,deesser=i=0.4:m=0.5:f=0.5,'
                    'acompressor=threshold=-24dB:ratio=3:attack=10:release=150:makeup=3',
                    '-ar', '48000', '-ac', '1', '-c:a', 'pcm_f32le', 'voice_proc.wav'], check=True)
    vI, gI = I('voice_proc.wav'), I('game_clean.wav')
    vg, gg = 10 ** ((-16 - vI) / 20), 10 ** ((-21 - gI) / 20)
    speech = [[x['start'], x['end']] for x in json.load(open('tr/segments.json', encoding='utf-8'))]
    D = 10 ** (-10 / 20); pk = 0.0
    with sf.SoundFile('game_clean.wav') as gin, sf.SoundFile('voice_proc.wav') as vin, sf.SoundFile('mix_full.wav', 'w', SR, 2, 'FLOAT') as out:
        t0 = 0
        while True:
            g = gin.read(BLK, dtype='float32'); n = len(g)
            if n == 0: break
            v = vin.read(n, dtype='float32')
            if len(v) < n: v = np.pad(v, (0, n - len(v)))
            mix = g * (gg * env(speech, t0, n, D, 0.15, 0.4))[:, None] + (v * vg)[:, None]
            pk = max(pk, float(np.abs(mix).max())); out.write(mix); t0 += n
    print(f'voice I {vI:.1f} game I {gI:.1f} peak {20*np.log10(pk+1e-9):.1f} dBFS', flush=True)
    print('AUDIO_DONE', flush=True)

if __name__ == '__main__':
    main()
