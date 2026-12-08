$ErrorActionPreference = 'Continue'; $w = Split-Path $PSScriptRoot -Parent; Set-Location $w
$py = "$env:USERPROFILE\dev\demucs-env\Scripts\python.exe"
function Log($m) { Add-Content "$w\logs\run.log" "$(Get-Date -f 'MM-dd HH:mm:ss') $m" }
function Fail($m) { Log $m; New-Item logs\4k.failed -Force | Out-Null; exit 1 }
Remove-Item logs\4k.done, logs\4k.failed -ErrorAction SilentlyContinue
# one part at a time: pieces -> final (finalize.py deletes pieces as it joins them), so C: never holds both parts twice
foreach ($P in 1, 2) {
    if (Test-Path "logs\p${P}_4k.done") { continue }
    $free = [math]::Round((Get-PSDrive C).Free / 1GB)
    if ($free -lt 70) { Fail "p$P 4k: only $free GB free on C:, need ~70" }   # Ch.2 ran at ~54 Mbps = ~55 GB for Part 1
    Log "p$P 4k render ($free GB free)"
    & $py -I scripts\render.py $P final4k *> "logs\render4k_p$P.log"; if ($LASTEXITCODE) { Fail "p$P 4k render FAILED" }
    Log "p$P finalize"
    & $py -I scripts\finalize.py $P "..\UPLOAD\GTA6 Ch3 Part $P - My Playthrough 4K.mp4" *> "logs\final_p$P.log"; if ($LASTEXITCODE) { Fail "p$P finalize FAILED" }
    Log "p$P 4k done"; New-Item "logs\p${P}_4k.done" -Force | Out-Null
}
Log '4k both done'; New-Item logs\4k.done -Force | Out-Null
