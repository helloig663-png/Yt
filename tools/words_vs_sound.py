"""Do the word times sit on the sound? Compares vo_words.json with the loudness of the sped-up voice and (with --fix) moves the edges:
a word never starts or ends inside a pause of 0.1 s or more. usage: python3 tools/words_vs_sound.py vo_fast.mp3 vo_words.json [--fix]"""
import json
import subprocess
import sys

import numpy as np

vo, wf = sys.argv[1:3]
p = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', vo, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True, check=True).stdout, dtype=np.int16).astype(np.float32)
n = 80; r = np.sqrt((p[:len(p) // n * n].reshape(-1, n) ** 2).mean(1)); r = np.convolve(r, np.ones(3) / 3, 'same')                       # 5 ms steps
q = r < np.percentile(r, 95) * 0.035
P, k = [], 0                                                                                                                        # pauses >= 0.1 s
while k < len(q):
    if q[k]:
        j = k
        while j < len(q) and q[j]:
            j += 1
        if (j - k) * 0.005 >= 0.1:
            P.append([k * 0.005, j * 0.005])
        k = j
    else:
        k += 1
W = json.load(open(wf)); bad = 0
for i, w in enumerate(W):
    for a, b in P:
        m = (w['start'] + w['end']) / 2
        if a < w['end'] and b > w['start']:                                                                                        # a pause inside the word: keep the bigger voiced side
            left, right = a - w['start'], w['end'] - b
            old = (w['start'], w['end'])
            if left >= right:
                w['end'] = round(max(w['start'] + 0.05, min(w['end'], a + 0.02)), 3)
            else:
                w['start'] = round(min(w['end'] - 0.05, max(w['start'], b - 0.01)), 3)
            if abs(old[0] - w['start']) + abs(old[1] - w['end']) > 0.08:
                bad += 1; print(f"  {w['text']:14s} {old[0]:.2f}-{old[1]:.2f} -> {w['start']:.2f}-{w['end']:.2f}   (pause {a:.2f}-{b:.2f})")
for u, v in zip(W, W[1:]):                                                                                                         # sound between two words that belongs to nobody
    gap = v['start'] - u['end']
    if gap > 0.12:
        s = sum(max(0, min(b, v['start']) - max(a, u['end'])) for a, b in P)
        if gap - s > 0.12:
            print(f"  sound without a word: {u['end']:.2f}-{v['start']:.2f} between {u['text']} and {v['text']} ({gap - s:.2f} s)")
print(len(P), 'pauses,', bad, 'words moved')
if '--fix' in sys.argv:
    json.dump(W, open(wf, 'w'))
