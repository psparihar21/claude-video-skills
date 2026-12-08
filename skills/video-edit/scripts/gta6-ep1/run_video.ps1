# Detached: episode video pieces only (resumable). Marker: video.done / video.failed
$ErrorActionPreference = 'Continue'
$w = "%USERPROFILE%\Videos\pipeline\GTA6-Ep1\work"; Set-Location $w
Remove-Item -LiteralPath "$w\video.done", "$w\video.failed" -ErrorAction SilentlyContinue
& "%USERPROFILE%\dev\demucs-env\Scripts\python.exe" scripts\render_episode.py *> "$w\render2.log"
if ($LASTEXITCODE) { Set-Content "$w\video.failed" "render" } else { Set-Content "$w\video.done" "ok" }
