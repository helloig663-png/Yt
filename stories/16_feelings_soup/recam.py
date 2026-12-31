"""change the camera of shots in plan.py: recam({'S05': '((cam0),(look0),(cam1),(look1),(fov0,fov1))', ...}) - used while checking the sheets"""
import re
P = 'stories/16_feelings_soup/plan.py'


def recam(d):
    t = open(P).read().split('\n')
    for n, (c0, l0, c1, l1, fov) in d.items():
        k = [i for i, l in enumerate(t) if re.match(r"shot\(['\"]" + n + r" ", l)]; assert len(k) == 1, (n, k); l = t[k[0]]
        a, b = l.index('cam('), l.index('fov='); e = re.match(r'fov=\([^)]*\)', l[b:]).end(); s = lambda q: q if isinstance(q, str) else str(list(q))
        t[k[0]] = l[:a] + f'cam({s(c0)}, {s(l0)}), cam({s(c1)}, {s(l1)}), fov={fov}' + l[b + e:]
    open(P, 'w').write('\n'.join(t))


def sub(*pairs):
    t = open(P).read()
    for a, b in pairs:
        assert t.count(a) == 1, (t.count(a), a[:120]); t = t.replace(a, b)
    open(P, 'w').write(t)
