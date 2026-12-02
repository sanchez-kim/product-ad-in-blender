#!/bin/sh
# Build out/motion-ad.mp4 from the rendered frames, with the three text overlays
# fading in over the last 3 seconds (8 s total at 30 fps).
# Usage: sh scripts/motion_ad.sh <project_dir>
# Needs: render/0001.png .. render/0240.png and ad/overlay_*.png (from shoot_ad.py).
set -e
cd "${1:-.}"
mkdir -p out
ffmpeg -hide_banner -loglevel error -y \
  -framerate 30 -start_number 1 -i render/%04d.png \
  -loop 1 -framerate 30 -i ad/overlay_kicker.png \
  -loop 1 -framerate 30 -i ad/overlay_headline.png \
  -loop 1 -framerate 30 -i ad/overlay_body.png \
  -filter_complex "[1:v]format=rgba,fade=t=in:st=5.0:d=1.0:alpha=1[k];[2:v]format=rgba,fade=t=in:st=5.4:d=1.2:alpha=1[h];[3:v]format=rgba,fade=t=in:st=6.0:d=1.2:alpha=1[b];[0:v][k]overlay=0:0:shortest=1[v1];[v1][h]overlay=0:0:shortest=1[v2];[v2][b]overlay=0:0:shortest=1,format=yuv420p[out]" \
  -map "[out]" -r 30 -frames:v 240 -c:v libx264 -preset slow -crf 16 -movflags +faststart out/motion-ad.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,pix_fmt:format=duration -of default=nw=1 out/motion-ad.mp4
