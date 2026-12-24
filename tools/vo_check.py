#!/usr/bin/env python3
"""Check a voiceover against the script, and get real word timings from it.

usage: python3 tools/vo_check.py <raw_vo.mp3> <narration.txt> <speed> [--words out_words.json]

  1. transcribes the voice with pocketsphinx (pip install pocketsphinx: the English model ships inside the wheel)
  2. matches the recognised words to the script, word by word
  3. prints every stretch of 3+ words that differs (MISSING / ADDED / DIFFERENT) and whether the recording stops early
  4. with --words: writes word timings for the sped-up voice (times / speed), in the format retime_to_vo.py reads
     (unmatched words are spread between their matched neighbours by length)

Read the report before anything else: a recogniser mishears some words ("heralded the screen" for "Harold didn't scream"),
but a missing sentence or a recording that stops early shows up as a long MISSING stretch at the end. Tell the user.
"""
import difflib
import json
import multiprocessing
import re
import subprocess
import sys

import numpy as np
from pocketsphinx import Decoder

vo, script, speed = sys.argv[1], sys.argv[2], float(sys.argv[3])
out = sys.argv[sys.argv.index('--words') + 1] if '--words' in sys.argv else None
SR = 16000
pcm = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', vo, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'],
                                   capture_output=True, check=True).stdout, dtype=np.int16)

# ---- transcribe in chunks cut at pauses (>= 0.15 s), up to ~6 s each
fr = pcm[:len(pcm) // 160 * 160].reshape(-1, 160).astype(np.float32)
rms = np.sqrt((fr ** 2).mean(1))
quiet = rms < np.percentile(rms, 95) * 0.04
cuts, k = [0], 0
while k < len(quiet):
    if quiet[k]:
        j = k
        while j < len(quiet) and quiet[j]:
            j += 1
        if j - k >= 15:
            cuts.append((k + j) // 2)
        k = j
    else:
        k += 1
cuts.append(len(quiet))
chunks, a = [], 0
for c in cuts[1:]:
    if c - a > 600 or c == cuts[-1]:
        chunks.append((a, c))
        a = c


def recognise(c, text=None):
    """one stretch of the voice -> [(word, start, end)]; with text: only WHERE those words are (forced alignment)"""
    global _dec
    if '_dec' not in globals():
        _dec = Decoder(samprate=SR, logfn='/dev/null')
    a, b = c
    if text:
        _dec.set_align_text(text)
    else:
        _dec.activate_search()
    _dec.start_utt(); _dec.process_raw(pcm[a * 160:b * 160].tobytes(), full_utt=True); _dec.end_utt()
    return [(s.word.split('(')[0], (a + s.start_frame) / 100, (a + s.end_frame + 1) / 100) for s in _dec.seg() or []
            if not (s.word.startswith(('<', '[')) or s.word == '(NULL)')]


pool = multiprocessing.get_context('fork').Pool(4)          # one recogniser per core: 85 s -> ~25 s, same words
rec = [w for part in pool.map(recognise, chunks, chunksize=1) for w in part]
speech_end = rec[-1][2] if rec else 0

# ---- match to the script
nar = open(script).read().replace('’', "'")
words = re.findall(r'\S+', nar)
toks = [re.sub(r"[^A-Za-z0-9']", '', w) for w in words]
NUM = {'1985': 'nineteen'}
norm = lambda w: NUM.get(w, {'mrs': 'missus', 'mr': 'mister', 'handprint': 'hand'}.get(w.lower(), w.lower()))
A, B = [norm(t) for t in toks], [w for w, _, _ in rec]
sm = difflib.SequenceMatcher(None, A, B, autojunk=False)
st, en = [None] * len(A), [None] * len(A)
for a, b, n in sm.get_matching_blocks():
    for k in range(n):
        st[a + k], en[a + k] = rec[b + k][1], rec[b + k][2]
print(f'voice: {len(pcm) / SR:.1f} s raw ({len(pcm) / SR / speed:.1f} s at {speed}x), speech ends at {speech_end:.1f} s')
print(f'matched {sum(s is not None for s in st)} of {len(A)} script words')
problems = 0
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'equal' or max(i2 - i1, j2 - j1) < 3:
        continue
    kind = {'delete': 'MISSING', 'insert': 'ADDED', 'replace': 'DIFFERENT'}[tag]
    print(f'  {kind:9s} script: "{" ".join(words[i1:i2])}"  | heard: "{" ".join(B[j1:j2])}"')
    problems += 1
print('check each DIFFERENT line by ear-shape: a mishearing sounds alike; anything else is a real difference.' if problems else 'no differences.')

# ---- the words it misheard: look for the SCRIPT's words in that gap. A good fit = they are spoken there, just misheard.
SAY = {'1985': 'nineteen eighty five', 'mrs': 'missus', 'twentynine': 'twenty nine', 'eightytwo': 'eighty two', 'birth': 'birth'}
i = 0
while i < len(A):
    if st[i] is not None:
        i += 1
        continue
    j = i
    while j < len(A) and st[j] is None:
        j += 1
    t0, t1 = (en[i - 1] if i else 0.0), (st[j] if j < len(A) else len(pcm) / SR)
    say = [SAY.get(t.lower().replace("'", ''), t.lower()).split() for t in toks[i:j]]
    got = []
    for pad in (0, 0.12, 0.25):                               # a tight gap: give it a little more room
        try:
            got = recognise((max(0, int((t0 - pad) * 100)), min(len(pcm) // 160, int((t1 + pad) * 100))), ' '.join(w for g in say for w in g)) if t1 + 2 * pad - t0 > 0.08 * (j - i) else []
        except Exception:                                     # a word the dictionary does not know
            got = []
        if len(got) == sum(map(len, say)):
            break
    if len(got) == sum(map(len, say)):
        k = 0
        for q, g in enumerate(say):
            st[i + q], en[i + q] = min(max(got[k][1], t0), t1), max(t0, min(got[k + len(g) - 1][2], t1))
            k += len(g)
        print(f'  misheard, found by alignment: "{" ".join(words[i:j])}" {t0:.2f}-{t1:.2f} s')
    else:
        print(f'  not aligned: "{" ".join(words[i:j])}" {t0:.2f}-{t1:.2f} s')
    i = j

last = max((i for i, s in enumerate(st) if s is not None), default=-1)
if last < len(A) - 3:
    print(f'!! THE RECORDING STOPS EARLY: nothing after "{" ".join(words[max(0, last - 4):last + 1])}" '
          f'({len(A) - 1 - last} script words never spoken). Ask the user for the rest.')
if out:
    i = 0
    while i < len(A):
        if st[i] is None:
            j = i
            while j < len(A) and st[j] is None:
                j += 1
            t0 = en[i - 1] if i else 0.0
            t1 = st[j] if j < len(A) else t0 + 0.3 * (j - i)
            L = [len(A[k]) + 2 for k in range(i, j)]
            c = t0
            for k in range(i, j):
                d = (t1 - t0) * L[k - i] / sum(L)
                st[k], en[k] = c, c + d
                c += d
            i = j
        else:
            i += 1
    for k in range(len(A)):               # no pause inside a word: trim the silence at its edges (captions and mouths follow this)
        f0, f1 = int(st[k] * 100), min(int(en[k] * 100), len(quiet))
        loud = [f for f in range(f0, f1) if not quiet[f]]
        if loud and (f1 - f0) > 12:
            st[k], en[k] = max(st[k], loud[0] / 100 - 0.03), min(en[k], loud[-1] / 100 + 0.08)
    res = [{'text': w, 'start': round(s / speed, 3), 'end': round(e / speed, 3)} for w, s, e in zip(words, st, en)]
    for i in range(1, len(res)):          # no zero-length words (they would flash): borrow from the word before
        if res[i]['end'] - res[i]['start'] < 0.06:
            ns = max(res[i - 1]['start'] + 0.06, res[i]['end'] - 0.06)
            if ns < res[i]['start']:
                res[i]['start'] = round(ns, 3)
                res[i - 1]['end'] = res[i]['start']
    json.dump(res, open(out, 'w'), indent=0)
    print('wrote', out)
