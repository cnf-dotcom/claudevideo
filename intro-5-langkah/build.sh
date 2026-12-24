#!/bin/bash
# ./build.sh <work_dir> ; work_dir needs src.mp4, bg/ (1080x1920 jpg frames), fg/ (from matte.py + rvm.onnx)
set -e; cd "$(dirname "$0")"; W=$1; rm -rf "$W/out"
python3 sfx.py "$W/sfx.wav" & node render.js "$W" "$W/out"; wait
ffmpeg -v error -y -framerate 24 -i "$W/out/%04d.jpg" -i "$W/src.mp4" -i "$W/sfx.wav" -filter_complex \
"[1:a]apad[v];[2:a]volume=0.55,pan=stereo|c0=c0|c1=c0[s];[v][s]amix=2:duration=shortest:normalize=0,loudnorm=I=-15:TP=-1.5,aresample=48000[a];[0:v]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[o]" \
-map "[o]" -map "[a]" -c:v libx264 -crf 17 -preset medium -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -t 6.667 intro_5_langkah_jubimas.mp4
