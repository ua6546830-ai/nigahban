#!/usr/bin/env bash
# Muxes the silent render with the finished mix. The audio is already at
# -14 LUFS from mix.py, so nothing here touches the level.
set -euo pipefail
cd "$(dirname "$0")"
declare -A SLUG=( [reel-a]="your-eyes-will-not-warn-you" [reel-b]="we-stopped-at-the-number" )
for n in "$@"; do
  out="out/nigahban-${n}-${SLUG[$n]}.mp4"
  ffmpeg -y -hide_banner -loglevel error \
    -i "out/${n}.mute.mp4" -i "out/${n}.audio.wav" \
    -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -ar 48000 -ac 2 \
    -shortest -movflags +faststart "$out"
  ffprobe -v error -show_entries format=duration,size \
    -show_entries stream=codec_name,width,height,r_frame_rate,sample_rate \
    -of default=nw=1 "$out" | tr '\n' ' '; echo " <- $out"
done
