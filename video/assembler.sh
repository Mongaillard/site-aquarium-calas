#!/usr/bin/env bash
# Assemble les images rendues et la bande-son en MP4 (H.264 + AAC, compatible partout).
set -euo pipefail
cd "$(dirname "$0")/sortie"
ffmpeg -y -hide_banner -loglevel error -framerate 30 -i images/f%05d.jpg -i musique.wav \
  -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -profile:v high -tune film \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11" -c:a aac -b:a 192k -ar 48000 \
  -movflags +faststart -shortest linstant-film.mp4
ffprobe -v error -show_entries format=duration,size -of default=nw=1 linstant-film.mp4
