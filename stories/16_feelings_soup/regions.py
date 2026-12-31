"""Four maps in one story: every shot says where it is (shot(..., reg='school' | 'ward' | 'home' | 'town')); each renderer loads one map and only the actors of its shots.
from regions import group, write"""
import json

MAPS = {'school': 'soup_school', 'ward': 'soup_hospital', 'home': 'soup_home', 'town': 'soup_town'}
region = lambda shot: shot.get('reg', 'school')


def group(story):
    g = {}
    for s in story['shots']:
        g.setdefault(region(s), []).append(s)
    return g


def write(story, r, path, shots, **kw):
    """the story for one region: its map, and only the actors that are on stage during its shots"""
    s = dict(story, map=MAPS[r], **kw); who = set()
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
