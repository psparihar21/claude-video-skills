# Lay a looped SnipSound bed under an already-cut voice+game mix, duck it under the voice, two-pass loudness to -14 LUFS.
param([string]$Cut,[string]$Music,[string]$Out,[double]$BedLufs=-29,[double]$Target=-14,[string]$Work)
$ErrorActionPreference='Continue'
$dur=[double](ffprobe -v error -show_entries format=duration -of csv=p=0 $Cut)
$fo=[math]::Round($dur-1.8,2)
ffmpeg -y -v error -stream_loop -1 -i $Music -t $dur -af "loudnorm=I=${BedLufs}:TP=-6:LRA=7,afade=t=in:d=0.8,afade=t=out:st=${fo}:d=1.8" -ar 48000 -ac 2 "$Work\bed.wav"
ffmpeg -y -v error -i "$Work\bed.wav" -i $Cut -filter_complex "[1]asplit[v1][v2];[0][v1]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=400[bd];[bd][v2]amix=inputs=2:normalize=0,alimiter=limit=0.89" -ac 2 -ar 48000 "$Work\withbed.wav"
$j=(ffmpeg -hide_banner -nostats -i "$Work\withbed.wav" -af "loudnorm=I=${Target}:TP=-2.5:LRA=11:print_format=json" -f null - 2>&1 | Out-String)
$m=[regex]::Match($j,'\{[^{}]*"input_i"[^{}]*\}').Value | ConvertFrom-Json
$ln="loudnorm=I=${Target}:TP=-2.5:LRA=11:measured_I=$($m.input_i):measured_TP=$($m.input_tp):measured_LRA=$($m.input_lra):measured_thresh=$($m.input_thresh):offset=$($m.target_offset):linear=true,alimiter=limit=0.7:level=disabled"
ffmpeg -y -v error -i "$Work\withbed.wav" -af $ln -c:a aac -b:a 256k -ar 48000 $Out
$r=ffmpeg -hide_banner -nostats -i $Out -af ebur128=peak=true -f null - 2>&1 | Select-String '^\s+(I:|Peak:)' | % { $_.Line.Trim() }
"$([math]::Round($dur,1)) s; $($r -join ' ')"
