"""Sculpting with distance fields: hoods, masks, antlers, cloaks and other smooth one-piece shapes for characters (the same idea as tools/hair_sculpt.py,
but for any shape). A shape is a function p (N, 3) -> signed distance; combine the helpers below, then

    piece(fn, lo, hi, res, c)   # -> {"shape": "mesh", ...}: save({name: [pieces]}) -> shared/sculpt.json; used as spec.hair = name, or by reference
                                #    from an actor layer: {on: 'torso', shape: 'mesh', ref: name, refI: 0, baked: True, size: [1, 1, 1], pos: [0, 0, 0], c: [r, g, b]}

Shade is baked per vertex: soft occlusion in folds and corners, times tone(p, n) for painted detail (cracks, wood grain, dirt). Front = -Z, studs.
Head: cylinder r 0.6, y -0.6..0.6. Torso: 2 x 2 x 1, y -1..1 (the head's centre is at torso y 1.62)."""
import base64
import json
import os

import numpy as np
from skimage.measure import marching_cubes

V = lambda *a: np.array(a, float)
norm = lambda q: np.sqrt((q * q).sum(-1))


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def ellipsoid(p, c, r):
    q = (p - V(*c)) / V(*r)
    k1, k2 = norm(q), norm(q / V(*r))
    return k1 * (k1 - 1) / (k2 + 1e-9)


def capsule(p, a, b, ra, rb=None):
    """a rounded rod from a to b, its radius running from ra to rb"""
    a, b = V(*a), V(*b)
    ba = b - a
    t = np.clip(((p - a) @ ba) / (ba @ ba), 0, 1)
    return norm(p - (a + t[:, None] * ba)) - (ra + ((ra if rb is None else rb) - ra) * t)


def box(p, c, r, e=0.02):
    """a block with half sizes r and rounded edges e"""
    q = np.abs(p - V(*c)) - (V(*r) - e)
    return norm(np.maximum(q, 0)) + np.minimum(q.max(-1), 0) - e


def turn(p, c, rx=0, ry=0, rz=0):
    """the points seen from a shape that is rotated by (rx, ry, rz) degrees about c"""
    q = p - V(*c)
    for ax, d in ((0, rx), (1, ry), (2, rz)):
        if d:
            a, (i, j) = np.radians(-d), ((1, 2), (2, 0), (0, 1))[ax]
            u, v = q[:, i] * np.cos(a) - q[:, j] * np.sin(a), q[:, i] * np.sin(a) + q[:, j] * np.cos(a)
            q = q.copy(); q[:, i], q[:, j] = u, v
    return q + V(*c)


def path(p, pts, radii, k=0.03):
    """a bent rod through pts (antlers, straps, roots), smoothly joined"""
    d = None
    for i in range(len(pts) - 1):
        e = capsule(p, pts[i], pts[i + 1], radii[i], radii[i + 1])
        d = e if d is None else smin(d, e, k)
    return d


def noise(p, f=1.0, seed=0):
    """cheap smooth 3D noise, about -1..1"""
    q, out = p * f, 0.0
    for k, a in enumerate((0.6, 0.3, 0.15)):
        s = 1.9 ** k
        out = out + a * (np.sin(q[:, 0] * s * 1.7 + seed + 2.1 * np.sin(q[:, 1] * s * 1.3 + seed * 1.7)) * np.sin(q[:, 1] * s * 1.9 + 1.3 * np.sin(q[:, 2] * s * 1.6 + seed)) + 0.6 * np.sin(q[:, 2] * s * 2.1 + 1.7 * np.sin(q[:, 0] * s * 1.1 + seed * 0.6)))
    return out


def piece(fn, lo, hi, res=0.02, c=(200, 200, 200), tone=None, ao=(0.04, 0.1, 0.22), smallest=60, **kw):
    lo, hi = V(*lo), V(*hi)
    ax = [np.arange(lo[k], hi[k] + res, res) for k in range(3)]
    G = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3)
    D = np.concatenate([fn(q) for q in np.array_split(G, max(1, len(G) // 300000))]).reshape([len(a) for a in ax])
    v, f, _, _ = marching_cubes(D, 0.0, spacing=(res,) * 3)
    v = v + lo
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    g = connected_components(coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), shape=(len(v),) * 2), directed=False)[1]
    cnt = np.bincount(g[f[:, 0]], minlength=g.max() + 1)
    f = f[cnt[g[f[:, 0]]] > smallest]                                                   # no loose crumbs
    used = np.unique(f); remap = np.zeros(len(v), int); remap[used] = np.arange(len(used)); v, f = v[used], remap[f]
    e = res * 0.3
    n = np.stack([fn(v + np.eye(3)[k] * e) - fn(v - np.eye(3)[k] * e) for k in range(3)], -1)
    n /= norm(n)[:, None] + 1e-9
    fn_ = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    if (fn_ * n[f[:, 0]]).sum() < 0:
        f = f[:, ::-1]
    s = np.ones(len(v))
    for h in ao:
        s *= 0.55 + 0.45 * np.clip(fn(v + n * h) / h, 0, 1)
    s = 0.5 + 0.56 * s
    if tone is not None:
        s = s * tone(v, n)
    b = lambda A, ty: base64.b64encode(np.ascontiguousarray(A.astype(ty)).tobytes()).decode()
    assert np.abs(v).max() < 4.09, 'a sculpted piece must stay within 4 studs of its part'
    print(f'  {len(v)} verts, {len(f)} tris')
    return {'shape': 'mesh', 'size': [1, 1, 1], 'pos': [0, 0, 0], 'c': c if isinstance(c, str) else list(c), 'plain': True, 'verts': len(v), 'v': b(np.round(v * 8000), '<i2'), 'n': b(np.round(n * 127), 'i1'),
            'uv': b(np.round((np.stack([v[:, 0] + v[:, 2], v[:, 1]], -1) % 8.0) * 4000), '<u2'), 's': b(np.clip(s * 200, 0, 255), 'u1'), 'i': b(f, '<u4'), **kw}


def facets(tris, shade, c=(200, 200, 200), **kw):
    """a piece from flat-shaded triangles (crystal folds, chipped stone): tris (T, 3, 3) wound counter-clockwise seen from outside, shade (T,) or (T, 3), 1 = the plain colour"""
    tris = np.asarray(tris, float)
    v = tris.reshape(-1, 3)
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]); n /= norm(n)[:, None] + 1e-9
    n = np.repeat(n, 3, 0)
    s = np.asarray(shade, float); s = np.repeat(s, 3) if s.ndim == 1 else s.reshape(-1)
    assert np.abs(v).max() < 4.09, 'a sculpted piece must stay within 4 studs of its part'
    b = lambda A, ty: base64.b64encode(np.ascontiguousarray(A.astype(ty)).tobytes()).decode()
    print(f'  {len(v)} verts, {len(tris)} flat tris')
    return {'shape': 'mesh', 'size': [1, 1, 1], 'pos': [0, 0, 0], 'c': list(c), 'plain': True, 'verts': len(v), 'v': b(np.round(v * 8000), '<i2'), 'n': b(np.round(n * 127), 'i1'),
            'uv': b(np.round((np.stack([v[:, 0] + v[:, 2], v[:, 1]], -1) % 8.0) * 4000), '<u2'), 's': b(np.clip(s * 200, 0, 255), 'u1'), 'i': b(np.arange(len(v)), '<u4'), **kw}


SCULPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'shared', 'sculpt.json')


def compact(q):
    """the triangle list in 16 bits when the mesh is small enough: half the size"""
    if q.get('shape') == 'mesh' and not q.get('i16') and q['verts'] < 65536:
        q = dict(q, i=base64.b64encode(np.frombuffer(base64.b64decode(q['i']), '<u4').astype('<u2').tobytes()).decode(), i16=True)
    return q


def save(styles, file='sculpt.json'):
    """file: 'sculpt.json' = characters and what they wear; 'sculpt_sets.json' = places and big props (two files, so neither gets near GitHub's 100 MB limit)"""
    f = os.path.join(os.path.dirname(SCULPT), file)
    H = json.load(open(f)) if os.path.exists(f) else {}
    H.update({k: [compact(q) for q in v] for k, v in styles.items()})
    json.dump(H, open(f, 'w'), separators=(',', ':'))
    print('sculpted:', ', '.join(styles), '| shared/' + file, round(os.path.getsize(f) / 1e6, 1), 'MB')
