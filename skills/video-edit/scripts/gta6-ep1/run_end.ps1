# Detached: video pieces -> mix -> assemble (measured) -> mux -> checks -> timeline + report tables. Marker: end.done / end.failed
$ErrorActionPreference = 'Continue'
$w = "%USERPROFILE%\Videos\pipeline\GTA6-Ep1\work"; $py = "%USERPROFILE%\dev\demucs-env\Scripts\python.exe"; Set-Location $w; $env:PYTHONPATH = "$w\scripts"
Remove-Item -LiteralPath "$w\end.done", "$w\end.failed" -ErrorAction SilentlyContinue
function fail($m) { Set-Content "$w\end.failed" $m; exit 1 }
& $py scripts\render_episode.py *> "$w\end_video.log"; if ($LASTEXITCODE -ne 0) { fail 'video' }
& $py scripts\audio_build2.py *> "$w\end_mix.log"; if ($LASTEXITCODE -ne 0) { fail 'mix' }
& $py scripts\assemble_audio.py *> "$w\end_asm.log"; if ($LASTEXITCODE -ne 0) { fail 'assemble' }
& ffmpeg -hide_banner -v error -y -i episode_video.mp4 -i episode_audio.m4a -map 0:v -map 1:a -c copy -shortest -movflags +faststart "..\GTA6_EP1_final.new.mp4" *> "$w\end_mux.log"; if ($LASTEXITCODE -ne 0) { fail 'mux' }
Move-Item -LiteralPath "..\GTA6_EP1_final.new.mp4" -Destination "..\GTA6_EP1_final.mp4" -Force
& $py scripts\checks.py *> "$w\end_checks.log"; if ($LASTEXITCODE -ne 0) { fail 'checks' }
& $py scripts\make_timeline.py *> "$w\end_tl.log"; if ($LASTEXITCODE -ne 0) { fail 'timeline' }
Set-Content "$w\end.done" "ok"
