#!/usr/bin/env bash
# frames + bed -> a posting-ready MP4. Instagram re-encodes everything, so the
# job here is to hand it a clean, high-bitrate master rather than a small file.
set -euo pipefail
name=$1; frames=$2; bed=$3
ffmpeg -nostdin -loglevel error -y \
  -framerate 30 -i "$frames/%05d.png" -i "$bed" \
  -filter_complex "[1:a]loudnorm=I=-15:TP=-1.5:LRA=11[a]" \
  -map 0:v -map "[a]" \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -profile:v high -level 4.1 \
  -movflags +faststart -r 30 -shortest \
  -c:a aac -b:a 192k -ar 48000 \
  "out/$name.mp4"
ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_name,width,height,r_frame_rate -of default=nw=1 "out/$name.mp4"
