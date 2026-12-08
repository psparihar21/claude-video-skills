# after mix + cut render: chapters -> fx plan -> episode audio -> splice + concat + mux. Marker: snd\orig.done / snd\orig.failed
$ErrorActionPreference = 'Continue'
$w = "%USERPROFILE%\Videos\pipeline\GTA6-Ep1\work"; $py = "%USERPROFILE%\dev\demucs-env\Scripts\python.exe"; Set-Location $w; $env:PYTHONPATH = "$w\scripts"
Remove-Item -LiteralPath "$w\snd\orig.done", "$w\snd\orig.failed" -ErrorAction SilentlyContinue
function fail($m) { Set-Content "$w\snd\orig.failed" $m; exit 1 }
while (-not ((Select-String -Path "$w\snd\cut.out.log" -Pattern 'CUT_DONE' -Quiet) -and (Select-String -Path "$w\snd\mix.out.log" -Pattern 'AUDIO2_DONE' -Quiet))) {
  if (Select-String -Path "$w\snd\cut.err.log", "$w\snd\mix.err.log" -Pattern 'Traceback' -Quiet) { fail 'inputs' }
  Start-Sleep 5
}
& $py scripts\report.py *> snd\report.log; if ($LASTEXITCODE -ne 0) { fail 'report' }
& $py scripts\fx_plan.py *> snd\fxplan.log; if ($LASTEXITCODE -ne 0) { fail 'fx_plan' }
& $py scripts\assemble_audio.py *> snd\asm.log; if ($LASTEXITCODE -ne 0) { fail 'assemble' }
& $py scripts\fx_render.py *> snd\fx.log; if ($LASTEXITCODE -ne 0) { fail 'fx_render' }
Set-Content "$w\snd\orig.done" "ok"
