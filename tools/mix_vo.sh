#!/usr/bin/env bash
# Speed a raw ElevenLabs voiceover up (speed AND pitch together, the channels' sound), then mix it over
# a rendered short with the music/SFX bed ducked under the voice.
#
# usage: tools/mix_vo.sh <raw_vo.mp3> <video.mp4> <out.mp4> [speed=1.4]
# also writes <out>_vo.mp3 (the sped-up voice on its own)
set -euo pipefail
vo="$1"; video="$2"; out="$3"; speed="${4:-1.4}"
fast="${out%.mp4}_vo.mp3"
sr=$(ffprobe -v error -select_streams a:0 -show_entries stream=sample_rate -of csv=p=0 "$vo")
# asetrate = resample without time-stretch: faster AND higher, like CapCut speed with "keep pitch" off
ffmpeg -v error -y -i "$vo" -af "asetrate=${sr}*${speed},aresample=44100" -b:a 192k "$fast"
ffmpeg -v error -y -i "$video" -i "$fast" -filter_complex \
  "[1:a]aformat=channel_layouts=stereo,volume=1.6,asplit=2[vo][key];\
   [0:a][key]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300[bed];\
   [bed][vo]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k "$out"
echo "voice $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$fast")s -> $out"
