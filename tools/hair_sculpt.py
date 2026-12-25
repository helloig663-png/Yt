"""Sculpted hair: every style is ONE smooth mesh per colour, like Roblox catalog hair (not a pile of balls and spikes).

How it works: each chunk of hair is a flat, tapered ribbon-clump swept along a curve that hugs the scalp. All chunks are signed
distance fields, melted together with a small smooth-min (chunks flow into each other but keep a soft groove between them), then
meshed with marching cubes. Shade (dark roots and grooves, lighter ends) and combed-strand UVs are baked per vertex.

    S = Sculpt()
    S.cap(hairline)                      # close-cropped layer: hairline(angle_deg) -> height the hair starts at
    S.clump([p0, p1, p2...], w, th, off) # p = (angle, height, extra radius) round the head, or ('xyz', x, y, z) in free space
    piece = S.piece('hair')              # -> {"shape": "mesh", ...} for shared/hair.json (needs numpy, scipy, scikit-image)

Head: cylinder r 0.6, y -0.6..0.6, rounded edges 0.22, front = -Z, angle 0 = front, +90 = its right (+X). Brows are at y ~0.3.
"""
import base64
import json
import math
import os

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from skimage.measure import marching_cubes

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'shared', 'hair.json')
R, HH, B = 0.6, 0.6, 0.22


def head_sdf(p, low=-HH):
    """distance to the head (low < -0.6 stretches it downwards, so long hair keeps hanging straight)"""
    q = np.hypot(p[..., 0], p[..., 2]) - (R - B)
    c, h = (HH + low) / 2, (HH - low) / 2
    y = np.abs(p[..., 1] - c) - (h - B)
    return np.hypot(np.maximum(q, 0), np.maximum(y, 0)) + np.minimum(np.maximum(q, y), 0) - B


def head_normal(p, low=-HH):
    e = 1e-3
    g = np.stack([head_sdf(p + np.eye(3)[k] * e, low) - head_sdf(p - np.eye(3)[k] * e, low) for k in range(3)], -1)
    return g / (np.linalg.norm(g, axis=-1, keepdims=True) + 1e-9)


def polar(a, y, r):
    return np.array([math.sin(math.radians(a)) * r, y, -math.cos(math.radians(a)) * r])


def curve(pts, n):
    """Catmull-Rom through the control points, evenly spaced"""
    P = np.array(pts, float)
    if len(P) == 2:
        fine = P[0] + (P[1] - P[0]) * np.linspace(0, 1, 60)[:, None]
    else:
        Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
        fine = []
        for i in range(1, len(Q) - 2):
            t = np.linspace(0, 1, 40, endpoint=i == len(Q) - 3)[:, None]
            a, b, c, d = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]
            fine.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
        fine = np.vstack(fine)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))]
    u = np.linspace(0, s[-1], n)
    return np.stack([np.interp(u, s, fine[:, k]) for k in range(3)], -1), s[-1]


class Sculpt:
    def __init__(self, res=0.022, k=0.022, seed=3):
        self.res, self.k, self.items, self.rng = res, k, [], np.random.default_rng(seed)

    # ------------------------------------------------------------ building blocks
    def clump(self, pts, w=0.16, th=0.07, off=(0.03, 0.07, 0.04), hug=True, tip=0.15, root=0.7, belly=0.35, ridges=2, groove=0.09,
              tone=None, out=None, low=-3.0, twist=0.0, flat=None, sharp=0):
        """a tapered chunk of hair. w / th = half width / half thickness at its widest; off = height over the scalp along its length;
        hug = project the curve on the scalp; tip / root = width there as a fraction of w; belly = where it is widest (0..1);
        out = fixed outward direction (free-hanging chunks); sharp = 1..2: the lock runs out to a point (smaller = thinner) instead of a rounded end"""
        xyz = [np.array(p[1:], float) if p[0] == 'xyz' else polar(p[0], p[1], R + (p[2] if len(p) > 2 else 0)) for p in pts]
        n = max(10, int(sum(np.linalg.norm(xyz[i + 1] - xyz[i]) for i in range(len(xyz) - 1)) / 0.05))
        c, L = curve(xyz, n)
        t = np.linspace(0, 1, n)
        if hug:
            o = np.interp(t, np.linspace(0, 1, len(off)), off)
            o = gaussian_filter1d(o, max(1, n / 10), mode='nearest')
            for _ in range(4):
                c = c - head_normal(c, low) * (head_sdf(c, low) - o)[:, None]
        N = np.tile(np.array(out, float), (n, 1)) if out is not None else head_normal(c, low)
        T_ = np.gradient(c, axis=0)
        T_ /= np.linalg.norm(T_, axis=1, keepdims=True) + 1e-9
        N = N - (N * T_).sum(1, keepdims=True) * T_
        ln = np.linalg.norm(N, axis=1)
        ok = np.flatnonzero(ln > 0.3)                                           # where the chunk runs along 'out' the frame is undefined:
        if len(ok) < n:                                                         # borrow it from the neighbours (else: thin spikes)
            src = N[ok] / ln[ok, None] if len(ok) else np.tile([[0.31, 0.2, 0.93]], (1, 1))
            N = src[np.abs(np.arange(n)[:, None] - (ok if len(ok) else np.zeros(1, int))[None]).argmin(1)]
            N = N - (N * T_).sum(1, keepdims=True) * T_
        N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
        for i in range(1, n):                                                   # never flip from one point to the next (a flip = a spike)
            if N[i] @ N[i - 1] < 0:
                N[i] = -N[i]
        N = gaussian_filter1d(N, 1.0, axis=0, mode='nearest')
        N = N - (N * T_).sum(1, keepdims=True) * T_
        N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
        S = np.cross(T_, N)
        if twist:
            a = np.radians(twist) * t
            N, S = N * np.cos(a)[:, None] + S * np.sin(a)[:, None], S * np.cos(a)[:, None] - N * np.sin(a)[:, None]
        up = np.clip(t / belly, 0, 1)
        dn = np.clip((t - belly) / (1 - belly), 0, 1)
        prof = np.where(t < belly, root + (1 - root) * np.sin(up * math.pi / 2), tip + (1 - tip) * (np.clip(1 - dn ** sharp, 0, 1) if sharp else np.sqrt(np.clip(1 - dn ** 2.2, 0, 1))))
        self.items.append(dict(c=c, S=S, N=N, T=T_, w=w * prof, th=th * (0.45 + 0.55 * prof), L=L, ridges=ridges, groove=groove,
                               tone=float(self.rng.uniform(0.93, 1.07)) if tone is None else tone, id=len(self.items)))
        return self

    def cap(self, line, th=0.035, soft=0.05, top=None, tone=0.86):
        """a close-cropped layer on the scalp above the hairline line(angle) (fades, sides, and the base under the chunks)"""
        self.items.append(dict(cap=line, th=th, soft=soft, tone=tone, id=len(self.items)))
        return self

    def blob(self, pos, size, tone=0.85, k=None):
        """a hidden or soft ellipsoid volume (the body under a bunch)"""
        self.items.append(dict(blob=np.array(pos, float), r=np.array(size, float) / 2, tone=tone, id=len(self.items)))
        return self

    # ------------------------------------------------------------ field
    def _clump_field(self, it, p):
        """(distance, across -1..1, along 0..1) of points p (N,3) to a swept elliptical ribbon"""
        c, T_ = it['c'], it['T']
        best, aa, tt = np.full(len(p), 9.0), np.zeros(len(p)), np.zeros(len(p))
        n = len(c)
        d2 = ((p[:, None, :] - c[None]) ** 2).sum(-1) if len(p) * n < 6e7 else None
        idx = np.concatenate([((q[:, None, :] - c[None]) ** 2).sum(-1).argmin(1) for q in np.array_split(p, max(1, len(p) * n // 20000000 + 1))]) if d2 is None else d2.argmin(1)
        rel = p - c[idx]
        step = it['L'] / (n - 1)
        s = np.clip((rel * T_[idx]).sum(1) / step, -1, 1)
        f = np.clip(idx + s, 0, n - 1)
        i0 = np.minimum(f.astype(int), n - 2)
        u = (f - i0)[:, None]
        lerp = lambda A: A[i0] * (1 - u) + A[i0 + 1] * u if A.ndim == 2 else A[i0] * (1 - u[:, 0]) + A[i0 + 1] * u[:, 0]
        rel = p - lerp(c)
        t_ = lerp(T_); t_ /= np.linalg.norm(t_, axis=1, keepdims=True) + 1e-9
        s_ = lerp(it['S']); s_ -= (s_ * t_).sum(1, keepdims=True) * t_; s_ /= np.linalg.norm(s_, axis=1, keepdims=True) + 1e-9
        a, b, g = (rel * s_).sum(1), (rel * np.cross(s_, t_)).sum(1), (rel * t_).sum(1)      # a true right-angled frame everywhere
        w, h = lerp(it['w']), lerp(it['th'])
        x = np.stack([a / w, b / h, g / np.minimum(w, h * 1.6)], -1)          # rounded ends
        k1 = np.linalg.norm(x, axis=1)
        k2 = np.linalg.norm(np.stack([a / w ** 2, b / h ** 2, g / np.minimum(w, h * 1.6) ** 2], -1), axis=1)
        d = np.where(k1 > 1e-6, k1 * (k1 - 1) / (k2 + 1e-9), -np.minimum(w, h))
        across = np.clip(a / w, -1.2, 1.2)
        if it['ridges']:                                                       # soft combed grooves running down the chunk
            d = d + it['groove'] * h * (0.5 - 0.5 * np.cos(across * math.pi * it['ridges'] * 2)) * (np.abs(across) < 0.98)
        return d, across, f / (n - 1)

    def field(self, p, attrs=False):
        D = np.full(len(p), 9.0)
        near = np.full(len(p), 9.0)
        tone, uv = np.ones(len(p)), np.zeros((len(p), 2))
        hd = head_sdf(p)
        ang = np.degrees(np.arctan2(p[:, 0], -p[:, 2]))
        for it in self.items:
            if 'cap' in it:
                line = np.array([it['cap'](a) for a in np.arange(-180, 181, 3)])
                y0 = np.interp(ang, np.arange(-180, 181, 3), line)
                d = np.maximum(hd - it['th'], (y0 - p[:, 1]) * 0.9)              # the cropped layer, cut at the hairline
                d = np.maximum(d, -(hd + 0.08))
                m = np.arange(len(p)); a, t = ang / 26.0, 0.5 - p[:, 1] * 0.6
            elif 'blob' in it:
                q = (p - it['blob']) / it['r']
                k1, k2 = np.linalg.norm(q, axis=1), np.linalg.norm(q / it['r'], axis=1)
                d = k1 * (k1 - 1) / (k2 + 1e-9)
                m = np.arange(len(p)); a, t = np.degrees(np.arctan2(q[:, 0], -q[:, 2])) / 26.0, 0.5 - q[:, 1] * 0.5
            else:
                pad = it['w'].max() + 0.1
                lo, hi = it['c'].min(0) - pad, it['c'].max(0) + pad
                m = np.flatnonzero(((p > lo) & (p < hi)).all(1))
                if not len(m):
                    continue
                d, a, t = self._clump_field(it, p[m])
            if attrs:
                b = d < near[m]
                mb = m[b]
                near[mb] = d[b]
                tone[mb] = it['tone'] * ((0.8 + 0.3 * np.asarray(t)[b]) if 'c' in it else 0.92)
                uv[mb, 0], uv[mb, 1] = it['id'] * 0.37 + np.asarray(a)[b] * 0.22, np.asarray(t)[b] * it.get('L', 1.0) * 0.8
            k = self.k
            h = np.maximum(k - np.abs(D[m] - d), 0) / k
            D[m] = np.minimum(D[m], d) - h * h * k * 0.25
        return (D, tone, uv) if attrs else D

    # ------------------------------------------------------------ mesh
    def _outward(self, v, f, shell, g):
        """+1 if this marching-cubes winding gives solid (not hollow) closed chunks a positive volume"""
        t = v[f[g[f[:, 0]] == shell][:400]]
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        c = t.mean(1)
        return 1.0 if (self.field(c + n * 0.01) - self.field(c - n * 0.01)).sum() > 0 else -1.0

    def mesh(self):
        lo, hi = np.array([9.0] * 3), np.array([-9.0] * 3)
        for it in self.items:
            if 'cap' in it:
                a, b = np.array([-0.75, -0.7, -0.75]), np.array([0.75, 0.75, 0.75])
            elif 'blob' in it:
                a, b = it['blob'] - it['r'], it['blob'] + it['r']
            else:
                a, b = it['c'].min(0) - it['w'].max(), it['c'].max(0) + it['w'].max()
            lo, hi = np.minimum(lo, a), np.maximum(hi, b)
        lo, hi, r = lo - 0.08, hi + 0.08, self.res
        ax = [np.arange(lo[k], hi[k], r) for k in range(3)]
        G = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3)
        D = np.concatenate([self.field(q) for q in np.array_split(G, max(1, len(G) // 400000))]).reshape([len(a) for a in ax])
        v, f, _, _ = marching_cubes(D, 0.0, spacing=(r, r, r))
        v = v + np.array([a[0] for a in ax])
        f = f[~(head_sdf(v)[f] < -0.035).all(1)]
        g = connected_components(coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), shape=(len(v),) * 2), directed=False)[1]
        big = np.bincount(g[f[:, 0]], minlength=g.max() + 1)
        f = f[big[g[f[:, 0]]] > 150]                                           # no loose crumbs
        q = v[f] - v.mean(0)
        vol = np.bincount(g[f[:, 0]], weights=(q[:, 0] * np.cross(q[:, 1], q[:, 2])).sum(1), minlength=g.max() + 1)
        shell = np.bincount(g[f[:, 0]], minlength=g.max() + 1).argmax()
        open_ = np.zeros(g.max() + 1, bool)                                    # an air pocket sealed inside the hair: inside-out next to the shell
        e_ = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1)
        ue, cnt = np.unique(e_, axis=0, return_counts=True)
        open_[g[ue[cnt == 1][:, 0]]] = True
        lab = g[f[:, 0]]
        f = f[(lab == shell) | open_[lab] | (np.sign(vol[lab]) == np.sign(self._outward(v, f, shell, g)))]                               # what's buried in the head is never seen
        used = np.unique(f)
        remap = np.zeros(len(v), int); remap[used] = np.arange(len(used))
        v, f = v[used], remap[f]
        e = 0.006
        n = np.stack([self.field(v + np.eye(3)[k] * e) - self.field(v - np.eye(3)[k] * e) for k in range(3)], -1)
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
        if (fn * n[f[:, 0]]).sum() < 0:
            f = f[:, ::-1]
        _, tone, uv = self.field(v, attrs=True)
        ao = np.ones(len(v))
        for h_ in (0.04, 0.09):                                                # soft shading in the grooves and under overhangs
            q = v + n * h_
            ao *= 0.5 + 0.5 * np.clip(np.minimum(self.field(q), head_sdf(q)) / h_, 0, 1)
        return v, n, uv, np.clip(tone * (0.42 + 0.62 * ao), 0, 1.2), f

    def piece(self, c='hair', plain=False):
        v, n, uv, s, f = self.mesh()
        b = lambda A, ty: base64.b64encode(np.ascontiguousarray(A.astype(ty)).tobytes()).decode()
        d = {'shape': 'mesh', 'size': [1, 1, 1], 'pos': [0, 0, 0], 'c': c, 'verts': len(v), 'v': b(np.round(v * 8000), '<i2'), 'n': b(np.round(n * 127), 'i1'),
             'uv': b(np.round((uv % 8.0) * 4000), '<u2'), 's': b(np.clip(s * 200, 0, 255), 'u1'), 'i': b(f, '<u4')}
        if plain:
            d['plain'] = True
        print(f'  {c}: {len(v)} verts, {len(f)} tris')
        return d


def save(styles):
    hair = json.load(open(PATH))
    hair.update(styles)
    json.dump(hair, open(PATH, 'w'), indent=1)
    print('hair styles:', ', '.join(styles))
