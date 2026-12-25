"""Series 117 Part 3: builds the map 'academy3' = the places of Parts 1-2 this episode needs + the new sets.
usage (repo root):  python3 stories/14_series117_part3/sets.py            -> shared/maps/academy3.json (everything)
                    python3 stories/14_series117_part3/sets.py old        -> shared/maps/_p3_old.json     only the old places      (quick looks: tools/look_at.py --map _p3_old)
                    python3 stories/14_series117_part3/sets.py tower ...  -> shared/maps/_p3_tower.json   only these new sets
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
for q in (HERE, os.path.join(ROOT, 'tools')):
    sys.path.insert(0, q)
from look_kit import Kit  # noqa: E402

# the old places that stay: everything else is dropped, so the map is lighter than Part 2's
KEEP = {'courtyard + castle': (-100, 120, -62, 112), 'arena': (-100, 120, -180, -62), 'great hall': (380, 460, -60, 60), 'hallway': (-345, -240, -60, 60), 'classroom': (-430, -345, -40, 40), 'erudition tower': (-520, -430, -60, 60), 'star sky': (-880, -545, -170, 170)}
KEEP_AS = {'court': 'courtyard + castle', 'hall': 'great hall', 'hallway': 'hallway', 'star': 'star sky'}                    # quick maps of one old place
inside = lambda x, z: any(a <= x <= b and c <= z <= d for a, b, c, d in KEEP.values())


def spot(f):
    if f.get('lumps'):
        return f['lumps'][0][0], f['lumps'][0][2]
    if 'at' in f:
        return f['at'][0], f['at'][-1]
    if 'area' in f:
        a = f['area']; return (a[0] + a[1]) / 2, (a[2] + a[3]) / 2
    q = (f.get('leaves') or f.get('stems'))[0]
    return q[0], q[2]


def old_places(only=None):
    global inside
    if only:
        a, b, c, d = KEEP[only]
        inside = lambda x, z: a <= x <= b and c <= z <= d
    m = json.load(open(os.path.join(ROOT, 'shared', 'maps', 'academy.json')))
    n = len(m['parts'])
    m['parts'] = [p for p in m['parts'] if p['name'] == 'Baseplate' or inside(p['pos'][0], p['pos'][2])]
    for p in list(m['parts']):                                                          # displacement mapping: the front of the castle, and the cobbles round the fountain
        if p['name'] == 'CastleMain':
            p.update(dmap=0.15, dstep=0.32)
        elif p['name'] == 'Courtyard':                                                  # cut into five, on the 8-stud grid of the stone pattern, so nobody sees the joints
            m['parts'].remove(p)
            for x0, x1, z0, z1 in ((-28, 28, -8, 48), (-60, -28, -12, 72), (28, 60, -12, 72), (-28, 28, -12, -8), (-28, 28, 48, 72)):
                m['parts'].append({**p, 'size': [x1 - x0, 0.4, z1 - z0], 'pos': [(x0 + x1) / 2, 0.0, (z0 + z1) / 2], **({'dmap': 0.095, 'dstep': 0.27} if z0 == -8 else {})})
    m['foliage'] = [f for f in m['foliage'] if inside(*spot(f))]
    m['particles'] = [e for e in m['particles'] if inside(e['at'][0], e['at'][2])]
    m['ambient'] = [e for e in m['ambient'] if inside(e['center'][0], e['center'][2])]
    m['spin'] = [e for e in m['spin'] if inside(e['center'][0], e['center'][2])]
    for f in m['foliage']:                                                              # the lawns get the new grass too
        if f['kind'] == 'grass':
            f.update(kind='meadow', density=2.4, h=0.5, wild=0.3, color=[96, 148, 58])
    print('old places:', n, '->', len(m['parts']), 'parts')
    return m


def main():
    want = sys.argv[1:]
    new = {}
    for mod, names in (('tower_set', ('tower', 'office')), ('stones_set', ('stones', 'valley'))):
        if os.path.exists(os.path.join(HERE, mod + '.py')) and (not want or set(want) & set(names)):
            m = __import__(mod)
            new.update({k: getattr(m, k) for k in names if hasattr(m, k) and (k in want if want else k != 'office')})            # (office alone = only the room; the tower has it inside)
    if want == ['old']:
        m, name = old_places(), '_p3_old'
    elif want and want[0] in KEEP_AS:
        m, name = old_places(KEEP_AS[want[0]]), '_p3_' + want[0]
    else:
        K = Kit('academy3', ground=(1600, 900))
        for k, f in new.items():
            f(K); print(' ', k, len(K.parts), 'parts so far')
        import zfight_fix
        zfight_fix.fix_zfighting(K.parts)
        name = 'academy3' if not want else '_p3_' + '_'.join(want)
        m = {'parts': K.parts, 'spin': getattr(K, 'spin', []), 'ambient': K.ambient, 'foliage': K.foliage, 'particles': K.particles, 'displace': 0.2, 'chunk': 70, 'pbr': True, 'volumetric': True}
        if not want:
            o = old_places()
            for k in ('spin', 'ambient', 'foliage', 'particles'):
                m[k] = o[k] + m[k]
            m['parts'] = o['parts'] + [p for p in m['parts'] if p['name'] != 'Baseplate']
    m['name'] = name; m['volumetric'] = True
    json.dump(m, open(os.path.join(ROOT, 'shared', 'maps', name + '.json'), 'w'), separators=(',', ':'))
    print('wrote shared/maps/' + name + '.json', len(m['parts']), 'parts,', len(m['foliage']), 'foliage groups,', len(m['particles']), 'emitters')


if __name__ == '__main__':
    main()
