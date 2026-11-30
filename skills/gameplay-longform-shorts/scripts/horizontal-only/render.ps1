# Per-segment render of a "src start end mode" list from the two PS5 recordings, then concat and mux.
# long: mode = "-" (full frame) or a crop "w:h:x:y" (static zoom). short: mode = w (wide page) or z (download panel zoom).
param([string]$Seg,[string]$Audio,[string]$Out,[string]$Mode="long",[int]$K=1,[string]$Codec="h264",[string]$Work)
$ErrorActionPreference='Stop'; New-Item -ItemType Directory -Force $Work | Out-Null
$src=@{ '1'="$env:USERPROFILE\Videos\PS5 Recordings\PS5 2026-11-10 01-17-25.mp4"; '2'="$env:USERPROFILE\Videos\PS5 Recordings\PS5 2026-11-10 01-27-26.mp4" }
if($Codec -eq 'hevc'){ $enc='-c:v','hevc_nvenc','-preset','p7','-tune','hq','-rc','vbr','-cq','19','-b:v','0','-tag:v','hvc1' } else { $enc='-c:v','h264_nvenc','-preset','p5','-rc','vbr','-cq','23','-b:v','0' }
$enc+='-r','60','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv'
$cas= if($K -gt 1){ ",cas=0.35" } else { "" }
$ow=1080*$K; $oh=1920*$K; $zx='(1+0.1*max(0,1-t/0.2))'
$list=@(); $i=0
foreach($l in Get-Content $Seg){ if(-not $l.Trim()){continue}; $p=$l.Trim().Split(' '); $a=[double]$p[1]; $len=[double]$p[2]-$a; $m=$p[3]
  $o=Join-Path $Work ("s{0:000}.mp4" -f $i)
  if($Mode -eq 'long'){
    $crop= if($m -ne '-'){ "crop=$m," } else { "" }
    $fc="[0:v]setpts=PTS-STARTPTS,${crop}scale=$(1920*$K):$(1080*$K):flags=lanczos$cas,format=yuv420p[vo]"
  } else {
    # wide: page from x=172 so the title is whole; the facecam sliver at the left edge is covered with a blurred patch
    $pre= if($m -eq 'w'){ "split[b1][b2];[b2]crop=60:364:232:716,boxblur=10[pt];[b1][pt]overlay=172:716,crop=1520:1080:172:0" } else { "crop=840:597:540:60" }
    $punch= if($i -gt 0){ ",scale=w='trunc($ow*$zx/2)*2':h='trunc($oh*$zx/2)*2':eval=frame,crop=${ow}:${oh}:x='(trunc($ow*$zx/2)*2-$ow)/2':y='(trunc($oh*$zx/2)*2-$oh)/2'" } else { "" }
    $fc="[0:v]setpts=PTS-STARTPTS,split=3[a][b][c];[a]crop=608:1080:656:0,scale=${ow}:${oh},boxblur=24:2,eq=brightness=-0.22[bg];[b]$pre,scale=${ow}:$(768*$K):flags=lanczos$cas[sc];[c]crop=232:270:0:726,scale=$(464*$K):$(540*$K):flags=lanczos[cm];[bg][sc]overlay=0:$(790*$K)[t];[t][cm]overlay=$(308*$K):$(200*$K)$punch,format=yuv420p[vo]"
  }
  ffmpeg -y -v error -hwaccel cuda -ss $a -t $len -i $src[$p[0]] -filter_complex $fc -map '[vo]' -an @enc $o
  if($LASTEXITCODE){ throw "segment $i failed" }
  $list += "file '$($o -replace '\\','/')'"; $i++ }
Set-Content "$Work\list.txt" $list -Encoding ascii
ffmpeg -y -v error -f concat -safe 0 -i "$Work\list.txt" -c copy "$Work\video.mp4"
ffmpeg -y -v error -i "$Work\video.mp4" -i $Audio -map 0:v -map 1:a -c copy -shortest -movflags +faststart $Out
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height -of compact $Out
