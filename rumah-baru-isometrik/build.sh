#!/bin/bash
# ./build.sh <work_dir>   (perlukan work_dir/v dan work_dir/h: bingkai daripada scene.py)
set -e; cd "$(dirname "$0")"; W=$1
python3 audio.py $W/a0.wav; ffmpeg -v error -y -i $W/a0.wav -af loudnorm=I=-15:TP=-1.5:LRA=9:linear=true -ar 48000 $W/a.wav
for f in ${2:-v h}; do
  [ -f $W/o$f/0600.png ] || node overlay.js $f $W/o$f
  [ $f = v ] && { S=1080:1920; N=JUBIMAS_rumah_baru_20s_9x16; } || { S=1920:1080; N=JUBIMAS_rumah_baru_20s_16x9; }
  ffmpeg -v error -y -framerate 30 -i $W/$f/%04d.png -framerate 30 -i $W/o$f/%04d.png -i $W/a.wav -filter_complex \
   "[0]scale=$S:flags=lanczos,unsharp=5:5:.45:5:5:0[a];[a][1]overlay=format=gbrp,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[o]" \
   -map "[o]" -map 2:a -t 20 -c:v libx264 -preset slow -crf 16 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart $N.mp4
done
