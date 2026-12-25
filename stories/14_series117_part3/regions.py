"""One place at a time: cuts the big map (and the story) into regions, so a renderer only loads what its shots can see. Same picture, a fraction of the loading time and memory.
usage (repo root): python3 stories/14_series117_part3/regions.py            -> shared/maps/_p3_r_<region>.json (after sets.py)
from regions import group: group(story) -> {region: [shot, ...]};  write(story, region, path, frame=...) -> a story file for that region"""
import json
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
#          x0    x1    z0    z1     (a camera in the box films that region; parts are kept inside 'see' when it is given: what can be seen from there)
BOX = {'front': (-100, 120, -200, 76), 'back': (-100, 120, 76, 330), 'stones': (-90, 90, -440, -200), 'greathall': (380, 470, -60, 70), 'training': (500, 620, -60, 60),
       'hallway': (-345, -240, -60, 60), 'tower': (-520, -430, -45, 45), 'stars': (-880, -520, -170, 170)}
SEE = {'front': (-110, 130, -200, 136), 'back': (-110, 130, 60, 340)}
inside = lambda b, x, z: b[0] <= x <= b[1] and b[2] <= z <= b[3]


def triple(v):
    """the first [x, y, z] in a nest of lists"""
    if isinstance(v, list) and len(v) >= 3 and all(isinstance(q, (int, float)) for q in v[:3]):
        return v
    if isinstance(v, list):
        for q in v:
            r = triple(q)
            if r:
                return r


def spot(f):
    if 'area' in f:
        a = f['area']; return (a[0] + a[1]) / 2, (a[2] + a[3]) / 2
    if 'at' in f and len(f['at']) == 2:
        return f['at']
    for k in ('trees', 'lumps', 'at', *f):
        if k in f and k not in ('colors', 'color', 'cols', 'bark'):
            r = triple(f[k])
            if r:
                return r[0], r[2]
    raise KeyError(list(f))


def maps():
    m = json.load(open(os.path.join(ROOT, 'shared', 'maps', 'academy3.json'))); out = {}
    for r, b in BOX.items():
        b = SEE.get(r, b); q = dict(m)
        q['parts'] = [p for p in m['parts'] if p.get('name') == 'Baseplate' or inside(b, p['pos'][0], p['pos'][2]) or (p.get('shape') == 'Terrain' and inside((b[0] - 60, b[1] + 60, b[2] - 60, b[3] + 60), p['pos'][0], p['pos'][2]))]
        q['foliage'] = [f for f in m['foliage'] if inside(b, *spot(f))]
        q['particles'] = [e for e in m['particles'] if inside(b, e['at'][0], e['at'][2])]
        q['ambient'] = [e for e in m['ambient'] if inside(b, *((e['center'][0], e['center'][2]) if 'center' in e else (e['at'][0], e['at'][2])))]
        q['spin'] = [e for e in m['spin'] if inside(b, e['center'][0], e['center'][2])]
        json.dump(q, open(os.path.join(ROOT, 'shared', 'maps', f'_p3_r_{r}.json'), 'w'), separators=(',', ':')); out[r] = len(q['parts'])
    print('regions:', out, 'of', len(m['parts']))


def region(shot):
    x, _, z = shot['from']['pos']
    for r, b in BOX.items():
        if inside(b, x, z):
            return r
    raise KeyError((shot['id'], x, z))


def group(story):
    g = {}
    for s in story['shots']:
        g.setdefault(region(s), []).append(s)
    return g


def write(story, r, path, shots, **kw):
    """the story for one region: its map, and only the actors that are on stage during its shots"""
    s = dict(story, map=f'_p3_r_{r}', **kw); who = set()
    P = {}
    for a in story['actions']:
        if a['a'] == 'place' and 'actor' in a:
            P.setdefault(a['actor'], []).append((a['t'], a['pos'][0] < 1900))
    for sh in shots:
        t0, t1 = sh['t'], sh['t'] + sh['d']
        for w, q in P.items():
            on = [v for t, v in q if t <= t0 + 0.05][-1:]
            if (on and on[0]) or any(v and t0 <= t <= t1 for t, v in q):
                who.add(w)
    who = who or {next(iter(story['actors']))}
    s['actors'] = {k: v for k, v in story['actors'].items() if k in who}
    s['actions'] = [a for a in story['actions'] if a.get('actor') is None or a['actor'] in who]
    s['actions'] = [a for a in s['actions'] if not any(isinstance(a.get(k), dict) and (a[k].get('actor') or a[k].get('head') or next(iter(who))) not in who for k in ('at', 'to'))]
    bad = {a['prop'] for a in story['actions'] if a['a'] == 'attach' and a.get('actor') not in who}
    s['actions'] = [a for a in s['actions'] if not (a.get('a') == 'attach' and a.get('actor') not in who)]
    json.dump(s, open(path, 'w')); return len(who)


if __name__ == '__main__':
    maps()
