"""hair.json: where the thin webs between two strands got a normal that points into the hair (black nicks in close-ups), take the normal of the real surface instead.   fix_normals.py finch_mane mom_star"""
import base64, json, sys
import numpy as np
H = json.load(open('shared/hair.json'))
for name in sys.argv[1:]:
    for p in H[name]:
        if p.get('shape') != 'mesh':
            continue
        d = lambda k, t: np.frombuffer(base64.b64decode(p[k]), t)
        v = d('v', np.int16).reshape(-1, 3) / 8000; n = d('n', np.int8).reshape(-1, 3) / 127; f = d('i', np.uint16 if p.get('i16') else np.uint32).reshape(-1, 3); s = d('s', np.uint8).astype(float)
        g = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); w = np.unique(np.round(v, 4), axis=0, return_inverse=True)[1].ravel()
        N = np.zeros((w.max() + 1, 3)); [np.add.at(N, w[f[:, k]], g) for k in range(3)]; N = N[w]; L = np.linalg.norm(N, axis=1, keepdims=True); N = np.where(L > 1e-12, N / np.maximum(L, 1e-12), n)
        bad = (n * N).sum(1) < 0.5; n = np.where(bad[:, None], N, n); s = np.where(bad, np.maximum(s, np.median(s) * 0.85), s)
        if name == 'finch_mane' and p is H[name][0]:                                              # the ends of his outer waves stuck out as a little square tab: pressed back in, lit like the hair round them
            m = (v[:, 1] > 0.6) & (v[:, 1] < 0.86) & (np.abs(v[:, 0]) > 0.58) & (v[:, 2] > -0.55) & (v[:, 2] < 0.15); sg = np.sign(v[:, 0]); v = v.copy(); v[m, 0] = sg[m] * (0.58 + 0.15 * (np.abs(v[m, 0]) - 0.58))
            n[m] = n[m] * 0.25 + np.stack([sg[m] * 0.8, np.full(m.sum(), 0.6), np.full(m.sum(), -0.25)], 1) * 0.75; n[m] /= np.linalg.norm(n[m], axis=1, keepdims=True); s[m] = np.maximum(s[m], np.median(s)); p['v'] = base64.b64encode(np.round(v * 8000).astype(np.int16).tobytes()).decode()
        p['n'] = base64.b64encode(np.clip(np.round(n * 127), -127, 127).astype(np.int8).tobytes()).decode(); p['s'] = base64.b64encode(s.astype(np.uint8).tobytes()).decode(); print(name, 'normals fixed:', int(bad.sum()), 'of', len(n))
json.dump(H, open('shared/hair.json', 'w'), indent=1)
