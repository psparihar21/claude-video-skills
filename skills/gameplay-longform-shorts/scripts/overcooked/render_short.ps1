# Short from the HORIZONTAL file: blurred fill + full-width gameplay band + header PNG, zoom-punch on each cut.
# Overcooked action spans the whole kitchen, so the Aitum vertical (centre crop) loses the players.
param([int]$K=1,[string]$Out='short_raw.mp4')   # K=1 -> 1080x1920, K=2 -> 2160x3840
$src="$env:USERPROFILE\Videos\PS5 Recordings\PS5 2026-11-14 14-53-49.mp4"; $W=1080*$K; $H=1920*$K; $fw=$W; $fh=608*$K; $y=656*$K
$wd="k_short$K"; New-Item -ItemType Directory -Force $wd | Out-Null; $list=@(); $i=0
$enc='-c:v','hevc_nvenc','-preset','p7','-tune','hq','-rc','vbr','-cq','20','-b:v','0','-tag:v','hvc1','-r','60','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv'
foreach($l in Get-Content sh2.txt){ if(-not $l.Trim()){continue}; $p=$l.Trim().Split(' '); $s=[double]$p[0]; $len=[double]$p[1]-$s
  $z= if($i -gt 0){'(1+0.12*max(0,1-t/0.22))'}else{'1'}
  $fc="[0:v]setpts=PTS-STARTPTS,split[a][b];[a]scale=-2:${H}:flags=bilinear,crop=${W}:${H},boxblur=40:2,eq=brightness=-0.12:saturation=1.2[bg];" +
      "[b]scale=w='trunc($fw*$z/2)*2':h='trunc($fh*$z/2)*2':eval=frame:flags=lanczos,crop=${fw}:${fh}:x='(trunc($fw*$z/2)*2-$fw)/2':y='(trunc($fh*$z/2)*2-$fh)/2',cas=0.35[fg];" +
      "[1:v]scale=${W}:${H}[hd];[bg][fg]overlay=0:${y}[c];[c][hd]overlay=0:0,format=yuv420p[vo]"
  $seg="$wd/s{0:000}.mp4" -f $i
  ffmpeg -y -v error -hwaccel cuda -ss $s -t $len -i $src -loop 1 -framerate 60 -t $len -i header_4k.png -filter_complex $fc -map '[vo]' -an @enc $seg
  if($LASTEXITCODE){ throw "seg $i failed" }; $list+="file 's{0:000}.mp4'" -f $i; $i++ }
Set-Content "$wd/list.txt" $list -Encoding ascii
ffmpeg -y -v error -f concat -safe 0 -i "$wd/list.txt" -i short.m4a -map 0:v -map 1:a -c copy -movflags +faststart $Out
ffprobe -v error -show_entries format=duration -of csv=p=0 $Out
