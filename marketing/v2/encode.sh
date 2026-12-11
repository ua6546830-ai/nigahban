#!/usr/bin/env bash
# Mux the silent picture from shoot3.js with the mix from sfx.py.
#
#   ./encode.sh reel-a
#
# The picture is already H.264 yuv420p straight out of the render pipe, so it
# is copied, not re-encoded. Audio goes to 48 kHz AAC, which is what Instagram
# and LinkedIn both want; anything else gets transcoded on their side.
set -euo pipefail
cd "$(dirname "$0")"

NAME="${1:-reel-a}"
case "$NAME" in
  reel-a) OUT="nigahban-reel-a-your-eyes-will-not-warn-you" ;;
  reel-b) OUT="nigahban-reel-b-we-stopped-at-the-number" ;;
  *)      OUT="nigahban-$NAME" ;;
esac

ffmpeg -y -hide_banner -loglevel error \
  -i "out/${NAME}.mute.mp4" \
  -i "out/${NAME}.audio.wav" \
  -map 0:v:0 -map 1:a:0 \
  -c:v copy \
  -c:a aac -b:a 192k -ar 48000 -ac 2 \
  -shortest -movflags +faststart \
  "out/${OUT}.mp4"

ffprobe -v error -show_entries \
  stream=index,codec_name,width,height,r_frame_rate,sample_rate,channels \
  -show_entries format=duration,size -of default=nw=1 "out/${OUT}.mp4"
echo "-> marketing/v2/out/${OUT}.mp4"
