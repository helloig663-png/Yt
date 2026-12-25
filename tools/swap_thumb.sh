#!/usr/bin/env bash
# Change only the thumbnail (the very first frame) of a finished video: the pictures before the second key frame are encoded again with the new first
# frame, everything after that and the whole sound are copied bit for bit. ~15 s instead of a new 4-minute encode, and an approved video stays as it was.
# usage: tools/swap_thumb.sh <finished.mp4> <new_thumb.jpg> <out.mp4> ["x264 options of the finished video", default: -preset medium -crf 18]
set -euo pipefail
final="$1"; thumb="$2"; out="$3"; x="${4:--preset medium -crf 18}"; tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
K=$(ffprobe -v error -select_streams v:0 -show_entries packet=pts_time,flags -of csv=p=0 "$final" | awk -F, '$2 ~ /K/ {print $1}' | sort -n | sed -n 2p)
N=$(python3 -c "print(round($K * 30))")
ffmpeg -v error -y -loop 1 -framerate 30 -t 0.0333 -i "$thumb" -t "$(python3 -c "print($K + 0.2)")" -i "$final" -filter_complex \
  "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30,format=yuv420p[t];[1:v]trim=start_frame=1:end_frame=$N,setpts=PTS-STARTPTS,setsar=1,format=yuv420p[m];[t][m]concat=n=2:v=1:a=0[v]" \
  -map "[v]" -frames:v "$N" -c:v libx264 $x -pix_fmt yuv420p -r 30 "$tmp/head.mp4"
ffmpeg -v error -y -ss "$K" -i "$final" -map 0:v -c copy "$tmp/tail.mp4"
ex() { ffprobe -v error -select_streams v:0 -show_entries stream=extradata_hash -show_data_hash md5 -of csv=p=0 "$1"; }
[ "$(ex "$tmp/head.mp4")" = "$(ex "$tmp/tail.mp4")" ] || { echo "encoder settings differ from the finished video: pass its x264 options as the 4th argument"; exit 1; }
printf "file '%s'\nfile '%s'\n" "$tmp/head.mp4" "$tmp/tail.mp4" > "$tmp/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$tmp/list.txt" -i "$final" -map 0:v -map 1:a -c copy -movflags +faststart "$tmp/out.mp4"
mv "$tmp/out.mp4" "$out"; echo "new first frame, $N of the frames encoded again, the rest copied -> $out"
