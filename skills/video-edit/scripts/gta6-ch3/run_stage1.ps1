$ErrorActionPreference = 'Continue'; $w = Split-Path $PSScriptRoot -Parent; Set-Location $w
$py = "$env:USERPROFILE\dev\demucs-env\Scripts\python.exe"
function Log($m) { Add-Content "$w\logs\run.log" "$(Get-Date -f 'MM-dd HH:mm:ss') $m" }
function Fail($m) { Log "$m FAILED"; New-Item logs\stage1.failed -Force | Out-Null; exit 1 }
Remove-Item logs\stage1.failed -ErrorAction SilentlyContinue
foreach ($P in 1, 2) {
  Log "preview $P"; & $py -I scripts\render.py $P preview *> "logs\render_p$P.log"; if ($LASTEXITCODE) { Fail "preview $P" }
  if (-not (Test-Path "p${P}_audio.wav") -or $P -eq 2) { Log "audio $P"; & $py -I scripts\audio.py $P *> "logs\audio_p$P.log"; if ($LASTEXITCODE) { Fail "audio $P" } }
  Log "loud $P"; & $py -I scripts\loud.py $P *> "logs\loud_p$P.log"; if ($LASTEXITCODE) { Fail "loud $P" }
  ffmpeg -hide_banner -v error -y -i "p${P}_preview_video.mp4" -i "p${P}_audio.m4a" -map 0:v -map 1:a -c copy -movflags +faststart "p${P}_preview.mp4"
  Log "part $P preview ready"
}
New-Item logs\stage1.done -Force | Out-Null; Log 'stage1 done'
