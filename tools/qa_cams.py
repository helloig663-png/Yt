"""Camera QA for a story: for every shot (start / middle / end) report
  INSIDE   the camera sits inside a solid map part (wall, house, furniture...)
  BLOCKED  a solid map part lies between the camera and what it looks at (the subject would be hidden)
Rotated parts are tested with their rotated-size AABB (conservative). Glass, neon, sky backdrops and thin decals are ignored.

usage: python3 tools/qa_cams.py stories/<id>/story.json [--all]
"""
import json
import math
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
story = json.load(open(sys.argv[1]))
parts = json.load(open(os.path.join(ROOT, 'shared', 'maps', story['map'] + '.json')))['parts']
SKIP = ('Sky', 'Star', 'Moon', 'Glass', 'Light', 'Glow', 'Bulb', 'Backdrop', 'Night', 'Lawn', 'Baseplate', 'Road', 'Sidewalk', 'Curb',
        'Joint', 'Lane', 'Edge', 'Zebra', 'Rug', 'Tile', 'Clap', 'Fig', 'Photo', 'Poster', 'Calendar', 'Border', 'Leaves', 'Bush', 'Recess',
        'Driveway', 'Walkway', 'Floor', 'Porch', 'Step')


def aabb(p):
    sx, sy, sz = p['size']
    rx, ry, rz = [math.radians(a) for a in (p.get('rot') or [0, 0, 0])]
    # rotated extents (conservative): rotate the 8 corners
    c = []
    for a in (-0.5, 0.5):
        for b in (-0.5, 0.5):
            for d in (-0.5, 0.5):
                x, y, z = a * sx, b * sy, d * sz
                x, y = x * math.cos(rz) - y * math.sin(rz), x * math.sin(rz) + y * math.cos(rz)
                x, z = x * math.cos(ry) + z * math.sin(ry), -x * math.sin(ry) + z * math.cos(ry)
                y, z = y * math.cos(rx) - z * math.sin(rx), y * math.sin(rx) + z * math.cos(rx)
                c.append((x, y, z))
    px, py, pz = p['pos']
    return [px + min(q[0] for q in c), px + max(q[0] for q in c), py + min(q[1] for q in c), py + max(q[1] for q in c),
            pz + min(q[2] for q in c), pz + max(q[2] for q in c)]


solid = []
for p in parts:
    n = p.get('name', '')
    if any(k in n for k in SKIP) or p.get('mat') in ('Glass', 'Neon') or (p.get('transp') or 0) > 0.3:
        continue
    if min(p['size']) < 0.12 and max(p['size']) < 3:
        continue
    solid.append((n, aabb(p)))


def inside(pt, m=0.15):
    for n, b in solid:
        if b[0] + m < pt[0] < b[1] - m and b[2] + m < pt[1] < b[3] - m and b[4] + m < pt[2] < b[5] - m:
            return n
    return None


def blocked(a, b):
    """first solid part on the segment a->b (ignoring the last 1.2 studs near the subject)"""
    d = [b[k] - a[k] for k in range(3)]
    L = math.sqrt(sum(v * v for v in d)) or 1e-6
    tmax_all = 1 - 1.2 / L
    best = None
    for n, bb in solid:
        t0, t1 = 0.0, tmax_all
        ok = True
        for k in range(3):
            lo, hi = bb[2 * k], bb[2 * k + 1]
            if abs(d[k]) < 1e-9:
                if not (lo < a[k] < hi):
                    ok = False
                    break
            else:
                u0, u1 = (lo - a[k]) / d[k], (hi - a[k]) / d[k]
                if u0 > u1:
                    u0, u1 = u1, u0
                t0, t1 = max(t0, u0), min(t1, u1)
                if t0 > t1:
                    ok = False
                    break
        if ok and t0 > 0.02:
            if best is None or t0 < best[1]:
                best = (n, t0)
    return best


# actor / prop positions over time are only known to the engine: subjects given as {'actor'} are skipped for BLOCKED
def pos_of(c):
    return c['pos'] if isinstance(c['pos'], list) else None


def look_of(c):
    return c['look'] if isinstance(c['look'], list) else None


bad = 0
for s in story['shots']:
    fr, to = s['from'], s['to']
    pf, pt = pos_of(fr), pos_of(to)
    if pf is None or pt is None:
        continue
    pm = [(pf[k] + pt[k]) / 2 for k in range(3)]
    lf, lt = look_of(fr), look_of(to)
    msgs = []
    for nm, p in (('start', pf), ('mid', pm), ('end', pt)):
        n = inside(p)
        if n:
            msgs.append(f'INSIDE {n} at {nm} {[round(v, 1) for v in p]}')
    for nm, p, l in (('start', pf, lf), ('end', pt, lt)):
        if l is None:
            continue
        b = blocked(p, l)
        if b:
            msgs.append(f'BLOCKED by {b[0]} at {nm}')
    if msgs or '--all' in sys.argv:
        bad += bool(msgs)
        print(f"{s['t']:7.2f} {s['id'][:70]}")
        for m in msgs:
            print('        ', m)
print('shots with problems:', bad)
