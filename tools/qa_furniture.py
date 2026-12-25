"""Bodies inside the scenery: every visible actor against every solid map part (walls, desks, pillars, rims), which qa_overlaps does not test.
usage: python3 tools/qa_furniture.py stories/<id>/story.json [--step 0.25] [--t0 0 --t1 999]
An actor is a 4 x 1.1 footprint (arms) from the shins up (2 x 1.1 below the hips), turned to its yaw; parts use their turned footprint. Seated actors touch their seat: read those lines with a picture.
"""
import json, math, os, subprocess, sys
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
a = sys.argv[1:]
get = lambda k, d: float(a[a.index(k) + 1]) if k in a else d
path = os.path.abspath(a[0]); story = json.load(open(path))
step, t0, t1 = get('--step', 0.25), get('--t0', 0), min(get('--t1', 1e9), story['duration'] - 0.05)
times = [round(t0 + k * step, 2) for k in range(int((t1 - t0) / step) + 1)]
out = subprocess.run(['node', os.path.join(ROOT, 'tools', 'qa_state.mjs'), os.path.relpath(path, ROOT), ','.join(map(str, times))], capture_output=True, text=True, cwd=ROOT).stdout
SKIP = ('Water', 'WaterFall', 'ForceField', 'Neon')
ARCH = tuple(a[a.index('--skip') + 1].split(',')) if '--skip' in a else ()                       # sculpted arches one walks through: their box is solid, they are not
boxes = []
for p in json.load(open(os.path.join(ROOT, 'shared', 'maps', story['map'] + '.json')))['parts']:
    if p.get('mat') in SKIP or p.get('transp', 0) >= 0.95 or p['shape'] in ('Flame', 'Terrain') or p.get('name') in ARCH: continue
    rx, ry, rz = [math.radians(v) for v in (p.get('rot') or (0, 0, 0))]
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    # tilt first (x, z), then the turn: footprint in the turned frame
    M = np.array([[cz, -sz, 0], [cx * sz, cx * cz, -sx], [sx * sz, sx * cz, cx]])
    h = np.abs(M) @ (np.array(p['size'], float) / 2)
    if max(h[0], h[2]) < 0.04 or h[1] < 0.04: continue
    boxes.append((p.get('name', '?'), *p['pos'], *h, cy, sy, p['shape'] in ('Cylinder', 'Lathe', 'Ball', 'Torus')))
C = np.array([b[1:4] for b in boxes]); H = np.array([b[4:7] for b in boxes])
def sat(ax, az, yaw, hw, hd, b):
    n, px, py, pz, hx, hy, hz, cy, sy, rnd = b
    c, s = math.cos(yaw), math.sin(yaw)
    A, B = [((c, -s), hw), ((s, c), hd)], [((cy, -sy), hx), ((sy, cy), hz)]
    dx, dz = px - ax, pz - az; best = 9
    for (ux, uz), _ in A + B:
        r = sum(abs(ux * vx + uz * vz) * e for (vx, vz), e in A) + sum(abs(ux * vx + uz * vz) * e for (vx, vz), e in B)
        best = min(best, r - abs(dx * ux + dz * uz))
    if rnd and best > 0:                                                    # round parts: distance from the centre to the body's rectangle
        lx, lz = dx * c - dz * s, dx * s + dz * c
        d = math.hypot(max(0, abs(lx) - hw), max(0, abs(lz) - hd)); best = min(best, max(hx, hz) - d)
    return best
SEATS = ('Seat', 'Bench', 'Stand', 'TrainBench', 'FountainRim', 'FountainBasin', 'WindowSeat')      # touching these is sitting on them
seen, seated, lines = {}, set(), 0
shots = story['shots']
for line in out.splitlines():
    if '{' not in line: continue
    lines += 1
    t, js = line.split(' ', 1); t = float(t); st = json.loads(js)
    sh = next((k for k, q in enumerate(shots) if q['t'] <= t < q['t'] + q['d']), len(shots) - 1)
    cam = shots[sh]['from']['pos'] if isinstance(shots[sh]['from'].get('pos'), list) else None
    for who, (x, z, yaw) in st['actors'].items():
        if x > 1900 or z > 500 or (cam and math.hypot(x - cam[0], z - cam[2]) > 45): continue
        y = st['ay'][who]; base = y - 0.0
        near = np.where((np.abs(C[:, 0] - x) < np.hypot(H[:, 0], H[:, 2]) + 2.2) & (np.abs(C[:, 2] - z) < np.hypot(H[:, 0], H[:, 2]) + 2.2) & (C[:, 1] - H[:, 1] < base + 5.0) & (C[:, 1] + H[:, 1] > base + 0.45))[0]
        for k in near:
            b = boxes[k]; low = b[2] + b[5] < base + 2.0
            d = sat(x, z, math.radians(yaw), 1.0 if low else 2.0, 0.5, b)
            if b[0] in SEATS and y > 0.01 + 0.2 * 0 and abs(b[2] + b[5] - y) < 2.6:
                seated.add(who); continue
            if d > 0.12:
                key = (sh, who, b[0]); q = seen.setdefault(key, [t, t, 0]); q[1] = t; q[2] = max(q[2], d)
for (sh, who, n), (a0, a1, d) in sorted(seen.items(), key=lambda q: q[1][0]):
    print(f"{shots[sh]['id'].split()[0]:6} {a0:6.2f}-{a1:6.2f}  {who:13} in {n:22} {d:.2f}")
print('samples', lines, 'of', len(times), ' problems', len(seen), ' sitting:', ' '.join(sorted(seated)))
