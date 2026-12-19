"""Floating-hair check: every lock's root, middle and tip must sit on the head or on a solid hair volume of the same style.

usage: python3 tools/qa_hair.py <style> [<style> ...] [--tol 0.08]
Supports: the head (cylinder r 0.6, y -0.6..0.6, rounded top) and every 'ball' piece of the style (ellipsoids).
A lock whose ROOT is more than tol from a support is floating (it is not attached to anything). Its middle point must be
within 2*tol (a lock lies ON the hair, it may not stand off it), and its tip within 3*tol (tips may lift a little).
Prints the offenders; exit code 1 if any.
"""
import json
import math
import os
import sys

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')


def rot_m(r):
    x, y, z = [math.radians(v) for v in r]
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rx @ Ry @ Rz       # three.js 'XYZ'


def dist_head(p):
    r = math.hypot(p[0], p[2])
    dy = max(0.0, abs(p[1]) - 0.6)
    dr = max(0.0, r - 0.6)
    return math.hypot(dr, dy)


def dist_ball(p, b):
    c = np.array(b['pos'], float)
    R = rot_m(b.get('rot', [0, 0, 0]))
    q = R.T @ (np.array(p) - c)
    s = np.array(b['size'], float) / 2
    k = np.linalg.norm(q / s)
    if k <= 1:
        return 0.0
    return float(np.linalg.norm(q) * (1 - 1 / k))   # approx. distance to the ellipsoid surface


def check(style, pieces, tol):
    balls = [b for b in pieces if b.get('shape') == 'ball']
    bad = []
    for i, p in enumerate(pieces):
        if p.get('shape') != 'lock':
            continue
        R = rot_m(p.get('rot', [0, 0, 0]))
        d = R[:, 1]
        o = R[:, 2]
        L = p['size'][1]
        c = np.array(p['pos'], float)
        root, tip = c - d * L / 2, c + d * L / 2
        mid = c + o * p.get('bend', 0.22) * L * 0.25          # the curl pushes the middle outward
        ds = [min([dist_head(q)] + [dist_ball(q, b) for b in balls]) for q in (root, mid, tip)]
        if ds[0] > tol or ds[1] > 2 * tol or ds[2] > 3 * tol:
            bad.append((i, [round(v, 2) for v in ds], [round(v, 2) for v in root], [round(v, 2) for v in tip]))
    return bad


def main():
    args = sys.argv[1:]
    tol = float(args[args.index('--tol') + 1]) if '--tol' in args else 0.08
    names = [a for a in args if not a.startswith('--') and not a.replace('.', '').isdigit()]
    H = json.load(open(os.path.join(ROOT, 'shared', 'hair.json')))
    total = 0
    for n in names:
        bad = check(n, H[n], tol)
        total += len(bad)
        locks = sum(1 for p in H[n] if p.get('shape') == 'lock')
        print(f'{n}: {len(bad)} floating of {locks} locks')
        for i, ds, r, t in bad[:12]:
            print(f'   #{i} gap root/mid/tip {ds}  root {r}  tip {t}')
    sys.exit(1 if total else 0)


if __name__ == '__main__':
    main()
