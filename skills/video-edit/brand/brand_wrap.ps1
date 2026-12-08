<#
Adds the Pushpstation pack (v4: cobalt, volt, coral and the four controller shapes) to a finished edit.
  long : 2.9 s sting at -IntroAt (where the cold-open hook ends), shape-burst transitions (circle, triangle, cross, square in turn) centred on each
         -Cuts time, a subscribe-click at -SubAt (default 6 s before the end), and a 15 s end screen
         whose wipe starts 0.42 s before the last frame (YouTube end-screen slots marked).
  -Kind sets the tag colour: gameplay (volt), news (coral), tech (sky).
  short: 2.6 s "Now playing" panel over the hook at 0 s, and a 3.6 s full-frame end card with the
         subscribe click on the last 3.6 s (skip it with -NoOutro). Nothing is appended.
Graphics render per video through HyperFrames (alpha ProRes 4444) at the video's own resolution.

  .\brand_wrap.ps1 -Video final.mp4 -Mode long -IntroAt 6.5 -Note "Mafia: The Old Country" -Cuts "95.2,301.8" -Out final-branded.mp4
  .\brand_wrap.ps1 -Video short.mp4 -Mode short -Note "Mafia: The Old Country" -Out short-branded.mp4
#>
param(
  [Parameter(Mandatory)][string]$Video,
  [Parameter(Mandatory)][ValidateSet("long","short")][string]$Mode,
  [Parameter(Mandatory)][string]$Out,
  [string]$Note = "PS5 Gameplay",         # game name
  [string]$Tag = "PS5 gameplay",          # tag cell text
  [ValidateSet("gameplay","news","tech")][string]$Kind = "gameplay",  # tag cell colour
  [double]$IntroAt = -1,                  # long: second where the hook ends; required for long
  [string]$Cuts = "",                     # long: comma-separated cut times that get a shape transition
  [double]$SubAt = -1,                    # long: subscribe click start; default 6 s before the end
  [string]$Next = "More gameplay soon",   # long end screen, top right
  [string]$Right = "Best video",          # long end screen, right slot label
  [string]$Music = "",                    # long end screen bed (SnipSound file); default = muffled tail audio
  [string]$Goal = "",                     # optional channel-goal line on the end card (long and short)
  [string]$Line1 = "Watch full video",    # short end card big line (a standalone Short: e.g. "Subscribe")
  [string]$Line2 = "on YouTube",          # short end card second line
  [double]$EndLen = 15,                   # long end screen seconds (YouTube end-screen elements need 5-20 s)
  [double]$IntroShift = 0,               # short: move the "Now playing" panel down this many px (of 1920), to clear a title at the top
  [switch]$NoOutro,                       # short only: the format already ends on its own outro scene
  [switch]$NoIntro                        # short only: no "Now playing" panel (the clip already opens on its own title card)
)
$ErrorActionPreference = "Continue"  # PS 5.1 turns native stderr into errors under Stop; exit codes are checked instead
if ($Mode -eq "long" -and $IntroAt -lt 0) { throw "-IntroAt is required for long videos: the second the cold-open hook ends." }
$env:Path += ";$env:APPDATA\npm"; $env:HYPERFRAMES_SKIP_SKILLS = "1"
$hf = Join-Path $PSScriptRoot "hf"; $sfx = Join-Path $PSScriptRoot "sfx"
$tmp = Join-Path $env:TEMP ("pushp-brand-" + [guid]::NewGuid().ToString("N").Substring(0, 8))
New-Item -ItemType Directory -Force $tmp | Out-Null
$Video = (Resolve-Path $Video).Path
$inv = [Globalization.CultureInfo]::InvariantCulture
function n($x) { ([double]$x).ToString("0.###", $inv) }

# --- probe
$p = (& ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,r_frame_rate -of csv=p=0 $Video).Split(",")
$codec = $p[0]; $W = [int]$p[1]; $H = [int]$p[2]
$fps = [math]::Round(([double]$p[3].Split("/")[0]) / ([double]$p[3].Split("/")[1]))
$dur = [double](& ffprobe -v error -show_entries format=duration -of csv=p=0 $Video)
$hasA = [bool](& ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 $Video)
$portrait = $H -gt $W
if (($Mode -eq "short") -ne $portrait) { throw "Mode $Mode does not match a ${W}x${H} video." }
$res = if ($portrait) { if ($H -ge 3840) { "portrait-4k" } else { "portrait" } } else { if ($W -ge 3840) { "landscape-4k" } else { "landscape" } }
Write-Host "video ${W}x${H} ${fps}fps $codec, $(n $dur) s, audio=$hasA -> $res"

# --- render graphics
function Render($comp, $vars, $f) {
  $vf = Join-Path $tmp "$comp.json"
  [IO.File]::WriteAllText($vf, ($vars | ConvertTo-Json -Compress), (New-Object Text.UTF8Encoding $false))
  Push-Location $hf
  & hyperframes render -c "$comp.html" --format mov --fps $f --resolution $res -o (Join-Path $tmp "$comp.mov") --variables-file $vf --quiet *> (Join-Path $tmp "$comp.log")
  Pop-Location
  if (-not (Test-Path (Join-Path $tmp "$comp.mov"))) { throw "HyperFrames render of $comp failed, see $tmp\$comp.log" }
}
$gf = [math]::Min($fps, 60)
$cutList = @($Cuts.Split(",") | Where-Object { $_.Trim() } | ForEach-Object { [double]::Parse($_.Trim(), $inv) })
if ($Mode -eq "long") {
  Render "intro_long" @{ note = $Note; tag = $Tag; kind = $Kind } $gf
  Render "subscribe" @{} $gf
  Render "outro_long" @{ next = $Next; right = $Right; goal = $Goal } 30   # 30 fps keeps the 15 s render quick; motion is slow
  $shapes = @("circle", "triangle", "cross", "square")  # each section cut gets the next shape in turn
  foreach ($s in ($shapes | Select-Object -First ([math]::Min(4, $cutList.Count)))) { Render "transition" @{ shape = $s } $gf; Move-Item (Join-Path $tmp "transition.mov") (Join-Path $tmp "transition-$s.mov") -Force }
} else {
  if (-not $NoIntro) { Render "intro_short" @{ note = $Note; tag = $Tag; kind = $Kind; shift = $IntroShift } $gf }
  if (-not $NoOutro) { Render "outro_short" @{ goal = $Goal; line1 = $Line1; line2 = $Line2 } $gf }
}

# --- composite
$enc = if ($codec -eq "hevc") { "hevc_nvenc" } else { "h264_nvenc" }
$ia = if ($hasA) { "[0:a]aresample=48000,aformat=channel_layouts=stereo" } else { "anullsrc=r=48000:cl=stereo,atrim=0:$(n $dur)" }
$ins = @("-i", $Video); $g = @(); $mixes = @()
function AddIn($path) { $script:ins += @("-i", $path); return (@($script:ins | Where-Object { $_ -eq "-i" }).Count - 1) }
# overlay graphic $v (input index) at time $t; sound $s at the same time
function Place($label, $v, $s, $t, $len) {
  $script:g += "[$($v):v]setpts=PTS-STARTPTS+$(n $t)/TB[o$label]"
  $script:g += "[cur][o$label]overlay=enable='between(t,$(n $t),$(n ($t + $len)))':eof_action=pass:format=auto[cur]"
  $script:g += "[$($s):a]adelay=$([int]($t * 1000)):all=1[a$label]"; $script:mixes += "[a$label]"
}
if ($Mode -eq "long") {
  $oStart = $dur - 0.42; $total = $oStart + $EndLen
  if ($SubAt -lt 0) { $SubAt = [math]::Max(0, $dur - 6) }
  $g += "[0:v]tpad=stop_mode=clone:stop_duration=$(n ($total - $dur)),format=yuv420p[cur]"
  Place "i" (AddIn "$tmp\intro_long.mov") (AddIn "$sfx\intro_long.wav") $IntroAt 2.9
  for ($k = 0; $k -lt $cutList.Count; $k++) {
    Place "t$k" (AddIn "$tmp\transition-$($shapes[$k % 4]).mov") (AddIn "$sfx\transition.wav") ($cutList[$k] - 0.46) 1
  }
  Place "s" (AddIn "$tmp\subscribe.mov") (AddIn "$sfx\subscribe.wav") $SubAt 3.4
  Place "o" (AddIn "$tmp\outro_long.mov") (AddIn "$sfx\outro_long.wav") $oStart $EndLen
  $g += "[cur]fade=t=out:st=$(n ($total - 0.6)):d=0.6,format=yuv420p[v]"
  # bed under the end screen: SnipSound music if given, else the last 15 s muffled
  if ($Music) { $mi = AddIn $Music; $g += "[$($mi):a]atrim=0:$(n $EndLen),asetpts=PTS-STARTPTS,loudnorm=I=-24:TP=-4,afade=t=in:d=0.6,afade=t=out:st=$(n ($EndLen - 1.6)):d=1.6,adelay=$([int]($dur * 1000)):all=1[bed]" }
  elseif ($hasA) { $ins += @("-ss", (n ([math]::Max(0, $dur - 15)))); $ti = AddIn $Video
    $g += "[$($ti):a]atrim=0:15,asetpts=PTS-STARTPTS,lowpass=f=700,volume=-14dB,afade=t=in:d=0.4,afade=t=out:st=12.5:d=2.5,adelay=$([int]($dur * 1000)):all=1[bed]" }
  else { $g += "anullsrc=r=48000:cl=stereo,atrim=0:1[bed]" }
  $g += "$ia,apad=whole_dur=$(n $total)[a0]"
  $g += "[a0][bed]" + ($mixes -join "") + "amix=$($mixes.Count + 2):normalize=0:duration=first,atrim=0:$(n $total),afade=t=out:st=$(n ($total - 0.8)):d=0.8,alimiter=limit=0.79:level=disabled[a]"
} else {
  $g += "[0:v]format=yuv420p[cur]"
  if (-not $NoIntro) { Place "i" (AddIn "$tmp\intro_short.mov") (AddIn "$sfx\intro_short.wav") 0 2.6 }
  if (-not $NoOutro) { Place "o" (AddIn "$tmp\outro_short.mov") (AddIn "$sfx\outro_short.wav") ([math]::Max(0, $dur - 3.6)) 3.6 }
  $g += "[cur]format=yuv420p[v]"
  $g += "$ia[a0]"
  $g += "[a0]" + ($mixes -join "") + "amix=$($mixes.Count + 1):normalize=0:duration=first,alimiter=limit=0.79:level=disabled[a]"
}
# ffmpeg labels can be reused only once each: number the running [cur] chain
$c = 0; $graph = ($g | ForEach-Object {
  $line = $_
  if ($line -match "^\[cur\]") { $line = $line -replace "^\[cur\]", "[c$c]" }
  if ($line -match "\[cur\]$") { $c++; $line = $line -replace "\[cur\]$", "[c$c]" }
  $line }) -join ";`n"
# audio in its own pass: mixed in one graph with the video, everything after the main video's last frame came out silent (end-screen bed + outro SFX, 2026-10-29)
$lines = $graph -split ";`n"; $isA = { $_ -match ':a\]|\[a0\]|\[bed\]|anullsrc' }
$gfile = Join-Path $tmp "graph.txt"; [IO.File]::WriteAllText($gfile, (@($lines | Where-Object { -not (& $isA) }) -join ";`n"))
$afile = Join-Path $tmp "agraph.txt"; [IO.File]::WriteAllText($afile, (@($lines | Where-Object $isA) -join ";`n"))
$mixwav = Join-Path $tmp "mix.wav"
& ffmpeg -v error -y @ins -/filter_complex $afile -map "[a]" -c:a pcm_f32le -ar 48000 $mixwav
if ($LASTEXITCODE -ne 0) { throw "ffmpeg audio pass failed; graph in $afile" }
$na = @($ins | Where-Object { $_ -eq "-i" }).Count
& ffmpeg -v error -stats -y @ins -i $mixwav -/filter_complex $gfile -map "[v]" -map "$($na):a" -c:v $enc -preset p7 -tune hq -rc vbr -cq 16 -b:v 0 `
  -pix_fmt yuv420p -r $fps -c:a aac -b:a 320k -ar 48000 -movflags +faststart $Out
if ($LASTEXITCODE -ne 0) { throw "ffmpeg failed; graph in $gfile" }

# --- measure
$od = [double](& ffprobe -v error -show_entries format=duration -of csv=p=0 $Out)
$lo = (& ffmpeg -hide_banner -nostats -i $Out -af ebur128=peak=true -f null - 2>&1 | Select-String -Pattern "^\s+(I|LRA|Peak):" | ForEach-Object { $_.Line.Trim() }) -join "  "
Write-Host "OUT $Out  $(n $od) s  $lo"
Remove-Item -Recurse -Force $tmp
