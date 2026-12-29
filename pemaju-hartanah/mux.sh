#!/bin/bash
# mux.sh JPG_DIR VOICE.wav MUSIC.wav OUT.mp4 DURATION VOICE_DELAY_MS [MUSIC_OFFSET_S]
# MUSIC_OFFSET_S = 10*(clip-1) keeps the music continuous when the clips are joined.
# Voice-over over a soft, ducked music bed; output loudness about -14 to -16 LUFS for social platforms.
set -e
ffmpeg -hide_banner -loglevel error -y -framerate 30 -i "$1/%04d.jpg" -i "$2" -i "$3" -filter_complex \
"[1:a]aresample=48000,highpass=f=70,loudnorm=I=-16:TP=-2:LRA=7,aresample=48000,adelay=$6:all=1,apad,aformat=channel_layouts=stereo,asplit[v][k];\
[2:a]aresample=48000,volume=${MUSIC_DB:--15}dB,atrim=${7:-0}:$(( ${7:-0} + $5 )),asetpts=PTS-STARTPTS${FADE:-},aformat=channel_layouts=stereo[m];\
[m][k]sidechaincompress=threshold=0.05:ratio=3:attack=30:release=350[d];\
[v][d]amix=inputs=2:normalize=0,volume=2.6dB,alimiter=limit=0.84:level=false,atrim=0:$5[a]" \
-map 0:v -map "[a]" -t "$5" -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -r 30 -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
-c:a aac -b:a 192k -ar 48000 -movflags +faststart "$4"
