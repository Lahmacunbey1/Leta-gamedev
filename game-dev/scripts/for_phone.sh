#!/bin/bash
# Joins videos into a format phones open: H.264 Main, yuv420p, AAC, fast start. Raises quiet sound.
#   for_phone.sh OUTPUT.mp4 INPUT [INPUT...]
# Variables: QUALITY (crf, default 23), WIDTH (maximum width, default 1280), PEAK (target sound peak dB, default -1.5)
set -eu
[ $# -lt 2 ] && { sed -n 2,4p "$0"; exit 2; }
OUT=$1; shift; G=(); F=""; N=0; SND=1
for f in "$@"; do G+=(-i "$f"); ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$f" | grep -q . || SND=0; done
for f in "$@"; do F+="[$N:v]scale='min(${WIDTH:-1280},iw)':-2,setsar=1,format=yuv420p[v$N];"; N=$((N+1)); done
for ((i=0;i<N;i++)); do F+="[v$i]"; [ $SND = 1 ] && F+="[$i:a]"; done; F+="concat=n=$N:v=1:a=$SND[v]"; [ $SND = 1 ] && F+="[a]"
TMP=$(mktemp "${TMPDIR:-/tmp}/tel_XXXXXX.mp4"); H=(-map "[v]"); [ $SND = 1 ] && H+=(-map "[a]" -c:a aac -b:a 160k)
ffmpeg -v error -y "${G[@]}" -filter_complex "$F" "${H[@]}" -c:v libx264 -profile:v main -preset faster -crf "${QUALITY:-23}" -movflags +faststart "$TMP"
if [ $SND = 1 ]; then
  MAX=$(ffmpeg -hide_banner -i "$TMP" -af volumedetect -vn -f null - 2>&1 | sed -n 's/.*max_volume: \(.*\) dB/\1/p'); GAIN=$(awk -v m="$MAX" -v t="${PEAK:--1.5}" 'BEGIN{a=t-m; if(a>18)a=18; if(a<0)a=0; printf "%.1f",a}')
  ffmpeg -v error -y -i "$TMP" -c:v copy -af "volume=${GAIN}dB,alimiter=limit=0.89" -c:a aac -b:a 160k -movflags +faststart "$OUT"; rm -f "$TMP"; echo "sound peak $MAX dB, gain $GAIN dB"
else mv "$TMP" "$OUT"; echo "no sound channel: silent"; fi
ffprobe -v error -show_entries stream=codec_name,profile,width,height,duration -of csv=p=0 "$OUT"; du -h "$OUT" | cut -f1
