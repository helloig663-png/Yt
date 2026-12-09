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
        if a['a'] == 'place':
            pos[a['actor']] = tuple(a['pos'])
        if a['a'] == 'walk':
            p = pos[a['actor']]
            dist = math.dist(p, a['to'])
            n = int(dist / 2.1)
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
    for e in story['sfx']:
        s = sfx(e['name'])
        st = int(e['t'] * SR)
        fx[st:st + len(s)] += s
    for t in walk_steps(story):
        s = sfx('step'); st = int(t * SR); fx[st:st + len(s)] += s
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
    clips = {name: sfx(name) for name in sorted({e['name'] for e in story['sfx']})}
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
