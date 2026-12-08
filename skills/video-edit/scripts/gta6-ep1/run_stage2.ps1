# Detached, resumable: waits for stage 1, renders the episode pieces, assembles audio, muxes the final. Markers: stage2.done / stage2.failed
$ErrorActionPreference = 'Continue'
$w = "%USERPROFILE%\Videos\pipeline\GTA6-Ep1\work"; $py = "%USERPROFILE%\dev\demucs-env\Scripts\python.exe"
Set-Location $w
Remove-Item -LiteralPath "$w\stage2.done", "$w\stage2.failed" -ErrorAction SilentlyContinue
while (-not (Test-Path "$w\stage1.done")) { if (Test-Path "$w\stage1.failed") { Set-Content "$w\stage2.failed" "stage1 failed"; exit 1 }; Start-Sleep 10 }
& $py scripts\render_episode.py *>> "$w\render.log"
if ($LASTEXITCODE) { Set-Content "$w\stage2.failed" "render"; exit 1 }
& $py scripts\assemble_audio.py *>> "$w\assemble.log"
if ($LASTEXITCODE) { Set-Content "$w\stage2.failed" "audio"; exit 1 }
& ffmpeg -hide_banner -v error -y -i episode_video.mp4 -i episode_audio.m4a -map 0:v -map 1:a -c copy -shortest -movflags +faststart "..\GTA6_EP1_final.mp4" *>> "$w\render.log"
if ($LASTEXITCODE) { Set-Content "$w\stage2.failed" "mux"; exit 1 }
Set-Content "$w\stage2.done" "ok"
