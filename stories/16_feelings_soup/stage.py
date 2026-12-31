# Props and small helpers (run by build_story.py before plan.py)
AT = {}
_place16 = place


def purge(key, name_, t):
    """drop the frame-by-frame steps still waiting for this person / tool from time t on"""
    actions[:] = [q for q in actions if not (q.get('step') == key and q.get(key) == name_ and q['t'] >= t - 1e-6)]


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


def stir(t, d, who, pot, lad='lad', scale=0.8, r=0.35, y=1.95, period=0.95, soup=None, hand=1.12, dip=0.0):
    """really stirring: the ladle's bowl goes round in the soup, the right hand holds its other end. pot = (x, z) of its middle, y = height of the hand, soup = height of the soup"""
    n = max(2, round(d * 30)); PON.add(lad); purge('prop', lad, t); act(t, 'show', prop=lad); x, z, yw, h, s = AT[who]
    for k in range(n + 1):
        w = 2 * math.pi * (k / 30) / period; P = [pot[0] + r * math.cos(w), soup + dip * max(0, math.sin(w * 0.5)), pot[1] + r * math.sin(w)]; a = math.radians(yw); fx_, fz_ = -math.sin(a), -math.cos(a)
        side = world(who, [hand, 0, 0]); G = [side[0] + fx_ * 1.2 * s + 0.25 * (P[0] - pot[0]), y + 0.05 * math.sin(w), side[2] + fz_ * 1.2 * s + 0.25 * (P[2] - pot[1])]
        H = arm(t + k / 30, who, 1, G); L = math.dist(H, P); full = 2.1 * scale; org = [P[i] + (H[i] - P[i]) / L * full for i in range(3)]; tool(t + k / 30, lad, org, P, scale)


def carry(t, who, pid, hw, a=1.2, scale=1.0, dy=0.0, rot=(0, 0, 0), d=8.0, ahead=0.0):
    """both hands flat against the sides of a thing that is 2 x hw wide (in body units); dy = its origin above the middle of the hands"""
    b = math.asin(max(-0.9, min(0.5, (hw + 0.52 - 1.5) / 1.3))); y = 1.5 - 1.3 * math.cos(b) * math.cos(a); z = -1.3 * math.cos(b) * math.sin(a)
    move(t, who, d, 0.01, rSx=a, rSz=b - 0.035, lSx=a, lSz=-b + 0.035); attach(t, pid, who, 'torso', (0, round(y - 1 + dy, 3), round(z - ahead, 3)), rot, scale)


lamps = lambda t, k: act(t, 'lamps', k=k, d=0.01)
SCH, WRD, HOM, TWN = dict(reg='school'), dict(reg='ward'), dict(reg='home'), dict(reg='town')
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
    n = n or max(2, round(d * 30))
    for k in range(n + 1):
        x, z, yw, h = path(k / n); act(t0 + d * k / n, 'place', actor=who, pos=[round(x, 3), round(z, 3)], yaw=yw, h=round(h, 3), glide=True)


def tears(t, d, *who, up=0, big=1.0):
    """big drops well up under the eyes, run down in front of the cheeks and fall (never upwards)"""
    for w in who:
        for r in (-0.27, 0.27):
            act(t, 'fx', kind='ps', type='crowns', at={'actor': w, 'y': 4.62, 'f': 0.7, 'r': r}, d=round(d, 3), n=max(3, round(4 * big)), box=[0.03, 0.02, 0.02], vel=[0.12 if r > 0 else -0.12, -0.15, 0], jit=0.05, g=-7, size=[0.11 * big ** 0.5, 0.1 * big ** 0.5], cols=[[0.5, 0.8, 1.0]], life=[0.62, 0.78], op=0.95, add=0.0, stretch=0.03)


def cry(t, d, who, fountain=True):
    face(t, who, 'cry'); shake(t, who, d, 'neckX', 0.07, -0.16)
    if fountain:
        tears(t, d, who)


def seat(t, who, table, side, u, f='happy', **pose_):
    """sits at table k, side -1 looks to +Z, 1 looks to -Z, u along the table"""
    x, z = TABLES[table]; s = cast[who].get('scale', 1); p = dict(rHx=1.5, lHx=1.5, rSx=0.2, rSz=0.02, lSx=0.2, lSz=-0.02); p.update(pose_)      # hands in the lap: nothing goes through the table
    put(t, who, x + u, z + side * 2.35, 0 if side > 0 else 180, round(SEAT - 0.2 - 1.5 * s, 3), f, **p)


SEATS = {'ren': (3, 1, -1.6), 'tyler': (3, 1, 2.65), 'bully1': (1, -1, -3.2), 'zuri': (1, -1, 0.85), 'bully2': (2, -1, 1.2), 'ida': (0, 1, -3.2), 'finn': (0, 1, 0.75), 'jonah': (0, -1, 3.3), 'mei': (5, 1, 2.6), 'omar': (5, 1, -2.2)}
_n = [0]


def tray(t, kind, table, side, u):
    k = _n[0] % 14; _n[0] += 1; pplace(t, f'tr_{kind}{k}', [TABLES[table][0] + u, TOP, TABLES[table][1] + side * 0.42], yaw=0 if side < 0 else 180)


def lunch(t, kind, who, f='happy', skip=()):
    """these people sit at their places with that soup in front of them"""
    for w in who:
        b = w.split('_')[0]; seat(t, w, *SEATS[b], f)
        if w not in skip:
            tray(t, kind, *SEATS[b])


NEAR, ALLK = ('ren', 'tyler', 'omar', 'mei'), ('ren', 'tyler', 'bully1', 'zuri', 'bully2', 'ida', 'finn', 'jonah', 'mei', 'omar')
PUDS = [(4.2, -2.6, 0.75), (-0.8, -5.6, 0.9), (15.6, 5.4, 0.8), (-3.6, 3.0, 1.0), (18.4, -4.6, 0.7), (2.2, 6.8, 0.85), (-18.2, 5.0, 0.8), (-5.4, -11.4, 0.7), (12.6, -13.2, 0.75), (19.0, 10.6, 0.8), (0.6, 12.6, 0.9), (-16.8, -12.6, 0.8), (5.6, -11.8, 0.65)]


def puddles(t, n=13, grow=0.0, s=1.0, kitchen=False):
    """nobody mops: from the sad Monday on they stay"""
    for k, (x, z, q) in enumerate(PUDS[:n]):
        pplace(t, f'pu{k}', [x, 0.215, z], yaw=47 * k, scale=(0.05 if grow else q * s))
        if grow:
            Pp(t + 0.05 * (k % 5), 'scale', f'pu{k}', to=q * s, d=grow)
    if kitchen:
        for k, (x, z, q) in enumerate(((-8.6, -29.8, 0.62), (-5.2, -21.0, 0.7), (6.0, -30.4, 0.6))):
            pplace(t, f'pk{k}', [x, 0.215, z], yaw=60 * k, scale=q)


def steam(t, d, x, y, z, s=0.4, c=(1, 0.95, 0.86), n=12, op=0.3):
    ps(t, d, 'steam', [x, y, z], n=n, box=[0.55 * s, 0.05, 0.55 * s], size=[0.4 * s, 1.6 * s], cols=[list(c)], op=op)


def notes(t, d, at, n=5, spread=1.2, rise=2.4, s=0.7, yaw=180, model='nt'):
    """music notes or little hearts popping up and floating away"""
    for k in range(n):
        pid = f'{model}{_n[0] % 12}'; _n[0] += 1; t0 = t + d * 0.6 * k / max(1, n - 1); a = k * 2.4; life = max(0.5, min(1.4, t + d - t0))
        pplace(t0, pid, [at[0] + math.cos(a) * spread * 0.3, at[1], at[2] + math.sin(a) * spread * 0.2], yaw=yaw, scale=0.08); Pp(t0, 'scale', pid, to=s * (0.8 + 0.12 * (k % 4)), d=0.16)
        pmove(t0, pid, [at[0] + math.cos(a) * spread, at[1] + rise * (0.75 + 0.12 * (k % 4)), at[2] + math.sin(a) * spread * 0.4], life, ease='out'); Pp(t0 + life, 'hide', pid)


for k_ in range(14):
    for kd in ('happy', 'sad', 'crush'):
        prop(f'tr_{kd}{k_}', 'tray_' + kd)
for k_ in range(12):
    prop(f'nt{k_}', 'note16'); prop(f'hr{k_}', 'heart_red' if k_ % 2 else 'heart_pink')
for k_ in range(13):
    prop(f'pu{k_}', 'puddle')
for k_ in range(3):
    prop(f'pk{k_}', 'puddle')
for k_ in range(16):
    prop(f'coin{k_}', 'carrot_coin')
for p_, m_ in {'vend': 'vending', 'bucket': 'mop_bucket', 'mop': 'mop', 'wsign': 'wet_sign', 'pot': 'soup_pot', 'pot_h': 'soup_pot_happy', 'pot_s': 'soup_pot_sad', 'pot_p': 'soup_pot_plain', 'pot_c': 'soup_pot_crush', 'serve': 'soup_pot_happy', 'serve_s': 'soup_pot_sad', 'gpot_h': 'soup_pot_happy', 'gpot_s': 'soup_pot_sad', 'gpot_c': 'soup_pot_crush',
               'lad': 'ladle', 'lad2': 'ladle', 'spo': 'soup_spoon', 'spo2': 'soup_spoon', 'mach': 'lunch_machine', 'tm': 'tray_machine', 'bm': 'bowl_machine', 'bh': 'bowl_happy', 'bs': 'bowl_sad', 'bp': 'bowl_plain', 'bc': 'bowl_crush', 'three': 'bowls_three', 'clk': 'clock_5', 'veg': 'board_veg', 'rec': 'recipe_up', 'poem': 'poem', 'mon': 'heart_monitor', 'iv': 'iv_stand', 'cru': 'crutches', 'cards': 'get_well', 'ban': 'banner_cobb',
               'flo': 'bouquet', 'flo2': 'bouquet', 'pup': 'puppy_sit', 'piz': 'pizza16', 'piz2': 'pizza16', 'piz3': 'pizza16', 'pbox': 'pizza_tray16', 'coo': 'cookies', 'coo1': 'cookie_one', 'coo2': 'cookie_one', 'din': 'dinner_plain', 'milk': 'milk_carton', 'cup': 'cupcake', 'hbr': 'heart_broken', 'hw': 'heart_red', 'hbL': 'heart_half_l', 'hbR': 'heart_half_r', 'knife': 'knife16', 'carr': 'carrot16', 'cbo': 'cut_board', 'milk2': 'milk_open', 'hank': 'hanky', 'uh0': 'tray_sad', 'uh1': 'tray_sad', 'uh2': 'tray_sad', 'uh3': 'tray_sad', 'stray': 'tray_happy', 'car': 'car', 'rp': 'puddle', 'gp': 'puddle'}.items():
    prop(p_, m_)
for n_, c_, i_, r_ in (('warm', (255, 210, 150), 9, 13), ('key', (255, 232, 200), 6, 11), ('cold', (170, 200, 255), 7, 12), ('gold', (255, 190, 90), 10, 12), ('pink', (255, 130, 170), 9, 12), ('red', (255, 60, 40), 9, 11), ('dawn', (150, 180, 255), 8, 13), ('door', (255, 220, 160), 18, 15), ('soft', (255, 226, 190), 4, 9)):
    prop('lt_' + n_, 'chalk_dot', scale=0.01, glow={'color': list(c_), 'i': i_, 'r': r_, 'y': 0, 'halo': 0})
PS = 0.62                                                                              # the pot on the stove
LADLE = dict(bone='rhand', offset=(0, 0.4, -0.1), rot=(-65, 0, 0), scale=0.85)
STIR = dict(rSx=1.25, rSz=-0.25, neckX=-0.2)


def cobb_door(t, f='smile', mop=True):
    """his place: beside the door, both hands on the mop"""
    put(t, 'cobb', 21.3, 4.4, 82, 0, f, rSx=1.0, rSz=0.2)
    if mop:
        attach(t, 'mop', 'cobb', 'rhand', (0.1, -2.9, -0.35), (-57, 0, 0), 1.0)
    pplace(t, 'bucket', [22.3, 0.2, 7.2], yaw=60)


SIP = dict(rSx=1.85, rSz=-0.42)


def spoon(t, who, pid='spo', s=1.3, d=3.0, ramp=0.05, **more):
    """the spoon goes to the mouth: its bowl sits at the lips, its handle ends in the hand (solved in torso space for the SIP pose)"""
    from scipy.spatial.transform import Rotation as Ro
    import numpy as np
    arm = Ro.from_euler('XYZ', [SIP['rSx'], 0, SIP['rSz'] + 0.035]); sh = np.array([1.5, 1.5, 0]); grip = sh + arm.apply([0, -1.35, 0]); lips = np.array([0.02, 2.36, -0.86])
    u = (grip - lips) / np.linalg.norm(grip - lips); org = lips + u * 0.7 * s; y = arm.inv().apply(u); z = arm.inv().apply([0, 1, 0.2]); z -= y * z.dot(y); z /= np.linalg.norm(z); x = np.cross(y, z)
    rot = Ro.from_matrix(np.column_stack([x, y, z])).as_euler('XYZ', degrees=True); off = arm.inv().apply(org - sh) - [0, -1.6, 0]
    attach(t, pid, who, 'rhand', tuple(round(float(v), 3) for v in off), tuple(round(float(v), 1) for v in rot), s); move(t, who, d, ramp, **{**SIP, **more})


def cheer(t, d, *who):
    """both arms straight up, bouncing (never sideways into the neighbour)"""
    for w in who:
        for k in range(int(d / 0.16)):
            move(t + 0.16 * k, w, 0.17, 0.08, rSx=2.95 - 0.3 * (k % 2), lSx=2.65 + 0.3 * (k % 2), rSz=0.1, lSz=-0.1)


def patient(t, f='sad', **k):
    put(t, 'cobb_bed', BED[0], BED[1] + 1.35, 0, 2.98 - 1.7 * 0.98, f, **{**dict(rHx=1.5, lHx=1.5, leanX=0.22, rSx=0.5, lSx=0.5), **k})


def ward(t):
    pplace(t, 'mon', [3.9, 2.9, 6.5], yaw=20); pplace(t, 'iv', [-2.9, 0.2, 3.9]); pplace(t, 'cru', [8.4, 0.2, 5.6], yaw=40)
