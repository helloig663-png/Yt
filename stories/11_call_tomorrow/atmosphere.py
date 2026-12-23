"""Particles for every scene (engine: preview/particles.js). add(actions, shots, W) is called at the end of build_story.py with the finished shots."""
import math

AMBER, WARM, NEON = [[1, 0.8, 0.45]], [[1, 0.88, 0.66]], [[0.45, 0.6, 1], [0.8, 0.45, 1], [0.4, 0.9, 1]]
DARK_CONF = [[0.06, 0.05, 0.08], [0.16, 0.05, 0.26], [0.1, 0.1, 0.13], [0.3, 0.08, 0.45]]


def add(actions, shots, W, bike):
    SH = {s['id'].split(' ')[0]: (s['t'], s['d']) for s in shots}

    def ps(name, typ, at, t=0.0, d=None, **kw):
        t0, dd = SH[name]
        actions.append({'t': round(t0 + t, 3), 'a': 'fx', 'kind': 'ps', 'type': typ, 'd': round(d if d is not None else dd - t + 0.002, 3), 'at': at, **kw})

    def each(names, *a, **kw):
        for n in names:
            ps(n, *a, **kw)

    # ------------------------------------------------ kitchen: warm dust in the lamplight; the cake's candles really glow
    CAKE = [[-3 + sx * 0.847, 4.36, -35.3 + 0.7 * z] for sx in (-1, 1) for z in (-1.95, -1.17, -0.39, 0.39, 1.17, 1.95)]
    PARTY = ['S01', 'S03', 'S14', 'S15', 'S16', 'S17', 'S18', 'S20', 'S21', 'S24', 'S27', 'S28', 'S29', 'S81']
    for n in PARTY:
        ps(n, 'dust', [-3, 6, -36.5], box=[6, 3, 5], n=80, cols=WARM)
        if n in ('S16', 'S28', 'S29'):
            continue
        for k, c in enumerate(CAKE):
            ps(n, 'glow', c, scale=0.85, seed=k + 3)
        ps(n, 'embers', [-3, 4.45, -35.3], box=[0.86, 0.05, 1.4], n=26)
    each(['S02', 'S06', 'S57', 'S64', 'S69', 'S71'], 'dust', [-3, 5.5, -36], box=[8, 3, 6], n=80, cols=WARM)
    # the ringing phone: violet light streaming off its edges
    for n, t in (('S01b', 0), ('S19', 0), ('S18', W['buzz'] - SH['S18'][0])):
        ps(n, 'aura', [-5.15, 3.12, -36.33], t=t, n=70 if n != 'S18' else 50)
    each(['S22', 'S25'], 'aura', [-5.15, 3.12, -36.33], n=70, cols=[[1, 0.25, 0.3], [1, 0.45, 0.2], [0.8, 0.2, 0.5]])
    ps('S24', 'embers', [-3, 3.6, -37.2], box=[2.2, 0.4, 0.4], n=40, cols=[[1, 0.3, 0.2], [1, 0.5, 0.2]], vel=[0, 1.7, 0])
    # the party: two confetti cannons, then a soft rain of it over the cake, Dad and Bea
    for sx in (-1, 1):
        ps('S14', 'confetti', [-3 + sx * 4.6, 3.2, -35.6], vel=[-sx * 4.2, 11.5, -0.6], n=170, seed=11 + sx)
    for n in ('S15', 'S16', 'S17'):
        ps(n, 'confall', {'S15': [-3, 7.6, -35.6], 'S16': [0.8, 9.0, -39.0], 'S17': [1.6, 7.0, -35.0]}[n], n=75, box=[3.2, 0.6, 2.2])
    # ------------------------------------------------ outside by day: drifting leaves, pollen in the sun
    for n, at in (('S04', [-15, 6, -10]), ('S05', [-235, 7.5, -10]), ('S12', [-235, 8, -10]), ('S13', [-235, 6.5, -11]), ('S08', [-80, 7, 7]), ('S09', [-40, 6, -15]), ('S32', [-235, 7.5, -12]), ('S33', [123, 7.5, -15])):
        ps(n, 'leaves', at, n=20)
        ps(n, 'dust', [at[0], 4.5, at[2]], n=60, box=[6, 3, 5], cols=[[1, 0.97, 0.75]], op=0.7)
    ps('S07', 'stink', [-4.85, 4.05, -36.6])
    ps('S06', 'steam', [-4.85, 3.9, -36.6], n=6, op=0.2)
    ps('S08', 'exhaust', {'prop': 'bus', 'local': [2.6, 1.0, 12.4]})
    ps('S08', 'exhaust', {'prop': 'bus', 'local': [3.2, 0.3, -7.4]}, n=16, cols=[[0.74, 0.68, 0.58]], size=[0.4, 1.6])
    ts = W['snaps'] - SH['S09'][0]
    ps('S09', 'sparks', [-38.62, 1.45, -17.0], t=ts, n=80, vel=[-1.6, 2.6, 0]); ps('S09', 'puff', [-38.9, 0.35, -16.8], t=ts + 0.12, n=18)
    # ------------------------------------------------ the downpour: splash crowns, water pouring off the umbrella, a mist over the ground
    ps('S10', 'crowns', [120, 0.24, -9], box=[14, 0.01, 8.4], n=420)
    ps('S10', 'umbrella', {'prop': 'umb', 'local': [0, 3.2, 0]}, round=True, floor=0.2)
    ps('S10', 'fog', [120, 0.7, -11], n=16, box=[10, 0.3, 5], size=[2.5, 4.5], op=0.42, cols=[[0.8, 0.87, 0.95]])
    ps('S11', 'twinkle', [587.4, 7.0, -2.0], n=34)
    each(['S11', 'S34', 'S35', 'S36', 'S37', 'S38', 'S42', 'S43', 'S49', 'S50', 'S51', 'S52', 'S53'], 'dust', [599, 5.5, -1], box=[7, 3.5, 6], n=90, cols=NEON, op=0.75)
    ps('S26', 'dust', [1, 5, -35], box=[4, 2, 3], cols=WARM)
    # ------------------------------------------------ the hall and the locks: dust, and a knock of it from every bolt
    each(['S30', 'S31', 'S82', 'S83', 'S89', 'S90'], 'dust', [-26, 5, -32], box=[4.5, 3, 5], n=80, cols=WARM)
    LOCK = {1: [-27.4, 4.3, -27.75], 2: [-27.4, 5.05, -27.75], 3: [-27.4, 5.8, -27.75], 4: [-27.4, 6.55, -27.75]}
    for q in range(4):
        ps('S89', 'sparks', LOCK[4 - q], t=0.22 + q * 0.46, n=26, jit=2.4, vel=[0, 0.8, -1.4], size=[0.03, 0.01])
        ps('S89', 'puff', LOCK[4 - q], t=0.22 + q * 0.46, n=9, size=[0.12, 0.5], vel=[0, 0.1, -0.8], jit=0.6)
    # ------------------------------------------------ the doorbell feed: ground fog, moths round the porch lamp
    LAMP = [-23.0, 6.6, -25.6]
    for n in ('S39', 'S40', 'S44', 'S45', 'S46', 'S47', 'S48', 'S41', 'S88'):
        ps(n, 'fog', [-24, 0.8, -12], box=[13, 0.4, 8], n=52, op=0.75)
        ps(n, 'moths', LAMP)
        ps(n, 'glow', [-23.0, 6.6, -26.2], scale=3.2, op=0.32, flick=0.08)
    # ------------------------------------------------ dinner: everything steams
    DIN = ['S54', 'S55', 'S56', 'S57', 'S63', 'S64', 'S65', 'S66', 'S68', 'S69', 'S71', 'S72', 'S86', 'S87']
    for n in DIN:
        for at, k in (([-5.0, 3.62, -36.45], 9), ([-1.0, 4.5, -34.9], 14), ([-6.6, 3.62, -35.2], 8), ([1.0, 3.62, -35.8], 8)):
            ps(n, 'steam', at, n=k, seed=k * 3 + at[0], op=0.3)
        if n not in ('S57', 'S64', 'S69', 'S71'):
            ps(n, 'dust', [-4, 5.5, -36], box=[7, 3, 5], cols=WARM)
    # ------------------------------------------------ the night street: rolling fog, leaves in the wind, breath in the cold
    for n in ('S58', 'S59', 'S60'):
        ps(n, 'fog', {'actor': 'ren', 'y': -0.35}, box=[26, 0.35, 10], n=110, op=0.9, now=True)
        ps(n, 'leaves', {'prop': 'rbike', 'local': [0, 4, 0]}, n=22, box=[14, 3, 8], vel=[4.5, -0.8, 0.4], life=[2, 3.6])
        ps(n, 'breath', {'actor': 'ren', 'y': 4.35, 'f': 1.1}, every=0.8, fwd=1.0)
        ps(n, 'breath', {'actor': 'milo', 'y': 4.35, 'f': 1.1}, every=0.9, fwd=1.0, pre=0.2)
        ps(n, 'exhaust', {'prop': 'rbike', 'local': [0, 0.15, 1.9]}, n=12, size=[0.2, 1.1], vel=[1.0, 0.4, 0], op=0.4, cols=[[0.5, 0.52, 0.6]])
    LAWN = ['S61', 'S62', 'S63', 'S67', 'S70', 'S73', 'S74', 'S75', 'S76', 'S77', 'S80', 'S85', 'S87', 'S91', 'S92', 'S93', 'S94']
    for n in LAWN:
        ps(n, 'fog', [-6, 0.95, -14], box=[17, 0.4, 10], n=84, op=0.85)
        ps(n, 'leaves', [-6, 6, -16], n=10, box=[9, 3, 6], cols=[[0.5, 0.36, 0.2], [0.42, 0.3, 0.2]])
    for n in ('S62', 'S67', 'S70', 'S74', 'S76', 'S77', 'S80', 'S85', 'S87', 'S91', 'S92', 'S93', 'S94', 'S88'):
        ps(n, 'breath', {'actor': 'ren', 'y': 4.3, 'f': 1.0, 'r': 0.6}, every=1.2 if n not in ('S80', 'S94', 'S88') else 0.7)
    ps('S61', 'breath', {'actor': 'milo', 'y': 4.4, 'f': 0.75})
    each(['S91', 'S62'], 'moths', [-3, 8.6, -26.2], n=9, orbit=2.2)
    ps('S73', 'aura', {'actor': 'ren', 'y': 1.75, 'f': 0.75, 'r': 0.52}, ring=[0.4, 0.06], box=[0.05, 0.75, 0.03], n=60)
    ps('S75', 'aura', [-3.2, 3.7, -16.05], ring=[0.42, 0.03], box=[0.04, 0.8, 0.03], n=90)
    ps('S92', 'aura', {'actor': 'ren', 'y': 3.3, 'f': 1.6, 'r': 0.9}, ring=[0.45, 0.05], box=[0.05, 0.7, 0.03], n=60, d=2.6)
    # his breath on the glass: a white patch blooming in front of his whisper
    ps('S78', 'glassfog', [-4.1, 4.55, -27.62], n=14, op=0.07)
    ps('S79', 'glassfog', [-4.1, 4.4, -27.62], n=26, op=0.1, box=[0.6, 0.42, 0.005])
    # ------------------------------------------------ THE OTHER REN: dark pixels flake off him. A few at first, more every time, a storm at the end
    def it(n, k, w=0, **kw):
        at = {'actor': 'double', 'y': 2.7}
        ps(n, 'glitch', at, n=k, seed=91 + k, now=n != 'S82', **kw)
        if w:
            ps(n, 'wisps', {'actor': 'double', 'y': 2.9, 'f': -1.25}, n=w, seed=57 + w, box=[1.7, 2.1, 0.25], now=True, **kw)      # behind him: in front it would cut hard edges into his face
    for n, k, w in (('S47', 8, 0), ('S48', 26, 10), ('S57', 10, 0), ('S69', 12, 0), ('S71', 20, 8), ('S72', 26, 10), ('S77', 34, 14), ('S78', 44, 18), ('S79', 70, 34), ('S83', 60, 34), ('S84', 50, 20), ('S86', 26, 12),
                    ('S90', 40, 20), ('S91', 46, 18)):
        it(n, k, w)
    it('S82', 260, 110); ps('S82', 'fog', [-25, 0.7, -42], box=[4.5, 0.4, 7], n=26, size=[2, 4], op=0.7, cols=[[0.3, 0.16, 0.5], [0.12, 0.08, 0.24]])
    ps('S83', 'fog', [-26, 0.7, -27], box=[2.4, 0.3, 4], vel=[0, 0.05, -1.6], n=26, size=[1.6, 3.6], op=0.6, cols=[[0.4, 0.36, 0.6]], life=[2.5, 4])
    ps('S86', 'confall', [-5, 8.4, -38.0], n=90, box=[3.6, 0.6, 2.0], cols=DARK_CONF)                                  # his party: black confetti
    it('S94', 320, 130); ps('S94', 'puff', {'actor': 'double', 'y': 2.6}, n=40, size=[0.8, 3.4], jit=4.2, op=0.9, cols=[[0.05, 0.02, 0.09], [0.14, 0.04, 0.24]])
    ps('S94', 'sparks', {'actor': 'double', 'y': 2.8}, n=60, jit=5.5, cols=[[0.7, 0.3, 1], [1, 0.4, 0.9]])
