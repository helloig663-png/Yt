"""Map Z-fighting fixer: finds Block faces of DIFFERENT-looking parts that lie in the same plane, face the same way and
overlap (they flicker on screen), and pushes the smaller face out by `step` along its normal (the part grows a hair on
that side), so the smaller piece - trim, a jamb, a rug ring, siding, a sign - sits just in front instead of in the
same plane. Repeats until nothing is left (or `passes` runs out).

    from zfight_fix import fix_zfighting;  fix_zfighting(parts)   # parts: the map's list of part dicts, edited in place
"""
import math
from collections import defaultdict

import numpy as np


def _rot(r):
    if not r:
        return np.eye(3)
    a, b, c = (math.radians(v) for v in r)
    Rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Rx @ Ry @ Rz                       # three.js Euler 'XYZ'


def _faces(i, p):
    R = _rot(p.get('rot')); s = np.array(p['size'], float); c = np.array(p['pos'], float)
    if p.get('shape') == 'Cylinder':          # axis = local X: only the two flat end caps (as 12-gons) can lie flush
        u, v = R[:, 1], R[:, 2]; r = min(s[1], s[2]) / 2
        for sg in (-1, 1):
            n = R[:, 0] * sg; ctr = c + n * s[0] / 2
            yield {'i': i, 'ax': 0, 'sg': sg, 'n': n, 'd': float(n @ ctr), 'area': math.pi * r * r,
                   'quad': [ctr + r * (math.cos(k * math.pi / 6) * u + math.sin(k * math.pi / 6) * v) for k in range(12)]}
        return
    for ax in range(3):
        for sg in (-1, 1):
            n = R[:, ax] * sg
            u, v = R[:, (ax + 1) % 3] * s[(ax + 1) % 3] / 2, R[:, (ax + 2) % 3] * s[(ax + 2) % 3] / 2
            ctr = c + n * s[ax] / 2
            yield {'i': i, 'ax': ax, 'sg': sg, 'n': n, 'd': float(n @ ctr), 'quad': [ctr + u + v, ctr - u + v, ctr - u - v, ctr + u - v],
                   'area': 4 * np.linalg.norm(u) * np.linalg.norm(v)}


def _clip(poly, a, b):
    out = []
    side = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
    for k in range(len(poly)):
        P, Q = poly[k], poly[(k + 1) % len(poly)]
        sp, sq = side(P), side(Q)
        if sp >= 0:
            out.append(P)
        if (sp >= 0) != (sq >= 0):
            t = sp / (sp - sq)
            out.append((P[0] + (Q[0] - P[0]) * t, P[1] + (Q[1] - P[1]) * t))
    return out


def _area(poly):
    return abs(sum(poly[k][0] * poly[(k + 1) % len(poly)][1] - poly[(k + 1) % len(poly)][0] * poly[k][1] for k in range(len(poly)))) / 2


def _overlap(f, g):
    n = f['n']
    U = np.cross(n, [1, 0, 0] if abs(n[0]) < 0.9 else [0, 1, 0]); U /= np.linalg.norm(U); V = np.cross(n, U)
    A = [(float(p @ U), float(p @ V)) for p in f['quad']]; B = [(float(p @ U), float(p @ V)) for p in g['quad']]
    if _area_signed(A) < 0: A = A[::-1]
    if _area_signed(B) < 0: B = B[::-1]
    poly = B
    for k in range(len(A)):
        poly = _clip(poly, A[k], A[(k + 1) % len(A)])
        if not poly:
            return 0.0
    return _area(poly) if len(poly) > 2 else 0.0


def _area_signed(poly):
    return sum(poly[k][0] * poly[(k + 1) % len(poly)][1] - poly[(k + 1) % len(poly)][0] * poly[k][1] for k in range(len(poly))) / 2


def fix_zfighting(parts, step=0.012, tol=0.004, min_area=0.002, passes=4, verbose=True, floor=True):
    # textured materials (stone, planks, glass...) flicker even between two parts of the SAME colour: their texture is laid
    # out differently on each part. Only plain untextured looks can safely share a plane.
    PLAIN = ('SmoothPlastic', 'Plastic', 'Neon', 'Fabric', 'Slate', 'Wet', 'WetGloss', None)
    look = lambda p: (tuple(p.get('color') or ()), p.get('mat'), p.get('transp', 0)) if p.get('mat') in PLAIN else ('textured', id(p))
    total = 0
    for _ in range(passes):
        buckets = defaultdict(list)
        for i, p in enumerate(parts):
            if p.get('shape', 'Block') not in ('Block', 'Cylinder') or p.get('name') == 'Baseplate':
                continue
            for f in _faces(i, p):
                xs, ys, zs = zip(*[q.tolist() for q in f['quad']])
                f['bb'] = (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))
                if floor and f['n'][1] < -0.9 and max(q[1] for q in f['quad']) < 0.85:
                    continue                      # undersides at floor level: never seen
                key = tuple(np.round(f['n'] * 40).astype(int))
                buckets[(key, round(f['d'] / 0.01))].append(f)
        grow = {}
        for (key, db), lst in buckets.items():
            cand = lst + buckets.get((key, db + 1), [])
            for f in lst:
                fb = f['bb']
                for k, g in enumerate(cand):
                    if g['i'] <= f['i'] and k < len(lst):
                        continue
                    gb = g['bb']                      # boxes apart: they cannot overlap (cheap test first)
                    if fb[0] > gb[1] + 0.02 or gb[0] > fb[1] + 0.02 or fb[2] > gb[3] + 0.02 or gb[2] > fb[3] + 0.02 or fb[4] > gb[5] + 0.02 or gb[4] > fb[5] + 0.02:
                        continue
                    if g['i'] == f['i'] or abs(f['d'] - g['d']) > tol or f['n'] @ g['n'] < 0.9995:
                        continue
                    if look(parts[f['i']]) == look(parts[g['i']]):
                        continue
                    if _overlap(f, g) < min_area:
                        continue
                    small = f if f['area'] <= g['area'] else g
                    grow[(small['i'], small['ax'], small['sg'])] = small['n']
        if not grow:
            break
        for (i, ax, sg), n in grow.items():
            p = parts[i]
            size = list(p['size']); size[ax] += step; p['size'] = [round(v, 4) for v in size]
            p['pos'] = [round(v, 4) for v in (np.array(p['pos'], float) + n * step / 2)]
        total += len(grow)
    if verbose:
        print(f'z-fighting fix: pushed out {total} faces')
    return total
