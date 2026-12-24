#!/usr/bin/env bash
# Final assembly for a YouTube Short:
#   1) speed+pitch the raw voiceover and mix it over the render (tools/mix_vo.sh)
#   2) put the thumbnail image in as the very first frame only (1/30 s), shifting picture and sound by one frame,
#      and open on the punch-in (zoom + tilt + blur snapping straight in ~0.33 s)
#   3) check the format: 1080x1920, 30 fps, H.264 + AAC, under 3:00
# usage: tools/finish_short.sh <raw_vo.mp3> <render.mp4> <thumb.jpg> <out.mp4> [speed=1.4] [bgm.mp3] [bgm_volume=0.5]
set -euo pipefail
vo="$1"; video="$2"; thumb="$3"; out="$4"; speed="${5:-1.4}"; bgm="${6:-}"; bgmvol="${7:-0.5}"
tmp="$(mktemp -d)"
"$(dirname "$0")/mix_vo.sh" "$vo" "$video" "$tmp/mixed.mp4" "$speed" $bgm $( [ -n "$bgm" ] && echo "$bgmvol" ) >/dev/null
cp "$tmp/mixed_vo.mp3" "${out%.mp4}_vo.mp3"
# the opening shake (user: every channel video starts with it; "just shake the camera, no need to blur it"): for ~0.55 s after the
# thumbnail frame the picture jolts hard - quick random-looking jerks in x/y, a little roll and a slight zoom snap - and settles. No blur.
# PUNCH=0 turns it off.
E="pow(max(0\\,1-t/0.55)\\,2)"
F="pow(max(0\\,1-on/16.5)\\,2)"      # the same curve counted in frames, for zoompan (always centred, zoomed enough that no black corner shows)
if [ "${PUNCH:-1}" = "1" ]; then
  intro="[2:v]setsar=1,fps=30,split=2[pa][pb];\
   [pa]trim=0:0.6,setpts=PTS-STARTPTS,rotate=a='0.05*$E*sin(t*59+0.5)':ow=iw:oh=ih:fillcolor=black,zoompan=z='1+0.1*max(0\,1-on/18)+0.2*$F':x='(iw-iw/zoom)/2+40*$F*sin(on*2.2333)':y='(ih-ih/zoom)/2+40*$F*sin(on*2.7667+1.3)':d=1:s=1080x1920:fps=30,setsar=1,format=yuv420p[pi];\
   [pb]trim=start=0.6,setpts=PTS-STARTPTS,setsar=1,format=yuv420p[pr];[pi][pr]concat=n=2:v=1:a=0[m]"
else
  intro="[2:v]setsar=1,fps=30,format=yuv420p[m]"
fi
ffmpeg -v error -y -loop 1 -framerate 30 -t 0.0333 -i "$thumb" -f lavfi -t 0.0333 -i anullsrc=r=44100:cl=stereo -i "$tmp/mixed.mp4" \
  -filter_complex "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30,format=yuv420p[t];\
   $intro;[t][1:a][m][2:a]concat=n=2:v=1:a=1[v][ar];[ar]volume=-0.7dB[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -movflags +faststart "$out"
rm -rf "$tmp"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate:format=duration -of compact "$out"
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$out")
python3 - "$dur" <<'E'
import sys; d = float(sys.argv[1]); print("OK under 3:00" if d < 180 else "TOO LONG for Shorts: %.1fs" % d)
E
