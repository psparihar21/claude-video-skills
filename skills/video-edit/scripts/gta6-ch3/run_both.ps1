$w = Split-Path $PSScriptRoot -Parent; Set-Location $w
& powershell -ExecutionPolicy Bypass -File "$w\scripts\run_p1.ps1"
& powershell -ExecutionPolicy Bypass -File "$w\scripts\run_p2.ps1"
