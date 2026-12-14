"""Framing QA with the real actor/prop positions (from the engine via tools/qa_state.mjs), at 3 points of every shot:
  CLOSE   the camera is within 3.2 studs of a visible actor (inside them / a blown-out face)
  BLOCK   another actor (or the Visitor) stands between the camera and the shot's subject
  BACK    the subject actor faces away from the camera (> 110 degrees off)
Camera positions are interpolated linearly between the shot's from/to (orbit/hand ignored).

usage: python3 tools/qa_framing.py stories/<id>/story.json [--only 12,15]
"""
import json
import math
import os
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
path = sys.argv[1]
story = json.load(open(path))
only = set()
if '--only' in sys.argv:
    only = {int(x) for x in sys.argv[sys.argv.index('--only') + 1].split(',')}
shots = sorted(story['shots'], key=lambda s: s['t'])
samples = []
for k, s in enumerate(shots):
    if only and k + 1 not in only:
        continue
    for f in (0.08, 0.5, 0.92):
        samples.append((k, f, round(s['t'] + s['d'] * f, 3)))
times = sorted({t for _, _, t in samples})
out = subprocess.run(['node', os.path.join(ROOT, 'tools', 'qa_state.mjs'), os.path.relpath(path, ROOT), ','.join(map(str, times))],
                     cwd=ROOT, capture_output=True, text=True).stdout
state = {}
for line in out.splitlines():
    t, js = line.split(' ', 1)
    state[round(float(t), 3)] = json.loads(js)
heights = {}
for a in story['actions']:
    if a['a'] in ('place',) and 'actor' in a:
        heights.setdefault(a['actor'], []).append((a['t'], a.get('h', 0)))


def actor_y(name, t):
    h = 0
    for (tt, hh) in heights.get(name, []):
        if tt <= t:
            h = hh
    return h


def scale(name):
    return story['actors'][name].get('scale', 1)


def seg_dist(p, a, b):
    ab = [b[i] - a[i] for i in range(3)]
    ap = [p[i] - a[i] for i in range(3)]
    L2 = sum(v * v for v in ab) or 1e-9
    u = max(0.0, min(1.0, sum(ap[i] * ab[i] for i in range(3)) / L2))
    q = [a[i] + ab[i] * u for i in range(3)]
    return math.dist(p, q), u


bad = 0
for (k, f, t) in samples:
    s = shots[k]
    st = state.get(t)
    if not st:
        continue
    fr, to = s['from'], s['to']
    if not isinstance(fr['pos'], list) or not isinstance(to['pos'], list):
        continue
    cpos = [fr['pos'][i] + (to['pos'][i] - fr['pos'][i]) * f for i in range(3)]
    look = to['look'] if f > 0.5 else fr['look']
    subj = None
    if isinstance(look, dict) and 'actor' in look:
        subj = look['actor']
        a = st['actors'].get(subj)
        if not a:
            continue
        lp = [a[0], 0.2 + actor_y(subj, t) + look.get('y', 4.5) * 0.9, a[1]]
    else:
        lp = look
    msgs = []
    vis = {n: v for n, v in st['actors'].items() if abs(v[0]) < 1900}
    for n, v in vis.items():
        y0 = 0.2 + actor_y(n, t)
        head = [v[0], y0 + 4.6 * scale(n), v[1]]
        body = [v[0], y0 + 2.6 * scale(n), v[1]]
        d = min(math.dist(cpos, head), math.dist(cpos, body))
        if d < 3.2:
            msgs.append(f'CLOSE to {n} ({d:.1f})')
        if n != subj:
            for pt in (head, body):
                dd, u = seg_dist(pt, cpos, lp)
                if dd < 1.1 * scale(n) and 0.05 < u < 0.9 and math.dist(pt, lp) > 1.5:
                    msgs.append(f'BLOCK by {n}')
                    break
    vp = st['props'].get('visitor')
    if vp and abs(vp[0]) < 1900:
        for yy in (2.5, 5.0, 7.5):
            dd, u = seg_dist([vp[0], vp[1] + yy, vp[2]], cpos, lp)
            if dd < 1.2 and 0.05 < u < 0.9 and math.dist([vp[0], vp[1] + yy, vp[2]], lp) > 2.0:
                msgs.append('BLOCK by visitor')
                break
        if math.dist(cpos, [vp[0], vp[1] + 5, vp[2]]) < 2.4 or (abs(cpos[0] - vp[0]) < 1.6 and abs(cpos[2] - vp[2]) < 1.0 and cpos[1] < vp[1] + 9.6):
            msgs.append('CLOSE to visitor')
    if subj and subj in vis:
        a = vis[subj]
        fx_, fz_ = -math.sin(math.radians(a[2])), -math.cos(math.radians(a[2]))
        cx, cz = cpos[0] - a[0], cpos[2] - a[1]
        L = math.hypot(cx, cz) or 1e-9
        ang = math.degrees(math.acos(max(-1, min(1, (fx_ * cx + fz_ * cz) / L))))
        if ang > 110:
            msgs.append(f'BACK of {subj} ({ang:.0f} deg)')
    if msgs:
        bad += 1
        print(f"#{k + 1:3d} {t:7.2f} {s['id'][:60]}: " + '; '.join(sorted(set(msgs))))
print('problem samples:', bad)
