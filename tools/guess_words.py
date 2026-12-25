"""Word times BEFORE the voice exists, so a video can be staged while the user records it (then replaced by the real ones from align_words.py).
Learns the pace (letters per second, pauses after commas / full stops / quotes) from the real word times of an earlier video.
usage: python3 tools/guess_words.py <narration.txt> <out vo_words.json> [--like stories/13_series117_part2/vo_words.json]"""
import json
import re
import sys

import numpy as np

a = sys.argv[1:]
like = a[a.index('--like') + 1] if '--like' in a else 'stories/13_series117_part2/vo_words.json'
L = json.load(open(like))
n = lambda w: len(re.sub(r"[^\w']", '', w))
A = np.array([[1, n(q['text'])] for q in L]); (c0, c1), *_ = np.linalg.lstsq(A, np.array([q['end'] - q['start'] for q in L]), rcond=None)
kind = lambda w: 'stop' if re.search(r'[.?!]"?$', w) else 'comma' if re.search(r'[,;:]"?$', w) else 'none'
gap = {k: float(np.mean([b['start'] - q['end'] for q, b in zip(L, L[1:]) if kind(q['text']) == k] or [0])) for k in ('stop', 'comma', 'none')}
t, out = L[0]['start'], []
for w in open(a[0]).read().split():
    d = max(0.09, c0 + c1 * n(w)); out.append({'text': w, 'start': round(t, 3), 'end': round(t + d, 3)}); t += d + gap[kind(w)]
json.dump(out, open(a[1], 'w')); print(f'{len(out)} words, {out[-1]["end"]:.1f} s; {c0:.3f} + {c1:.3f} s per letter, pauses {({k: round(v, 2) for k, v in gap.items()})}')
