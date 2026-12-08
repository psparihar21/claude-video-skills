# Detached Shorts v2 build (resumable). Marker: stage4.done / stage4.failed
$w = "%USERPROFILE%\Videos\pipeline\GTA6-Ep1\work"; Set-Location $w
Remove-Item -LiteralPath "$w\stage4.done", "$w\stage4.failed" -ErrorAction SilentlyContinue
& "%USERPROFILE%\dev\demucs-env\Scripts\python.exe" scripts\make_shorts2.py *>> "$w\shorts2\batch.log"
if ($LASTEXITCODE) { Set-Content "$w\stage4.failed" "shorts2" } else { Set-Content "$w\stage4.done" "ok" }
