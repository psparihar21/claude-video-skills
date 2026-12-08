$env:Path += ";$env:APPDATA\npm"; $env:HYPERFRAMES_SKIP_SKILLS = "1"
$w = "%USERPROFILE%\Videos\pipeline\GTA6-Ch3\work"; $g = "$w\gfx"; $hf = "$env:USERPROFILE\.claude\skills\video-edit\brand\hf"
$enc = New-Object Text.UTF8Encoding $false
$jobs = Get-Content "$g\jobs.json" -Raw -Encoding UTF8 | ConvertFrom-Json
Push-Location $hf
foreach ($j in $jobs) {
  $comp = $j[0]; $name = $j[1]; $out = "$g\$name.mov"
  if ((Test-Path $out) -and (Get-Item $out).Length -gt 100000) { continue }
  [IO.File]::WriteAllText("$g\$name.json", ($j[2] | ConvertTo-Json -Compress), $enc)
  & hyperframes render -c "$comp.html" --format mov --fps 30 --resolution landscape-4k -o "$out.tmp.mov" --variables-file "$g\$name.json" --quiet *> "$g\$name.log"
  if ((Test-Path "$out.tmp.mov") -and (Get-Item "$out.tmp.mov").Length -gt 100000) { Move-Item "$out.tmp.mov" $out -Force; Add-Content "$w\logs\gfx.log" "ok $name" } else { Add-Content "$w\logs\gfx.log" "FAIL $name" }
}
Pop-Location
if (Select-String "$w\logs\gfx.log" -Pattern '^FAIL' -Quiet) { New-Item "$w\logs\gfx.failed" -Force | Out-Null } else { New-Item "$w\logs\gfx.done" -Force | Out-Null }

