# Pre-post check (added 2026-11-24)

Review the finished file the way a stranger would meet it, before it is posted. The idea came from a reel advertising an app (Creedom). This is done locally: nothing is uploaded and no account is needed.

Run it on every final Short and long video, after the brand wrap and the delivery specs pass. Also run it when the user asks "is this Short good?", "rate my reel", or "check before posting".

## 1. Measure

```powershell
& "$env:APPDATA\uv\tools\video-timeline-copilot\Scripts\python.exe" -I "$HOME\.claude\skills\video-edit\scripts\prepost.py" "<final.mp4>" "<job>\prepost"
```

It writes `measures.json`, `open.jpg` (first 4 s), `body.jpg` (whole video) and `end.jpg` (last 4 s). **Read all three sheets.** `stills` means nearly still: a moving cursor or small text can fall under it. Dissolves are not counted as cuts.

Words: use the job's own transcript, remapped to the final cut. Only if there is none, run `whisper_gpu.py` (on the laptop's CPU, a 69 s Short took 4.5 min with large-v3). Whisper can drop the last sentence or invent "Thank you for watching" (it did both on the Nov 17 Short): before calling an ending clipped or a CTA missing, transcribe the last 15 s alone. Say that you read the words and measured the sound, and that you did not hear the performance.

## 2. Score, 1 to 5, each with a timestamp as proof

| Part | 5 means | 1 means |
|---|---|---|
| Hook | In 0-2 s, muted, the picture and text show what the title promised, and the first line opens a question | Nothing happens, or the picture is about something else |
| Pacing | What is on screen changes when interest would drop, no long still that nobody is talking about | Long stills or one unchanged layout for most of the video |
| Visuals | The thing being discussed is large and readable on a phone, text clear of the Shorts buttons and bottom caption area | Viewer cannot read what the voice is talking about |
| Audio | Passes the loudness spec, no unplanned quiet, first word at once | Fails the spec, or a dead gap at the start |
| Ending | Lands on a finished thought, short tail, or flows back into the start | Clipped word or a long empty tail |
| CTA | One clear ask, voiced or on screen, that fits the video | None, or several competing asks |

Total = the plain average to one decimal. An edit that follows My style is not marked down for following it: RULES.md wins.

If the opening line scores 3 or less, run `clipify/scripts/hookscore.py` on an English rendering of it, as a rough check only.

## 3. Report (in chat, short)

1. The scores, the total, and the worst moments second by second: `0:00-0:09  dimmed GTA screen while the voice says Black Friday`.
2. **One biggest fix**, then at most two small ones.
3. If Hook is 3 or less, a new opening in this order: (a) **a line the user already said later in the video**, with its source time, so nothing has to be recorded; (b) a new line to record, Hinglish in English letters, "aap". Add the 2 s on-screen text. Never invent a fact, price or date to make a hook stronger, and recheck any price or offer that may have ended.
4. Ask: post it, or make the fix? **Do not re-cut until the user says yes.** After a yes: re-render, run this again, and show before and after. One round, unless the user asks for more.

The score is an editor's opinion plus measurements. It does not predict views, so never say it does. To learn whether it means anything, compare it later with the real retention curve (`yt-audit` `scripts/retention.py`).
