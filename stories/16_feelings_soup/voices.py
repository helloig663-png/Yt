"""Own voices for the people who speak: Miss Rosa (ElevenLabs Sarah), Mr Cobb (Bill), Principal Stone (Brian); Adam stays the narrator and Ren.
vo/vo_fast_adam.mp3 (1.32x) + vo_words_adam.json -> vo/vo_cast.wav + vo_words.json (the words of the new voices aligned by sound).
A quote keeps its place in the time line; only Mr Cobb's line gets HOLD more seconds (a whole number of frames).   usage: python3 stories/16_feelings_soup/voices.py"""
import json, os, shutil, subprocess
import numpy as np
from pocketsphinx import Decoder
from scipy.io import wavfile
D = 'stories/16_feelings_soup/'; SR = 44100; HOLD = 0.8; A0, W0 = D + 'vo/vo_fast_adam.mp3', D + 'vo_words_adam.json'
if not os.path.exists(A0): shutil.copy(D + 'vo/vo_fast.mp3', A0); shutil.copy(D + 'vo_words.json', W0)


def rd(p, af='anull', a=None, b=None):
    c = ['ffmpeg', '-v', 'error'] + (['-ss', str(a), '-to', str(b)] if b else []) + ['-i', p, '-af', af, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).copy()


def fade(x, i=0.006, o=0.02):
    n, m = int(i * SR), int(o * SR); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); return x


def align(x, words):
    """start / end of every word in the clip"""
    pcm = (np.interp(np.arange(0, len(x) / SR, 1 / 16000), np.arange(len(x)) / SR, x) / max(1e-6, np.abs(x).max()) * 26000).astype(np.int16).tobytes()
    d = Decoder(samprate=16000, loglevel='FATAL'); t = [w.lower().strip('.,?!"') for w in words]; d.set_align_text(' '.join(t)); d.start_utt(); d.process_raw(pcm, full_utt=True); d.end_utt()
    s = [(q.start_frame / 100, q.end_frame / 100 + 0.01) for q in (d.seg() or []) if not q.word.startswith(('<', '['))]
    if len(s) != len(words):                                                    # too soft for the aligner: share the clip by the length of the words
        print('   by length:', words); L = np.cumsum([0] + [len(w) + 1 for w in words]) / sum(len(w) + 1 for w in words) * len(x) / SR; s = list(zip(L[:-1], L[1:]))
    return s


N = open(D + 'narration.txt').read().split(); W = json.load(open(W0)); X = rd(A0); C = D + 'vo/cast/'
# first word, number of words, who, [(from, to) in the recording], pitch, tempo, pause between the parts, earliest start (s before / after the narrator's), level dB against the narrator
STONE = os.path.exists(C + 'stone.mp3')
Q = [('Still', 2, 'rosa', [(2.12, 3.5)], 1.05, 1.18, 0, -0.04, -2.5),
     ("I can't cook, sweetheart,", 4, 'rosa', [(4.28, 6.55)], 1.07, 1.3, 0, -0.29, 0),
     ('I never could.', 29, 'rosa', [(6.88, 7.98, 3), (8.44, 9.78, 3), (10.16, 11.44, 4), (11.62, 13.24, 6), (13.86, 15.42, 7), (16.34, 17.5, 4), (17.66, 18.4, 2)], 1.07, 1.22, 0.13, -0.03, 0),
     ('Who are you', 5, 'rosa', [(21.84, 23.12)], 1.07, 1.17, 0, -0.02, 0),
     ('It tastes like somebody', 5, 'cobb', [(0.12, 1.36, 3), (1.86, 3.42, 2)], 1.0, 1.14, 0.2, 0.0, 0)]
if STONE: Q = json.load(open(C + 'stone_cuts.json')) + Q
clean = lambda s: s.replace('"', '')


def find(first, n):
    f = first.split()
    for k in range(len(N)):
        if [clean(w) for w in N[k:k + len(f)]] == f and (N[k].startswith('"') or len(f) > 2): return k
    raise KeyError(first)


db = lambda x: 20 * np.log10(np.sqrt(np.mean(x[np.abs(x) > 0.01] ** 2)) + 1e-9); REF = db(X); out = X.copy(); shift_at = None; peak = np.abs(X).max()
quiet = lambda a, b: a if b <= a + 0.02 else min(np.arange(a, b, 0.005), key=lambda t: np.sum(X[int(t * SR):int((t + 0.02) * SR)] ** 2)) + 0.01
rows = []
for first, n, who, parts, pit, tem, gap, off, lev in Q:
    k = find(first, n); a, b = W[k]['start'], W[k + n - 1]['end']
    c0 = quiet(W[k - 1]['end'] - 0.03, a + 0.02); c1 = quiet(b - 0.04, W[k + n]['start'] - 0.02 if k + n < len(W) else b)
    clips = [fade(rd(C + who + '.mp3', f'aresample={SR},asetrate={SR}*{pit},aresample={SR},atempo={tem}', *p[:2])) for p in parts]; z = np.zeros(int(gap * SR), np.float32)
    x = np.concatenate([v for i, cl in enumerate(clips) for v in ((z, cl) if i else (cl,))]); x *= 10 ** ((REF + lev - db(x)) / 20); x = np.tanh(x / 0.85) * 0.85
    words = [clean(w) for w in N[k:k + n]]; s, q0, tt = [], 0, 0.0
    for p, cl in zip(parts, clips):
        m = p[2] if len(p) > 2 else n; s += [(u + tt, v + tt) for u, v in align(cl, words[q0:q0 + m])]; q0 += m; tt += len(cl) / SR + gap
    t0 = a + off; room = W[k + n]['start'] - t0 if k + n < len(W) else 9
    rows.append((k, n, c0, c1, t0, x, s, who)); print(f'{who:6s} {" ".join(words)[:44]:46s} narrator {a:.2f}-{b:.2f}  new {t0 + s[0][0]:.2f}-{t0 + s[-1][1]:.2f}  room until {t0 + room:.2f}')
for k, n, c0, c1, t0, x, s, who in rows:                                     # the narrator's words out, the new voice in
    i, j = int(c0 * SR), int(c1 * SR); m = int(0.01 * SR); out[i:j] = 0; out[i - m:i] *= np.linspace(1, 0, m); out[j:j + m] *= np.linspace(0, 1, m)
if not STONE:                                                                # no recording of his own yet: Adam's two pieces, deeper and darker, same timing (made here, costs nothing)
    for first, n in (('One more sad', 4), ('and this cooks', 5)):
        k = find(first, n); c0 = quiet(W[k - 1]['end'] - 0.03, W[k]['start'] + 0.02); c1 = quiet(W[k + n - 1]['end'] - 0.04, W[k + n]['start'] - 0.02)
        y = rd(A0, f'aresample={SR},asetrate={SR}*0.76,aresample={SR},atempo={1 / 0.76:.4f},bass=g=4:f=160,treble=g=-3:f=4000', c0, c1); i, m = int(c0 * SR), int((c1 - c0) * SR); y = np.pad(y, (0, max(0, m - len(y))))[:m]; y *= 10 ** ((db(X[i:i + m]) + 0.5 - db(y)) / 20); out[i:i + m] = fade(y)
        print('stone  (deeper Adam)', ' '.join(N[k:k + n]), round(c0, 2), round(c1, 2))
cob = [r for r in rows if r[7] == 'cobb'][0]; cut = int((cob[3]) * SR); out = np.concatenate([out[:cut], np.zeros(round(HOLD * SR), np.float32), out[cut:]])
W = [dict(w) for w in W]
for q in range(cob[0] + cob[1], len(W)): W[q]['start'] = round(W[q]['start'] + HOLD, 3); W[q]['end'] = round(W[q]['end'] + HOLD, 3)
for k, n, c0, c1, t0, x, s, who in rows:
    i = int(t0 * SR); out[i:i + len(x)] += x[:len(out) - i]
    for q in range(n): W[k + q]['start'], W[k + q]['end'] = round(t0 + s[q][0], 3), round(t0 + s[q][1], 3)
for q in range(1, len(W)):
    if W[q]['start'] < W[q - 1]['start']: print('ORDER', q, N[q])
    W[q - 1]['end'] = min(W[q - 1]['end'], W[q]['start'])
wavfile.write(D + 'vo/vo_cast.wav', SR, (np.clip(out, -1, 1) * 32700).astype(np.int16)); json.dump(W, open(D + 'vo_words.json', 'w'))
json.dump({'hold': HOLD, 'at': round(cob[3], 3)}, open(D + 'vo/hold.json', 'w')); print('narrator', round(REF, 1), 'dB; length', round(len(out) / SR, 2))
