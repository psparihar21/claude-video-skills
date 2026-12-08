#!/usr/bin/env bash
# Stabilize the four phone ranges at 1440x2560 (two-pass vidstab). Output stab/R<n>.mp4, time 0 = range start.
set -euo pipefail
cd "$(dirname "$0")"
PHONE="$HOME/Videos/PS5 Recordings/VID_20261204_223417714.mp4"
mkdir -p stab
# name start dur smoothing
while read -r N S D SM; do
  [ -f "stab/$N.mp4" ] && continue
  ffmpeg -nostdin -v error -y -ss "$S" -i "$PHONE" -t "$D" -vf "scale=1440:2560:flags=lanczos,fps=30" -c:v h264_nvenc -preset p6 -rc vbr -cq 14 -b:v 0 -pix_fmt yuv420p -an "stab/${N}_src.mp4"
  ( cd stab && ffmpeg -nostdin -v error -y -i "${N}_src.mp4" -vf "vidstabdetect=shakiness=6:accuracy=15:result=${N}.trf" -f null - )
  ( cd stab && ffmpeg -nostdin -v error -y -i "${N}_src.mp4" -vf "vidstabtransform=input=${N}.trf:smoothing=${SM}:optzoom=1:interpol=bicubic:crop=black,unsharp=5:5:0.5" \
      -c:v h264_nvenc -preset p6 -rc vbr -cq 14 -b:v 0 -pix_fmt yuv420p -an "${N}.mp4" )
  echo "stabilized $N"
done <<'EOF'
R1 1.4 12.4 15
R2 20.5 13.7 15
R3 41.2 14.8 45
R4 125.9 13.1 30
EOF
