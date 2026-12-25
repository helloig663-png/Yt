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
KEEP = {'courtyard + castle': (-100, 120, -62, 112), 'arena': (-100, 120, -180, -62), 'great hall': (380, 460, -60, 60), 'training hall': (500, 620, -60, 60), 'hallway': (-345, -240, -60, 60), 'erudition tower': (-520, -430, -60, 60), 'star sky': (-880, -545, -170, 170)}
KEEP_AS = {'court': 'courtyard + castle', 'hall': 'great hall', 'hallway': 'hallway', 'star': 'star sky'}                    # quick maps of one old place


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
    boxes = [KEEP[only]] if only else list(KEEP.values())
    inside = lambda x, z: any(a <= x <= b and c <= z <= d for a, b, c, d in boxes)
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
    for p in m['parts']:                                                                # two hedges of Part 1 hung a hand above the ground
        if p.get('name') == 'Hedge' and p['pos'][1] - p['size'][1] / 2 > 0.1:
            p['pos'] = [p['pos'][0], round(p['size'][1] / 2 - 0.06, 3), p['pos'][2]]
    red_hall(m['parts'])
    red_air(m['particles']); m['particles'] = [e for e in m['particles'] if inside(e['at'][0], e['at'][2])]
    print('old places:', n, '->', len(m['parts']), 'parts')
    return m


def red_air(P):
    """particles for the red morning in the old places (only while the light is red): falling ash and cinders, smoke over the roofs, dust shaken from the ceiling, papers blowing down the halls"""
    add = lambda type_, at, far=170, **k: P.append({'type': type_, 'at': at, 'far': far, 'when': 'red', **k})
    yard = [-110, -40, 110, 40]                                                                                  # the whole front court: a cloud of ash round the camera, sparks in it
    add('ash', [0, 14, 12], field=[26, 18, 26], area=yard, n=1500, size=[0.2, 0.2], vel=[0.9, -0.95, 0.35]); add('cinders', [0, 13, 14], field=[24, 16, 24], area=yard, n=760, size=[0.15, 0.05], vel=[1.2, -0.7, 0.4])
    for x in (-40, -14, 22, 44):
        add('smoke', [x, 36, 74], box=[5, 1, 2], n=16, size=[3, 14], life=[5, 9], vel=[1.3, 2.2, 0], op=0.4, cols=[[0.2, 0.05, 0.05], [0.09, 0.03, 0.04]])
    for z in (-14, 8):
        add('dust', [420, 22, z], box=[17, 7, 10], n=150, vel=[0, -0.75, 0], life=[5, 9], size=[0.08, 0.06], cols=[[0.8, 0.66, 0.56]])
    add('cinders', [424, 12, 4], box=[14, 9, 20], n=60, vel=[-0.4, -0.35, 0])
    for z in (-20, 0, 20):
        add('cinders', [-298, 7, z], box=[6, 5, 9], n=34, vel=[-0.7, -0.35, -0.3]); add('ash', [-298, 8, z], box=[6, 5, 9], n=34, vel=[-0.7, -0.6, -0.2])
    add('papers', [-300, 1.6, 6], n=26, box=[4.5, 1.2, 24])


def red_hall(parts):
    """the great hall on the red morning: the wall toward the sun gets real openings behind its stained glass, so the light falls in as beams; the glass has turned red"""
    for p in list(parts):
        x, y, z = p['pos']
        if not 380 < x < 460 or abs(z) > 60:
            continue
        if p['name'] == 'LightShaft':
            parts.remove(p)                                                            # (painted-on beams: there are real ones now)
        elif p['name'] in ('StainedGlass', 'StainedGlassTop'):
            p['color'] = [round((v * 0.34 + r * 0.66) * 0.86) for v, r in zip(p['color'], (255, 58, 30))]
        elif p['name'] in ('StainedFrame', 'StainedFrameArch') and x > 420:
            p['noShadow'] = True
        elif p['name'] == 'HallWallSide' and x > 420:
            parts.remove(p)
            q = lambda y0, y1, z0, z1: parts.append({**p, 'size': [0.8, round(y1 - y0, 3), round(z1 - z0, 3)], 'pos': [x, round((y0 + y1) / 2, 3), round((z0 + z1) / 2, 3)]})
            zs, w, lo, hi = (-30, -17, -4, 9, 22), 2.35, 7.2, 22.6
            q(0.2, lo, -40, 40); q(hi, 30.2, -40, 40)
            for a, b in zip((-40, *[z_ + w for z_ in zs]), (*[z_ - w for z_ in zs], 40)):
                q(lo, hi, a, b)


def main():
    want = sys.argv[1:]
    olds, news = [w for w in want if w in KEEP_AS], [w for w in want if w not in KEEP_AS and w != 'old']
    new = {}
    if news or not want:
        for mod, names in (('tower_set', ('tower', 'office')), ('stones_set', ('stones', 'valley'))):
            if not want or set(news) & set(names):
                m = __import__(mod)
                new.update({k: getattr(m, k) for k in names if (k in news if want else k != 'office')})            # (office alone = only the room; the tower has it inside)
    K = Kit('academy3', ground=(1600, 900))
    for k, f in new.items():
        f(K); print(' ', k, len(K.parts), 'parts so far')
    if new:
        import zfight_fix
        zfight_fix.fix_zfighting([p for p in K.parts if p['shape'] != 'Terrain'])
    m = {'parts': K.parts, 'spin': getattr(K, 'spin', []), 'ambient': K.ambient, 'foliage': K.foliage, 'particles': K.particles, 'displace': 0.2, 'chunk': 70, 'pbr': True, 'volumetric': True}
    for o in ([old_places()] if not want or 'old' in want else [old_places(KEEP_AS[w]) for w in olds]):
        for k in ('spin', 'ambient', 'foliage', 'particles'):
            m[k] = o[k] + m[k]
        m['parts'] = o['parts'] + [p for p in m['parts'] if p['name'] != 'Baseplate']
    name = 'academy3' if not want else '_p3_' + '_'.join(want)
    m['name'] = name
    json.dump(m, open(os.path.join(ROOT, 'shared', 'maps', name + '.json'), 'w'), separators=(',', ':'))
    print('wrote shared/maps/' + name + '.json', len(m['parts']), 'parts,', len(m['foliage']), 'foliage groups,', len(m['particles']), 'emitters')


if __name__ == '__main__':
    main()
