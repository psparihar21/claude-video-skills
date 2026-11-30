# GTA 6 Ep 1 build scripts (Nov 18-29 2026)

Template for a story-game episode from ONE horizontal PS5 OBS recording (1440p30, 3 audio tracks). Paths inside still point at the deleted `%USERPROFILE%\Videos\pipeline\GTA6-Ep1\work`; copy the folder into the new job's `work\scripts\` and change `$w` / file names first. Python: `%USERPROFILE%\dev\demucs-env\Scripts\python.exe`, `PYTHONPATH=scripts`, cwd = `work`. Rules: `video-pipeline/references/channel-standard.md`.

Order used for the approved final:
1. `vad_transcribe.py` - mic transcript (energy VAD, Whisper per region, VAD off).
2. `menu_scan2.py`, `refine_menus.py` - menu / pause windows with exact edges; `plan.py` -> `plan.json` (keep / cut list).
3. `pieces.py` -> `pieces.json` (src pieces, paused-talk pieces on the blurred backdrop, crossfades).
4. `game_only.py` - game track = track 2 minus mic (track 2 had the mic in it).
5. `audio_build2.py` - voice chain + game ducked under speech -> `mix_full2.wav` (plan and mutes are empty on purpose: original game sound).
6. `render_episode.py` - every piece to HEVC NVENC, concat copy; `assemble_audio.py` - sample-exact audio with crossfades; mux.
7. `fx_plan.py` / `fx_render.py` / `fx_verify.py` - punch-ins and chapter lower-thirds re-rendered at keyframe windows only.
8. `cam_render.py` - camera box shown large during the setup tour.
9. `checks.py`, `orig_check.py` - loudness, sync, silences, frames; `make_timeline.py` - Resolve FCPXML/EDL; `report.py` / `write_report.py` - EDIT_REPORT.md.
10. `run_*.ps1` - detached runners with markers (`run_orig.ps1` is the last full chain).

Do NOT reuse: `music_*.py`, `demucs_sections.py`, `sections.py`, `mic_bleed.py`, `snd_test.py` (music removal the user rejected), `make_shorts*.py` (rejected Shorts; next time clip Shorts from the finished long video), `patch_final.py`, `render_cut.py` (one-off patches).

Only this README is published; the scripts stay in the local skills folder (they hold personal paths).
