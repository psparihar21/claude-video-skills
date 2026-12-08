# Renders gfx/card_jobs.json (from card_jobs.py) with brand/hf/myth_card.html: 3840x2160 ProRes 4444 with alpha, 3.4 s.
$env:Path += ";$env:APPDATA\npm"; $env:HYPERFRAMES_SKIP_SKILLS = "1"
$g = "%USERPROFILE%\Videos\pipeline\GTA6-Myths\work-shorts\gfx"; $hf = "$env:USERPROFILE\.claude\skills\video-edit\brand\hf"
$enc = New-Object Text.UTF8Encoding $false
$jobs = Get-Content "$g\card_jobs.json" -Raw | ConvertFrom-Json
Push-Location $hf
foreach ($j in $jobs) {
  $name = $j[0]; $out = "$g\$name.mov"
  if ((Test-Path $out) -and (Get-Item $out).Length -gt 100000) { continue }
  [IO.File]::WriteAllText("$g\$name.json", ($j[1] | ConvertTo-Json -Compress), $enc)
  & hyperframes render -c "myth_card.html" --format mov --fps 30 --resolution landscape-4k -o "$out.tmp.mov" --variables-file "$g\$name.json" --quiet *> "$g\$name.log"
  if ((Test-Path "$out.tmp.mov") -and (Get-Item "$out.tmp.mov").Length -gt 100000) { Move-Item "$out.tmp.mov" $out -Force; "ok $name" } else { "FAIL $name" }
}
Pop-Location
