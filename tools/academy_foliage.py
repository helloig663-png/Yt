"""Instanced foliage for the academy map (preview/foliage.js): real leaves on every tree, needles on the pines, petal-by-petal flowers, grass on
every lawn. build(parts) edits the parts (the old balls shrink into the dark inside of the crowns) and returns map.foliage."""
import math
import random

GREEN = [(86, 140, 66), (104, 160, 74), (72, 124, 60), (122, 172, 84)]
HEAL = [(96, 178, 88), (122, 204, 104), (78, 158, 76), (164, 226, 130)]
PINE = [(46, 104, 62), (58, 122, 70), (38, 88, 54), (74, 138, 82)]
PINK = [(250, 184, 206), (255, 212, 226), (255, 236, 243), (246, 170, 196)]
LEAFY = [(70, 138, 72), (92, 160, 82), (58, 120, 66)]


def build(parts):
    R = random.Random(1717)
    F = []
    named = lambda n: [p for p in parts if p['name'] == n]

    def crowns(name, per, n, size, colors, look='leaf', shrink=0.8, core=(58, 98, 48), fallen=None):
        ps = named(name)
        for i in range(0, len(ps), per):
            grp = ps[i:i + per]
            F.append({'kind': 'crown', 'look': look, 'lumps': [[*p['pos'], *[round(v / 2, 3) for v in p['size']]] for p in grp], 'n': n, 'size': size, 'colors': colors, 'seed': len(F) * 7 + 3})
            if fallen:
                F.append({'kind': 'fallen', 'at': [grp[0]['pos'][0], grp[0]['pos'][2]], 'r': fallen, 'n': 130, 'colors': colors, 'y': 0.05, 'seed': len(F)})
            for p in grp:
                p['size'], p['color'] = [round(v * shrink, 3) for v in p['size']], list(core)

    crowns('TreeLeaves', 4, 1300, 1.3, GREEN)
    crowns('HealTreeLeaves', 5, 2100, 1.35, HEAL, core=(62, 120, 62))
    crowns('TinyLeaves', 3, 240, 0.3, HEAL, core=(62, 120, 62))
    loose = [p for p in named('Blossom') if p['size'][0] < 0.5]                    # the tiny blossoms on the potted tree of the Abundance table
    for p in loose:
        p['name'] = 'BlossomLoose'
    crowns('Blossom', 4, 900, 1.05, PINK, look='blossom', core=(206, 130, 160), fallen=5.5)
    pn = named('PineNeedles')                                                    # each tier of a pine = one flat skirt of fir sprigs, narrower toward the top
    for i in range(0, len(pn), 4):
        grp = pn[i:i + 4]
        lumps, b = [], grp[0]
        for p in grp:
            h, d = p['size'][0], p['size'][1]
            for u, w in ((-0.3, 1.0), (0.12, 0.78)):
                lumps.append([p['pos'][0], round(p['pos'][1] + u * h, 3), p['pos'][2], round(d / 2 * w, 3), round(h * 0.4, 3), round(d / 2 * w, 3)])
        top = grp[-1]
        lumps.append([top['pos'][0], round(top['pos'][1] + top['size'][0] * 0.72, 3), top['pos'][2], 0.5, round(top['size'][0] * 0.6, 3), 0.5])
        far = abs(b['pos'][0] + 150) > 36
        F.append({'kind': 'crown', 'look': 'needle', 'lumps': lumps, 'n': 420 if far else 640, 'size': 2.3 if far else 1.9, 'colors': PINE, 'seed': i + 5})
        for p in grp:
            p['size'] = [p['size'][0], round(p['size'][1] * 0.62, 3), round(p['size'][2] * 0.62, 3)]
            p['color'] = [34, 70, 46]
    for p in named('Hedge'):                                                     # a clipped hedge: leaves all along it
        L, h, d = p['size']
        k = max(2, round(L / 2.2))
        F.append({'kind': 'crown', 'look': 'leaf', 'lumps': [[round(p['pos'][0] - L / 2 + (j + 0.5) * L / k, 3), p['pos'][1], p['pos'][2], round(L / k * 0.72, 3), round(h * 0.56, 3), round(d * 0.62, 3)] for j in range(k)],
                  'n': 1500, 'size': 0.62, 'colors': GREEN, 'seed': 91 + len(F), 'floor': 0.1})
        p['size'] = [round(L * 0.96, 3), round(h * 0.86, 3), round(d * 0.8, 3)]
        p['color'] = [58, 98, 48]
    # ---- flowers: the greenhouse beds, the garlands, the lilies
    bl, st, lv = [], [], []
    vary = lambda c: [max(0, min(255, round(v + R.uniform(-9, 7)))) for v in c]
    stems, blooms = named('Stem'), named('Bloom')
    for j, (s, b) in enumerate(zip(stems, blooms)):
        x, y, z = b['pos']
        for q in range(3):                                                       # each old ball-on-a-stick becomes a clump of three
            a = q * 2.1 + j
            dx, dz, hy = math.cos(a) * 0.24 * (q > 0), math.sin(a) * 0.3 * (q > 0), R.uniform(-0.35, 0.25)
            st.append([round(x + dx * 0.4, 3), 1.5, round(z + dz * 0.4, 3), round(x + dx, 3), round(y + hy, 3), round(z + dz, 3), 0.025])
            bl.append([('rose', 'cosmos', 'tulip', 'daisy')[(j + j // 6 + q) % 4], round(x + dx, 3), round(y + hy, 3), round(z + dz, 3), round(dx * 1.4 + R.uniform(-0.2, 0.2), 3), 1.0, round(dz * 1.4 - 0.25, 3), round(R.uniform(0.62, 0.86), 3), vary(b['color'])])
        for q in range(4):
            a = q * 95 + j * 40
            L = R.uniform(0.7, 1.05)
            lv.append([round(x + math.sin(math.radians(a)) * 0.1, 3), 1.52, round(z + math.cos(math.radians(a)) * 0.1, 3), a, round(R.uniform(14, 40), 1), round(L, 3), round(L * 0.32, 3), LEAFY[(q + j) % 3]])
    PAV = (-150.0, -80.0)
    for j, p in enumerate(named('Garland')):
        x, y, z = p['pos']
        ox, oz = x - PAV[0], z - PAV[1]
        r = math.hypot(ox, oz) or 1
        for q, sg in enumerate((1, -1)):                                          # blossoms facing out and in
            bl.append([('cosmos', 'rose', 'daisy')[(j + q) % 3], x, round(y + (q - 0.5) * 0.1, 3), z, round(sg * ox / r, 3), 0.25, round(sg * oz / r, 3), 0.72, vary(p['color'])])
        lv.append([x, y, z, round(j * 77 % 360, 1), 70, 0.6, 0.24, LEAFY[j % 3]])
    for p in named('LilyFlower'):
        x, y, z = p['pos']
        bl.append(['cosmos', x, round(y - 0.1, 3), z, 0, 1, 0, 0.95, [255, 196, 222]]); bl.append(['rose', x, round(y - 0.06, 3), z, 0, 1, 0, 0.6, [255, 226, 238]])
    for j, p in enumerate(named('Vine')):                                        # hanging vines: leaves all the way down a thin stem
        x, y, z = p['pos']; h = p['size'][1]
        p['size'], p['color'] = [0.09, h, 0.09], [84, 116, 58]
        for q in range(int(h * 5)):
            L = R.uniform(0.42, 0.62)
            lv.append([x, round(y + h / 2 - 0.1 - q / 5, 3), z, round(q * 137.5, 1), round(R.uniform(80, 120), 1), round(L, 3), round(L * 0.55, 3), LEAFY[q % 3]])
    for p in named('BlossomLoose'):
        x, y, z = p['pos']
        bl.append(['cosmos', x, y, z, round(R.uniform(-1, 1), 2), 0.8, round(R.uniform(-1, 1), 2), 0.34, vary(p['color'])])
    # ---- wild flowers in the lawns
    solid = [q for q in (footprint(p) for p in parts) if q]
    clear = lambda x, z: not any(h[0] - 0.4 < x < h[1] + 0.4 and h[2] - 0.4 < z < h[3] + 0.4 for h in solid)
    for _ in range(420):
        area = R.choice(((-100, 100, -40, -12), (-100, -61, -10, 72), (61, 100, -10, 72), (-172, -128, 36, 72), (-180, -120, -115, -50)))
        x, z = R.uniform(area[0], area[1]), R.uniform(area[2], area[3])
        if not clear(x, z):
            continue
        c = R.choice(((250, 250, 246), (255, 214, 90), (238, 150, 196), (176, 140, 236)))
        for q in range(R.randint(2, 4)):
            dx, dz, h = R.uniform(-0.6, 0.6), R.uniform(-0.6, 0.6), R.uniform(0.55, 0.95)
            st.append([round(x + dx, 3), 0, round(z + dz, 3), round(x + dx, 3), round(h, 3), round(z + dz, 3), 0.018])
            bl.append([('daisy', 'cosmos')[q % 2], round(x + dx, 3), round(h, 3), round(z + dz, 3), round(R.uniform(-0.3, 0.3), 3), 1, round(R.uniform(-0.3, 0.3), 3), round(R.uniform(0.34, 0.5), 3), vary(c)])
    F.append({'kind': 'bouquet', 'stems': st, 'blooms': bl, 'leaves': lv})
    # ---- grass on every lawn people see, in 40-stud squares, clear of everything that stands on the ground
    for (x0, x1, z0, z1), dens in (((-120, 120, -60, 72), 2.2), ((-200, -104, -8, 104), 1.9), ((-184, -120, -124, -48), 2.0), ((104, 144, -110, 72), 1.4), ((-60, 60, -176, -92), 1.2)):
        for gx in range(x0, x1, 40):
            for gz in range(z0, z1, 40):
                a = [gx, min(gx + 40, x1), gz, min(gz + 40, z1)]
                F.append({'kind': 'grass', 'area': a, 'holes': [h for h in solid if h[0] < a[1] and h[1] > a[0] and h[2] < a[3] and h[3] > a[2]], 'density': dens, 'h': 0.52, 'y': 0.0, 'color': [108, 162, 60], 'seed': gx * 3 + gz + 900})
    for f in F:
        if f['kind'] == 'fallen':
            (x, z), r = f['at'], f['r']
            f['holes'] = [h for h in solid if h[0] < x + r and h[1] > x - r and h[2] < z + r and h[3] > z - r]
    drop = {'Stem', 'Bloom', 'Garland', 'LilyFlower', 'BlossomLoose'}
    parts[:] = [p for p in parts if p['name'] not in drop]
    return F


def footprint(p):
    """the ground a part covers, if it sits on the ground: [x0, x1, z0, z1] (round parts: a disc cut into strips would be finer; the square inside it is enough)"""
    s, (rx, ry, rz) = p['size'], p.get('rot') or (0, 0, 0)
    if p['name'] in ('Baseplate', 'BarrierDome', 'LaneLine', 'ArenaFloorMark') or p.get('transp', 0) >= 1:
        return None
    if p['shape'] == 'Cylinder' and abs(abs(rz) - 90) < 1:
        ex, ey, ez = s[1] / 2, s[0] / 2, s[2] / 2
    else:
        c, q = abs(math.cos(math.radians(ry))), abs(math.sin(math.radians(ry)))
        ex, ey, ez = s[0] / 2 * c + s[2] / 2 * q, s[1] / 2, s[0] / 2 * q + s[2] / 2 * c
    if p['pos'][1] - ey > 0.5 or p['pos'][1] + ey < 0.04 or p['pos'][0] < -210:
        return None
    return [round(p['pos'][0] - ex - 0.12, 2), round(p['pos'][0] + ex + 0.12, 2), round(p['pos'][2] - ez - 0.12, 2), round(p['pos'][2] + ez + 0.12, 2)]
