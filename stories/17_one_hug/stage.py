# Props and small helpers (run by build_story.py before plan.py)
AT = {}
_n = [0]
_place16 = place


def purge(key, name_, t):
    """drop the frame-by-frame steps still waiting for this person / tool from time t on"""
    actions[:] = [q for q in actions if not (q.get('step') == key and q.get(key) == name_ and q['t'] >= t - 0.035)]


def place(t, who, x, z, yaw, h=0.0):
    purge('actor', who, t); AT[who] = (x, z, yaw, h, cast[who].get('scale', 1)); _place16(t, who, x, z, yaw, h)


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


STR, INS, WLD, SCO = dict(reg='street'), dict(reg='in'), dict(reg='wild'), dict(reg='school')
SCALE = lambda w: cast[w].get('scale', 1)
HZ = {'ren': -0.57, 'ren_toes': -0.57, 'ren_cold': -0.57, 'ren_frozen': -0.57, 'finch': -0.68, 'fyoung': -0.68}                                          # where the chest heart sits
for w_ in cast:
    for k_ in ('full', 'low', 'out'):
        prop(f'h_{w_}_{k_}', 'hug_' + k_, **({'glow': {'color': [255, 176, 80], 'i': 1.6, 'r': 7, 'y': 0, 'halo': 0}} if k_ == 'full' else {}))


def heart(t, kind, *who, s=0.9):
    """how much hug is left: full, low, out"""
    for w in who:
        for k in ('full', 'low', 'out'):
            if k != kind and f'h_{w}_{k}' in PON: hide(t, f'h_{w}_{k}')
        attach(t, f'h_{w}_{kind}', w, 'torso', (0, 0.42, HZ.get(w, -0.625)), (0, 0, 0), s)


def beat(t, pid, n=2, a=1.25, s=0.9, gap=0.42):
    for k in range(n): Pp(t + gap * k, 'scale', pid, to=s * a, d=0.09); Pp(t + gap * k + 0.1, 'scale', pid, to=s, d=0.16)


warm = lambda t, who, r, d=1.0: act(t, 'warm', actor=who, r=r, d=d)                                                                                    # the snow melts round them
storm = lambda t, d, n=2600: ps(t, d, 'dust', [0, 0, 0], n=n, field=[24, 14, 24], vel=[15, -5, 3.5], jit=1.6, turb=0.8, tf=1.4, size=[0.15, 0.15], cols=[[1, 1, 1], [0.88, 0.94, 1]], op=0.95, add=0)
flurry = lambda t, d, n=420: ps(t, d, 'dust', [0, 0, 0], n=n, field=[30, 16, 30], vel=[0.7, -2.0, 0.3], jit=0.4, turb=0.7, tf=1.0, size=[0.13, 0.13], cols=[[1, 1, 1], [0.92, 0.96, 1]], op=0.9, add=0)
gust = lambda t, d, x, y, z, n=14: ps(t, d, 'fog', [x, y, z], n=n, box=[14, 3.2, 12], vel=[8, -0.4, 1.5], life=[2, 3.4], size=[4, 8], cols=[[0.62, 0.72, 0.92], [0.8, 0.88, 1]], op=0.28)
outside = lambda t, d, x=0, z=-22: (ps(t, d, 'dust', [x, 5, z], n=2000, box=[13, 7, 12], vel=[13, -4.6, 1], life=[0.9, 1.7], jit=1.4, turb=0.7, size=[0.15, 0.15], cols=[[1, 1, 1], [0.86, 0.92, 1]], op=0.95, add=0))
breath = lambda t, d, who, n=12: ps(t, d, 'breath', {'head': who}, n=n)
snowpuff = lambda t, at, n=26, s=1.0: act(t, 'fx', kind='ps', type='puff', at=[round(v, 3) for v in at], d=1.3, n=n, box=[0.3 * s, 0.15, 0.3 * s], jit=2.2 * s, size=[0.18 * s, 0.7 * s], cols=[[1, 1, 1], [0.88, 0.94, 1]], op=0.85)


def shiver(t, d, *who):
    for w in who:
        for k in range(int(d * 14)): move(t + k / 14, w, 1 / 14, 0.02, twist=0.05 * (-1) ** k, neckY=0.03 * (-1) ** k)


def sit(t, who, x, z, yaw, top, f=None, **p):
    put(t, who, x, z, yaw, round(top - 0.2 - 1.5 * SCALE(who), 3), f, **{**dict(rHx=1.5, lHx=1.5, rSx=0.25, lSx=0.25), **p})


def kneel(t, who, x, z, yaw, y=0.3, f=None, **p):
    put(t, who, x, z, yaw, round(y - 1.5 * SCALE(who), 3), f, **{**dict(rHx=-1.5, lHx=-1.5), **p})


def hug(t, a, b, x, z, yaw, d=6.0, dist=None, high=2.32, low=0.66, fa='happy', fb='happy', ha=0.0, hb=0.0, nb=0.35, na=-0.35):
    """a (the taller one) has both arms over b's shoulders, b has both arms round a's waist: no arm goes through an arm"""
    s = (SCALE(a) + SCALE(b)) / 2; r = math.radians(yaw); q = dist or 1.34 * s
    put(t, a, x, z, yaw, ha, fa, d, rSx=high, lSx=high, rSz=-0.16, lSz=0.16, neckY=na, neckX=-0.12, leanX=-0.03)
    put(t, b, x - math.sin(r) * q, z - math.cos(r) * q, yaw + 180, hb, fb, d, rSx=low, lSx=low, rSz=0.02, lSz=-0.02, neckY=nb, neckX=0.05)


def backhug(t, a, b, x, z, yaw, d=6.0, fa='happy', fb='happy', ha=0.0, side=0.0, **k):
    """a hugs b from behind: both look the same way, a's arms over b's shoulders"""
    s = (SCALE(a) + SCALE(b)) / 2; r = math.radians(yaw); q = 1.3 * s; put(t, b, x, z, yaw, 0, fb, d, rSx=0.12, lSx=0.12, **k); put(t, a, x + math.sin(r) * q + side * math.cos(r), z + math.cos(r) * q - side * math.sin(r), yaw, ha, fa, d, rSx=1.75, lSx=1.75, rSz=-0.12, lSz=0.12, leanX=-0.05)


def watch(t, d, who, at, scale=0.62):
    """holds the stopwatch up in the right hand, its face to where they look"""
    yw = math.radians(AT[who][2]); H = arm(t, who, 1, at, d); pplace(t, 'sw', [H[0] - math.sin(yw) * 0.78, H[1] + 0.1, H[2] - math.cos(yw) * 0.78], yaw=AT[who][2], scale=scale)


def cradle(t, who, x, z, yaw, f='smile', kid='ren_frozen', kf='sleep', d=8.0, h=1.45, side=0.0, na=-0.95, nb=0.5):
    """carries the kid upright against the chest: the kid's arms over the shoulders, who's arms under them; no arm goes through anything"""
    F, R = fwd(yaw), rgt(yaw); q = 1.46
    put(t, who, x, z, yaw, 0, f, d, rSx=0.85, lSx=0.85, rSz=0.0, lSz=0.0, neckY=na, neckX=-0.06); put(t, kid, x + F[0] * q + R[0] * side, z + F[1] * q + R[1] * side, yaw + 180, h, kf, d, rSx=-0.5, lSx=-0.42, rSz=0.0, lSz=0.0, neckY=nb, neckX=-0.2, rHx=-0.4, lHx=-0.25)
    return F, R, q


def cradle_walk(t, d, who, x0, z0, x1, z1, kid='ren_frozen', f='smile', kf='sleep', h=1.45, side=0.0):
    """the same, walking: his legs swing, the kid rocks with him"""
    yaw = yaw_to(x0, z0, x1, z1); F, R, q = cradle(t, who, x0, z0, yaw, f, kid, kf, d + 1, h, side, 0.0, 0.0); g = lambda u: 0.06 * abs(math.sin(u * d * 5.2)); K = (F[0] * q + R[0] * side, F[1] * q + R[1] * side)
    glide(t, d, who, lambda u: (x0 + (x1 - x0) * u, z0 + (z1 - z0) * u, yaw, g(u))); glide(t, d, kid, lambda u: (x0 + (x1 - x0) * u + K[0], z0 + (z1 - z0) * u + K[1], yaw + 180, h + g(u)))
    gait(t, d, who)


def gait(t, d, who, f=5.2, a=0.5):
    for k in range(int(d * 30)): act(t + k / 30, 'anim', actor=who, name='pose', d=1 / 30, pose={'rHx': round(a * math.sin(k / 30 * f), 3), 'lHx': round(-a * math.sin(k / 30 * f), 3)}, ramp=0.01, snap=True, cut=True, step='actor')


def run(t, d, who, path, f=11.0, a=0.95, arms=True):
    """runs along path(u) -> (x, z, yaw, h)"""
    glide(t, d, who, path)
    for k in range(int(d * 30)):
        w = k / 30 * f; act(t + k / 30, 'anim', actor=who, name='pose', d=1 / 30, pose={'rHx': round(a * math.sin(w), 3), 'lHx': round(-a * math.sin(w), 3), 'leanX': -0.16, **({'rSx': round(-a * math.sin(w), 3), 'lSx': round(a * math.sin(w), 3)} if arms else {})}, ramp=0.01, snap=True, cut=True, step='actor')


def steps(t, pid, d, fn, scale=None):
    """a prop frame by frame: fn(u) -> (pos, yaw, pitch, roll)"""
    PON.add(pid); act(t, 'show', prop=pid); n = max(2, round(d * 30))
    for k in range(n + 1):
        p, yw, pi_, ro = fn(k / n); act(t + d * k / n, 'place', prop=pid, pos=[round(v, 3) for v in p], yaw=round(yw, 2), pitch=round(pi_, 2), roll=round(ro, 2), **({'scale': scale} if scale else {}), step='prop')


def throw(t, d, pid, a, b, up=1.5, scale=1.0):
    steps(t, pid, d, lambda u: ([a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + 4 * up * u * (1 - u), a[2] + (b[2] - a[2]) * u], 300 * u, 260 * u, 0), scale); hide(t + d + 0.03, pid)


def dig(t, d, who='finch', period=1.7, scale=1.0, full='shf', empty='she', puff=True):
    """really shoveling: right hand on the grip, left hand on the shaft, the blade goes into the snow at his left, comes up full, throws it over the shoulder, comes back empty"""
    K = [(0.0, (0.75, 3.3, -0.95), (-0.62, 2.1, -1.1)), (0.24, (0.8, 3.15, -0.9), (-0.6, 1.95, -1.15)), (0.5, (0.72, 2.45, -1.05), (-0.75, 2.5, -1.2)), (0.66, (0.95, 2.3, -0.9), (-0.7, 3.1, -1.05)), (0.8, (0.9, 2.7, -0.95), (-0.68, 2.7, -1.1)), (1.0, (0.75, 3.3, -0.95), (-0.62, 2.1, -1.1))]
    for p in (full, empty): PON.add(p); purge('prop', p, t)
    was = None
    for k in range(round(d * 30) + 1):
        u = (k / 30 / period) % 1.0; i = next(j for j in range(5) if u <= K[j + 1][0]); a, b = K[i], K[i + 1]; w = (u - a[0]) / (b[0] - a[0]); w = w * w * (3 - 2 * w); mix = lambda p, q: [p[j] + (q[j] - p[j]) * w for j in range(3)]
        tt = t + k / 30; Hr, Hl = arm(tt, who, 1, world(who, mix(a[1], b[1]))), arm(tt, who, -1, world(who, mix(a[2], b[2]))); v = [Hl[j] - Hr[j] for j in range(3)]; L = math.hypot(*v); org = [Hr[j] - v[j] / L * 0.45 * scale for j in range(3)]; on = full if 0.24 < u < 0.66 else empty
        if on != was: act(tt, 'show', prop=on); act(tt, 'hide', prop=empty if on == full else full); was = on; (on == empty and k and puff) and (snowpuff(tt, [Hr[j] + v[j] / L * 4.0 * scale for j in range(3)], 34, 1.5), fx(tt, 'whoosh')); (on == full) and fx(tt - 0.1, 'rustle')
        tool(tt, on, org, Hl, scale)


HILL = lambda z: 14 * (0.5 - 0.5 * math.cos(math.pi * min(1, max(0, (z + 10) / 40)))); SLOPE = lambda z: math.degrees(math.atan(14 * math.pi / 80 * math.sin(math.pi * min(1, max(0, (z + 10) / 40)))))


def sledge(t, d, who, pid, x, z0, z1, f='laugh'):
    y = lambda u: z0 + (z1 - z0) * u ** 1.25
    sit(t, who, x, z0, 0, HILL(z0) + 1.0, f, leanX=0.25, rSx=0.1, lSx=0.1); glide(t, d, who, lambda u: (x, y(u), 0, round(HILL(y(u)) + 0.83 - 0.2 - 1.5 * SCALE(who) + 0.17 + 0.03 * math.sin(u * 40), 3))); steps(t, pid, d, lambda u: ((x, HILL(y(u)) + 0.1 + 0.03 * math.sin(u * 40), y(u)), 0, -SLOPE(y(u)), 0))
    for k in range(int(d * 9)): u = k / (d * 9); snowpuff(t + u * d, [x, HILL(y(u)) + 0.3, y(u) + 1.6], 9, 0.9)


def doors(t, ren=True, finch=True):
    if ren: pplace(t, 'dr', DOOR_R, yaw=180)
    if finch: pplace(t, 'df', DOOR_F, yaw=0)


def hall(t, open_=0, mitten=True):
    """Ren's hall: front door (open_ = degrees), the board with or without the mitten"""
    pplace(t, 'dh', DOOR_H, yaw=-open_); pplace(t, 'mn' if mitten else 'mne', NAIL, yaw=180); lit(t, 'nail', [3.6, 6.6, -5.2])


def finchroom(t):
    pplace(t, 'fr', FRAME_F, yaw=0); lit(t, 'pic', [120.0, 7.6, 5.4]); pplace(t, 'th', [128.93, 5.2, -5.6], yaw=90, scale=0.8)


for k_ in range(12):
    prop(f'nt{k_}', 'note16'); prop(f'hr{k_}', 'heart_red' if k_ % 2 else 'heart_pink')
for p_, m_ in {'dr': 'door_ren', 'df': 'door_finch', 'dh': 'door_ren', 'mn': 'mitten_nail', 'mne': 'mitten_nail_empty', 'fr': 'mitten_frame', 'th': 'thermo17', 'mit': 'mitten_l', 'mit2': 'mitten', 'mit3': 'mitten', 'she': 'shovel17', 'shf': 'shovel17_full', 'tub': 'ice_tub', 'cone': 'ice_cone', 'cone2': 'ice_cone', 'chs': 'chilis', 'chi': 'chili', 'tv': 'tv_storm',
               'day': 'days_364', 'sw': 'stopwatch17', 'bin': 'binos', 's1': 'sled17', 's2': 'sled17', 's3': 'sled17', 'sb': 'snowball', 'sb2': 'snowball', 'pile': 'snowball_pile', 'big': 'hug_full', 'bigl': 'hug_low', 'bigo': 'hug_out'}.items():
    prop(p_, m_)
for n_, c_, i_, r_ in (('nail', (255, 206, 140), 4, 8), ('pic', (255, 206, 130), 15, 14), ('warm', (255, 170, 80), 7, 12), ('glow', (255, 160, 70), 7, 14), ('cold', (150, 190, 255), 6, 12), ('key', (255, 232, 200), 6, 12), ('soft', (255, 220, 170), 4, 10)):
    prop('lt_' + n_, 'chalk_dot', scale=0.01, glow={'color': list(c_), 'i': i_, 'r': r_, 'y': 0, 'halo': 0})


