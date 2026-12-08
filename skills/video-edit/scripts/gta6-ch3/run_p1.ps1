$ErrorActionPreference = 'Continue'; $w = Split-Path $PSScriptRoot -Parent; Set-Location $w
$py = "$env:USERPROFILE\dev\demucs-env\Scripts\python.exe"
function Log($m) { Add-Content "$w\logs\run.log" "$(Get-Date -f 'MM-dd HH:mm:ss') $m" }
Remove-Item logs\p1.done, logs\p1.failed -ErrorAction SilentlyContinue
Log "p1 redo: preview"; & $py -I scripts\render.py 1 preview *> logs\render_p2.log; if ($LASTEXITCODE) { Log 'p1 render FAILED'; New-Item logs\p1.failed -Force | Out-Null; exit 1 }
& $py -I scripts\audio.py 1 *> logs\audio_p2.log; if ($LASTEXITCODE) { Log 'p1 audio FAILED'; New-Item logs\p1.failed -Force | Out-Null; exit 1 }
& $py -I scripts\loud.py 1 *> logs\loud_p2.log; if ($LASTEXITCODE) { Log 'p1 loud FAILED'; New-Item logs\p1.failed -Force | Out-Null; exit 1 }
ffmpeg -hide_banner -v error -y -i p1_preview_video.mp4 -i p1_audio.m4a -map 0:v -map 1:a -c copy -movflags +faststart p1_preview.mp4
Log 'p1 redo ready'; New-Item logs\p1.done -Force | Out-Null

