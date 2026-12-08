# Detached, 3 parallel Shorts workers on disjoint sets (brand_wrap uses a unique temp folder per run). Marker: stage4.done / stage4.failed
$w = "%USERPROFILE%\Videos\pipeline\GTA6-Ep1\work"; Set-Location $w
Remove-Item -LiteralPath "$w\stage4.done", "$w\stage4.failed" -ErrorAction SilentlyContinue
$py = "%USERPROFILE%\dev\demucs-env\Scripts\python.exe"
$sets = @("1 4 7", "2 5", "3 6"); $procs = @()
for ($i = 0; $i -lt $sets.Count; $i++) {
  $procs += Start-Process -FilePath $py -ArgumentList (@("scripts\make_shorts2.py") + $sets[$i].Split(' ')) -WorkingDirectory $w -WindowStyle Hidden -PassThru `
            -RedirectStandardOutput "$w\shorts2\worker$i.out.log" -RedirectStandardError "$w\shorts2\worker$i.err.log"
}
$procs | Wait-Process
$bad = @($procs | Where-Object { $_.ExitCode -ne 0 }).Count
if ($bad) { Set-Content "$w\stage4.failed" "$bad worker(s) failed" } else { Set-Content "$w\stage4.done" "ok" }
