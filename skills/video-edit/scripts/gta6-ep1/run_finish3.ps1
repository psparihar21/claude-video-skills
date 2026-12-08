# Detached: rebuild the mix (force_mute + room tone) -> assemble -> mux. Markers: final3.done / finish3.failed
$ErrorActionPreference = 'Continue'
$w = "%USERPROFILE%\Videos\pipeline\GTA6-Ep1\work"; $py = "%USERPROFILE%\dev\demucs-env\Scripts\python.exe"; Set-Location $w; $env:PYTHONPATH = "$w\scripts"
Remove-Item -LiteralPath "$w\final3.done", "$w\finish3.failed" -ErrorAction SilentlyContinue
function fail($m) { Set-Content "$w\finish3.failed" $m; exit 1 }
& $py scripts\audio_build2.py *> "$w\audio3.log"; if ($LASTEXITCODE -ne 0) { fail 'audio' }
& $py scripts\assemble_audio.py *> "$w\assemble3.log"; if ($LASTEXITCODE -ne 0) { fail 'assemble' }
& ffmpeg -hide_banner -v error -y -i episode_video.mp4 -i episode_audio.m4a -map 0:v -map 1:a -c copy -shortest -movflags +faststart "..\GTA6_EP1_final.new.mp4" *>> "$w\assemble3.log"; if ($LASTEXITCODE -ne 0) { fail 'mux' }
Move-Item -LiteralPath "..\GTA6_EP1_final.new.mp4" -Destination "..\GTA6_EP1_final.mp4" -Force
Set-Content "$w\final3.done" "ok"
