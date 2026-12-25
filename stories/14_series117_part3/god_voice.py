"""The Destruction Sovereign's voice under the narrator's line "Bring me the Pathless boy.": the same words, an octave down, doubled, with the echo of a sky -> vo/god.wav (laid under the line by plan.py)"""
import json
import os
import subprocess

import numpy as np
from scipy.io import wavfile

D = os.path.dirname(os.path.abspath(__file__)); W = json.load(open(D + '/vo_words.json'))
i = next(k for k, w in enumerate(W) if w['text'].startswith('"Bring')); a, b = W[i]['start'] - 0.05, W[i + 4]['end'] + 0.06
SR = 44100
def cut(af):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-to', str(b), '-i', D + '/vo/vo_fast.mp3', '-af', af, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout, dtype=np.int16).astype(float) / 32767
low = cut('asetrate=44100*0.56,aresample=44100,atempo=1.3363,atempo=1.3363')                          # pitched down, the words stay where they are
mid = cut('asetrate=44100*0.72,aresample=44100,atempo=1.3889')
n = int((b - a + 1.6) * SR); out = np.zeros(n)
for s, g in ((low, 1.0), (mid, 0.6)):
    s = s[:n]; out[:len(s)] += np.tanh(s * 2.6) * g
dry = out.copy()
for d, g in ((0.09, 0.42), (0.17, 0.34), (0.29, 0.26), (0.43, 0.2), (0.61, 0.14), (0.86, 0.09)):             # rolls away over the roofs
    k = int(d * SR); out[k:] += dry[:-k] * g
t = np.arange(n) / SR; out += 0.25 * np.sin(2 * np.pi * 41 * t) * np.clip(np.convolve(np.abs(dry), np.ones(2205) / 2205, 'same') * 3, 0, 1)
out *= np.clip((n / SR - t) * 3, 0, 1); out = out / np.abs(out).max() * 0.9
wavfile.write(D + '/vo/god.wav', SR, (out * 32767).astype(np.int16)); print('god.wav', round(n / SR, 2), 's, starts at', round(a, 2))
