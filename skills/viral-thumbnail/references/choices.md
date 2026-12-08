# Decisions and corrections (TLOU2 Ep 1, 2026-11-11), newest overrides older

1. First thumbnail (video-packaging, a motion-blurred gameplay frame, hook "EPISODE 1" + "FULL GAMEPLAY"): "thumbnail is not good, create a good thumbnail which can get viral; if you can get a good image use the official image".
2. Official PlayStation Store key art (Ellie in flooded Seattle, 3840x2160, no title text) + big title + volt "2" + round face badge: accepted as the direction.
3. "its ep1 not full gameplay and my face is not looking good" - the tag must say `EP 1`, never "full gameplay"; the first face crop (side-looking, from the horizontal facecam) was rejected.
4. "my mouth is open" - the second face (front-facing but mid-word) was rejected. Chosen: vertical OBS file, recording 1 at 190 s, mouth closed, frontal, serious look.
5. "this one is better but it can be more better, remove hindi from the image" - no language word on the image. Language lives in the title and description only.
6. "add the skill in our skill set which can create viral thumbnails" - this skill.

## Design that was approved
- 1280x720, key art scaled 1.18 and shifted so the character sits right of centre, left side darkened (alpha 175, 640 px).
- Title `THE LAST / OF US` white Impact 150 px with black stroke and a 7 px coral (#ff6246) extruded shadow, `2` in volt (#d6ff3a) 230 px.
- Chips: `PS5` volt on navy (#080a18) top-left; `EP 1` coral with white Impact 120 px bottom-left.
- Face: 300 px circle bottom-right, volt ring 10 px with a soft glow.
- Colours match `video-edit/brand/hf/brand.css` (volt, coral, ink); the packaging copy rules (English only, hook 2-4 words) still apply.

## Facts to remember
- The facecam in the vertical file is 1080x960 at y=960; the face sits at about x 260-960, y 1130-1830 of the full frame.
- During gameplay he looks sideways at the screen nearly always; the first recording's opening commentary (0-300 s) has the best front-facing frames.
- Official art source: `store.playstation.com/concept/230079` (TLOU Part II Remastered). The images are Sony/Naughty Dog property.
- Title lint (video-packaging `title.py`) flags the game name repeated on thumbnail and title; accepted on purpose for official-art thumbnails.

# GTA 6 Ep 1 (2026-11-29), newest overrides older
7. Classic layout on a dark cutscene frame (Lucia on the prison payphone, "GTA 6", PS5 + EP 1 chips, no face badge because no photo exists): "thumbnail is not good". Asked to research the top gaming channels and the most-viewed GTA 6 first videos on YouTube and copy that.
8. Bold layout (bold.py): source 1:19:25.2 highway crash, Jason close-up from the boat cutscene (final 22:37.8) in a slanted volt-edged panel, "MY FIRST GTA EVER", "#1": accepted, "add to skill". Bold is now the default for gameplay episodes.
9. No facecam in that recording and no face photo on disk: the panel used the game's lead character. Ask the user for a bright, front-facing photo for the next episode.

# GTA 6 Myths (2026-12-02), accepted with the video ("now its perfect")
10. Bold layout, art = source frame 8612 s (Jason flipping a truck by hand, bright daytime), `art_box` [480,0,2560,1170]; title "GTA 6 / MYTHS / TESTED" with MYTHS in volt; number "38" (the myth count, not an episode).
11. Face from the 16:9 recording's own webcam corner (bottom-left): sample frames from the first minute of talk, pick one looking at the camera with the mouth closed (0:40 here), tight `box` so no background or brand logo shows. It is small, so it looks soft: still offer the user a sharp photo. Brief: `examples/gta6-myths-bold.json`.

# GTA 6 Myths v2 (2026-12-02): "thumbnail is not good ... it should look professional ... create a image of me as a gta 6 player or something crazy which can go viral ... improve your thumbnail creation skill as it is right now very bad"
12. Rejected: bold layout with the soft webcam face in a flat panel and the character's back to camera (dull, no emotion, the face too small and blurry).
13. Made: `cutout` layout. AI game-cover art of the user's face (Canva, shocked, hands on head, Hawaiian shirt, gold chain), white sticker outline + pink glow, face top-right big; red supercar frame (source 16322.3 s, `art_box` [640,150,2340,1106], brightness 1.22); "38 GTA 6 / MYTHS"; A = `SECRET CAR?` stamp, B = `CONFIRMED` + `BUSTED` stamps for YouTube Test & Compare. Tried and dropped: night gas-station flames (too dark, reads as a red smear) and the top-down fire truck (cluttered HUD).
14. Paid generator plugins (Abracadabrax, AITOPIA, CellCog) skipped: free tools only. Local Stable Diffusion skipped: torch on this GPU blue-screened the laptop 3 times.
15. The user picked B ("b is good"): `CONFIRMED` + `BUSTED` stamps beat `SECRET CAR?`. For myth / test videos default to the verdict stamps; the A version stays only as the Test & Compare alternative.

# GTA 6 Ch.2 finale, little brother's first playthrough (2026-12-05)
16. Bold layout with Jason as stand-in face, "LITTLE BRO VS FINAL MISSION", "CH.2": "thumbnail is very poor use image generation and create something funny and which can get viral like a baby in diapers playing gta 6".
17. Made: cutout layout with a Canva-generated 3D cartoon baby in a diaper (backwards red cap, headset, controller, shocked face) left, cop-car explosion frame (source 745.5 s) right, "BABY BRO / PLAYS GTA 6" (GTA 6 volt), red slanted `1ST TIME!` stamp. First crop showed the ammo counter and gun icon top right: `art_box` y start moved to 285.
18. "baby takes too much space and make it indian": regenerated as an Indian toddler (brown skin, black hair, orange vest over the diaper; the first Indian prompt was blocked by Canva's safety filter) and shrunk to `height` 0.8, bottom-left, about a third of the width. Brief: `examples/gta6-ch2-baby/brief.json`.

# GTA 6 Myths Shorts covers (2026-12-05)
19. "create thumbnail with the updated skills" for the 19 myth Shorts: cutout layout as a 1080x1920 cover (`"size": [1080, 1920]`, title lines `"center": true`). Frame from the long 4K video, 1216x2160 `art_box` slice with x0 >= 660 (clear of the facecam corner), character `height` 0.5 bottom right, chip (`MYTH #N` or `3 MYTHS TESTED`) top centre, CONFIRMED + BUSTED stamps left middle. Script: `examples/gta6-myths-shorts/make_covers.py` (one table row per Short).
20. Frames rejected on the contact sheet: a burned-in CONFIRMED card (Short 18), a game subtitle line (Short 19), a dark red smear (Short 07). Always tile all covers and look before delivering; phone check at 120 px wide (`_phone.png`, moved out of UPLOAD after the check).
