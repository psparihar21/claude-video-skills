import json
O = json.load(open('overlays.json')); M = O['marks']
def ts(t): t = int(t); return f"{t//3600}:{t%3600//60:02d}:{t%60:02d}" if t >= 3600 else f"{t//60}:{t%60:02d}"
V = {'C': 'CONFIRMED', 'B': 'BUSTED', 'H': 'HALF TRUE', None: ''}
L = ["# GTA 6 Myths - edit decision (v1, 720p preview)", "",
     f"Final length **{ts(O['dur'])}** (from 4:34:12 of recording). 1440p30 HEVC, -14 LUFS. Original recording untouched.", "",
     "## Structure", "",
     "1. **Cold open 0:00-0:08** - gas station explodes, fire-truck cannon hits a van, forest-fire explosion, penthouse jump -> WASTED (game sound only).",
     "2. **Brand sting** 2.9 s (Pushpstation v4, 'GTA 6 / 38 myths tested').",
     "3. **Intro** - your best take: 'Hello hello guys welcome back... aaj hum kuch myth bust karne wale hain GTA 6 mein... video ko end tak dekhna, last mein surprise hai'.",
     "4. **38 myths + 1 bonus**, each opening with a shape transition + MYTH #N card, verdict stamp on your verdict line.",
     "5. **SECRET MYTH** (the car part: hidden fastest-car location, $12,000 house, fastest car damage test).",
     "6. **Outro** - thanks, Instagram, new mic, 'UFO and Bigfoot get their own video', subscribe click on 'subscribe my channel Pushpstation', 15 s end screen ('UFO + Bigfoot video soon').", "",
     "## Chapters (also the YouTube chapters)", "", "| Time | Myth | Verdict |", "|---|---|---|", "| 0:00 | Intro | |"]
for m in M:
    name = 'SECRET MYTH: Hidden fastest car' if m['num'] == 99 else ('BONUS: ' + m['name'].split(': ')[-1] if m['num'] == 270 else f"Myth {m['num']}: {m['name']}")
    L.append(f"| {ts(m['out'])} | {name} | {V[m['verdict']]} |")
L += ["", "## What was cut", "",
      "- Retakes: intro (2 false starts), Myth 1 'myth one' repeats, Myth 5 second intro, Myth 6 number fumbles, Myth 10 restarts, Myth 14 first intro and the 17-min break, Myth 23 re-intros (kept the RDR2 'favourite game, everyone cried' take), Myth 24 second intro, 'myth number 34' slip before 36, 'so myth 14' slip in the Myth 15 verdict.",
      "- Repeated words inside a take (round 4, your note on Myth 2): Myth 1 dangling 'myth first mein', Myth 2 'second myth' x3, Myth 3 first intro, Myth 5 'pichhle GTA 6 ki', Myth 7 'myth 7 hai' + 'light post light post' + 'yeh myth bhi hai', Myth 23 'to sab' + 'red dead red dead', Myth 24 intro repeated after the eating part, Myth 25 'boat ko boat', Myth 28 'tow truck utha liya' x3, Myth 31 and 32 doubled 'myth number', Myth 33 'ID ke neeche' x2, Myth 38 'koi hi easter aage'. Always the last take kept. Left in: Myth 4 'apna banda ... apne bande' (no pause to cut on without chopping a word).",
      "- Side talk: mic chat after Myth 4, reading the myth list with someone (twice), police-station hunt for Myth 16 (~13 min), ambulance hunt (kept two funny lines), laptop-storage aside, the 'cut cut cut' section in Myth 20.",
      "- Silence: every pause over 2 s when you are not talking is shortened to ~0.7 s + 0.6 s, keeping the loudest game moment of a long gap (crashes, explosions) and 5 s before each verdict line so the result is on screen.",
      "- Bigfoot search (separate video) and the 'Myth 39' Bigfoot part.", "",
      "## Round 5 (your 2026-12-02 notes)", "",
      "- Added action that the silence squeeze had dropped: Myth 4 parking + Jason getting in with no animation, Myth 5 the flip, Myth 6 both tire bursts, Myth 10 car into the gas station, Myth 13 the fight + map + taxi with cops ('journey can't be skipped'), Myth 14 the ramp jump, Myth 16 the cop photos, Myth 18 guns from the trunk, Myth 20 map + beer shop + drinking + driving, Myth 21 the dive, Myth 23 the map, Myth 24 map + ordering + eating + the drink thrown + 'staff won't serve you' + waffles, Myth 27 steal / flip / flip back / into the water, alligator lunge in the river, Myth 35 train walk, Myth 37 roof + jump + fall, Myth 38 shooting the moon + cops, secret myth map + much more of the red car.",
      "- Cut: 05:33 friend chat, Myth 8 tighter (old 08:45-09:20 gone), Myth 9 'agli bata', Myth 12 ends on 'twelfth myth busted' with the BUSTED stamp on that line, Myth 14 bridged with 'account suspended, khud jaana padega', old 17:20 bit, Myth 16 running, Myth 30 now starts at 'myth number 30 thi ki'.",
      "- Myth 22 and Myth 35 endings no longer cut mid-sentence; Myth 25 starts on 'myth number 25'. Myth 29 card renamed 'Shove a Shopping Cart'.",
      "- Frozen frames while you talk over a black screen are now slow-motion REPLAYs of the moment before it.",
      "- Paul Walker's car card (Toyota Supra photo, Wikimedia Commons, Tokumeigakarinoaoshima, CC BY-SA 4.0: keep this credit in the description).",
      "- Funny extras: 'video lambi ho rahi hai, laptop mein storage...', 'galti se triangle daba di', 'reel chala rahi hai, screen atki thi'.", "",
      "## Kept on purpose (funny)", "",
      "- 'gaadi paltani hai, thokni nahi hai' + failed flips, 'Superman ki tarah palta di', 'kitni gaadiyan chori karni padi', ambulance runs you over (Myth 18), 'ye log meri myth ki video banwana chahte hain', 'badhiya dive maari', 'photo kheenchne pe maar hi daala', 'train ne roki nahi, iske upar hi chadha do', 'bhaiya salty bol diya', the ambulance hunt lines.", "",
      "## Sound", "",
      "- Mix built from track 2 (game, checked game-only) + track 3 (mic): voice cleaned with DeepFilterNet (noise removal capped at 18 dB so it stays natural), then HP 80 / EQ / de-esser / 3:1 comp / limiter at -16 LUFS; game raised to -18 LUFS and **ducked 8 dB whenever you talk** (150 ms down, 400 ms up), plus an automatic extra cut (up to 12 dB) wherever the game is still loud under your voice. Original game sound, no music added under gameplay. Brand sounds on sting, transitions, stamps, subscribe, end screen.", "",
      "## Not done yet / please check in the preview", "",
      "- Nudity: blur pass runs on the preview frames; any blurred spans will be listed before the final render.",
      "- The 1440p final renders only after your yes.", ""]
open('../edit-decision.md', 'w', encoding='utf-8').write('\n'.join(L)); print('written', len(M), 'chapters')
