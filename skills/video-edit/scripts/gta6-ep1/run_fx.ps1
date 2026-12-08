$ErrorActionPreference = 'Continue'
$w = "%USERPROFILE%\Videos\pipeline\GTA6-Ep1\work"; $py = "%USERPROFILE%\dev\demucs-env\Scripts\python.exe"; Set-Location $w
& $py scripts\fx_render.py *> fx\full.out.log
if ($LASTEXITCODE -eq 0) { & $py scripts\fx_verify.py *> fx\verify.log; & $py scripts\fx_final_check.py *> fx\final_check.log }
Set-Content fx\run_fx.done "exit $LASTEXITCODE"
