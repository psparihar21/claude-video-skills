# Detached chain: wait for the music plan -> audio_build2 -> 3 Shorts workers -> wait for the video -> assemble + mux the episode.
# Markers: mix.done, shorts4.done, final.done, finish.failed
$ErrorActionPreference = 'Continue'
$w = "%USERPROFILE%\Videos\pipeline\GTA6-Ep1\work"
$py = "%USERPROFILE%\dev\demucs-env\Scripts\python.exe"
Set-Location $w
$env:PYTHONPATH = "$w\scripts"
Remove-Item -LiteralPath "$w\mix.done", "$w\shorts4.done", "$w\final.done", "$w\finish.failed" -ErrorAction SilentlyContinue
function fail($m) { Set-Content "$w\finish.failed" $m; exit 1 }

while (-not (Select-String -Path "$w\fix.out.log" -Pattern 'MUSIC_PLAN_DONE' -Quiet)) {
  if (Select-String -Path "$w\fix.err.log" -Pattern 'Traceback' -Quiet) { fail 'music_fix' }
  Start-Sleep 10
}
& $py scripts\audio_build2.py *> "$w\audio2.log"
if ($LASTEXITCODE -ne 0) { fail 'audio_build2' }
Set-Content "$w\mix.done" "ok"

$sets = @("1 4 7", "2 5", "3 6"); $procs = @()
for ($i = 0; $i -lt $sets.Count; $i++) {
  $procs += Start-Process -FilePath $py -ArgumentList (@("scripts\make_shorts4.py") + $sets[$i].Split(' ')) -WorkingDirectory $w -WindowStyle Hidden -PassThru -RedirectStandardOutput "$w\shorts2\w4_$i.out.log" -RedirectStandardError "$w\shorts2\w4_$i.err.log"
}

while (-not (Test-Path "$w\video.done")) { if (Test-Path "$w\video.failed") { fail 'video' }; Start-Sleep 10 }
& $py scripts\assemble_audio.py *> "$w\assemble2.log"
if ($LASTEXITCODE -ne 0) { fail 'assemble' }
& ffmpeg -hide_banner -v error -y -i episode_video.mp4 -i episode_audio.m4a -map 0:v -map 1:a -c copy -shortest -movflags +faststart "..\GTA6_EP1_final.new.mp4" *>> "$w\assemble2.log"
if ($LASTEXITCODE -ne 0) { fail 'mux' }
Move-Item -LiteralPath "..\GTA6_EP1_final.new.mp4" -Destination "..\GTA6_EP1_final.mp4" -Force
Set-Content "$w\final.done" "ok"

$procs | Wait-Process
if (@($procs | Where-Object { $_.ExitCode -ne 0 }).Count) { fail 'shorts' }
Set-Content "$w\shorts4.done" "ok"
