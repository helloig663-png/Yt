"""Synthesise a temporary music bed + SFX for a story preview (no samples, no network).

usage: python3 tools/synth_audio.py stories/01_friend_counter/story.json [--no-music]
(no music also when story.json has "bgm": "youtube": the user adds BGM in the YouTube app)
writes renders/<id>_audio.wav

This is placeholder sound design so the preview isn't silent. For the real upload, swap in a
voiceover plus real SFX/music (see stories/<id>/SCRIPT.md for the cue list).
"""
import json
import math
import os
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 44100
rng = np.random.default_rng(3)


def env_adsr(n, a=0.005, d=0.1, s=0.6, r=0.2):
    t = np.arange(n) / SR
    dur = n / SR
    e = np.where(t < a, t / max(a, 1e-6), 1.0)
    e = np.where((t >= a) & (t < a + d), 1 - (1 - s) * (t - a) / d, e)
    e = np.where(t >= a + d, s, e)
    e = np.where(t > dur - r, e * np.clip((dur - t) / r, 0, 1), e)
    return e


def piano(freq, dur, vel=0.5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for h, amp in ((1, 1.0), (2, 0.45), (3, 0.18), (4, 0.1), (5, 0.05)):
        f = freq * h * (1 + 0.0004 * h * h)
        out += amp * np.sin(2 * np.pi * f * t) * np.exp(-t * (2.2 + h * 0.9))
    out *= np.minimum(1, t / 0.004)
    out *= np.clip((dur - t) / 0.08, 0, 1)
    return out * vel


def note(name):
    names = {'C': -9, 'C#': -8, 'D': -7, 'Eb': -6, 'E': -5, 'F': -4, 'F#': -3, 'G': -2, 'Ab': -1, 'A': 0, 'Bb': 1, 'B': 2}
    n, o = name[:-1], int(name[-1])
    return 440 * 2 ** ((names[n] + (o - 4) * 12) / 12)


def bandnoise(n, lo, hi):
    sos = butter(2, [lo, hi], btype='band', fs=SR, output='sos')
    return sosfilt(sos, rng.standard_normal(n))


def sweep_noise(dur, f0, f1, q=0.6):
    """noise through a moving band-pass (block-wise)."""
    n = int(dur * SR)
    out = np.zeros(n)
    block = 512
    src = rng.standard_normal(n + block)
    for i in range(0, n, block):
        u = i / n
        fc = f0 * (f1 / f0) ** u
        sos = butter(2, [max(30, fc * (1 - q / 2)), min(SR / 2 - 100, fc * (1 + q / 2))], btype='band', fs=SR, output='sos')
        seg = sosfilt(sos, src[i:i + block * 2])[block // 2: block // 2 + block]
        out[i:i + block] = seg[: len(out[i:i + block])]
    return out


def sfx(name):
    if name == 'whoosh':
        d = 0.42; n = int(d * SR); t = np.arange(n) / SR
        s = sweep_noise(d, 300, 2600) * np.sin(np.pi * t / d) ** 2
        return s / np.abs(s).max() * 0.5
    if name == 'riser':
        d = 1.0; n = int(d * SR); t = np.arange(n) / SR
        s = sweep_noise(d, 200, 4000, 0.4) * (t / d) ** 2 * np.clip((d - t) / 0.05, 0, 1)
        return s / np.abs(s).max() * 0.28
    if name == 'pop':
        d = 0.12; n = int(d * SR); t = np.arange(n) / SR
        f = 900 * np.exp(-t * 28) + 220
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30)
        return s * 0.55
    if name == 'sparkle':
        d = 0.9; n = int(d * SR); out = np.zeros(n)
        for k in range(9):
            st = int(rng.uniform(0, 0.45) * SR); f = rng.uniform(2200, 5200)
            m = n - st; t = np.arange(m) / SR
            out[st:] += np.sin(2 * np.pi * f * t) * np.exp(-t * 9) * 0.12
        return out
    if name == 'shopbell':  # the little brass bell over a shop door, knocked by the door: a quick jingle of 4 strikes
        d = 1.5; n = int(d * SR); out = np.zeros(n)
        for k, (st, v) in enumerate(((0.0, 1.0), (0.09, 0.7), (0.2, 0.5), (0.34, 0.3))):
            i0 = int(st * SR); m = n - i0; t = np.arange(m) / SR
            out[i0:] += v * sum(a * np.sin(2 * np.pi * f * (1 + 0.004 * k) * t) * np.exp(-t * kk) for f, a, kk in
                                ((2093, 1, 5), (2960, 0.55, 7), (4186, 0.35, 9), (5274, 0.2, 12)))
        return out / np.abs(out).max() * 0.75
    if name == 'ding':
        d = 1.6; n = int(d * SR); t = np.arange(n) / SR
        s = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, a, k in
                ((1318.5, 1, 2.5), (2637, 0.4, 4), (3950, 0.2, 6), (1976, 0.3, 3)))
        return s * 0.28 * np.minimum(1, t / 0.002)
    if name == 'womp':  # sad trombone-ish
        out = []
        for nm, d in (('Bb3', 0.28), ('A3', 0.28), ('Ab3', 0.28), ('G3', 0.75)):
            n = int(d * SR); t = np.arange(n) / SR
            f = note(nm) * (1 + (0.012 * np.sin(2 * np.pi * 6 * t) if nm == 'G3' else 0))
            ph = 2 * np.pi * np.cumsum(np.full(n, 1.0) * f) / SR
            saw = sum(np.sin(h * ph) / h for h in range(1, 9))
            sos = butter(2, 1400, fs=SR, output='sos')
            out.append(sosfilt(sos, saw) * env_adsr(n, 0.02, 0.05, 0.8, 0.06))
        return np.concatenate(out) * 0.3
    if name == 'crash':  # number crashing: falling glitch + thud
        d = 0.75; n = int(d * SR); t = np.arange(n) / SR
        f = 900 * np.exp(-t * 4) + 60
        sq = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR))
        sq = np.round(sq * 4) / 4
        gate = (np.floor(t * 28) % 2 == 0) * 0.7 + 0.3
        thud = np.sin(2 * np.pi * 55 * t) * np.exp(-t * 8) * (t > 0.5)
        return (sq * gate * np.exp(-t * 2.5) * 0.18 + thud * 0.6)
    if name == 'step':
        d = 0.06; n = int(d * SR); t = np.arange(n) / SR
        return bandnoise(n, 150, 1800) * np.exp(-t * 70) * 0.10
    T = lambda d: (int(d * SR), np.arange(int(d * SR)) / SR)
    if name == 'crack':  # egg shell crack: two sharp clicks + crunchy noise
        n, t = T(0.35)
        s = bandnoise(n, 1500, 7000) * np.exp(-t * 40) * 0.6
        s[int(0.06 * SR):] += bandnoise(n - int(0.06 * SR), 900, 5000) * np.exp(-t[: n - int(0.06 * SR)] * 30) * 0.5
        return s
    if name == 'stone':  # grinding into stone
        n, t = T(0.7)
        return bandnoise(n, 80, 900) * np.minimum(1, t / 0.05) * np.exp(-t * 3) * 0.7
    if name == 'splash':
        n, t = T(0.9)
        return (bandnoise(n, 400, 6000) * np.exp(-t * 4.5) + bandnoise(n, 80, 400) * np.exp(-t * 9)) * 0.55
    if name in ('roar', 'fire'):  # rumbly breath / fire whoosh
        d = 1.1 if name == 'roar' else 0.9
        n, t = T(d)
        env = np.minimum(1, t / 0.08) * np.exp(-t * 2.2)
        rumble = np.sin(2 * np.pi * (70 + 30 * np.sin(2 * np.pi * 7 * t)) * t) * 0.5 if name == 'roar' else 0
        return (sweep_noise(d, 300 if name == 'roar' else 700, 1200 if name == 'roar' else 3000, 0.8) + rumble) * env * 0.6
    if name == 'bark':
        out = np.zeros(int(0.7 * SR))
        for st in (0.0, 0.3):
            n, t = T(0.16)
            f = 420 * np.exp(-t * 6) + 180
            b = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.25 + bandnoise(n, 300, 2500) * 0.4
            out[int(st * SR): int(st * SR) + n] += b * np.exp(-t * 14)
        return out * 0.7
    if name == 'snore':
        n, t = T(1.4)
        return bandnoise(n, 90, 500) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.8 * t - 1.5)) * 0.35
    if name == 'tick':
        out = np.zeros(int(1.6 * SR))
        for k in range(4):
            n, t = T(0.04)
            out[int(k * 0.4 * SR): int(k * 0.4 * SR) + n] += bandnoise(n, 2000, 8000) * np.exp(-t * 120) * 0.6
        return out
    if name == 'door':
        n, t = T(0.5)
        return (np.sin(2 * np.pi * 90 * t) * np.exp(-t * 14) + bandnoise(n, 200, 1600) * np.exp(-t * 20)) * 0.6
    if name == 'wind':
        return sweep_noise(2.0, 250, 700, 0.5) * np.sin(np.pi * np.arange(int(2.0 * SR)) / SR / 2.0) * 0.35
    if name == 'stuck':  # boing + rustle
        n, t = T(0.6)
        f = 260 + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5) * 0.35 + bandnoise(n, 1500, 6000) * np.exp(-t * 6) * 0.2
    if name in ('yell', 'echo'):  # distant calls (a muffled tone with echo)
        d = 1.6; n, t = T(d)
        base = np.zeros(n)
        for k, a in enumerate((1, 0.45, 0.2)):
            st = int(k * 0.35 * SR); m = int(0.35 * SR)
            tt = np.arange(m) / SR
            base[st: st + m] += np.sin(2 * np.pi * (480 if name == 'echo' else 330) * tt) * np.sin(np.pi * tt / 0.35) * a
        sos = butter(2, 900, fs=SR, output='sos')
        return sosfilt(sos, base) * 0.25
    if name == 'heartbeat':
        out = np.zeros(int(0.9 * SR))
        for st, a in ((0.0, 1.0), (0.22, 0.7)):
            n, t = T(0.15)
            out[int(st * SR): int(st * SR) + n] += np.sin(2 * np.pi * 55 * t) * np.exp(-t * 22) * a
        return out * 0.9
    if name == 'rustle':
        n, t = T(0.8)
        return bandnoise(n, 1200, 7000) * (np.abs(np.sin(2 * np.pi * 9 * t)) ** 3) * np.exp(-t * 2) * 0.4
    if name == 'howl':
        d = 2.2; n, t = T(d)
        f = 380 + 260 * np.sin(np.pi * t / d) + 8 * np.sin(2 * np.pi * 5 * t)
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 1.5
        sos = butter(2, 1500, fs=SR, output='sos')
        return sosfilt(sos, s) * 0.32
    if name == 'hoot':
        out = np.zeros(int(0.9 * SR))
        for st in (0.0, 0.32):
            n, t = T(0.22)
            out[int(st * SR): int(st * SR) + n] += np.sin(2 * np.pi * 420 * t) * np.sin(np.pi * t / 0.22) * 0.35
        return out
    if name == 'cheer':  # crowd: many noisy voices
        n, t = T(2.2)
        s = bandnoise(n, 300, 3000) * (0.6 + 0.4 * np.sin(2 * np.pi * 3.3 * t) * np.sin(2 * np.pi * 1.7 * t))
        return s * np.minimum(1, t / 0.2) * np.exp(-t * 0.9) * 0.45
    if name == 'silence':
        return np.zeros(int(0.1 * SR))
    if name == 'flutter':
        n, t = T(0.7)
        return bandnoise(n, 600, 3000) * (np.abs(np.sin(2 * np.pi * 22 * t)) ** 4) * np.exp(-t * 2.5) * 0.35
    # ---- story 16
    if name == 'plop':  # a slice of carrot falls into soup
        n, t = T(0.28); return np.sin(2 * np.pi * np.cumsum(260 + 900 * np.clip(t / 0.09, 0, 1) ** 2) / SR) * np.exp(-t * 26) * 0.5 + bandnoise(n, 800, 3000) * np.exp(-t * 60) * 0.12
    if name == 'clang':  # a steel ladle hitting the tiles
        n, t = T(1.1); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) * g for f, k, g in ((1180, 6, 0.3), (1935, 8, 0.24), (2870, 11, 0.18), (4210, 16, 0.12))) + bandnoise(n, 1500, 7000) * np.exp(-t * 60) * 0.4
    if name == 'bell':  # the school bell, one short ring
        n, t = T(0.9); trem = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 17 * t)); return sum(np.sin(2 * np.pi * f * t) * g for f, g in ((1320, 0.2), (2110, 0.13), (3170, 0.08))) * trem * np.minimum(1, t / 0.01) * np.clip((0.9 - t) / 0.35, 0, 1) * 0.6
    if name == 'sob':  # somebody crying: three wobbling falling 'uh-huh-huu'
        n, t = T(1.3); out = np.zeros(n)
        for st0, f0, d in ((0.0, 430, 0.24), (0.3, 460, 0.24), (0.62, 520, 0.6)):
            st = int(st0 * SR); tt = np.arange(min(n - st, int(d * SR))) / SR; f = f0 * (1 - 0.32 * tt / d) + 16 * np.sin(2 * np.pi * 7 * tt)
            ph = 2 * np.pi * np.cumsum(f) / SR; out[st:st + len(tt)] += (np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)) * np.sin(np.pi * tt / d) ** 0.7
        return out * 0.3
    if name == 'hum':  # a man humming three notes
        n, t = T(1.0); out = np.zeros(n)
        for st0, f0, d in ((0.0, 196, 0.3), (0.3, 247, 0.28), (0.58, 294, 0.42)):
            st = int(st0 * SR); tt = np.arange(min(n - st, int(d * SR))) / SR; ph = 2 * np.pi * np.cumsum(f0 * (1 + 0.012 * np.sin(2 * np.pi * 5.5 * tt))) / SR
            out[st:st + len(tt)] += (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.12 * np.sin(4 * ph)) * np.minimum(1, tt / 0.04) * np.clip((d - tt) / 0.07, 0, 1)
        return out * 0.36
    if name == 'slurp':  # soup off a spoon
        n, t = T(0.42); return bandnoise(n, 700, 4200) * (0.6 + 0.4 * np.sin(2 * np.pi * 34 * t)) * (t / 0.42) ** 0.6 * np.clip((0.42 - t) / 0.03, 0, 1) * 0.34 + np.sin(2 * np.pi * np.cumsum(500 + 1300 * t / 0.42) / SR) * np.sin(np.pi * t / 0.42) * 0.07
    if name == 'simmer':  # a pot bubbling softly
        n, t = T(2.4); out = bandnoise(n, 200, 1200) * 0.05
        for k in range(26):
            st = int(rng.uniform(0, 2.2) * SR); tt = np.arange(min(n - st, int(0.09 * SR))) / SR; f = rng.uniform(260, 620); out[st:st + len(tt)] += np.sin(2 * np.pi * (f * tt + f * 3.2 * tt ** 2)) * np.exp(-tt * 34) * 0.3
        return out * np.sin(np.pi * t / 2.4) ** 0.4
    if name == 'laugh':
        out = np.zeros(int(1.0 * SR))
        for k in range(5):
            n, t = T(0.12)
            out[int(k * 0.17 * SR): int(k * 0.17 * SR) + n] += np.sin(2 * np.pi * (520 - k * 25) * t) * np.sin(np.pi * t / 0.12) * 0.3
        return out
    # ---- story 05
    if name == 'knock':  # one heavy knock on a wooden front door: a low thump + a woody crack
        n, t = T(0.45)
        thump = np.sin(2 * np.pi * 95 * t) * np.exp(-t * 22) + 0.6 * np.sin(2 * np.pi * 170 * t) * np.exp(-t * 30)
        wood = bandnoise(n, 400, 2600) * np.exp(-t * 60)
        crack = bandnoise(n, 1800, 5200) * np.exp(-t * 140)          # a sharper knuckle crack so it cuts through the voice
        return (thump * 1.15 + 1.0 * wood + 0.55 * crack) * np.clip(t / 0.002, 0, 1) * 0.85
    if name == 'knock_soft':  # a tiny, polite knock (Harold)
        n, t = T(0.3)
        return (np.sin(2 * np.pi * 240 * t) * np.exp(-t * 40) + 0.5 * bandnoise(n, 1200, 4000) * np.exp(-t * 90)) * 0.75
    if name == 'creak':  # a slow door creak: a scratchy, wobbling squeal
        n, t = T(1.6)
        f = 380 + 120 * np.sin(2 * np.pi * 0.7 * t) + 60 * np.sin(2 * np.pi * 5.3 * t)
        saw = 2 * ((np.cumsum(f) / SR) % 1.0) - 1
        grit = (np.random.default_rng(7).random(n) < 0.08) * 1.0
        return (saw * 0.35 + grit * 0.2) * np.sin(np.pi * t / 1.6) ** 0.7 * 0.5
    if name == 'drip':  # a water drop
        n, t = T(0.22)
        f = 1400 * np.exp(-t * 18) + 500
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 26) * 0.45
    if name == 'drag':  # something heavy dragged across a wooden floor
        n, t = T(2.4)
        return bandnoise(n, 120, 900) * (0.55 + 0.45 * np.abs(np.sin(2 * np.pi * 1.6 * t))) * np.sin(np.pi * t / 2.4) * 0.5
    if name == 'sand':  # hourglass sand pouring: a soft hiss
        n, t = T(1.8)
        return bandnoise(n, 3000, 9000) * np.sin(np.pi * t / 1.8) * 0.18
    if name == 'chime':  # clock strikes twelve: a deep bell with a long tail
        n, t = T(2.2)
        f = 196.0
        out = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * dcy) for (m, a, dcy) in ((1, 0.5, 1.6), (2.0, 0.25, 2.4), (2.76, 0.18, 3.2), (5.4, 0.08, 5)))
        return out * np.clip(t / 0.004, 0, 1) * 0.6
    if name == 'scratch':  # pencil scratching on paper
        n, t = T(1.4)
        return bandnoise(n, 2500, 7000) * (0.35 + 0.65 * np.abs(np.sin(2 * np.pi * 3.2 * t)) ** 3) * np.sin(np.pi * t / 1.4) * 0.3
    if name == 'rip':  # paper ripping open
        n, t = T(0.6)
        crackle = (np.random.rand(n) < 0.08) * np.random.randn(n)
        return (bandnoise(n, 900, 6000) * 0.6 + crackle * 0.5) * np.exp(-t * 3) * np.clip(t / 0.01, 0, 1) * 0.5
    if name == 'rattle':  # a big old window shaking in its frame: loose panes buzzing, the wooden casements knocking, a latch jingling
        n, t = T(1.6)
        env = np.clip(t / 0.05, 0, 1) * np.clip((1.6 - t) / 0.5, 0, 1)
        panes = sum(np.sin(2 * np.pi * f * t + 3 * np.sin(2 * np.pi * 21 * t)) * a for f, a in ((1870, 0.3), (2710, 0.22), (3940, 0.14), (5320, 0.08))) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 19 * t))) * 0.35
        knock = np.zeros(n)
        for k in range(28):
            i = int((0.02 + k * 0.055 + np.random.rand() * 0.02) * SR); m = min(n - i, int(0.05 * SR))
            if m > 0:
                q = np.arange(m) / SR; knock[i:i + m] += (np.sin(2 * np.pi * (210 + 60 * (k % 3)) * q) + 0.5 * np.random.randn(m)) * np.exp(-q * 90) * (0.6 + 0.4 * np.random.rand())
        return (panes + knock * 0.6 + bandnoise(n, 2500, 8000) * 0.1 * np.abs(np.sin(2 * np.pi * 19 * t))) * env * 0.6
    if name == 'rumble':  # a deep thud behind a wall + gravelly rattle
        n, t = T(1.1)
        boom = np.sin(2 * np.pi * (42 - 12 * t) * t) * np.exp(-t * 4.5)
        rattle = bandnoise(n, 120, 1600) * np.exp(-t * 6) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * t))
        return (boom * 0.9 + rattle * 0.35) * 0.8
    if name == 'wallbreak':  # a stone wall blowing in: sharp crack, a huge low boom, then rubble crashing and trickling down
        n, t = T(3.2)
        crack = bandnoise(n, 1500, 9000) * np.exp(-t * 40) * 0.9
        boom = (np.sin(2 * np.pi * (48 - 16 * t) * t) * np.exp(-t * 2.6) + bandnoise(n, 30, 220) * np.exp(-t * 3.2) * 0.8)
        crumble = np.zeros(n)
        for k in range(70):                                       # chunks landing: short gritty knocks, thinning out
            st = int((0.08 + rng.exponential(0.55)) * SR)
            if st >= n - 2000: continue
            m = int(rng.uniform(0.04, 0.16) * SR); tt = np.arange(m) / SR
            lo = rng.uniform(80, 400); hi = lo * rng.uniform(4, 12)
            crumble[st:st + m] += bandnoise(m, lo, hi) * np.exp(-tt * rng.uniform(25, 60)) * rng.uniform(0.15, 0.5) * np.exp(-st / SR * 0.9)
        dust = bandnoise(n, 400, 5000) * np.exp(-t * 1.2) * 0.12 * np.clip(t * 4, 0, 1)
        out = crack + boom * 1.0 + crumble + dust
        return out / np.abs(out).max() * 0.95
    if name == 'explode':  # Series 117 Part 3: a door blown in by fire: a crack, a chest-deep boom that sinks, a roar of flame, splinters raining down
        n, t = T(3.0)
        crack = bandnoise(n, 900, 11000) * np.exp(-t * 34)
        boom = np.sin(2 * np.pi * (62 * t - 11 * t ** 2 + 1.6 * t ** 3)) * np.exp(-t * 2.2) * 1.2 + bandnoise(n, 28, 160) * np.exp(-t * 2.6)
        roar = bandnoise(n, 160, 2600) * np.exp(-t * 2.3) * np.clip(t * 9, 0, 1) * (0.75 + 0.25 * np.sin(2 * np.pi * 11 * t)) * 0.55
        wood = np.zeros(n)
        for k in range(46):
            st = int((0.12 + rng.exponential(0.45)) * SR); m = int(rng.uniform(0.02, 0.07) * SR); tt = np.arange(m) / SR
            if st + m < n: wood[st:st + m] += bandnoise(m, rng.uniform(300, 900), rng.uniform(2500, 6000)) * np.exp(-tt * 70) * rng.uniform(0.2, 0.6)
        out = crack + boom + roar + wood * 0.6
        return out / np.abs(out).max() * 0.98
    if name == 'bowdraw':  # a bowstring pulled tight: dry little creaks that climb, the wood groaning under them
        n, t = T(1.5); out = np.zeros(n); st = 0.03
        while st < 1.32:                                         # creak after creak, closer together and higher
            u = st / 1.4; m = int(0.05 * SR); tt = np.arange(m) / SR; f = 210 + 330 * u + rng.uniform(-12, 12); i = int(st * SR)
            out[i:i + m] += (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 2.76 * tt) + 0.35 * bandnoise(m, 900, 4200)) * np.exp(-tt * 75) * (0.35 + 0.5 * u); st += 0.085 - 0.05 * u + rng.uniform(-0.006, 0.006)
        groan = np.sin(2 * np.pi * (88 * t + 16 * t ** 2)) * (0.5 + 0.5 * np.sin(2 * np.pi * 19 * t)) * np.clip(t * 2, 0, 1) * np.clip((1.45 - t) * 6, 0, 1) * 0.28
        out = out + groan; return out / np.abs(out).max() * 0.8
    if name == 'meteor':  # something burning falls across the sky, far away: a long sinking hiss
        n, t = T(2.2); e = np.clip(t * 2.2, 0, 1) * np.clip((2.15 - t) * 1.2, 0, 1)
        out = sweep_noise(2.2, 2600, 260, 0.7)[:n] * e; out = out / np.abs(out).max() + 0.35 * np.sin(2 * np.pi * (330 * t - 58 * t ** 2)) * e; return out / np.abs(out).max() * 0.4
    if name == 'firewind':  # a storm of light and fire pouring through a doorway
        n, t = T(4.2); e = np.clip(t * 4, 0, 1) * np.clip((4.1 - t) * 1.2, 0, 1)
        out = bandnoise(n, 90, 900) * (0.7 + 0.3 * np.sin(2 * np.pi * 3.1 * t + 2 * np.sin(2 * np.pi * 0.7 * t))) * e + bandnoise(n, 1200, 6500) * (0.5 + 0.5 * np.sin(2 * np.pi * 7.3 * t)) * 0.22 * e
        return out / np.abs(out).max() * 0.55
    if name == 'godcall':  # a huge low brass-like swell: the Sovereign shows itself
        n, t = T(2.4); e = np.clip(t * 7, 0, 1) * np.clip((2.35 - t) * 1.1, 0, 1); out = np.zeros(n)
        for f, a in ((36.7, 1.0), (55.0, 0.8), (73.4, 0.7), (110.0, 0.45), (146.8, 0.25)):
            for h in range(1, 6): out += a / h ** 1.25 * np.sin(2 * np.pi * f * h * t + 0.35 * np.sin(2 * np.pi * 5.2 * t) + h)
        return np.tanh(out * e * 0.5) * 0.7
    if name == 'debris':  # stones bouncing and rolling to rest
        n, t = T(1.6); out = np.zeros(n)
        for k in range(22):
            st = int(rng.uniform(0.0, 1.2) * SR); m = int(0.08 * SR); tt = np.arange(m) / SR
            if st + m < n: out[st:st + m] += bandnoise(m, 200, 3000) * np.exp(-tt * 45) * rng.uniform(0.1, 0.35)
        return out * 0.8
    if name == 'shatter':  # a magic shield breaking: a bright glassy crack, tinkling shards, a sparkling tail
        n, t = T(1.8)
        crack = bandnoise(n, 2500, 12000) * np.exp(-t * 30) * 0.8
        tink = np.zeros(n)
        for k in range(40):
            st = int(rng.exponential(0.25) * SR)
            if st >= n - 4000: continue
            m = int(0.25 * SR); tt = np.arange(m) / SR; f = rng.uniform(2500, 7500)
            tink[st:st + m] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * rng.uniform(12, 30)) * rng.uniform(0.05, 0.16)
        thump = np.sin(2 * np.pi * 70 * t) * np.exp(-t * 12) * 0.5
        out = crack + tink + thump
        return out / np.abs(out).max() * 0.85
    if name == 'shieldup':  # a magic barrier springing up: rising shimmer + hum
        n, t = T(0.9)
        hum = np.sin(2 * np.pi * (220 + 180 * t) * t) * 0.25 + np.sin(2 * np.pi * (440 + 360 * t) * t) * 0.12
        return (hum + sweep_noise(0.9, 800, 6000) * 0.25) * np.sin(np.pi * np.clip(t / 0.9, 0, 1)) * 0.6
    if name == 'twang':  # a bow string released + the arrow's whoosh
        n, t = T(0.6)
        string = np.sin(2 * np.pi * 180 * t) * np.exp(-t * 18) * 0.5 + np.sin(2 * np.pi * 360 * t) * np.exp(-t * 25) * 0.2
        return string + sweep_noise(0.6, 600, 4000) * np.exp(-t * 6) * 0.35
    if name == 'clink':  # an arrow glancing off armour: a sharp metallic ping
        n, t = T(0.5)
        ping = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * dmp) for f, dmp in ((1850, 14), (3120, 18), (4700, 24))) * 0.22
        out = ping + bandnoise(n, 2000, 9000) * np.exp(-t * 60) * 0.4
        return out / np.abs(out).max() * 0.7
    if name == 'coins':  # story 09: a shower of gold coins landing (many bright clinks + a jingle bed)
        n, t = T(1.6)
        out = bandnoise(n, 3000, 11000) * np.exp(-t * 2.2) * 0.12
        rg = np.random.default_rng(9)
        for k in range(26):
            t0 = rg.uniform(0, 1.3); f = rg.uniform(2200, 5200); i0 = int(t0 * SR)
            tt = t[:n - i0]
            out[i0:] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * rg.uniform(25, 45)) * rg.uniform(0.15, 0.35)
        return out / np.abs(out).max() * 0.6
    if name == 'thunk':  # an arrow hitting a target
        n, t = T(0.35)
        return (np.sin(2 * np.pi * 140 * t) * np.exp(-t * 30) + bandnoise(n, 300, 2500) * np.exp(-t * 45) * 0.5) * 0.7
    if name == 'punch':  # a fist smashing stone: a heavy thud + crack
        n, t = T(0.7)
        out = np.sin(2 * np.pi * (70 - 30 * t) * t) * np.exp(-t * 10) + bandnoise(n, 800, 7000) * np.exp(-t * 30) * 0.6
        return out / np.abs(out).max() * 0.85
    if name == 'thud':  # a body landing hard on sand
        n, t = T(0.5)
        return (np.sin(2 * np.pi * 60 * t) * np.exp(-t * 14) + bandnoise(n, 100, 1200) * np.exp(-t * 20) * 0.5) * 0.8
    if name in ('gasp', 'scream'):  # a crowd reacting (many voices: formant-ish noise bands, wavering)
        d = 1.2 if name == 'gasp' else 2.6
        n, t = T(d); out = np.zeros(n)
        for k in range(14):
            f0 = rng.uniform(500, 1400) if name == 'scream' else rng.uniform(350, 900)
            vib = np.sin(2 * np.pi * rng.uniform(4, 7) * t) * rng.uniform(15, 40)
            ph = 2 * np.pi * np.cumsum(f0 + vib) / SR
            out += np.sin(ph) * rng.uniform(0.02, 0.05) + bandnoise(n, f0 * 0.7, f0 * 2.2) * rng.uniform(0.01, 0.03)
        env = np.clip(t / 0.08, 0, 1) * np.exp(-t * (2.5 if name == 'gasp' else 0.7))
        return out * env * (1.6 if name == 'scream' else 1.3)
    if name == 'burn':  # the mark burning onto his hand: a hot sizzle + a low magical swell
        n, t = T(1.6)
        sizzle = bandnoise(n, 3000, 11000) * (0.6 + 0.4 * np.random.rand(n)) * np.exp(-t * 1.6) * 0.25
        swell = np.sin(2 * np.pi * 110 * t) * 0.25 * np.sin(np.pi * t / 1.6) + np.sin(2 * np.pi * 220.5 * t) * 0.1 * np.sin(np.pi * t / 1.6)
        return sizzle + swell
    if name == 'magic':  # a soft magical whoosh-chime (powers in the opening montage)
        n, t = T(0.9)
        return sweep_noise(0.9, 500, 5000) * np.sin(np.pi * t / 0.9) ** 2 * 0.3 + sum(np.sin(2 * np.pi * f * t) * np.exp(-t * 5) * 0.08 for f in (1320, 1760, 2640))
    if name == 'flashback':  # into / out of a memory: air sucked in for 0.34 s, then on the cut a soft washed-out bloom of bells that swims in pitch
        n, t = T(1.9); c = 0.34; k = np.clip(t / c, 0, 1); a = np.clip(t - c, 0, None); on = (t >= c) * np.minimum(1, a / 0.012)
        inhale = bandnoise(n, 500, 5200) * k ** 3 * (t < c) * 0.55 + np.sin(2 * np.pi * 440 * t) * k ** 4 * (t < c) * 0.1
        wob = 0.35 * np.sin(2 * np.pi * 5.2 * a)
        bells = sum(g * np.sin(2 * np.pi * f * a + wob * f / 900) * np.exp(-a * r) for f, g, r in ((587.3, 0.2, 2.2), (880, 0.16, 2.6), (1174.7, 0.12, 3.0), (1760, 0.07, 3.8)))
        air = bandnoise(n, 1200, 7000) * np.exp(-a * 4.5) * 0.3; low = np.sin(2 * np.pi * 82 * a) * np.exp(-a * 5) * 0.35
        return (inhale + on * (bells + air + low)) * 0.52 * np.minimum(1, (1.9 - t) / 0.2)
    if name == 'stomp':  # giant footstep: low thud
        n, t = T(0.5)
        return (np.sin(2 * np.pi * (55 - 20 * t) * t) * np.exp(-t * 9) + bandnoise(n, 40, 300) * np.exp(-t * 14) * 0.6) * 0.8
    if name == 'erase':  # rubbery eraser swoosh
        n, t = T(0.45)
        return sweep_noise(0.45, 400, 1800) * np.sin(np.pi * t / 0.45) ** 2 * 0.5
    if name == 'dust':  # soft dissolving shimmer
        n, t = T(1.2)
        return (bandnoise(n, 3000, 9000) * 0.5 + np.sin(2 * np.pi * 1800 * t) * 0.1 * (np.random.rand(n) < 0.02)) * np.exp(-t * 2.2) * 0.4
    if name == 'lock':  # padlock click
        n, t = T(0.18)
        return (np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 60) + bandnoise(n, 1500, 5000) * np.exp(-t * 40) * 0.5) * 0.6
    if name == 'squeak':  # tiny voice blip
        n, t = T(0.22)
        return np.sin(2 * np.pi * (1100 + 500 * np.sin(np.pi * t / 0.22)) * t) * np.sin(np.pi * t / 0.22) * 0.25
    if name == 'sting':  # twist sting: low hit + high shimmer
        n, t = T(1.8)
        return (np.sin(2 * np.pi * 73 * t) * np.exp(-t * 2.5) * 0.7 + np.sin(2 * np.pi * 1318 * t) * np.exp(-t * 3) * 0.15 + bandnoise(n, 60, 400) * np.exp(-t * 6) * 0.4) * 0.8
    # story 11: phones, locks, rain
    if name == 'buzz':  # a phone vibrating on a table: two burrs
        n, t = T(0.95)
        g = np.convolve(((t % 0.5) < 0.36).astype(float), np.ones(600) / 600, 'same')
        return (np.sign(np.sin(2 * np.pi * 148 * t)) * 0.35 + np.sin(2 * np.pi * 296 * t) * 0.3 + bandnoise(n, 200, 1400) * 0.25) * g * 0.42
    if name == 'ring':  # an eerie little ringtone: a music-box phrase in a minor key
        n, t = T(1.7); out = np.zeros(n)
        for k, f in enumerate((1318.5, 1046.5, 1244.5, 987.8, 1318.5, 1046.5)):
            st = int(k * 0.17 * SR); tt = np.arange(n - st) / SR
            out[st:] += (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 2.01 * tt)) * np.exp(-tt * 7) * 0.32
        return out
    if name == 'beep':  # a tablet notification: two clean notes
        n, t = T(0.6); out = np.sin(2 * np.pi * 880 * t) * np.exp(-t * 14) * 0.5
        st = int(0.13 * SR); tt = np.arange(n - st) / SR; out[st:] += np.sin(2 * np.pi * 1318.5 * tt) * np.exp(-tt * 9) * 0.5
        return out
    if name == 'text':  # a message arriving
        n, t = T(0.4); out = np.sin(2 * np.pi * 1174.7 * t) * np.exp(-t * 22) * 0.45
        st = int(0.09 * SR); tt = np.arange(n - st) / SR; out[st:] += np.sin(2 * np.pi * 1568 * tt) * np.exp(-tt * 16) * 0.45
        return out
    if name == 'hangup':  # the line goes dead: three flat tones
        n, t = T(1.15)
        return np.sin(2 * np.pi * 480 * t) * (((t % 0.4) < 0.24) & (t < 1.1)) * 0.28
    if name == 'static':  # a bad line crackling
        n, t = T(1.2)
        return bandnoise(n, 900, 5200) * (0.35 + 0.65 * (np.random.rand(n // 800 + 1) > 0.5).repeat(800)[:n]) * np.sin(np.pi * t / 1.2) ** 0.5 * 0.22
    if name == 'rain':
        n, t = T(3.6)
        return (bandnoise(n, 900, 9000) * 0.5 + bandnoise(n, 200, 900) * 0.25) * np.clip(t / 0.25, 0, 1) * np.clip((3.6 - t) / 0.5, 0, 1) * 0.3
    if name == 'deadbolt':  # a heavy lock turning home: a ratchet, then a deep clack
        n, t = T(0.42); out = np.zeros(n)
        for st0, f, a in ((0.0, 1900, 0.2), (0.06, 1700, 0.2), (0.15, 520, 0.75)):
            st = int(st0 * SR); tt = np.arange(n - st) / SR
            out[st:] += (np.sin(2 * np.pi * f * tt) * np.exp(-tt * 48) + bandnoise(n - st, 300, 4200) * np.exp(-tt * 62) * 0.8 + np.sin(2 * np.pi * 95 * tt) * np.exp(-tt * 26) * (0.8 if a > 0.5 else 0)) * a
        return out
    if name == 'chainsnap':  # a bike chain letting go: a crack, then links rattling down
        n, t = T(0.9); out = bandnoise(n, 1200, 7000) * np.exp(-t * 45) * 0.8
        for k in range(16):
            st = int((0.08 + k * 0.04 + 0.02 * np.random.rand()) * SR); tt = np.arange(n - st) / SR
            out[st:] += np.sin(2 * np.pi * (2300 + 1500 * np.random.rand()) * tt) * np.exp(-tt * 55) * 0.2
        return out * 0.7
    if name == 'bus':  # a bus pulling in: a diesel hum and an air-brake hiss
        n, t = T(1.7)
        return (np.sign(np.sin(2 * np.pi * 58 * t)) * 0.14 + bandnoise(n, 60, 420) * 0.4) * np.sin(np.pi * t / 1.7) * 0.6 + bandnoise(n, 2600, 8000) * np.exp(-((t - 1.15) / 0.16) ** 2) * 0.22
    if name == 'drone':  # a low, wrong hum under a stare
        n, t = T(3.2)
        return (np.sin(2 * np.pi * 55 * t) + 0.7 * np.sin(2 * np.pi * 58.3 * t) + 0.25 * np.sin(2 * np.pi * 311 * t + 3 * np.sin(2 * np.pi * 0.7 * t))) * np.sin(np.pi * t / 3.2) ** 1.2 * 0.3
    if name == 'pound':  # fists on the front door
        n, t = T(0.7); out = np.zeros(n)
        for st0 in (0.0, 0.17, 0.36):
            st = int(st0 * SR); tt = np.arange(n - st) / SR
            out[st:] += np.sin(2 * np.pi * 88 * np.exp(-tt * 4) * tt) * np.exp(-tt * 20) * 0.9 + bandnoise(n - st, 200, 1800) * np.exp(-tt * 45) * 0.4
        return out * 0.8
    # ---- story 12 (Birthday Song)
    if name in ('hb1', 'hb2', 'hb3', 'hball', 'jingle', 'truckjingle'):   # little tunes: a warm choir of "la" voices, a jangly music box, a truck's horn chime running down
        A4 = 440.0
        N = lambda s_: A4 * 2 ** ((s_ - 9) / 12)                    # semitones above C4
        tunes = {'hb1': [(7, .5), (7, .25), (9, .75), (7, .75), (12, .75), (11, 1.2)], 'hb2': [(7, .5), (7, .25), (9, .75), (7, .75), (14, .75), (12, 1.2)], 'hb3': [(7, .5), (7, .25), (19, .75), (16, .75), (12, 1.0)],
                 'hball': [(7, .5), (7, .25), (19, .75), (16, .75), (12, .75), (11, .75), (9, 1.0), (17, .5), (17, .25), (16, .75), (12, .75), (14, .75), (12, 1.8)],
                 'jingle': [(16, .5), (16, .5), (16, 1), (16, .5), (16, .5), (16, 1), (16, .5), (19, .5), (12, .75), (14, .25), (16, 1.6)], 'truckjingle': [(12, .5), (16, .5), (19, .5), (16, .5), (12, .5), (16, .5), (19, 1.0)]}[name]
        beat = {'hball': 0.36, 'jingle': 0.27, 'truckjingle': 0.3}.get(name, 0.42)
        tot = sum(b for _, b in tunes) * beat + 0.8
        n, t = T(tot); out = np.zeros(n); st = 0.0
        for k, (s_, b) in enumerate(tunes):
            i0 = int(st * SR); m = min(n - i0, int((b * beat + (0.25 if name[0] == 'h' else 0.7)) * SR)); tt = np.arange(m) / SR
            if name.startswith('hb'):
                env = np.clip(tt / 0.05, 0, 1) * np.clip((m / SR - tt) / 0.22, 0, 1)
                v = np.zeros(m)
                for det, oc, g in ((0.995, 1, 1.0), (1.004, 1, 0.9), (1.0, 0.5, 0.7), (1.008, 1, 0.5), (0.99, 2, 0.16)):
                    f = N(s_) * det * oc * (1 + 0.006 * np.sin(2 * np.pi * (5.1 + det) * tt)); ph = 2 * np.pi * np.cumsum(f) / SR
                    v += g * (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.28 * np.sin(3 * ph) + 0.1 * np.sin(4 * ph))
                out[i0:i0 + m] += v * env * 0.13
            else:
                slow = 1 - 0.42 * max(0, k - 3) / 4 if name == 'truckjingle' else 1        # the truck's chime droops as it is switched off
                f = N(s_ + 12) * slow
                out[i0:i0 + m] += (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt * 9) + 0.25 * np.sin(2 * np.pi * f * 5.4 * tt) * np.exp(-tt * 16)) * np.exp(-tt * 6) * 0.3
            st += b * beat
        return out / np.abs(out).max() * (0.5 if name.startswith('hb') else 0.42)
    if name in ('cough', 'coughs'):  # a hacking cough: throat bursts with a rasp (coughs = a fit of three)
        reps = (0.0,) if name == 'cough' else (0.0, 0.3, 0.62)
        n, t = T(0.5 + reps[-1]); out = np.zeros(n)
        for st0 in reps:
            st = int(st0 * SR); tt = np.arange(n - st) / SR
            env = np.clip(tt / 0.006, 0, 1) * np.exp(-tt * 15) + 0.35 * np.exp(-((tt - 0.17) / 0.05) ** 2)
            out[st:] += (bandnoise(n - st, 380, 1500) * 1.3 + bandnoise(n - st, 1500, 4200) * 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 165 * np.exp(-tt * 1.6) * tt)) * 0.5) * env
        return out / np.abs(out).max() * 0.7
    if name == 'spray':  # a garden hose at full blast
        n, t = T(1.5)
        return (bandnoise(n, 900, 7000) + 0.5 * bandnoise(n, 250, 900)) * np.clip(t / 0.05, 0, 1) * np.clip((1.5 - t) / 0.35, 0, 1) * (0.85 + 0.15 * np.sin(2 * np.pi * 23 * t)) * 0.42
    if name == 'curtain':  # curtain rings sliding along a rod
        n, t = T(0.34); out = bandnoise(n, 1800, 6500) * np.sin(np.pi * np.clip(t / 0.3, 0, 1)) * 0.4
        for k in range(7):
            st = int((0.02 + k * 0.035) * SR); tt = np.arange(n - st) / SR
            out[st:] += np.sin(2 * np.pi * (3100 + 170 * k) * tt) * np.exp(-tt * 70) * 0.22
        return out
    if name == 'radio':  # half a bar of tinny dance music through a small speaker, then a click and nothing
        n, t = T(0.95); f = np.repeat([523, 659, 784, 659, 880, 784], int(0.13 * SR))[:n]; f = np.pad(f, (0, max(0, n - len(f))), mode='edge')
        v = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.25 + bandnoise(n, 1500, 4000) * (np.sin(2 * np.pi * 3.8 * t) > 0.6) * 0.3
        sos = butter(2, [500, 2800], btype='band', fs=SR, output='sos'); v = sosfilt(sos, v) * (t < 0.62)
        ck = int(0.62 * SR); tt = np.arange(n - ck) / SR
        v[ck:] += np.sin(2 * np.pi * 1700 * tt) * np.exp(-tt * 120) * 0.8 + bandnoise(n - ck, 900, 5000) * np.exp(-tt * 90) * 0.7
        return v * 0.75
    if name == 'squawk':  # a parrot: two raspy, sliding cries
        n, t = T(0.62); out = np.zeros(n)
        for st0, f0 in ((0.0, 1250), (0.27, 1550)):
            st = int(st0 * SR); tt = np.arange(n - st) / SR
            f = f0 * (1 + 0.5 * np.sin(np.pi * np.clip(tt / 0.24, 0, 1))) * (1 + 0.09 * np.sign(np.sin(2 * np.pi * 85 * tt)))
            out[st:] += np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.sin(np.pi * np.clip(tt / 0.25, 0, 1)) * 0.3
        sos = butter(2, [900, 5200], btype='band', fs=SR, output='sos')
        return sosfilt(sos, out)
    if name == 'gulp':  # drinking: three swallows
        n, t = T(0.95); out = np.zeros(n)
        for st0 in (0.0, 0.3, 0.6):
            st = int(st0 * SR); tt = np.arange(n - st) / SR
            out[st:] += np.sin(2 * np.pi * np.cumsum(210 + 330 * np.clip(tt / 0.1, 0, 1)) / SR) * np.sin(np.pi * np.clip(tt / 0.13, 0, 1)) * 0.6
        return out
    if name == 'cane':  # a cane tapping quickly over a stone floor
        n, t = T(0.9); out = np.zeros(n)
        for st0 in (0.0, 0.3, 0.6):
            st = int(st0 * SR); tt = np.arange(n - st) / SR
            out[st:] += (np.sin(2 * np.pi * 420 * tt) * 0.6 + bandnoise(n - st, 1500, 5000) * 0.5) * np.exp(-tt * 55)
        return out * 0.7
    if name == 'grow':  # getting older: a rising shimmer with a soft pop at the top
        n, t = T(1.0)
        v = sum(np.sin(2 * np.pi * np.cumsum(f0 * 2 ** (t * 0.9)) / SR) * g for f0, g in ((330, 1), (415, 0.7), (495, 0.6), (990, 0.25)))
        return v * np.clip(t / 0.1, 0, 1) * np.clip((1.0 - t) / 0.2, 0, 1) * (0.7 + 0.3 * np.sin(2 * np.pi * 11 * t)) * 0.2
    if name == 'match':  # striking a match, a flame catching
        n, t = T(0.6)
        return bandnoise(n, 2500, 9000) * (np.exp(-((t - 0.07) / 0.04) ** 2) + 0.45 * np.exp(-np.clip(t - 0.12, 0, 9) * 7) * (t > 0.12)) * 0.6
    if name == 'cork':  # a tiny cork popping out
        n, t = T(0.3)
        return np.sin(2 * np.pi * np.cumsum(380 + 900 * np.exp(-t * 60)) / SR) * np.exp(-t * 32) * 0.8 + bandnoise(n, 1000, 5000) * np.exp(-t * 90) * 0.4
    if name == 'squish':  # a big soft hug: two bodies meet (padded thump), cloth rubs as the arms squeeze
        n, t = T(0.6); g = lambda c, w: np.exp(-((t - c) / w) ** 2)
        return np.sin(2 * np.pi * np.cumsum(70 + 60 * np.exp(-t * 22)) / SR) * np.clip(t / 0.01, 0, 1) * np.exp(-t * 11) * 0.7 + bandnoise(n, 250, 1400) * g(0.05, 0.045) * 0.5 + bandnoise(n, 900, 3600) * (g(0.2, 0.07) + 0.6 * g(0.36, 0.08)) * 0.22
    raise ValueError(name)


def music(dur):
    """Soft emotional piano: Am F C G arpeggios (96 bpm), brighter after 'one' (t >= 17)."""
    out = np.zeros(int((dur + 2) * SR))
    beat = 60 / 96
    eighth = beat / 2
    prog = [['A2', 'A3', 'C4', 'E4'], ['F2', 'F3', 'A3', 'C4'], ['C3', 'C4', 'E4', 'G4'], ['G2', 'G3', 'B3', 'D4']]
    pattern = [1, 2, 3, 2, 1, 3, 2, 3]
    bar = 0
    t = 0.0
    while t < dur:
        ch = prog[bar % 4]
        bright = t >= 17.0
        st = int(t * SR)
        b = piano(note(ch[0]), beat * 4, 0.32)
        out[st:st + len(b)] += b
        for i, p in enumerate(pattern):
            nn = ch[p]
            if bright and i % 2 == 0:
                nn = nn[:-1] + str(int(nn[-1]) + 1)
            x = piano(note(nn), eighth * 3, 0.16 + (0.04 if i == 0 else 0))
            s0 = int((t + i * eighth) * SR)
            out[s0:s0 + len(x)] += x[: len(out) - s0]
        t += beat * 4
        bar += 1
    # gentle low-pass + fade
    sos = butter(2, 5000, fs=SR, output='sos')
    out = sosfilt(sos, out)
    n = int(dur * SR)
    out = out[:n]
    fade = np.ones(n); fl = int(0.8 * SR); fade[-fl:] = np.linspace(1, 0, fl)
    out *= fade * np.minimum(1, np.arange(n) / (0.3 * SR))
    return out


def walk_steps(story):
    """footstep times from walk actions (stride 4.2 studs per cycle = 2 steps)."""
    pos = {k: (a['start'][0], a['start'][1]) for k, a in story['actors'].items()}
    times = []
    for a in sorted(story['actions'], key=lambda a: a['t']):
        if 'actor' not in a or a.get('prop'):
            continue  # prop / lighting / fx actions
        if a['a'] == 'place':
            pos[a['actor']] = tuple(a['pos'])
        if a['a'] == 'walk':
            p = pos[a['actor']]
            dist = math.dist(p, a['to'])
            n = min(int(dist / 2.1), 60)
            for i in range(n):
                times.append(a['t'] + (i + 0.5) * 2.1 / a['speed'])
            pos[a['actor']] = tuple(a['to'])
    return times


def main(path, with_music=True):
    story = json.load(open(path))
    dur = story['duration']
    n = int(dur * SR)
    # music is off when the user adds the BGM in the YouTube app at upload (story "bgm": "youtube")
    with_music = with_music and story.get('bgm') != 'youtube'
    mix = music(dur) * 0.55 if with_music else np.zeros(n)
    fx = np.zeros(n + SR * 2)
    for e in story['sfx']:                                       # {t, name, gain} or {t, file: 'a wav in the repo', gain}
        if e.get('file'):
            sr_, s = wavfile.read(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', e['file'])); assert sr_ == SR; s = s.astype(float) / 32767; s = s.mean(1) if s.ndim > 1 else s
        else:
            s = sfx(e['name'])
        st = int(e['t'] * SR); s = s[:max(0, len(fx) - st)]
        fx[st:st + len(s)] += s * e.get('gain', 1.0)
    for t in walk_steps(story):
        s = sfx('step'); st = int(t * SR)
        if st + len(s) < len(fx): fx[st:st + len(s)] += s
    mix = mix + fx[:n]
    mix = mix / max(1e-6, np.abs(mix).max()) * (0.85 if with_music else 0.6)
    stereo = np.stack([mix, mix], axis=1)
    out = os.path.join(os.path.dirname(path), '..', '..', 'renders', f"{story['id']}_audio.wav")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    wavfile.write(out, SR, (stereo * 32767).astype(np.int16))
    print('wrote', os.path.normpath(out))


def export_sfx(story_path, out_dir):
    """Write each SFX cue + the music bed as MP3s you can upload to Roblox (Config.SOUND_IDS / MUSIC_ID)."""
    import subprocess
    import tempfile
    story = json.load(open(story_path))
    os.makedirs(out_dir, exist_ok=True)
    clips = {name: sfx(name) for name in sorted({e['name'] for e in story['sfx'] if e.get('name')})}
    clips['music_bed'] = music(story['duration']) * 0.9
    for name, s in clips.items():
        s = s / max(1e-6, np.abs(s).max()) * 0.9
        with tempfile.NamedTemporaryFile(suffix='.wav') as tmp:
            wavfile.write(tmp.name, SR, (s * 32767).astype(np.int16))
            dst = os.path.join(out_dir, f'{name}.mp3')
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', tmp.name, '-b:a', '160k', dst], check=True)
        print('wrote', dst)


if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0] == '--export-sfx':
        export_sfx(args[1], args[2])
    else:
        files = [a for a in args if not a.startswith('--')]
        main(files[0] if files else 'stories/01_friend_counter/story.json', with_music='--no-music' not in args)
