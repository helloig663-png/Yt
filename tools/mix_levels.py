"""How loud is the music under the voice?  usage: python3 tools/mix_levels.py <vo_fast.mp3> <bgm.mp3> <seconds> [volume ...]
Runs the same ducking as mix_vo.sh and prints LUFS of the voice and of the ducked music for each volume. Goal: the music 14-16 dB under the voice."""
import re
import subprocess
import sys

vo, bgm, dur = sys.argv[1:4]
def lufs(cmd, graph, out):
    e = subprocess.run(['ffmpeg', '-hide_banner', *cmd, '-filter_complex', graph + f';[{out}]ebur128=framelog=quiet[z]', '-map', '[z]', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1])
inp = ['-i', vo, '-stream_loop', '-1', '-i', bgm]
V = f'[0:a]aformat=sample_rates=44100:channel_layouts=stereo,volume=1.6,apad=whole_dur={dur}'
v = lufs(['-i', vo], V + '[v]', 'v'); print(f'voice {v:.1f} LUFS')
for q in sys.argv[4:] or ['0.46']:
    m = lufs(inp, V + f'[k];[1:a]aformat=sample_rates=44100:channel_layouts=stereo,atrim=0:{dur},asetpts=PTS-STARTPTS,volume={q}[m];[m][k]sidechaincompress=threshold=0.08:ratio=2.5:attack=30:release=400[o]', 'o'); print(f'music at {q}: {m:.1f} LUFS = {v - m:.1f} dB under the voice')
