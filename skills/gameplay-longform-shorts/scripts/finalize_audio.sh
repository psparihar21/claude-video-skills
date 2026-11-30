#!/usr/bin/env bash
# Second audio pass for a long game-audio-heavy episode. mix_audio.ps1 left the TLOU2 mix at -15.7 LUFS / -1.0 dBTP
# because the game track has a wide loudness range (LRA 14). This compresses, limits, gains to about -14.2 LUFS and
# encodes AAC; result -14.2 LUFS, peak -1.1 dBTP (YouTube-safe; the strict target of -1.5 needs limit 0.55).
# usage: finalize_audio.sh <mix_work_dir containing cut.wav> <out.m4a>
set -e
D="$1"; OUT="$2"
ffmpeg -v error -y -i "$D/cut.wav" -af "acompressor=threshold=-26dB:ratio=3:attack=15:release=300:makeup=5,alimiter=limit=0.8:level=disabled" "$D/cut_c.wav"
ffmpeg -v error -y -i "$D/cut_c.wav" -af "alimiter=limit=0.62:level=disabled:attack=3:release=60" "$D/cut_l.wav"
M=$(ffmpeg -hide_banner -nostats -i "$D/cut_l.wav" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+I:" | awk '{print $2}')
G=$(awk -v m="$M" 'BEGIN{print -14.2-m}')
echo "integrated=$M gain=$G"
ffmpeg -v error -y -i "$D/cut_l.wav" -af "volume=${G}dB,alimiter=limit=0.66:level=disabled:attack=3:release=60" -c:a aac -b:a 256k -ar 48000 "$OUT"
ffmpeg -hide_banner -nostats -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I:|Peak:)"
