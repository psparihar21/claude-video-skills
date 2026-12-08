# Myth / commentary video builder (GTA 6 Myths, approved 2026-12-02)

Built for `PS5 2026-11-30 22-52-21.mp4` (4.5 h, 2560x1440 30 fps, 3 OBS tracks) -> 54:51 final with 38 myths + SECRET MYTH.
The user's verdict on round 5: "now its perfect". Use this folder as the template for the next myth / tips / "I tested X" video.
Paths and source times inside the scripts are from that job: copy the folder into the new job's `work\scripts\` and change them.

Python: `%USERPROFILE%\dev\demucs-env\Scripts\python.exe -I` (has soundfile, numpy, scipy). Set `PYTHONIOENCODING=utf-8` when it prints Hindi.
Whisper runs in the video-timeline-copilot python (no soundfile there: feed it a 16 kHz wav and read with `wave`).

## Order
| Step | Script | Does |
|---|---|---|
| 1 | `run_transcribe.ps1` | Whisper large-v3 on the mic track (Hindi words + a `translate` pass in English to read the content). |
| 2 | `denoise.py`, `bleed_check.py` | DeepFilterNet on the mic (`--atten-lim 18`), check the game is not in the mic track. |
| 3 | `black_map.py` | blackdetect with the facecam cropped out (`crop=iw*0.78:ih*0.8:iw*0.2:ih*0.1`) -> `black_src.json`. |
| 4 | `retakes.py` | 2-word phrases repeated within 14 s -> retake candidates; review by hand, add to `RETAKES` in myth_plan.py. |
| 5 | `myth_plan.py` | **The edit.** `MYTHS` = (num, card name, verdict C/B/H, best-take source ranges). `keep_range` keeps speech + padding and squeezes silent gaps; `EXTRA` = forced full-keep ranges per myth (the proof shot: flip, crash, map, purchase, animal), picked by eye on contact sheets; `finish()` removes black screens (except talk over them) and RETAKES. -> `plan.json` |
| 6 | `timeline.py` | plan -> `timeline.json` (segments, card / verdict times, `FORCE` overrides for a verdict stamp time). |
| 7 | `build_pieces.py` | timeline -> `pieces.json` + `overlays.json`: cold-open HOOK clips, brand sting, MYTH #N cards, verdict stamps, talk-over-black -> `replay` pieces (slow-mo of the moment before the black, "REPLAY" tag; back-to-back replays chain), photo overlays (`supra_card`). |
| 8 | `gfx_jobs.py` + `run_gfx.ps1` | renders `brand/hf/myth_card.html` and `verdict.html` per myth to ProRes 4444 alpha `.mov`. `supra_card.py` = a CC-licensed photo card with the credit. |
| 9 | `render.py preview` / `render.py final` | one NVENC piece per entry (content-hash names, only changed pieces re-render), then concat. 720p h264 preview, 1440p HEVC final. |
| 10 | `audio.py` + `mix.py` | game + clean voice per piece; voice -16 LUFS; game -18 LUFS ducked -8 dB on Whisper + VAD speech, plus the **adaptive duck** (game held 12 dB under the median speech level). |
| 11 | `loud.py` | -14 LUFS, TP -2.5 limit before AAC. `run_round3.ps1` shows preview + audio + loudness + mux in one detached run. |
| 12 | `decision.py` | writes `edit-decision.md` with chapters (from the final clock) and every round's changes. |

## Review helpers (used for every user note)
- `where.py` - preview time -> source time and myth; writes per-myth transcript sheets `transcript/myth/NNN.txt`.
- `sheet.py START END [STEP]` - labelled contact sheet of the source (6 columns) to pick proof shots by eye.
- `edge.py A-B` - word times + 0.1 s mic energy, to put a cut on a real pause.
- `retx.py` / `retx_kept.py` - English translation of dropped / kept speech, to find jokes and lines that were cut.
- `words_at.py`, `read_tr.py`, `peak_in.py`, `hook_peaks.py`, `intro_dump.py` - quick lookups.

## What the user corrected (round by round)
1. Best take only, pauses out, game ducked, fast cuts, UFO/Bigfoot dropped, car myth last as SECRET MYTH.
2-3. Nudity blurred (tracked), funny clips kept.
4. Repeated words: keep the last take. Voice cleaned (DeepFilterNet). Game louder (-18 / -8 dB duck).
5. 33 notes, all about **showing the proof**: the action the voice talks about, the map he reads, the purchase, both tire bursts, the animal; no frozen frames under talk (REPLAY instead); verdict stamp on the verdict line, never mid-sentence; side chat and lines meant for the editor cut; game too loud in two spots (adaptive duck); promised photo added (Wikimedia CC BY-SA, credit on screen + description).
