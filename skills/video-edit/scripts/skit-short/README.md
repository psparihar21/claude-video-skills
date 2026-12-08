# Skit Short: trend clip + own phone footage + clean game sound

Built for the Friday-plan GTA 6 Short (Dec 4-5 2026, approved as v4). Final: `%USERPROFILE%\Videos\pipeline\Friday-Plan-Short\UPLOAD\Friday-Plan-GTA6-Short.mp4`, 47.1 s, 1080x1920 30 fps, BT.709 tv range, -14.4 LUFS.

Story: viral trend question (2.9 s, "Be honest, what do you do on Friday nights?") -> phone: finger on the PS button, controller lights up, pan over food and beer, PS logo on the TV (PS5 startup chime, hit on the logo) -> GTA VI title -> full GTA 6 intro filmed off the TV with the clean game music from an OBS capture laid under it -> zoom into the TV -> Jason drinks a beer and throws the bottle -> Pushpstation end card.

## Files
- `stab.sh` - two-pass vidstab of each phone range at 1440x2560 (`stab/R<n>.mp4`, time 0 = range start). Run from the job's `work\`.
- `build.py` - everything else (run with the faceless-vo-script `.venv` python): eased speed ramps (setpts with a quadratic time map) instead of jump cuts, xfade dissolves, zoompan punch-in / zoom-into-TV / ease-out, grade, colour conversion, all audio placed from event times, two-pass loudnorm. Then `brand\brand_wrap.ps1 -Mode short -NoIntro -Line1 Subscribe -Line2 "for more GTA 6"`.
- Paths and times inside both are this job's (phone `VID_20261204_223417714.mp4`, capture `GTA6 2026-12-03 20-31-33.mp4`); copy to the new job and edit the constants and key lists.

## How it was done (reuse these)
- Phone audio is never used (road + fan noise); every sound comes from clean sources.
- Phone footage of the TV + an OBS capture of the same game screens: match two visual events (here the six stars and the Rockstar logo) to get one offset (phone = capture + 29.0 s) and lay the capture audio under the phone picture.
- An in-game action you can't see clearly (the bottle throw) can be found as a sharp transient in the phone audio (highpass 1.5 kHz, peak vs local mean); a cleaned 0.7 s of it (highpass 200, afftdn) can be the action's sound effect.
- PS5 startup sound: swell 0.95-4.93 s then the hit; the swell is slowed with atempo 0.82 so it starts right after the PS-button click, and the hit lands on the cut to the TV logo.
- Ramps: only through continuous camera moves; 1x on the moments (press, light, food, logo), 3-5x through holds and pans, speed eased between keys.

## Pitfalls
- Phone video is full-range BT.601 (`yuvj420p`, `pc`); the trend clip is limited-range BT.709. Convert every shot (`scale=out_range=tv:out_color_matrix=bt709,format=yuv420p` + colour tags) or brightness jumps between shots.
- vidstab: a centred zoom (`optzoom=1`) cut a head at the top of the phone frame off at the neck. For shots where something important touches the frame edge use `optalgo=gauss:optzoom=0:zoom=0:crop=keep` (no zoom, steadier with `smoothing=80`). The default L1 path refuses `optzoom=0` without a `zoom` budget and then does nothing.
- `ffmpeg` inside `while read` loops eats the heredoc: always `-nostdin`.
- `concat` changes the timebase to 1/1000000: `settb=1/30` after it, and on every xfade input.
- `-shortest` in the final mux dropped 4 video frames; make sound and picture the same length and leave it out. Pad the mix (`apad=whole_dur`) when the picture ends on a held frame.
- `brand_wrap.ps1 -Mode short`: the end card window drifts a few frames (v3: stopped 5 frames before the end; v4: started 0.5 s late). Measure the top-left corner per frame (card ~182 UAVG) and, if it drops early, clone its last frame (`trim=end_frame=N,tpad=stop_mode=clone:stop=K`).
- Only what the phone recorded can be shown: if the TV image runs off the phone frame (head cut at the top), the only fix is re-recording from the capture card.
