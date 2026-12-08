# Detached: after the final mix/mux, rebuild Short 1, recheck Shorts, metadata, long-video checks, report. Marker: last.done / last.failed
$ErrorActionPreference = 'Continue'
$w = "%USERPROFILE%\Videos\pipeline\GTA6-Ep1\work"; $py = "%USERPROFILE%\dev\demucs-env\Scripts\python.exe"; Set-Location $w; $env:PYTHONPATH = "$w\scripts"
Remove-Item -LiteralPath "$w\last.done", "$w\last.failed" -ErrorAction SilentlyContinue
while (-not (Test-Path "$w\final3.done")) { if (Test-Path "$w\finish3.failed") { Set-Content "$w\last.failed" "mix"; exit 1 }; Start-Sleep 10 }
Move-Item -LiteralPath "..\shorts\Short_01.mp4" -Destination "shorts\old_v4\Short_01_prev2.mp4" -Force
& $py scripts\make_shorts4.py 1 *> "$w\last_s1.log"; if ($LASTEXITCODE -ne 0) { Set-Content "$w\last.failed" "short1"; exit 1 }
& $py scripts\checks_shorts.py *> "$w\last_cs.log"
& $py scripts\shorts_meta.py *> "$w\last_meta.log"
& $py scripts\checks.py *> "$w\last_checks.log"
& $py scripts\report.py *> "$w\last_report.log"
Set-Content "$w\last.done" "ok"
