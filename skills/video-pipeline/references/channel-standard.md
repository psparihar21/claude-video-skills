# Pushpstation channel standard (every "edit a video for my channel")

Written 2026-11-30 from every decision the user made Oct 14 - Nov 30 2026. **This is the one checklist for a channel edit.** `video-edit/RULES.md` still overrides it on any later rule; when the user corrects something, add the rule there AND update the line here.

The user said (2026-11-11 and 2026-11-30): whenever they ask for a video edit for the channel, run the whole chain - proper hook, intro, outro, transitions, cuts, sound, title, thumbnail - using the skills, without being reminded.

## 0. Before anything
- Ask once (AskUserQuestion, recommended first): long + Shorts / only long / only Shorts; anything the message did not say. Never ask what the message already answers.
- Never touch the original recording. Work in `%USERPROFILE%\Videos\pipeline\<Game>-Ep<N>\work\`.
- Read `video-edit/RULES.md` (newest rules at the bottom win) and this file. For a gameplay episode also `gameplay-longform-shorts/references/choices.md`; for a poster news Short `poster-news-short/references/choices.md`.
- Hardware: RTX 5070 laptop. NVENC (hevc_nvenc / h264_nvenc) for every encode; **torch only on CPU** (3 blue screens after torch-CUDA jobs, Nov 19-20). Long jobs run detached (Start-Process) with `.done` / `.failed` markers and resumable pieces. Free tools only.

## 1. Which route
| Input | Route |
|---|---|
| PS5 horizontal + `Vertical\` twin | `gameplay-longform-shorts` (its story-game variant for story games) |
| One horizontal PS5 recording, story game (GTA 6, TLOU) | this file + the GTA 6 Ep 1 scripts in `video-edit/scripts/gta6-ep1/` (map in its README.md) |
| Several horizontal PS5 recordings of one long story chapter, delivered in parts | this file + `video-edit/scripts/gta6-ch3/` (README.md + edit-decision.md, approved 2026-12-08): tightened to story + dialogue, 2 parts in 4K, 6 Shorts per part |
| One horizontal PS5 recording, myth / tips / "I tested X" commentary | this file section 2b + `video-edit/scripts/myths/` (README.md, approved 2026-12-02) |
| Tech / unboxing footage | `video-edit` (its My style: cards, push-ins, voice script) |
| News Short from posters | `poster-news-short` |
| Skit Short: trend clip + own phone footage of the TV + clean capture sound | `video-edit/scripts/skit-short/` (README.md, approved 2026-12-05) |
| Own published video to re-cut | `video-pipeline` Step 0 kind `edited` |

## 2. Cuts (gameplay episode)
- **Story game = the whole story, not the dead time** (RULES 2026-12-07). Remove pause/settings menus, maps, loading screens (incl. the sky-camera transitions), replayed overlap (restart: join by audio cross-correlation on a clean frame), and anything the user names. Keep every cutscene, every line of dialogue and every mission beat. Then tighten: stretches of 20 s+ with no subtitles and no action keep 3 s at each end (silent drives, walking to markers, phone apps, TV, wardrobe, shopping); every proposed trim is checked on a frame strip and story beats are vetoed; trim joins get a 10-frame dissolve. Builder: `video-edit/scripts/gta6-ch3/` (README.md). Never run `keep_list.py` on a full episode.
- Find menus by eye on 1-per-second contact sheets, then exact edges from frame differences (`menu_scan2.py`, `refine_menus.py`). Cut about 0.9 s past each menu so its blur fade is gone.
- Talking over a paused menu: keep the talk on the blurred backdrop with a slow push-in, and **keep the facecam box visible**. If the user shows something on camera (setup tour), enlarge the camera (`cam_render.py`).
- Nudity: tracked blur over it, never shown (RULES 2026-12-01; checked every 0.5 s across the kept timeline). Anything else the user flags: cut the whole shot at its scene edges, check frames on both sides.
- Myth / commentary videos: see 2b.
- Every cut: never inside a word (check against the mic transcript), 2-frame video crossfade, 0.4 s audio crossfade.

## 2b. Cuts (myth / commentary video; approved GTA 6 Myths, 2026-12-02)
- Best take of each retried myth only; inside a take, a repeated intro or restarted sentence keeps only the last one (`retakes.py`, cut on a real pause from `edge.py`).
- Squeeze silent gameplay, but **never the proof**: whatever the voice points at ('dekho', 'confirmed/busted', a reaction) stays whole - the flip, crash, both tire bursts, the jump, the purchase, the map he reads, the animal. Pick it by eye on contact sheets (`sheet.py`) and force it in (`EXTRA`).
- Cut side chat with friends and lines for the editor ('cut cut cut', 'agli bata'). Never end a myth mid-sentence.
- Black / death screen under talk: slow-motion REPLAY of the moment before it, never a frozen frame. Black screens without talk are cut.
- MYTH #N card at each myth start, CONFIRMED / BUSTED / HALF TRUE stamp on the verdict line; a moved myth becomes the closing SECRET MYTH. Chapters for every myth.
- When he promises a picture, add one: a CC-licensed photo (Wikimedia) with the credit on screen and in the description.
- Review the preview with the user by their preview timestamps; `where.py` maps them back to the source.

## 3. Hook, intro, transitions, outro
- **Cold open first** (4-8 s, no greeting or logo before it): 2-3 clips from the loudest real action, each starting just before its peak, readable muted (`action_peaks.py`, then look at frames). It is a teaser; the moment plays again later.
- **Brand pack v4** (cobalt / volt / coral, controller shapes, extruded type) via `video-edit/brand/brand_wrap.ps1`, 4K in, 4K out:
  - long: `-Mode long -IntroAt <end of cold open> -Note "<Game>" -Kind gameplay -Next "<next episode>" -Cuts "<chapter starts>" -SubAt <sign-off line>` -> 2.9 s sting after the hook, shape transitions at chapter changes, subscribe click, 15 s end screen (YouTube element positions per RULES 2026-10-29).
  - Short: `-Mode short -Note "<Game>"` -> end card "Watch full video / on YouTube".
- Inside gameplay: no wipes, no shake, no transition on every cut. Chapter starts get a small lower-third label; big reactions get a punch-in zoom (`fx_plan.py` / `fx_render.py`, re-rendered only at keyframe windows so cuts and sound stay exact).
- Captions: **never unless the user asks in that job**, and never over in-game dialogue (the game already shows subtitles).

## 4. Sound
- OBS: track 1 mix, track 2 game, track 3 mic. **Check track 2 really is game-only** (GTA 6 Ep 1 had the mic in track 2 too; `game_only.py` subtracts the mic, sample-exact, and asserts the voice is gone).
- **Game sound stays original.** Never run music separation (demucs) or mute windows on game audio unless the user asks again after hearing a sample: it ruined gunfire and engines and left silent gaps (Nov 25). Ask the user to turn in-game music / streamer mode on while recording; if copyrighted music is in the game track, keep it and warn about Content ID.
- Voice: OBS RNNoise already cleans the mic, so no DeepFilterNet unless the mic is noisy without it (`voice-enhance`). Chain: high-pass 80, light EQ, de-esser, compressor 3:1, limiter.
- Commentary videos: game -18 LUFS ducked -8 dB, plus the adaptive duck in `myths/mix.py` (game held 12 dB under his median speech level, speech from VAD as well as Whisper).
- Mix: voice -16 LUFS, game about -21 LUFS ducked 10 dB under speech (150 ms / 400 ms ramps), final **-14 LUFS, true peak <= -1.5 dBTP** after AAC (limit before AAC at about -2.5).
- No added music bed under gameplay. SnipSound only where a bed is needed (end screen, news Shorts).
- Checks: `silencedetect` (no silent gap >= 2 s that the recording does not have), A/V length within 0.05 s, sync constant across start / middle / end.

## 5. Shorts
- From a gameplay episode: **clip them out of the finished long video** (same picture and original sound), never rebuild the audio.
- 6-7 complete mini-stories from across the whole episode (setup -> action -> payoff such as WASTED / escape), 50-62 s, cut between dialogue lines; show the candidate list first and let the user pick.
- Layout: centre crop for third-person gameplay, blurred fill for cutscenes and two-shots; hook line on top for 3 s; brand short wrap; -14 LUFS.
- Multi-part chapter (approved GTA 6 Ch.3, 2026-12-08): **6 Shorts per part**, each a different mission, each with its own 1080x1920 cover (different frame, title, chip colour, AI pose or side) and its own title + description; never repeat a title or cover across the batch.
- From a myth / commentary long video (2026-12-02): every myth in exactly one Short - solo Shorts (30-56 s) for big visual payoffs, themed 3-4 myth combos for the rest; **portrait layout = webcam band on top + game cropped to fill below, never letterboxed**; question title, verdict badge over the burned stamp, progress dots; punch-in hard cuts, 0.3 s slide between myths; Kevin MacLeod CC BY bed ducked under the voice; `video-edit/scripts/myth-shorts/` (README.md).

## 6. Title, thumbnail, description
- **Thumbnail:** `viral-thumbnail` **cutout layout (default since 2026-12-02)**: the user as AI game-cover art made from their own face (Canva), sticker outline over a bright frame of the video's hero object, 2 variants for Test & Compare. Older: bold layout (2026-11-29): bright daytime action frame from the recording, the user's own face in the right panel (ask for a bright front-facing photo; a game lead character only as a stand-in, and say so), 3-4 word title bar, big `#N`. Check the 168 px phone view. No language word, no logos, no generated people.
- **Title:** English, honest, the game name in the first ~40 characters, 55-70 characters, ends `| Episode N (PS5)`. Every claim ("first GTA ever", "without piracy", prices) must match what the user says in the recording, the thumbnail and the description - ask when two of them disagree.
- **Description:** hook line from the footage, what happens, chapters from the FINAL video (checked on frames), platform line, 3 hashtags last; tags line. Research the game facts first. All copy **in chat code blocks, never a file**; say web search gives no CTR or search-volume data.

## 7. Gates (the user only clicks)
1. The intake question. 2. `edit-decision.md` + a 720p preview of the hook, sting and joins -> wait for "yes" before the 4K render. 3. Shorts picks. 4. Thumbnail. 5. Any deletion (list what and how big; it cannot be undone).

## 8. Deliver
- Run the checks (loudness, ffprobe, blackdetect, silencedetect, frames before/after every cut, `video-edit/references/prepost-check.md`). Say what was not watched or listened to.
- Final folder (2026-12-08): ONE flat folder `%USERPROFILE%\Videos\<Game> <Ep> - Ready to Upload\` with only the files to post (long parts + thumbnails A/B, Shorts + their covers, each image named to sort next to its video); open it in Explorer. The long video is delivered in **4K** (3840x2160 HEVC, upscaled from a 1440p source with scale_cuda lanczos; RULES 2026-12-02). Send the small files with SendUserFile.
- The user reviews that folder first. Only after their OK: save any new scripts into the skills, then delete the work folder and previews (`Remove-Item -LiteralPath <folder> -Recurse -Force`). Never the original recordings.
- After the user says it is all uploaded (2026-12-08): delete the Ready to Upload folder; then list the original recordings and any older job folders with sizes and ask once per group (they cannot be re-edited once gone).
- End with: file paths, loudness, chapters, titles/description in code blocks, "Anything to change? Should it become a rule?"
