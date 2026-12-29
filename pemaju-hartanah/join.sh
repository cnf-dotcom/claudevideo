#!/bin/bash
# join.sh OUT.mp4 CLIP1.mp4 CLIP2.mp4 ...   Joins the 10 s clips without re-encoding the picture.
set -e; out=$1; shift; l=$(mktemp); in=(); f=""; n=$#; i=1
for c in "$@"; do echo "file '$(realpath "$c")'" >> "$l"; in+=(-i "$c"); f+="[$i:a]atrim=0:10,asetpts=PTS-STARTPTS[a$i];"; i=$((i+1)); done
for k in $(seq $n); do f+="[a$k]"; done
ffmpeg -hide_banner -loglevel error -y -f concat -safe 0 -i "$l" "${in[@]}" -filter_complex "${f}concat=n=$n:v=0:a=1[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart "$out"; rm "$l"
