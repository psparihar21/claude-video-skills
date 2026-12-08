"""Energy VAD on the (RNNoise-cleaned) mic, then Whisper on each speech region with VAD off.
Whisper's own VAD drops 10-25 s of real speech on this channel (Nov 17 lesson), so we do VAD ourselves.
Usage: python -I vad_transcribe.py mic.wav out_dir [--model large-v3] [--vad-only]
"""
import json, os, site, sys, wave
from pathlib import Path
import numpy as np

def add_cuda_dlls():
    for base in site.getsitepackages():
        for b in (Path(base) / "nvidia").glob("*/bin"):
            os.add_dll_directory(str(b)); os.environ["PATH"] = str(b) + os.pathsep + os.environ["PATH"]

def regions(x, sr, hop=0.02):
    n = int(sr * hop); m = len(x) // n
    fr = x[: m * n].reshape(m, n).astype(np.float32) / 32768
    db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
    floor = np.percentile(db, 20)
    thr = max(floor + 12, -50.0)
    on = db > thr
    # hangover 0.25 s, merge gaps < 0.35 s, drop blips < 0.2 s
    segs, i = [], 0
    while i < m:
        if on[i]:
            j = i
            while j < m and on[j]: j += 1
            segs.append([i * hop, j * hop]); i = j
        else: i += 1
    merged = []
    for s, e in segs:
        if merged and s - merged[-1][1] < 0.35: merged[-1][1] = e
        else: merged.append([s, e])
    out = [[round(max(0, s - 0.1), 2), round(e + 0.25, 2)] for s, e in merged if e - s >= 0.2]
    return out, float(floor), float(thr), db

def main():
    mic, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(exist_ok=True, parents=True)
    model_name = sys.argv[sys.argv.index("--model") + 1] if "--model" in sys.argv else "large-v3"
    with wave.open(str(mic)) as w:
        sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16)
    segs, floor, thr, db = regions(x, sr)
    np.save(out / "mic_db20ms.npy", db.astype(np.float16))
    (out / "vad.json").write_text(json.dumps({"floor_db": floor, "thr_db": thr, "regions": segs}))
    print(f"VAD: floor {floor:.1f} dB thr {thr:.1f} dB, {len(segs)} regions, {sum(e-s for s,e in segs):.0f} s speech")
    if "--vad-only" in sys.argv: return
    # group regions into chunks <= 28 s (gaps < 1.2 s join) so Whisper has context
    chunks = []
    for s, e in segs:
        if chunks and s - chunks[-1][1] < 1.2 and e - chunks[-1][0] <= 28: chunks[-1][1] = e
        else: chunks.append([s, e])
    add_cuda_dlls()
    from faster_whisper import WhisperModel
    model = WhisperModel(model_name, device="cuda", compute_type="float16")
    x16 = x[:: sr // 16000].astype(np.float32) / 32768  # 48k -> 16k decimation (mic is lowpassed speech)
    words, segout = [], []
    for k, (s, e) in enumerate(chunks):
        a = x16[int(s * 16000): int(e * 16000)]
        res, info = model.transcribe(a, language="hi", word_timestamps=True, vad_filter=False, beam_size=5,
                                     condition_on_previous_text=False, no_speech_threshold=0.6)
        for seg in res:
            if seg.no_speech_prob > 0.8 and seg.avg_logprob < -1.0: continue
            ws = [{"text": w.word.strip(), "start": round(s + w.start, 3), "end": round(s + w.end, 3), "p": round(w.probability, 3)} for w in seg.words or []]
            words += ws
            segout.append({"start": round(s + seg.start, 2), "end": round(s + seg.end, 2), "text": seg.text.strip(), "lp": round(seg.avg_logprob, 2)})
        if k % 50 == 0: print(f"chunk {k}/{len(chunks)} t={s:.0f}", flush=True)
    (out / "words.json").write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")
    (out / "segments.json").write_text(json.dumps(segout, ensure_ascii=False, indent=0), encoding="utf-8")
    print("DONE", len(words), "words")

if __name__ == "__main__":
    main()
