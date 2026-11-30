# Decisions and corrections (MycoPunk session, 22-23 Oct 2026)

Newest decisions override older ones. Dates are 2026.

## What the user asked, in order
1. "one horizontal and other vertical: long format video from horizontal, shorts from vertical; research how gameplay should look in these formats; use all skills and tools"; Shorts end with "watch full gameplay on the channel"; the long video ends with "thanks for watching, like and subscribe if you liked it, join back for the next gameplay of Mafia: The Old Country".
2. After the first cut: "like the 2nd Short, the long video is perfect". Changes to the Short: remove captions, double the length with more clips and fast cuts, start by showing which game it is with the poster, like the long format; render both in 4K.
3. "keep these two files, remove the other clips".
4. "create a thumbnail for YouTube long and Short, and the description for the long video, captions for Shorts and Instagram".
5. "don't save title/description/captions in a doc, show them in chat so I can copy and paste; research the net for what can go viral and keep it related to our video". (Shown in chat in code blocks; saved doc deleted.)
6. "save the scripts and all the changes in the skills".

## What was built and accepted
- Long: 15:21, 36 segments, 4 s action cold open, mic and game rebuilt from tracks 3 and 2 (voice -16, game -23 ducked, final -14.6 LUFS, peak -2.4), outro card over the last 9 s (his own sign-off), 3840x2160 60 fps HEVC, 3.45 GB.
- Short: 89 s, 12 fast cuts (blast, cowboy joke, cockroach, welding + jetpack, punch, space, "full tabahi"), zoom-punch 1.10 to 1.0 over 0.2 s on every live cut, no captions, 2.85 s "NOW PLAYING / MYCOPUNK / PS5 GAMEPLAY · PS PLUS" poster card over the opening blast, 3.5 s "WATCH THE FULL GAMEPLAY on the channel" card, -14.3 LUFS, 2160x3840 HEVC.
- First-round Shorts (1080p, captions, hook title) are superseded; the user liked the jetpack one best, so a jetpack/welding block stays in every Short version.

## Lessons (do not repeat)
- 4K in one filter graph: "Cannot allocate memory", 0-byte or 4-second output. Render per segment, concat with `-c copy`.
- A 4K render that ends mid-way (the machine slept, the date rolled over): the progress file shows the last finished segment; resume from the next one.
- Loudnorm `linear=true` alone let AAC peaks reach +0.2 dBFS on the long file; target TP -2.5 and add `alimiter=limit=0.7:level=disabled`, then measure the m4a.
- Hindi captions timed from Whisper on sparse speech were unreliable (clumped times, a hallucinated "subscribe kar do"). For captions re-transcribe the clip alone with VAD off and still treat times as approximate. Captions are not wanted in the finished Short anyway.
- The vertical file has an intermittent bright green strip at the bottom of the game area. Do not pick a thumbnail or cover frame that shows it (it appeared at 3.5 s of the Short; a calm arena frame at 14 s was clean).
- The vertical frame is about 1080x956 game on top and the facecam below with black side bars; a text block over the facecam's top band is clear of the face.
- Facecam in the horizontal file is bottom-left (about 230x360 px at 1080p). It stays in the long video as is (HUD fully visible).
- Whisper `--prompt` with game names leaked into silence as fake speech: leave the prompt out on gameplay commentary.
- PS5 hub frames show an avatar and the icon row; crop the poster to the art only.

## Copy that was approved (shape to reuse)
Research first: search the game's facts (developer, publisher, release date, PS Plus tier, what the game is) and treat them as claims with sources. Only describe what is in the footage. For the MycoPunk run: co-op looter shooter by Pigeons at Play, published by Devolver Digital, 1.0 on 20 Oct 2026, PS Plus Game Catalog (Extra/Premium) from day one; grid-based weapon upgrades; Borderlands-like look. No search-volume data came from the web search; say so.

Long titles (<60 chars, game + PS5 first), rank 1 = search phrase:
- `MycoPunk PS5 Gameplay: First Look (PS Plus, Hindi)`
- `MycoPunk Is on PS Plus: Is It Worth Playing? (PS5)` (a question the video answers)
- `I Tried MycoPunk on PS5 (Jetpack, Bosses, Upgrades)`

Long description shape (under 120 words): line 1 stands alone with game + PS5 + PS Plus + language; one line of who/what/release; one line of what is in the video; "Next gameplay on this channel: <game>."; chapters (first at 0:00, each verified on frames, checked to a few seconds); `Not affiliated with <developer>, <publisher> or Sony Interactive Entertainment.`; 3 hashtags last. No "like and subscribe" in the description unless asked.

Short title (English only since 2026-11-03): one question (`Is MycoPunk worth playing on PS Plus? #Shorts`) and one statement (`MycoPunk on PS5: jetpack, bosses and chaos #Shorts`). Short description: 1-2 lines, full gameplay is on the channel, `#Shorts #<Game> #PS5`. Instagram: hook in the first 125 characters, channel pointer, next game, blank line, 7 specific hashtags (`#<Game> #PS5 #PSPlus #PS5Gameplay #Gaming #IndianGamers #FPSGames`), no #fyp/#viral. Hashtag counts from the research: 2-4 for Shorts, 5-10 for Reels (vendor blogs, loosely).

Thumbnail (video-packaging, Path B local renderer): hook `FIRST LOOK`, eyebrow `PS Plus game`, frame from the final video with the boss and gun visible (2.0 s; the type covered 15% of the subject; the right-side variant covered 40% and was dropped). Shorts cover: hook `MYCOPUNK`, eyebrow `PS5 gameplay`, clean frame.

# TLOU2 Ep 1 session (10-11 Nov 2026): corrections and lessons, newest wins

## What the user asked, in order
1. "uses these clips to create ep of gameplay of last of us part 2, it has 2 recording each of long video and short video, it a full gameplay like my channel ep1 and for shorts just create gameplay shorts and points that watch full video on youtube" (4 files in `PS5 Recordings`: two horizontal, two vertical, one continuous playthrough).
2. After my first cut: "you have made the cuts in the gameplay that i dont want" (keep_list.py thinned a story game: wrong. Story episodes keep all gameplay), "i have restarted the game when the player was singing in the start, sync that and do a proper cut it should not overlap" (recording 2 replays the last ~100 s of recording 1), "you have not used any skills or tools, i need the gameplay with the proper hook intro outro like my video, whenever i say video edit for my channel you have to do that" (run the whole chain: voice-enhance, mix, hook, brand_wrap, packaging; never hand-roll a plain cut).
3. "when it will be ready?" / "is it done?" - give honest time estimates from measured speeds. 4K upscale of 87 min took ~2 h 20 min; offer 1080p (~40 min) as the faster option.
4. "recreate the short and keep the exciting part, right now it looks too boring" - Short v1 used calm clips; v2 only action, 11 clips + 3.5 s tail, 46 s.
5. Package: "description and thumbnail and captions and title full package according to our channel". Titles: the user wants "The Last of Us 2 Gameplay | Game Critic | Story" style (pipes, game name first). Thumbnails: see `viral-thumbnail` skill.

## Facts and numbers
- Recordings: rec 1 18:54 (1080p60, 17.9 min: settings + opening cutscene, ends in the Skip Cinematic menu), rec 2 19:56 (1440p30, 75 min). Audio lag rec2 = rec1 - 958.91 s. Join rec1 1052 s = rec2 93.09 s. Vertical offsets +1.83 s / +1.67 s.
- Long: hook 6.3 s + rec1 214-1052 + rec2 93.09-4505.4 + 15 s end screen = 87:51, 3840x2160 60 fps HEVC, 20.6 GB, -14.2 LUFS, peak -1.2 dBTP. Short v2: 46 s, 2160x3840, -14.4 LUFS, peak -2.2.
- Game: The Last of Us Part II Remastered on PS5, Naughty Dog / Sony Interactive Entertainment, released 19 Jan 2024; added to PS Plus Game Catalog (Extra/Premium) 26 Sep 2025 per Gematsu and Push Square, but not confirmed for Nov 2026, so the copy did not claim PS Plus.
- Chapters were taken from frames of the final video: timeline T = rec2 time + 751.21 s after the join.

## Lessons (do not repeat)
- Two PowerShell runs sharing one WorkDir overwrote each other's segments (`moov atom not found`). One run per WorkDir, check `tasklist` for stray ffmpeg before relaunch.
- A cut list file without a trailing newline glued two numbers together (`1062.01088.16`) when `cat`-ed with another file; join with `(cat a; echo; cat b) | grep .`.
- `np.convolve` of a 160k-sample window over 4M samples took 10+ minutes; use cumsum for local energy.
- `ffmpeg drawtext` segfaulted on this build; do not use it (put times in file names or tile order instead).
- `sleep` in a foreground Bash call is blocked; wait with a Monitor until-loop or run in the background and read the log.
- Mic stem at 16 kHz is for analysis only; the mix needs 48 kHz stems (`-ar 48000`).
- The Short end card text now lives in `video-edit/brand/hf/outro_short.html` ("Watch full video" / "on YouTube"); `.bak` has the old wording.
- Do not start the 4K render before the user says yes to the preview (a 4K render was started early and had to be cancelled).

# Overcooked 2 "Playing with friends" Ep 2 (14 Nov 2026): lessons
- Mic track 3 was silent (-70 LUFS); the user recorded the room voice on the phone (`Downloads\Mobile Devices\*.aac`). Sync by cross-correlating phone vs game track at several points (phone = game - 99.87 s, drift < 50 ms over 40 min), pad with `adelay`, then voice-enhance and use it as the Mic in mix_audio.ps1. The voice was clear (2.7k words of Hindi banter).
- Co-op party game episode: keep every level from its recipe card / intro to the end of its Kitchen Complete screen, plus story cutscenes; cut only map walking, Initializing loaders and black. Shape transition (`-Cuts`) at every join. 36:46 from 45:38.
- Contact sheets made with `-ss X -t Y -i ... fps=1/2,tile` were off by 1.5 to 16 s at some boundaries; the first cut list started levels on loading screens and cut off Time's Up + results. Always confirm every segment start and end with single-frame accurate seeks (`-ss t -i src -frames:v 1`) at 1.5 s steps before rendering.
- Short for a wide top-down game (Overcooked): the Aitum vertical is a centre crop that loses the players, so build the Short from the HORIZONTAL file: full-width gameplay band, blurred fill, brand header (game name extruded + "PLAYING WITH FRIENDS · EP 2" volt chip) and a coral "WATCH FULL EP ON YOUTUBE / PUSHPSTATION CHANNEL" bar under the band. Clips picked from loudest voice reactions (action_peaks.py on the voice), opener = the most chaotic shout. 19 clips, 2:00 as asked. Script: `scripts/overcooked/render_short.ps1` + header.py.
- Python with numpy/Pillow on this PC: `C:\voice\chatterbox\.venv\Scripts\python.exe` (the faceless-vo-script venv had no numpy). Pillow reading a .py with `·` needs `encoding='utf-8'` or the chip shows "Â·".
