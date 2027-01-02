# Props and small helpers (run by build_story.py before plan.py)
AT = {}
_n = [0]
_place16 = place


def purge(key, name_, t):
    """drop the frame-by-frame steps still waiting for this person / tool from time t on"""
    actions[:] = [q for q in actions if not (q.get('step') == key and q.get(key) == name_ and q['t'] >= t - 0.035)]


def place(t, who, x, z, yaw, h=0.0):
    purge('actor', who, t); AT[who] = (x, z, yaw, h, (cast[who].get("scale") or 1)); _place16(t, who, x, z, yaw, h)


def world(who, p):
    """a point of the upright body (x right, y up from the feet, -z ahead; units of the body) in the world"""
    x, z, yw, h, s = AT[who]; a = math.radians(yw); c, n = math.cos(a), math.sin(a); return [x + s * (p[0] * c + p[2] * n), 0.2 + h + s * p[1], z + s * (-p[0] * n + p[2] * c)]


def reach(who, side, p):
    """arm angles (Sx, Sz) that point the arm at the world point p, and where the middle of the hand then is"""
    x, z, yw, h, s = AT[who]; a = math.radians(yw); c, n = math.cos(a), math.sin(a); dx, dy, dz = (p[0] - x) / s, (p[1] - 0.2 - h) / s, (p[2] - z) / s
    q = [dx * c - dz * n - 1.5 * side, dy - 3.5, dx * n + dz * c]; L = math.hypot(*q); u = [v / L for v in q]; b, A_ = math.asin(max(-1, min(1, u[0]))), math.atan2(-u[2], -u[1])
    return A_, b - 0.035 * side, world(who, [1.5 * side + 1.3 * u[0], 3.5 + 1.3 * u[1], 1.3 * u[2]])


def arm(t, who, side, p, d=1 / 30):
    A_, b, H = reach(who, side, p); k = 'r' if side > 0 else 'l'; act(t, 'anim', actor=who, name='pose', d=round(d, 4), pose={k + 'Sx': round(A_, 4), k + 'Sz': round(b, 4)}, ramp=0.01, snap=True, cut=True, step='actor'); return H


def tool(t, prop_, org, tip, scale, roll=0):
    """a straight tool: its origin at org, its lower end towards tip"""
    v = [tip[i] - org[i] for i in range(3)]; L = math.hypot(*v); u = [q / L for q in v]; PON.add(prop_)
    act(t, 'place', prop=prop_, pos=[round(q, 4) for q in org], yaw=round(math.degrees(math.atan2(-u[0], -u[2])), 2), pitch=round(math.degrees(math.atan2(math.hypot(u[0], u[2]), -u[1])), 2), roll=roll, scale=scale, step='prop')



lamps = lambda t, k: act(t, 'lamps', k=k, d=0.01)
_pplace16 = pplace


def pplace(t, prop_, pos, yaw=0, scale=None, show=True, pitch=0, roll=0):
    """always says how it stands: nothing keeps the tilt of an earlier fall"""
    _pplace16(t, prop_, pos, yaw=yaw, scale=scale, show=show, pitch=pitch, roll=roll)


_pmove16 = pmove


def pmove(t, prop_, to, d, roll=None, pitch=None, **kw):
    n = len(actions); _pmove16(t, prop_, to, d, **kw)
    for q in actions[n:]:
        if q['a'] == 'move':
            q.update({k: v for k, v in (('roll', roll), ('pitch', pitch)) if v is not None})


def put(t, who, x, z, yaw, h=0.0, f=None, d=None, **joints):
    place(t, who, x, z, yaw, h)
    if f:
        face(t, who, f)
    if joints:
        pose(t, who, d or 7.0, 0.01, **joints)


def move(t, who, d=0.4, ramp=0.12, **joints):
    """joints go to these values for d seconds (each joint is replaced, not added)"""
    act(t, 'anim', actor=who, name='pose', d=round(d, 3), pose=joints, ramp=ramp)


def shake(t, who, d, joint='neckY', a=0.12, base=0.0, f=9.0):
    """sobbing, giggling: a joint trembling round its value"""
    for k in range(int(d * f)):
        move(t + k / f, who, 1 / f, 0.05, **{joint: base + a * (-1) ** k})


def lit(t, k, pos):
    pplace(t, f'lt_{k}', pos)


def lands(prop_, t, *a, **kw):
    actions.extend([q for q in tumble(prop_, t, *a, fade_at_rest=99, **kw) if not (q['a'] == 'hide' or (q['a'] == 'fade' and q['to'] == 0))])


def glide(t0, d, who, path, n=None):
    d = max(0.06, d - 0.07); n = n or max(2, round(d * 30))          # done before the cut: a late step would pull them back
    for k in range(n + 1):
        x, z, yw, h = path(k / n); act(t0 + d * k / n, 'place', actor=who, pos=[round(x, 3), round(z, 3)], yaw=yw, h=round(h, 3), glide=True, step='actor')


def tears(t, d, *who, up=0, big=1.0):
    """big drops well up under the eyes, run down in front of the cheeks and fall (never upwards)"""
    for w in who:
        for r in (-0.27, 0.27):
            act(t, 'fx', kind='ps', type='crowns', at={'actor': w, 'y': 4.62, 'f': 0.7, 'r': r}, d=round(d, 3), n=max(3, round(4 * big)), box=[0.03, 0.02, 0.02], vel=[0.12 if r > 0 else -0.12, -0.15, 0], jit=0.05, g=-7, size=[0.11 * big ** 0.5, 0.1 * big ** 0.5], cols=[[0.5, 0.8, 1.0]], life=[0.62, 0.78], op=0.95, add=0.0, stretch=0.03)


def cry(t, d, who, fountain=True):
    face(t, who, 'cry'); shake(t, who, d, 'neckX', 0.07, -0.16)
    if fountain:
        tears(t, d, who)


def notes(t, d, at, n=5, spread=1.2, rise=2.4, s=0.7, yaw=180, model='nt'):
    """music notes or little hearts popping up and floating away"""
    for k in range(n):
        pid = f'{model}{_n[0] % 12}'; _n[0] += 1; t0 = t + d * 0.6 * k / max(1, n - 1); a = k * 2.4; life = max(0.5, min(1.4, t + d - t0))
        pplace(t0, pid, [at[0] + math.cos(a) * spread * 0.3, at[1], at[2] + math.sin(a) * spread * 0.2], yaw=yaw, scale=0.08); Pp(t0, 'scale', pid, to=s * (0.8 + 0.12 * (k % 4)), d=0.16)
        pmove(t0, pid, [at[0] + math.cos(a) * spread, at[1] + rise * (0.75 + 0.12 * (k % 4)), at[2] + math.sin(a) * spread * 0.4], life, ease='out'); Pp(t0 + life, 'hide', pid)


def cheer(t, d, *who):
    """both arms straight up, bouncing (never sideways into the neighbour)"""
    for w in who:
        for k in range(int(d / 0.16)):
            move(t + 0.16 * k, w, 0.17, 0.08, rSx=2.95 - 0.3 * (k % 2), lSx=2.65 + 0.3 * (k % 2), rSz=0.1, lSz=-0.1)


STR, INS = dict(reg='street'), dict(reg='in')
SCALE = lambda w: cast[w].get('scale') or 1


def sit(t, who, x, z, yaw, top, f=None, **p):
    put(t, who, x, z, yaw, round(top - 0.2 - 1.5 * SCALE(who), 3), f, **{**dict(rHx=1.5, lHx=1.5, rSx=0.25, lSx=0.25), **p})


def kneel(t, who, x, z, yaw, y=0.3, f=None, **p):
    put(t, who, x, z, yaw, round(y - 1.5 * SCALE(who), 3), f, **{**dict(rHx=-1.5, lHx=-1.5), **p})


def gait(t, d, who, f=5.2, a=0.5):
    for k in range(int(d * 30)): act(t + k / 30, 'anim', actor=who, name='pose', d=1 / 30, pose={'rHx': round(a * math.sin(k / 30 * f), 3), 'lHx': round(-a * math.sin(k / 30 * f), 3)}, ramp=0.01, snap=True, cut=True, step='actor')


def run(t, d, who, path, f=11.0, a=0.95, arms=True):
    """runs along path(u) -> (x, z, yaw, h)"""
    glide(t, d, who, path)
    for k in range(int(d * 30)):
        w = k / 30 * f; act(t + k / 30, 'anim', actor=who, name='pose', d=1 / 30, pose={'rHx': round(a * math.sin(w), 3), 'lHx': round(-a * math.sin(w), 3), 'leanX': -0.16, **({'rSx': round(-a * math.sin(w), 3), 'lSx': round(a * math.sin(w), 3)} if arms else {})}, ramp=0.01, snap=True, cut=True, step='actor')


def psteps(t, pid, d, fn, scale=None):
    """a prop frame by frame: fn(u) -> (pos, yaw, pitch, roll)"""
    PON.add(pid); act(t, 'show', prop=pid); n = max(2, round(d * 30))
    for k in range(n + 1):
        p, yw, pi_, ro = fn(k / n); act(t + d * k / n, 'place', prop=pid, pos=[round(v, 3) for v in p], yaw=round(yw, 2), pitch=round(pi_, 2), roll=round(ro, 2), **({'scale': scale} if scale else {}), step='prop')


def throw(t, d, pid, a, b, up=1.5, scale=1.0):
    psteps(t, pid, d, lambda u: ([a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + 4 * up * u * (1 - u), a[2] + (b[2] - a[2]) * u], 300 * u, 260 * u, 0), scale); hide(t + d + 0.03, pid)




# ================================================================ story 18: flowers, sack, doors, work
BL, _open, _sc, _rt = {'street': [], 'in': []}, [], [0], random.Random(18)
_clear18 = clear


def clear(t, *keep, flowers=False):
    """everybody off stage; the flowers of the scene end with the cut too (flowers=True keeps them)"""
    _clear18(t, *keep)
    if not flowers:
        for b in _open:
            if b[8] is None: b[8], b[12] = round(t - 0.02, 3), True
        _open.clear(); _sc[0] += 1


def blo(t, L, reg='street', size=1.0, turf=True):
    """flowers of this scene: seen from second t on (those without an own birth second are already standing there)"""
    for b in L:
        b = (list(b) + [None] * 14)[:14]; b[9], b[10] = b[9] or 0, b[10] or 0; b[4] = round(b[4] * size, 3); b[11] = round(t - 0.01, 3); b[13] = _sc[0]; BL[reg].append(b); _open.append(b)
        if turf and (len(L) < 24 or _rt.random() < 0.6):                            # a little tuft of grass comes up round it
            g = list(b); g[4] = round(min(1.7, 0.9 * b[4] * _rt.uniform(0.85, 1.25) + 0.15), 3); g[3] = round(_rt.uniform(0, 360), 1); g[5], g[6] = 'turf', None; g[7] = None if b[7] is None else round(b[7] - 0.06, 3); BL[reg].append(g); _open.append(g)


def trail(t, who, x0, z0, x1, z1, v=4.0, back=0.0, f=None, reg='street', h=0.0, arms=None, until=None, **fl):
    """walks from (x0, z0) to (x1, z1); flowers pop up in the footsteps, and stand on the 'back' studs walked before"""
    yw = yaw_to(x0, z0, x1, z1); put(t, who, x0, z0, yw, h, f, **(arms or {})); walk(t, who, x1, z1, v); L = math.hypot(x1 - x0, z1 - z0); u = ((x1 - x0) / L, (z1 - z0) / L)
    blo(t, Fl.steps([(x0 - u[0] * back, z0 - u[1] * back), (x1, z1)], t - back / v, v, **{**dict(size=0.85, per=(2, 4), spread=0.6), **fl}), reg)


PETC = [[0.99, 0.86, 0.9], [1, 0.78, 0.28], [0.93, 0.26, 0.36], [1, 1, 0.98], [0.62, 0.5, 0.96], [0.96, 0.46, 0.74]]
petals = lambda t, d, at, n=20, box=(2, 1, 2), vel=(0.3, -0.7, 0.1), **k: ps(t, d, 'leaves', at, **{**dict(n=n, box=list(box), vel=list(vel), life=[1.4, 2.6], size=[0.17, 0.17], cols=PETC), **k})
burst = lambda t, at, n=40, up=5.0, jit=2.6, **k: ps(t, 2.6, 'confetti', at, **{**dict(n=n, vel=[0, up, 0], jit=jit, g=-5, tex=4, size=[0.18, 0.18], cols=PETC), **k})
stars = lambda t, d, at, n=26, box=(1.4, 1.2, 1.2), **k: ps(t, d, 'twinkle', at, n=n, box=list(box), **k)
GL = {'color': [255, 190, 110], 'i': 15, 'r': 16, 'y': 0.5, 'halo': 0.6}
for p_, m_ in {'dr': 'door_ren18', 'dm': 'door_moss', 'di': 'door_moss', 'dg': 'doorglow18', 'sg': 'sign18', 'bus': 'city_bus', 'mow': 'mower18', 'sw': 'sandwich18', 'lst': 'list18', 'lsh': 'list_sheet', 'll': 'list_l', 'lr': 'list_r', 'pen': 'pencil', 'mp': 'map18', 'mph': 'map_hand', 'ch': 'chart18', 'ch2': 'chart18b',
               'ss': 'sack_shut', 'so': 'sack_open', 'se': 'sack_empty', 'sl': 'sack_slung', 'c1': 'cat_sit', 'c2': 'cat_grey', 'c3': 'cat_eat_o', 'c4': 'cat_eat', 'c5': 'cat_curl', 'cb': 'cat_bowl', 'bike': 'kid_bike', 'wr': 'wrench18', 'oil': 'oilcan18', 'brm': 'broom', 'bread': 'bread18', 'bl': 'blanket18', 'bowl': 'bowl_happy', 'bowl2': 'bowl_happy', 'band': 'moss_band',
               'fd': 'fl_daisy', 'fd2': 'fl_daisy', 'fd3': 'fl_daisy', 'ft': 'fl_tulip', 'ft2': 'fl_tulip', 'fr': 'fl_rose', 'fr2': 'fl_rose', 'fp': 'fl_poppy', 'fp2': 'fl_poppy', 'fc': 'fl_cosmos', 'fs': 'fl_sunflower', 'ff': 'fl_forget', 'lunch': 'lunchbox_blue'}.items():
    prop(p_, m_)
prop('lan', 'lantern18', glow=dict(GL)); prop('lan2', 'lantern18', glow={**GL, 'i': 10}); prop('lp1', 'lantern18')
for n_, c_, i_, r_ in (('warm', (255, 196, 120), 26, 20), ('gold', (255, 204, 120), 9, 11), ('key', (255, 232, 200), 6, 12), ('moon', (150, 190, 255), 7, 13), ('soft', (255, 220, 170), 4, 10), ('door', (255, 190, 110), 14, 15)):
    prop('lt_' + n_, 'chalk_dot', scale=0.01, glow={'color': list(c_), 'i': i_, 'r': r_, 'y': 0, 'halo': 0})


def doors(t, ren=180, moss=90, sign=False, lit_=False):
    """Ren's front door and Mr Moss's (moss=180: open), his lantern on its post, the sign; lit_: light falls out of his house"""
    pplace(t, 'dr', DOOR_R, yaw=ren); pplace(t, 'dm', DOOR_M, yaw=222 if moss == 180 else moss); pplace(t, 'lp1' if not lit_ else 'lan', [77.6, 5.0, -3.7], scale=1.1)
    if sign: pplace(t, 'sg', [70.4, 0.2, sign if sign is not True else -5.0], yaw=90)
    if moss == 180: pplace(t, 'dg', [79.6, 0.62, 1.9], yaw=90)
    if lit_: lit(t, 'warm', [77.8, 4.2, 0])


def room(t, door=0, sack='ss', at=(128.2, 0.25, 0.4)):
    pplace(t, 'di', DOOR_MI, yaw=door); pplace(t, 'mp', MAP18, yaw=90)
    if sack: pplace(t, sack, at, yaw=10)


def hold(t, pid, who, off=(0, -0.95, -0.35), rot=(-90, 0, 0), s=0.8, bone='rhand'): attach(t, pid, who, bone, off, rot, s)


def slung(t, who, s=1.0, d=7.0, pid='sl'):
    """the sack over the right shoulder: the fist beside the ear holds its neck, the sack hangs down the back"""
    pose(t, who, d, 0.01, rSx=3.95, rSz=0.12); attach(t, pid, who, 'torso', (1.4, 2.1, 1.5), (0, 0, 0), s)


def reachfor(t, d, who, side, a, b=None, ease=True):
    """the hand goes from a to b (world points)"""
    b = b or a
    for k in range(max(1, round(d * 30))):
        u = k / max(1, round(d * 30) - 1); u = u * u * (3 - 2 * u) if ease else u; arm(t + k / 30, who, side, [a[i] + (b[i] - a[i]) * u for i in range(3)])


def sweep(t, d, who, period=0.9, scale=0.8, y0=0.2):
    """really sweeping: both hands on the stick, the bristles brush over the floor"""
    PON.add('brm'); act(t, 'show', prop='brm')
    def grip(tt, side, u):
        L = math.hypot(*u); u = [q / L for q in u]; arm(tt, who, side, world(who, [1.5 * side + 3 * u[0], 3.5 + 3 * u[1], 3 * u[2]])); return world(who, [1.5 * side + 1.72 * u[0], 3.5 + 1.72 * u[1], 1.72 * u[2]])
    for k in range(round(d * 30) + 1):
        a = math.sin(k / 30 / period * 6.2832); tt = t + k / 30; Hr, Hl = grip(tt, 1, (-0.6, 0.38, -0.7)), grip(tt, -1, (0.56 + 0.14 * a, -0.44, -0.7)); v = [Hl[j] - Hr[j] for j in range(3)]; L = math.hypot(*v); v = [q / L for q in v]; m = (Hr[1] - y0) / -v[1]; tip = [Hr[j] + v[j] * m for j in range(3)]
        tool(tt, 'brm', [tip[j] - v[j] * 6.0 * scale for j in range(3)], tip, scale)
        if k % round(period * 15) == 0: fx(tt, 'rustle'); ps(tt, 0.7, 'puff', [tip[0], 0.3, tip[2]], n=7, size=[0.15, 0.7], op=0.3, cols=[[0.9, 0.84, 0.72]])


def town(t, keep=None):
    """the last morning: a trail from every front door, all of them to Mr Moss"""
    for k, (x, s) in enumerate([(-122, -1), (-88, -1), (-48, -1), (-16, -1), (16, -1), (48, -1), (-122, 1), (-88, 1), (-48, 1), (-16, 1), (17, 1), (48, 1)]):
        z = s * (18.6 if (x, s) != (17, 1) else 12); F = Fl.steps([(x, z), (x + 0.5, s * 10.5), (x + 5, s * 6.0), (min(62, x + 24), s * (2.6 + 0.5 * (k % 4) - 1)), (63, s * 0.6), (76, s * 0.3)], per=(1, 3), size=0.84, spread=0.85, gait=0.8, seed=3 + k, sun=0.02); blo(t, [b for b in F if not keep or keep(b)])


HOME = [(-16.6, -18.0), (-16, -12), (-13, -9.4), (8, -8.8), (20, -3.0), (44, 0.6), (64, 0.2), (76, 0)]
night = lambda t, **k: blo(t, Fl.steps(HOME, **{**dict(kinds=Fl.MIX, per=(5, 8), size=0.82, spread=1.15, gait=0.85, seed=5, sun=0.03), **k}))
