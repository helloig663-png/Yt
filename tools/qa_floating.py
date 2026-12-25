"""Floating / unsupported parts check for a map: every part must touch the ground or another part.

usage: python3 tools/qa_floating.py <map name> [--x0 X --x1 X] [--gap 0.08] [--skip FaintStar,SkyStar]   (sculpted pieces are listed apart: their box is only a guess, look at them)
Boxes are world-axis bounds of each part (rotation included, conservative). A part is FLOATING when its box touches no other part's
box (with a small gap) and its bottom is above the ground (y > 0.25). Lights-only parts (transp 1) are skipped.
"""
import json, math, os, sys
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
a = sys.argv[1:]
name = a[0]
get = lambda k, d: float(a[a.index(k) + 1]) if k in a else d
gap, x0, x1 = get('--gap', 0.08), get('--x0', -1e9), get('--x1', 1e9)
skip = tuple(a[a.index('--skip') + 1].split(',')) if '--skip' in a else ()
parts = json.load(open(os.path.join(ROOT, 'shared', 'maps', name + '.json')))['parts']


def rot(r):
    x, y, z = [math.radians(v) for v in r]
    Rx = np.array([[1, 0, 0], [0, math.cos(x), -math.sin(x)], [0, math.sin(x), math.cos(x)]])
    Ry = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    Rz = np.array([[math.cos(z), -math.sin(z), 0], [math.sin(z), math.cos(z), 0], [0, 0, 1]])
    return Rx @ Ry @ Rz


boxes = []
for i, p in enumerate(parts):
    s = np.array(p['size'], float) / 2
    if p.get('shape') == 'Cylinder':                 # axis X, radius sy/2
        s = np.array([p['size'][0] / 2, p['size'][1] / 2, p['size'][1] / 2])
    R = rot(p.get('rot', [0, 0, 0]))
    ext = np.abs(R) @ s
    c = np.array(p['pos'], float)
    boxes.append((c - ext, c + ext))
lo = np.array([b[0] for b in boxes]); hi = np.array([b[1] for b in boxes])
bad = []
for i, p in enumerate(parts):
    if p.get('transp', 0) >= 1 or not (x0 <= p['pos'][0] <= x1) or lo[i][1] <= 0.25:
        continue
    touch = np.all(lo <= hi[i] + gap, axis=1) & np.all(hi >= lo[i] - gap, axis=1)
    touch[i] = False
    if not touch.any() and p.get('name', '?') not in skip:
        bad.append((p.get('name', '?') + (' (sculpt)' if p.get('shape') == 'Sculpt' else ''), [round(v, 2) for v in p['pos']]))
bad.sort(key=lambda b: '(sculpt)' in b[0])
print(f'{len(bad)} floating parts')
for n, pos in bad[:60]:
    print('  ', n, pos)
