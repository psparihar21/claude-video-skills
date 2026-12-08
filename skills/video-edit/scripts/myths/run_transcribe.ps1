$ErrorActionPreference='Stop'
try {
  ffmpeg -nostdin -hide_banner -loglevel error -y -i "%USERPROFILE%\Videos\PS5 Recordings\PS5 2026-11-30 22-52-21.mp4" -map 0:a:2 -ac 1 -ar 48000 -c:a pcm_s16le "%USERPROFILE%\Videos\pipeline\GTA6-Myths\work\audio\mic.wav"
  ffmpeg -nostdin -hide_banner -loglevel error -y -i "%USERPROFILE%\Videos\PS5 Recordings\PS5 2026-11-30 22-52-21.mp4" -map 0:a:1 -c:a pcm_s16le "%USERPROFILE%\Videos\pipeline\GTA6-Myths\work\audio\game.wav"
  & "%USERPROFILE%\AppData\Roaming\uv\tools\video-timeline-copilot\Scripts\python.exe" -I "%USERPROFILE%\.claude\skills\video-edit\scripts\gta6-ep1\vad_transcribe.py" "%USERPROFILE%\Videos\pipeline\GTA6-Myths\work\audio\mic.wav" "%USERPROFILE%\Videos\pipeline\GTA6-Myths\work\transcript" 2>&1 | Tee-Object "%USERPROFILE%\Videos\pipeline\GTA6-Myths\work\logs\transcribe.log"
  if (Test-Path "%USERPROFILE%\Videos\pipeline\GTA6-Myths\work\transcript\words.json") { New-Item "%USERPROFILE%\Videos\pipeline\GTA6-Myths\work\logs\transcribe.done" -Force | Out-Null } else { throw 'no words.json' }
} catch { $_ | Out-File "%USERPROFILE%\Videos\pipeline\GTA6-Myths\work\logs\transcribe.failed" }
