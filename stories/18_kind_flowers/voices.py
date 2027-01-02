"""Mr Moss speaks with his own voice (ElevenLabs Grampa Werthers, vo/cast/moss.mp3); Adam stays the narrator and Ren.
vo/vo_fast_adam.mp3 (1.3x) + vo_words_adam.json -> vo/vo_cast.wav + vo_words.json. Every quote may make the track longer (hold, whole frames): an old man does not hurry.
usage (repo root): python3 stories/18_kind_flowers/voices.py"""
import json, subprocess
import numpy as np
from scipy.io import wavfile
D = 'stories/18_kind_flowers/'; SR = 44100
def rd(p, af='anull', a=None, b=None):
    c = ['ffmpeg', '-v', 'error'] + (['-ss', str(a), '-to', str(b)] if b else []) + ['-i', p, '-af', af, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']; return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).copy()
N = open(D + 'narration.txt').read().split(); W = json.load(open(D + 'vo_words_adam.json')); X = rd(D + 'vo/vo_fast_adam.mp3'); F = json.load(open(D + 'vo/cast/moss_words.json'))
Q = [('"Get', 'grass!"', 4, 0, (0.50, 2.34)), ('"Because', 'one,"', 7, 4, (2.66, 5.28)), ('"And', 'bad."', 9, 11, (5.38, 8.46)), ('"Get', 'grass,"', 4, 20, (8.60, 10.17))]; PITCH, TEMPO = 1.0, 1.12       # first and last word, count, first word in the recording, cut
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x[np.abs(x) > 0.01] ** 2)) + 1e-9); REF = db(X)
quiet = lambda a, b: a if b <= a + 0.02 else min(np.arange(a, b, 0.005), key=lambda t: np.sum(X[int(t * SR):int((t + 0.02) * SR)] ** 2)) + 0.01
out, words, last, add = [], [], 0.0, 0.0; used = 0
for f1, f2, n, q0, (c, d) in Q:
    k = next(i for i in range(len(N)) if N[i] == f1 and N[min(len(N) - 1, i + n - 1)] == f2); a, b = W[k]['start'], W[k + n - 1]['end']; c0, c1 = quiet(W[k - 1]['end'] - 0.03, a + 0.02), quiet(b - 0.04, W[k + n]['start'] + 0.01)
    x = rd(D + 'vo/cast/moss.mp3', f'aresample={SR},asetrate={SR}*{PITCH},aresample={SR},atempo={TEMPO}', c, d); r = PITCH * TEMPO; x[:200] *= np.linspace(0, 1, 200); x[-900:] *= np.linspace(1, 0, 900); x *= 10 ** ((REF + 0.5 - db(x)) / 20); x = np.tanh(x / 0.85) * 0.85
    words += [dict(w, start=w['start'] + add, end=w['end'] + add) for w in W[used:k]]; seg = X[int(last * SR):int(c0 * SR)].copy(); seg[-400:] *= np.linspace(1, 0, 400); out.append(seg)
    gap = 0.07; room = c1 - c0; need = gap + len(x) / SR + 0.05; hold = max(0, np.ceil((need - room) * 30) / 30); slot = np.zeros(int((room + hold) * SR), np.float32); i = int(gap * SR); slot[i:i + len(x)] += x[:len(slot) - i]; out.append(slot)
    for j in range(n): _, s, e = F[q0 + j]; words.append({'text': N[k + j], 'start': c0 + add + gap + max(0, s - c) / r, 'end': c0 + add + gap + (min(e, d) - c) / r})
    print(f"{' '.join(N[k:k + n]):28s} narrator {a:.2f}-{b:.2f}  now {words[-n]['start']:.2f}-{words[-1]['end']:.2f}  hold {hold:.2f}"); add += hold; last, used = c1, k + n
words += [dict(w, start=w['start'] + add, end=w['end'] + add) for w in W[used:]]; seg = X[int(last * SR):].copy(); seg[:300] *= np.linspace(0, 1, 300); out.append(seg); y = np.concatenate(out)
for i, w in enumerate(words):
    w['start'], w['end'] = round(float(w['start']), 3), round(float(w['end']), 3)
    if i: words[i - 1]['end'] = min(words[i - 1]['end'], w['start'])
    if i and w['start'] < words[i - 1]['start']: print('ORDER', i, w)
assert len(words) == len(N); [w.update(text=N[i]) for i, w in enumerate(words)]
wavfile.write(D + 'vo/vo_cast.wav', SR, (np.clip(y, -1, 1) * 32700).astype(np.int16)); json.dump(words, open(D + 'vo_words.json', 'w')); print('length', round(len(y) / SR, 2), 'held', round(add, 2))
