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
| Tech / unboxing footage | `video-edit` (its My style: cards, push-ins, voice script) |
| News Short from posters | `poster-news-short` |
| Own published video to re-cut | `video-pipeline` Step 0 kind `edited` |

## 2. Cuts (gameplay episode)
- **Story game = the whole episode.** Remove only pause/settings menus, loading screens, replayed overlap (restart: join by audio cross-correlation on a clean frame), and anything the user names. Never cut quiet gameplay; never run `keep_list.py` on a full episode.
- Find menus by eye on 1-per-second contact sheets, then exact edges from frame differences (`menu_scan2.py`, `refine_menus.py`). Cut about 0.9 s past each menu so its blur fade is gone.
- Talking over a paused menu: keep the talk on the blurred backdrop with a slow push-in, and **keep the facecam box visible**. If the user shows something on camera (setup tour), enlarge the camera (`cam_render.py`).
- Nudity or anything the user flags: cut the whole shot at its scene edges, check frames on both sides.
- Every cut: never inside a word (check against the mic transcript), 2-frame video crossfade, 0.4 s audio crossfade.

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
- Mix: voice -16 LUFS, game about -21 LUFS ducked 10 dB under speech (150 ms / 400 ms ramps), final **-14 LUFS, true peak <= -1.5 dBTP** after AAC (limit before AAC at about -2.5).
- No added music bed under gameplay. SnipSound only where a bed is needed (end screen, news Shorts).
- Checks: `silencedetect` (no silent gap >= 2 s that the recording does not have), A/V length within 0.05 s, sync constant across start / middle / end.

## 5. Shorts
- From a gameplay episode: **clip them out of the finished long video** (same picture and original sound), never rebuild the audio.
- 6-7 complete mini-stories from across the whole episode (setup -> action -> payoff such as WASTED / escape), 50-62 s, cut between dialogue lines; show the candidate list first and let the user pick.
- Layout: centre crop for third-person gameplay, blurred fill for cutscenes and two-shots; hook line on top for 3 s; brand short wrap; -14 LUFS.

## 6. Title, thumbnail, description
- **Thumbnail:** `viral-thumbnail` bold layout (default since 2026-11-29): bright daytime action frame from the recording, the user's own face in the right panel (ask for a bright front-facing photo; a game lead character only as a stand-in, and say so), 3-4 word title bar, big `#N`. Check the 168 px phone view. No language word, no logos, no generated people.
- **Title:** English, honest, the game name in the first ~40 characters, 55-70 characters, ends `| Episode N (PS5)`. Every claim ("first GTA ever", "without piracy", prices) must match what the user says in the recording, the thumbnail and the description - ask when two of them disagree.
- **Description:** hook line from the footage, what happens, chapters from the FINAL video (checked on frames), platform line, 3 hashtags last; tags line. Research the game facts first. All copy **in chat code blocks, never a file**; say web search gives no CTR or search-volume data.

## 7. Gates (the user only clicks)
1. The intake question. 2. `edit-decision.md` + a 720p preview of the hook, sting and joins -> wait for "yes" before the 4K render. 3. Shorts picks. 4. Thumbnail. 5. Any deletion (list what and how big; it cannot be undone).

## 8. Deliver
- Run the checks (loudness, ffprobe, blackdetect, silencedetect, frames before/after every cut, `video-edit/references/prepost-check.md`). Say what was not watched or listened to.
- Final folder: `<pipeline>\<Game>-Ep<N>\UPLOAD\` with only the files to post (long, Shorts, thumbnail). Send them with SendUserFile.
- After the user's yes: save any new scripts into the skills, then delete the work folder (`Remove-Item -LiteralPath <folder> -Recurse -Force`). Never the original recordings.
- End with: file paths, loudness, chapters, titles/description in code blocks, "Anything to change? Should it become a rule?"
