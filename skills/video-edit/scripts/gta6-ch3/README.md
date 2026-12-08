# GTA 6 Chapter 3 build scripts (Dec 6-8 2026) - APPROVED 2026-12-08 ("i like the content good job save these in the skills")

The approved template for a long story chapter recorded over several sessions and delivered as 2 parts + 6 Shorts per part.
`edit-decision.md` here is the record of what was kept, cut, blurred and delivered (use it as the model for the next one).

Two-part story episode from FIVE horizontal PS5 OBS recordings (GTA6 profile: 1440p30, one game-audio track, no mic/cam).
Builds on the approved Ch.2 builder (multi-file: every piece carries a source index `k`). Python: `%USERPROFILE%\dev\demucs-env`
(NudeNet / OpenCV parts: `%USERPROFILE%\dev\blur-env`), cwd = the job's `work` folder, `sources.json` = list of recordings.

Order used:
1. Proxies + game WAV per file; `gray_k.raw` (2 fps 320x180), `thumb_k.rgb`, `band_k.raw` (subtitle band 560x72 of the 960x540 proxy).
2. `menuscore*.py` (map / pause-list / weapon-wheel templates) -> `menuspans2.py` -> `confirm.py` -> `refine.py` (frame-accurate) -> `cuts_auto.json`.
3. `nn_scan.py` (NudeNet 2 fps) + `nn_review.py` sheets; club blur boxes in `build.py` CLUB_BOX, burned in by `blur_src.py` (check with `bchk*.py`).
4. Tightening (RULES 2026-12-07): `subfeat3.py` (dialogue = game subtitles) -> `trim_plan.py 20 3 3 --write` (+ `protect.json` for races/chases)
   -> `trimsheet.py` (look at EVERY trim) -> `apply_trims.py` (veto story beats) -> `plan.py` -> `edge_fix.py` / `edge_fix2.py` (repeat until 0).
5. `build.py` -> pieces, overlays, chapters, gfx jobs; `run_gfx.ps1` (HyperFrames cards); `render.py P preview|final4k`; `audio.py P`; `loud.py P`.
6. Checks: `qc_joins.py P video` (before/after frames of every join), `reel.py` (review reel), `ascii_check.py` before any render.
Runners: `run_p1.ps1`, `run_p2.ps1`, `run_both.ps1`. `finalize.py P OUT` joins 4K pieces + audio, deleting pieces as it goes (disk).
7. 4K: `run_4k.ps1` = per part `render.py P final4k` -> `finalize.py` into `..\UPLOAD\` (one part at a time; checks free disk first). ~1.8x realtime on the RTX 5070.
8. Shorts (Dec 8, from the FINISHED 4K long video): find the moment with `psheet.py` (labelled frames of the long video) and
   `subruns.py P START END` (dialogue lines on the long timeline: cut only between them). Put the segments in `short.py` SHORTS
   (start, end, crop centre; optional HUD inset such as the race position counter, with the second it disappears).
   `short.py NAME FINAL OUT [--test]` (test on the 720p preview first) -> `brand_wrap.ps1 -Mode short -Note "GTA 6" -IntroShift 410`
   -> `short_loud.py IN OUT` (-14 LUFS, TP <= -1.5). Keep the payoff out of the last 3.6 s: the brand end card covers it.
9. Before the 4K render (Dec 8): `tabscan.py` finds any pause screen the menu templates missed by the pause TAB BAR (any map style;
   it caught a light-style map in Part 2 that every other detector missed). Cut it in plan.py, rebuild, rerun audio/loud for that part.
10. Shorts: 6 per part (user, Dec 8), all defined in `short.py` SHORTS (None as crop centre = whole frame over a blurred fill, for cutscenes);
    `run_shorts.ps1 NAME ...` builds them from the 4K finals AFTER the 4K render (NVENC contention made one 4K piece fail once).
    Covers: viral-thumbnail `examples/gta6-ch3/make_ch3_covers.py` (one cover per Short, 5 AI poses + mirrored copies; the Canva AI credit quota ran out after 4 images on Dec 8; when it is empty, reuse the saved poses in viral-thumbnail/assets). Long thumbnails A/B: `examples/gta6-ch3/brief_p*_thumb_*.json`.
    Club bed: `video-edit/brand/music/` (Kevin MacLeod, CC BY 4.0, credit in CREDITS.txt); audio.py reads it from `music_dl\`, so copy it there.
11. Deliver (user, Dec 8): the runners write to `..\UPLOAD`; at the end move every file to post into ONE flat folder
    `%USERPROFILE%\Videos\<Game> Ch<N> - Ready to Upload` (parts + thumbnails A/B, `Short NN - slug.mp4` + `- cover.jpg` side by side)
    and open it. The user reviews there first; only after their OK delete the work folder and the phone previews (`Remove-Item -Recurse -Force`).
    Titles / descriptions / tags go in chat code blocks only.
