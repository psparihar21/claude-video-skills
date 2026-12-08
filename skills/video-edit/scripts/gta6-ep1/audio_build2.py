"""Full-timeline mix v2 (streamed, low RAM): true game-only track + ONE copy of the voice.
game_only.wav with every section of music_plan.json replaced by its dialogue stem and the flagged windows muted -> game_clean2.wav
voice chain in the brief's order: high-pass 80 -> (noise reduction: OBS RNNoise already applied) -> EQ -> de-esser -> compressor 3:1 -> limiter
game at -21 LUFS, ducked -10 dB under speech (150 ms / 400 ms ramps) -> mix_full2.wav. Extra mutes: force_mute.json [[a,b],...] if present."""
import json, os, re, subprocess, numpy as np, soundfile as sf
SR = 48000; BLK = 30 * SR
from audio_build import I, env
from scipy.signal import lfilter

def main():
    plan, mutes = [], []   # 2026-11-25 user: keep the original game sound everywhere, music included (music_plan.json / force_mute.json no longer used)
    stems = [(x['start'], x['end'], sf.SoundFile(x['stem'])) for x in plan]
    with sf.SoundFile('game_only.wav') as gin, sf.SoundFile('game_clean2.wav', 'w', SR, 2, 'FLOAT') as gout:
        t0 = 0
        while True:
            g = gin.read(BLK, dtype='float32'); n = len(g)
            if not n: break
            ta, tb = t0 / SR, (t0 + n) / SR
            for s, e, fh in stems:
                if e <= ta or s >= tb: continue
                i0 = max(t0, int(s * SR)); i1 = min(t0 + n, int(e * SR), int(s * SR) + fh.frames)
                if i1 <= i0: continue
                fh.seek(i0 - int(s * SR)); v = fh.read(i1 - i0, dtype='float32')
                tt = np.arange(i0, i1) / SR; w = np.clip(np.minimum(tt - s, e - tt) / 0.25, 0, 1).astype(np.float32)[:, None]
                g[i0 - t0:i1 - t0] = g[i0 - t0:i1 - t0] * (1 - w) + v * w
            g *= env(mutes, t0, n, 0.0, 0.3, 0.3)[:, None]
            gout.write(g); t0 += n
    print('game_clean2 done', flush=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'mic_iso.wav', '-af',
                    'highpass=f=80,equalizer=f=250:t=o:w=1:g=-2,equalizer=f=3000:t=o:w=1.2:g=2.5,deesser=i=0.4:m=0.5:f=0.5,'
                    'acompressor=threshold=-24dB:ratio=3:attack=10:release=150:makeup=3,alimiter=limit=0.8:attack=5:release=80:level=disabled',
                    '-ar', '48000', '-ac', '1', '-c:a', 'pcm_f32le', 'voice_proc2.wav'], check=True)
    vI, gI = I('voice_proc2.wav'), I('game_clean2.wav'); vg, gg = 10 ** ((-16 - vI) / 20), 10 ** ((-21 - gI) / 20)
    speech = [[x['start'], x['end']] for x in json.load(open('tr/segments.json', encoding='utf-8'))]; D = 10 ** (-10 / 20); pk = 0.0
    # faint generated room tone (-58 dBFS) only where the pause-menu music was muted under his voice, so the gated mic never cuts to digital zero
    tone = []; rng = np.random.default_rng(6); zi = np.zeros(1)
    with sf.SoundFile('game_clean2.wav') as gin, sf.SoundFile('voice_proc2.wav') as vin, sf.SoundFile('mix_full2.wav', 'w', SR, 2, 'FLOAT') as out:
        t0 = 0
        while True:
            g = gin.read(BLK, dtype='float32'); n = len(g)
            if not n: break
            v = vin.read(n, dtype='float32'); v = np.pad(v, (0, n - len(v))) if len(v) < n else v
            mix = g * (gg * env(speech, t0, n, D, 0.15, 0.4))[:, None] + (v * vg)[:, None]
            w, zi = lfilter([0.05], [1, -0.95], rng.standard_normal(n), zi=zi)   # soft low-passed noise
            mix += (w / (w.std() + 1e-9) * 10 ** (-58 / 20) * (1 - env(tone, t0, n, 0.0, 0.3, 0.3)))[:, None].astype(np.float32)
            pk = max(pk, float(np.abs(mix).max())); out.write(mix); t0 += n
    # how far the voice sits above the ducked game while he speaks (median over speech segments)
    d = []
    with sf.SoundFile('game_clean2.wav') as gi, sf.SoundFile('voice_proc2.wav') as vi:
        for a, b in speech:
            if b - a < 1: continue
            gi.seek(int(a * SR)); vi.seek(int(a * SR)); G = gi.read(int((b - a) * SR), dtype='float32'); V = vi.read(int((b - a) * SR), dtype='float32')
            d.append(20 * np.log10((np.sqrt((V ** 2).mean()) * vg + 1e-9) / (np.sqrt((G ** 2).mean()) * gg * D + 1e-9)))
    print(f'voice I {vI:.1f} game I {gI:.1f} peak {20*np.log10(pk+1e-9):.1f} dBFS; voice over ducked game: median {np.median(d):.1f} dB, worst {min(d):.1f} dB ({len(d)} segments)', flush=True)
    assert np.median(d) > 8, 'voice is not clearly on top'
    print('AUDIO2_DONE', flush=True)

if __name__ == '__main__':
    main()
