# Myth Shorts from the finished long video (GTA 6 Myths, 2026-12-02)

Turns the approved 4K myth video (`UPLOAD/GTA6-Myths-final-4K.mp4`, 54:51, 38 myths + bonus + secret) into 18 vertical Shorts:
8 solo Shorts for the big visual myths (30-56 s) + 10 themed combos of 3-4 myths (57-88 s). Every myth appears in exactly one Short.
Paths inside the scripts are from that job; copy the folder to the new job's `work-shorts\scripts\` and change them.
Python: `%USERPROFILE%\dev\demucs-env\Scripts\python.exe -I` (numpy, PIL). `-I` ignores PYTHONIOENCODING: scripts call `sys.stdout.reconfigure(encoding="utf-8")` for Hindi.

## Format the user wants (2026-12-02, after rejecting a letterboxed version)
"shorts are not in correct format i want in potrate format means video also and cut my face cam and add it on the top"
- **Never letterbox the 16:9 frame in a Short.** Fill 9:16: facecam band on top (2160x1300, cropped from the long video's webcam box,
  face below the Shorts top bar), thin volt line, game cropped to fill 2160x2540 below (crop x 1001-2838 of 3840: clear of facecam and minimap).
- **Opening, one thing at a time** (user 2026-12-03: "keep the intro also just show the things one by one first into then number and make the number little small and then the tiitle"):
  brand intro panel 0-2.6 s (`brand_wrap -IntroShift 410` = in the top of the game area, where the card goes) -> the long video's own myth card
  (`brand/hf/myth_card.html`, same label/number/name/shape, re-rendered by `card_jobs.py` + `run_cards.ps1`) at 78 % size, centred at y 1400,
  for 3.4 s -> question title (chip "GTA 6 MYTH #N Â· i/n" + 2-line Impact question) at y 1320, just below the volt line, to the end. Combos: each
  next myth starts with its card, then its title. Nothing ever overlaps the face band ("my face should be visible wholely").
- The long video has its big card burned in for ~3 s at each myth start (`cards.py` measures it -> `cards.json`). Those seconds are re-rendered
  from the ORIGINAL OBS recording (`piece_obs`: same crops after scaling 2560x1440 to 4K; sound stays the final's), located by audio
  cross-correlation (`align.py`, `align_all.py` -> `align.json` = final time -> OBS time; both halves of a 4 s window must agree; check
  borderline ones on the facecam picture). The final is an exact 1.5x scale of the source (checked by frame difference).
- **One verdict sticker only** (user 2026-12-04: "showing confirmed and busted sticker twice as overlaying each other just keep 1"): from
  0.7 s before the long video's stamp to the end of that piece the picture comes from the OBS recording too (`align_stamps.py` ->
  `stamp_align.json`, piecewise offsets: 6 of 39 verdicts sit on an edit cut, found where 0.2 s audio chunks switch offset). Then the badge
  (CONFIRMED green / BUSTED red / HALF TRUE blue) is centred low in the game area (y 2560, off the faces, clear of YouTube's side buttons),
  0.35 s before the stamp time. `CLEAN_SKIP` in plan.py = verdicts where the OBS picture is unusable (M10: black, the long video showed a
  replay): those keep the long picture and the old badge spot that covers its stamp. Check every verdict with `check_verdict.py`.
- Combos: progress dots (1 2 3, filled with check / X / 50%) right under the question title (y 1980), shown with the title (not during the card).
- **Ending** (user 2026-12-04: "cut 1 sec from the last as it shows the beginning for another myth"; then 2026-12-05: "cut was stopped
  while i was saying myth confirmed and frame got stuck and still i can see the two confirmed stickers"): cut the **picture** away from the
  long video before its next myth, never the **voice**. The sound runs to the range end R (a word end), the picture is the clean OBS
  recording running on under the title + centred badge, a 0.6 s beat, then the end card. Never a frozen frame (`tpad clone` read as
  "stuck"). A `CLEAN_SKIP` myth (OBS black after "wasted"; the long video held a still with its own stamp): game area = a clean "wasted"
  frame from the recording with a slow push-in, facecam live, badge centred. The long video's wipe sound (brand `transition.wav`, unity)
  can start inside the last words (M5: R-0.34): subtract it. `END_CUT` in plan.py + render_short.py still do the old thing;
  `tailfix.py` (this folder) re-ends finished Shorts this way. Fold it into render_short.py before the next myth job.
- Do not over-trim a myth (user 2026-12-04 on a 3-myth combo: "skips most of the thing"): keep the setup, the attempt and the payoff, not
  just the question and the verdict. A myth with a real journey (map, location, getting there) gets its own Short with location pins
  (`PINS` in plan.py, `gfx.pin`), e.g. Short 19 Arthur Morgan's hat: intro -> map PORT GELLHORN -> YARD SALE -> the hat.
- Hard cuts inside a myth with a 1.08 -> 1.0 punch-in over 0.2 s; 0.3 s `smoothleft` xfade + acrossfade between myths.
- A piece never opens on the long video's cobalt transition (`blue.json`, trim the start); ends keep it (it carries the end of the sentence).
- Music: Kevin MacLeod "Hyperfun" / "Funkorama" (incompetech.com, CC BY 4.0, credit line in every description), bed at -24 LUFS before
  a 5:1 sidechain duck on the voice; "Volatile Reaction" was too dense (-7.9 LUFS). SnipSound files are only free inside its own web editor now.
- Brand: `brand_wrap.ps1 -Mode short -Note "GTA 6 Myths" -Tag "Myth tested" -IntroShift 410` (panel in the top of the game area, before the card), end card over the 3.65 s tail. Result -13 to -15.4 LUFS, peak -2 dBFS.

## Order
| Step | Script | Does |
|---|---|---|
| 1 | Whisper (`gta6-ep1/vad_transcribe.py`) on a 16 kHz mono wav of the final | word times of the FINAL clock (the long job's work folder was deleted) |
| 2 | `chapters.py` | chapter list (from the long video's description) -> `chapters.json`, `transcript/by_myth.txt` |
| 3 | `stamps.py`, `stamps2.py` | verdict stamp times from pixels (volt = confirmed, coral red = busted in windows, sky blue = half true) |
| 4 | `blue.py` | cobalt brand transitions -> `blue.json` (ignore blue maps by hand) |
| 5 | `strips.py`, `sheet.py`, `words_at.py` | proof shots by eye, cut points on word ends |
| 6 | `plan.py` | **the edit**: per myth (chip, question, verdict, ranges) + the 18 Shorts and their music. Asserts every myth used once |
| 6b | `cards.py` | length of the burned-in myth title card at each myth start -> `cards.json` |
| 6c | `align_all.py` | each myth's first piece -> its time in the original OBS recording -> `align.json` (~10 min) |
| 6d | `card_jobs.py` + `run_cards.ps1` | the myth cards again with alpha (40 x HyperFrames, ~20 min) |
| 6e | `align_stamps.py` | each verdict -> OBS time(s) -> `stamp_align.json` (~1 min; `align.py` energy is a running sum now) |
| 6f | `sheet_range.py NAME A B STEP` | long-video contact sheet of a span, to re-cut a myth |
| 7 | `render_short.py ID...` | cached pieces (`pieces_v3`) -> raw Short; asserts every verdict stamp is inside a range |
| 8 | `wrap_all.ps1` / `run_all_v2.ps1` | brand wrap each raw as soon as its `short-ID.json` exists |
| 9 | `check_open.py`, `check_verdict.py` | contact sheets of every opening and every verdict, look before copying to UPLOAD |

Research (2026-12-02): Shorts may run 3 min, but blogs put the best length at 20-60 s (Quso, Opus, Adobe); no CTR data. Solo Shorts for
myths with a big visual payoff, 3-myth combos (one theme) for the rest.
