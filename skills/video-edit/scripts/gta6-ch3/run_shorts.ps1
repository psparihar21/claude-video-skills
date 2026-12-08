# run_shorts.ps1 race roof ... : each Short from its part's 4K final -> brand wrap -> -14 LUFS -> UPLOAD\Shorts
$Names = @($args)   # plain argument list: -File passes each name separately
$ErrorActionPreference = 'Continue'; $w = Split-Path $PSScriptRoot -Parent; Set-Location $w
$py = "$env:USERPROFILE\dev\demucs-env\Scripts\python.exe"
function Log($m) { Add-Content "$w\logs\run.log" "$(Get-Date -f 'MM-dd HH:mm:ss') $m" }
$num = @{ race='01'; roof='02'; pawn='03'; excavator='04'; jewelry='05'; wasted='06'; raul='07'; lab='08'; necklace='09'; port='10'; jeep='11'; donovan='12' }
$slug = @{ race='street race'; roof='highway to rooftop'; pawn='pawn shop hold-up'; excavator='excavator'; jewelry='jewelry store hit'; wasted='jason wasted';
           raul='car for raul'; lab='drug lab'; necklace='i told you i should drive'; port='supercar heist'; jeep='jeep flipped'; donovan='lose the cops' }
$part = @{ race=1; roof=1; pawn=1; excavator=1; jewelry=1; wasted=1; raul=2; lab=2; necklace=2; port=2; jeep=2; donovan=2 }
New-Item -ItemType Directory -Force "$w\shorts\4k", "..\UPLOAD\Shorts" | Out-Null
foreach ($n in $Names) {
    $final = (Resolve-Path "..\UPLOAD\GTA6 Ch3 Part $($part[$n]) - My Playthrough 4K.mp4").Path
    $raw = "$w\shorts\4k\$n-raw.mp4"; $wrapped = "$w\shorts\4k\$n-wrapped.mp4"; $out = "$w\..\UPLOAD\Shorts\Short $($num[$n]) - $($slug[$n]).mp4"
    if (Test-Path $out) { continue }
    Log "short ${n}: build"
    & $py -I scripts\short.py $n $final $raw *> "logs\short_$n.log"; if ($LASTEXITCODE) { Log "short $n build FAILED"; continue }
    & powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\.claude\skills\video-edit\brand\brand_wrap.ps1" -Video $raw -Mode short -Note "GTA 6" -Tag "Chapter 3" -IntroShift 410 -Out $wrapped *> "logs\wrap_$n.log"
    if (-not (Test-Path $wrapped)) { Log "short $n wrap FAILED"; continue }
    & $py -I scripts\short_loud.py $wrapped $out *> "logs\loud_short_$n.log"; if ($LASTEXITCODE) { Log "short $n loudness FAILED"; continue }
    Log "short $n done"
}
Log "shorts batch done: $($Names -join ' ')"; New-Item "logs\shorts_$($Names[0]).done" -Force | Out-Null
