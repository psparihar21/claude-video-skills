# Detached runner: survives Claude session restarts. Writes stage1.done / stage1.failed markers.
$env:CUDA_VISIBLE_DEVICES = "-1"
$ErrorActionPreference = 'Continue'
$w = "%USERPROFILE%\Videos\pipeline\GTA6-Ep1\work"
Set-Location $w
Remove-Item -LiteralPath "$w\stage1.done", "$w\stage1.failed" -ErrorAction SilentlyContinue
& "%USERPROFILE%\dev\demucs-env\Scripts\python.exe" scripts\audio_build.py *> "$w\audio_build.log"
$a = $LASTEXITCODE
& "%USERPROFILE%\Videos\pipeline\GTA6-Ep1\templates\make_templates.ps1" -Game "GTA 6" -Episode 1 -Subtitle "First time playing" *> "$w\templates.log"
$ok = ($a -eq 0) -and (Test-Path "$w\mix_full.wav") -and (Test-Path "%USERPROFILE%\Videos\pipeline\GTA6-Ep1\templates\outro.mp4")
if ($ok) { Set-Content "$w\stage1.done" "ok" } else { Set-Content "$w\stage1.failed" "audio exit $a" }
