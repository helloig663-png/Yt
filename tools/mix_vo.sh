#!/usr/bin/env bash
# Speed a raw ElevenLabs voiceover up (speed AND pitch together, the channels' sound), then mix it over
# a rendered short: SFX bed from the render, optional background music ducked under the voice.
#
# usage: tools/mix_vo.sh <raw_vo.mp3> <video.mp4> <out.mp4> [speed=1.4] [bgm.mp3] [bgm_volume=0.5]
# Music target: about 14-16 dB under the voice (LUFS) during speech; the old 0.18 + hard ducking left it 32 dB under = inaudible.
# The voice is padded to the length of the picture: without that the ducking ends with the last word and the ending goes silent.
# also writes <out>_vo.mp3 (the sped-up voice on its own)
set -euo pipefail
vo="$1"; video="$2"; out="$3"; speed="${4:-1.4}"; bgm="${5:-}"; bgmvol="${6:-0.5}"
fast="${out%.mp4}_vo.mp3"
sr=$(ffprobe -v error -select_streams a:0 -show_entries stream=sample_rate -of csv=p=0 "$vo")
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$video")
# asetrate = resample without time-stretch: faster AND higher, like CapCut speed with "keep pitch" off
ffmpeg -v error -y -i "$vo" -af "asetrate=${sr}*${speed},aresample=44100" -b:a 192k "$fast"
if [ -n "$bgm" ]; then
  fo=$(python3 -c "print(max(0.0, $dur - 2.0))")
  ffmpeg -v error -y -i "$video" -i "$fast" -stream_loop -1 -i "$bgm" -filter_complex \
    "[1:a]aformat=sample_rates=44100:channel_layouts=stereo,volume=1.6,apad=whole_dur=${dur},asplit=3[vo][key1][key2];\
     [2:a]aformat=sample_rates=44100:channel_layouts=stereo,atrim=0:${dur},asetpts=PTS-STARTPTS,volume=${bgmvol},afade=t=in:d=1,afade=t=out:st=${fo}:d=2[m];\
     [m][key1]sidechaincompress=threshold=0.08:ratio=2.5:attack=30:release=400[music];\
     [0:a][key2]sidechaincompress=threshold=0.05:ratio=3:attack=20:release=300[bed];\
     [bed][music][vo]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.8:level=disabled[a]" \
    -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k "$out"
else
  ffmpeg -v error -y -i "$video" -i "$fast" -filter_complex \
    "[1:a]aformat=channel_layouts=stereo,volume=1.6,apad=whole_dur=${dur},asplit=2[vo][key];\
     [0:a][key]sidechaincompress=threshold=0.05:ratio=3:attack=20:release=300[bed];\
     [bed][vo]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.8:level=disabled[a]" \
    -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k "$out"
fi
echo "voice $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$fast")s${bgm:+ + bgm} -> $out"
