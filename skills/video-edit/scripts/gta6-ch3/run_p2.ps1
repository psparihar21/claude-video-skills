$ErrorActionPreference = 'Continue'; $w = Split-Path $PSScriptRoot -Parent; Set-Location $w
$py = "$env:USERPROFILE\dev\demucs-env\Scripts\python.exe"
function Log($m) { Add-Content "$w\logs\run.log" "$(Get-Date -f 'MM-dd HH:mm:ss') $m" }
Remove-Item logs\p2.done, logs\p2.failed -ErrorAction SilentlyContinue
Log "p2 redo: preview"; & $py -I scripts\render.py 2 preview *> logs\render_p2.log; if ($LASTEXITCODE) { Log 'p2 render FAILED'; New-Item logs\p2.failed -Force | Out-Null; exit 1 }
& $py -I scripts\audio.py 2 *> logs\audio_p2.log; if ($LASTEXITCODE) { Log 'p2 audio FAILED'; New-Item logs\p2.failed -Force | Out-Null; exit 1 }
& $py -I scripts\loud.py 2 *> logs\loud_p2.log; if ($LASTEXITCODE) { Log 'p2 loud FAILED'; New-Item logs\p2.failed -Force | Out-Null; exit 1 }
ffmpeg -hide_banner -v error -y -i p2_preview_video.mp4 -i p2_audio.m4a -map 0:v -map 1:a -c copy -movflags +faststart p2_preview.mp4
Log 'p2 redo ready'; New-Item logs\p2.done -Force | Out-Null
