# Brand-wraps every raw Short once render_short.py has written its short-ID.json (= encode finished).
$o = "%USERPROFILE%\Videos\pipeline\GTA6-Myths\work-shorts\out"; $ids = if ($args.Count) { @($args) } else { 1..19 | ForEach-Object { "{0:D2}" -f $_ } }  # wrap_all.ps1 05 09 ... = only these
$deadline = (Get-Date).AddHours(2)
while ($ids.Count -and (Get-Date) -lt $deadline) {
  foreach ($id in @($ids)) {
    $raw = Get-ChildItem "$o\short-$id-*-raw.mp4" -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($raw -and (Test-Path "$o\short-$id.json") -and $raw.LastWriteTime -le (Get-Item "$o\short-$id.json").LastWriteTime) {
      $out = $raw.FullName -replace '-raw\.mp4$', '.mp4'
      & powershell -ExecutionPolicy Bypass -File "$HOME\.claude\skills\video-edit\brand\brand_wrap.ps1" -Video $raw.FullName -Mode short -Note "GTA 6 Myths" -Tag "Myth tested" -IntroShift 410 -Out $out 2>&1 | Select-Object -Last 1
      $ids = $ids | Where-Object { $_ -ne $id }
    }
  }
  Start-Sleep 20
}
"left: $ids"

