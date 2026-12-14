"""Word timings for a TTS voiceover without a speech model: spread the words over the VOICED time (pauses removed) in
proportion to their length (letters + a per-word base), then snap every sentence start to the nearest real pause end.
TTS reads at a very even rate, so this stays on track where pause-partitioning (align_words.py) can drift.

usage: python3 tools/align_prop.py voice.mp3 narration.txt out_words.json [noise_db=-35] [min_sil=0.12]
"""
import json
import re
import subprocess
import sys

audio, txt, out = sys.argv[1:4]
noise = sys.argv[4] if len(sys.argv) > 4 else '-35'
minsil = sys.argv[5] if len(sys.argv) > 5 else '0.12'
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', audio], capture_output=True, text=True).stdout)
log = subprocess.run(['ffmpeg', '-i', audio, '-af', f'silencedetect=n={noise}dB:d={minsil}', '-f', 'null', '-'], capture_output=True, text=True).stderr
starts = [float(x) for x in re.findall(r'silence_start: ([0-9.]+)', log)]
ends = [float(x) for x in re.findall(r'silence_end: ([0-9.]+)', log)]
sil = list(zip(starts, ends + [dur] * (len(starts) - len(ends))))
# voiced spans
voiced, t = [], 0.0
for a, b in sil:
    if a > t:
        voiced.append((t, a))
    t = b
if t < dur:
    voiced.append((t, dur))
voiced = [(a, b) for a, b in voiced if b - a > 0.03]
total = sum(b - a for a, b in voiced)

words = NARR = open(txt).read().split()
weights = [len(re.sub(r"[^\w']", '', w)) + 2.2 + (3.0 if re.search(r'[.?!]"?$', w) else 1.2 if w.endswith(',') else 0) for w in words]   # TTS stretches the last word of a sentence/clause
W = sum(weights)


def at(frac):
    """voiced-time fraction -> real time"""
    need = frac * total
    for a, b in voiced:
        if need <= b - a:
            return a + need
        need -= b - a
    return voiced[-1][1]


res, acc = [], 0.0
for w, wt in zip(words, weights):
    s = at(acc / W)
    acc += wt
    e = at(acc / W)
    res.append({'text': w, 'start': round(s, 3), 'end': round(e, 3)})
# snap sentence starts (word after .?! ) to the nearest pause end within 0.7 s, shifting that sentence's words with it
pause_ends = [b for a, b in sil if b - a >= 0.15]
sent_starts = [0] + [i + 1 for i, w in enumerate(words[:-1]) if re.search(r'[.?!]"?$', w) and w not in ('Mr.', 'Mrs.')]
last = -1.0
for si, i in enumerate(sent_starts):
    j = sent_starts[si + 1] if si + 1 < len(sent_starts) else len(words)
    s0 = res[i]['start']
    # monotonic: a sentence may only snap to a pause end after the previous sentence's start + its minimum length
    cands = [p for p in pause_ends if p > last + 0.22 * (i - (sent_starts[si - 1] if si else 0)) and abs(p - s0) < 0.9]
    if cands:
        near = min(cands, key=lambda p: abs(p - s0))
        s_end = res[j]['start'] if j < len(res) else res[-1]['end']
        dshift = max(-0.6 * (s0 - last) if last >= 0 else -0.6, min(near - s0, 0.6 * (s_end - s0)))
        ns0 = s0 + dshift
        k_ = (s_end - ns0) / max(1e-6, s_end - s0)          # squeeze/stretch the sentence so it still ends where it did
        for q in range(i, j):
            res[q]['start'] = round(ns0 + (res[q]['start'] - s0) * k_, 3)
            res[q]['end'] = round(ns0 + (res[q]['end'] - s0) * k_, 3)
    last = res[i]['start']
for q in range(1, len(res)):                      # final pass: strictly increasing word starts
    if res[q]['start'] < res[q - 1]['start'] + 0.06:
        res[q - 1]['start'] = round(min(res[q - 1]['start'], res[q]['start'] - 0.06), 3) if q > 1 and res[q]['start'] - 0.06 > res[q - 2]['start'] + 0.06 else res[q - 1]['start']
        res[q]['start'] = max(res[q]['start'], round(res[q - 1]['start'] + 0.06, 3))
    res[q - 1]['end'] = min(res[q - 1]['end'], res[q]['start'])
json.dump(res, open(out, 'w'), indent=0)
print(f'{len(words)} words over {total:.1f}s voiced of {dur:.1f}s; {len(sent_starts)} sentences snapped to pauses')
for a, b in ((0, 30), (30, 60), (60, 90), (90, 120), (120, dur)):
    n = sum(1 for r in res if a <= r['start'] < b)
    print(f'  {a:5.0f}-{b:5.0f}s: {n} words ({n / (b - a):.2f}/s)')
