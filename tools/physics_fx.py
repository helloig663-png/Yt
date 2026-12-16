"""Simple rigid-body physics for story props -> keyframed 'move' actions (the engine plays moves as straight segments).

Gravity at Roblox-character scale: a 5-stud character is ~1.8 m, so 1 stud ~ 0.36 m and g = 9.8 / 0.36 ~ 27 studs/s^2.

    from physics_fx import tumble, arrow_bounce, shatter_shards
    actions += tumble('shard3', t0, pos, vel, spin, ...)          # anything thrown: falls, bounces, slides, rests (optionally fades)
    actions += arrow_bounce('arrow1', t0, start, hit, normal, ...) # an arrow flies in point-first, glances off, tumbles, lands, fades
"""
import math
import random

G = 27.0


def _ori_from_vel(v):
    hz = math.hypot(v[0], v[2])
    return math.degrees(math.atan2(v[1], hz)), math.degrees(math.atan2(-v[0], -v[2]))   # (pitch, yaw) so the model's -Z points along v


def tumble(prop, t0, pos, vel, spin=(0, 0, 0), ori=(0, 0, 0), ground=0.2, half=0.1, rest=0.28, friction=0.55, life=3.0,
           dt=1 / 15, fade_at_rest=0.35, fade_d=0.3, fade_air=None, sparkle=None, g=G):
    """simulate a thrown prop. ori/spin = (pitch, yaw, roll) degrees and degrees/s. fade_air: seconds after t0 to dissolve in the air
    (before landing). sparkle: fx colour [r,g,b] 0..1 to burst where it dissolves. Returns actions."""
    x, y, z = pos
    vx, vy, vz = vel
    p, yw, r = ori
    sp, sy, sr = spin
    acts = [{'t': round(t0, 3), 'a': 'place', 'prop': prop, 'pos': [round(x, 3), round(y, 3), round(z, 3)], 'yaw': round(yw, 1), 'pitch': round(p, 1), 'roll': round(r, 1)},
            {'t': round(t0, 3), 'a': 'show', 'prop': prop}, {'t': round(t0, 3), 'a': 'fade', 'prop': prop, 'to': 1, 'd': 0.01}]
    t, rested, sub = 0.0, None, 8
    end = life
    while t < life:
        for _ in range(sub):                                                   # integrate finely, emit one keyframe per dt
            h = dt / sub
            vy -= g * h
            x, y, z = x + vx * h, y + vy * h, z + vz * h
            p, yw, r = p + sp * h, yw + sy * h, r + sr * h
            if y < ground + half:
                y = ground + half
                if abs(vy) > 1.5:
                    vy = -vy * rest; vx *= friction; vz *= friction; sp *= 0.5; sr *= 0.5; sy *= 0.6
                else:
                    vy = 0.0
                    dec = 14.0 * h                                             # sliding friction
                    sp_h = math.hypot(vx, vz)
                    if sp_h <= dec:
                        vx = vz = 0.0
                    else:
                        vx -= vx / sp_h * dec; vz -= vz / sp_h * dec
                    sp *= 0.85; sr *= 0.85; sy *= 0.85
                    p += (round(p / 90) * 90 - p) * 0.15                          # settle flat
                    r += (round(r / 90) * 90 - r) * 0.15
        t += dt
        acts.append({'t': round(t0 + t - dt, 3), 'a': 'move', 'prop': prop, 'to': [round(x, 3), round(y, 3), round(z, 3)], 'yaw': round(yw, 1),
                     'pitch': round(p, 1), 'roll': round(r, 1), 'd': round(dt, 3), 'ease': 'linear'})
        if fade_air is not None and t >= fade_air:
            end = t; break
        if rested is None and y <= ground + half + 1e-3 and vy == 0 and math.hypot(vx, vz) < 0.05:
            rested = t
        if rested is not None and t >= rested + fade_at_rest:
            end = t; break
    acts.append({'t': round(t0 + end, 3), 'a': 'fade', 'prop': prop, 'to': 0, 'd': fade_d})
    if sparkle:
        acts.append({'t': round(t0 + end, 3), 'a': 'fx', 'kind': 'sparkle', 'at': [round(x, 2), round(y + 0.2, 2), round(z, 2)], 'd': 0.5, 'n': 8, 'radius': 0.5, 'color': sparkle})
    acts.append({'t': round(t0 + end + fade_d + 0.02, 3), 'a': 'hide', 'prop': prop})
    return acts


def arrow_bounce(prop, t0, start, hit, normal, speed=70.0, bounce=0.32, seed=1, sparkle=(0.5, 1.0, 0.95)):
    """an arrow flies point-first from start to hit, glances off a hard surface (normal), tumbles, lands, slides and fades."""
    R = random.Random(seed)
    d = [hit[i] - start[i] for i in range(3)]
    L = math.sqrt(sum(q * q for q in d))
    T = L / speed
    v = [q / L * speed for q in d]
    pitch, yaw = _ori_from_vel(v)
    acts = [{'t': round(t0, 3), 'a': 'place', 'prop': prop, 'pos': list(start), 'yaw': round(yaw, 1), 'pitch': round(pitch, 1), 'roll': 0},
            {'t': round(t0, 3), 'a': 'show', 'prop': prop}, {'t': round(t0, 3), 'a': 'fade', 'prop': prop, 'to': 1, 'd': 0.01},
            {'t': round(t0, 3), 'a': 'move', 'prop': prop, 'to': list(hit), 'd': round(T, 3), 'ease': 'linear'}]
    th = t0 + T
    n = normal
    dn = sum(v[i] * n[i] for i in range(3))
    refl = [(v[i] - 2 * dn * n[i]) * bounce for i in range(3)]                 # glance off, losing most of its speed
    refl[0] += R.uniform(-4, 4); refl[1] += R.uniform(3, 7)                     # kicked up and aside
    acts.append({'t': round(th, 3), 'a': 'fx', 'kind': 'shards', 'at': [round(q, 2) for q in hit], 'd': 0.35, 'n': 10, 'color': [0.75, 1.0, 0.95]})
    acts += tumble(prop, th, hit, refl, spin=(R.choice((-1, 1)) * R.uniform(700, 1100), R.uniform(-200, 200), R.uniform(-400, 400)),
                   ori=(pitch, yaw, 0), half=0.12, rest=0.3, friction=0.5, life=3.0, fade_at_rest=0.4, fade_d=0.35, sparkle=list(sparkle))[3:]
    return acts


def shatter_shards(prefix, t0, centres, impact, away, seed=7, fade_air=(0.45, 0.8), sparkle=(1.0, 0.85, 0.45)):
    """a shield breaking: each piece (centre in world) flies out from the impact point and away from the attacker, spinning,
    and dissolves into sparkles in the air. Returns (actions, prop ids)."""
    R = random.Random(seed)
    acts, ids = [], []
    for k, c in enumerate(centres):
        pid = f'{prefix}{k}'
        ids.append(pid)
        dx, dy = c[0] - impact[0], c[1] - impact[1]
        dist = math.hypot(dx, dy) + 0.3
        out = 9 + R.uniform(0, 7)
        vel = [dx / dist * out + R.uniform(-2, 2), dy / dist * out * 0.6 + R.uniform(3, 8), 0.0]
        vel = [vel[0] + away[0] * R.uniform(6, 13), vel[1], vel[2] + away[2] * R.uniform(6, 13)]
        acts += tumble(pid, t0, c, vel, spin=(R.uniform(-600, 600), R.uniform(-400, 400), R.uniform(-600, 600)), ori=(0, 0, 0),
                       half=0.05, fade_air=R.uniform(*fade_air), fade_d=0.25, sparkle=list(sparkle))
    return acts, ids
