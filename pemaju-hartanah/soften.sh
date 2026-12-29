#!/bin/bash
# soften.sh IN.wav OUT.wav [TEMPO]   Warmer, gentler tone: less presence and hiss, light compression.
ffmpeg -hide_banner -loglevel error -y -i "$1" -af "atempo=${3:-1},highpass=f=80,equalizer=f=220:t=q:w=0.9:g=1.5,equalizer=f=3400:t=q:w=1:g=-2.5,highshelf=f=6500:g=-3,acompressor=threshold=0.05:ratio=2:attack=15:release=200:makeup=1.2" -ar 48000 "$2"
