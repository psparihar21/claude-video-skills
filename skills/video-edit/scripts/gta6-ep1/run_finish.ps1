# Detached chain: wait for the music plan -> audio_build2 -> 3 Shorts workers -> wait for the video -> assemble + mux the episode.
# Markers: mix.done, shorts4.done, final.done, finish.failed
$ErrorActionPreference = 'Continue'
$w = "%USERPROFILE%\Videos\pipeline\GTA6-Ep1\work"; $py = "%USERPROFILE%\dev\demucs-env\Scripts\python.exe"; Set-Location $w
Remove-Item -LiteralPath "$w\mix.done", "$w\shorts4.done", "$w\final.done", "$w\finish.failed" -ErrorAction SilentlyContinue
function fail($m) { Set-Content "$w\finish.failed" $m; exit 1 }
while (-not (Select-String -Path "$w\fix.out.log" -Pattern 'MUSIC_PLAN_DONE' -Quiet)) { if (Select-String -Path "$w\fix.err.log" -Pattern 'Traceback' -Quiet) { fail 'music_fix' }; Start-Sleep 10 }
Set-Location "$w\scripts"; & $py ..\scripts\audio_build2.py *> "$w\audio2.log"; $a = $LASTEXITCODE; Set-Location $w
