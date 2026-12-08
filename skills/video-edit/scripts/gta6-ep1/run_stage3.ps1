# Detached Shorts build (resumable: finished Shorts are skipped). Marker: stage3.done / stage3.failed
$w = "%USERPROFILE%\Videos\pipeline\GTA6-Ep1\work"; Set-Location $w
Remove-Item -LiteralPath "$w\stage3.done", "$w\stage3.failed" -ErrorAction SilentlyContinue
& "%USERPROFILE%\dev\demucs-env\Scripts\python.exe" scripts\make_shorts.py *>> "$w\shorts\batch.log"
if ($LASTEXITCODE) { Set-Content "$w\stage3.failed" "shorts" } else { Set-Content "$w\stage3.done" "ok" }
