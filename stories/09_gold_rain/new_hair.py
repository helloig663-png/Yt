"""Story 09 hair/hats -> shared/hair.json (head-centre studs, front = -Z). Run from the repo root after tools/hair_roblox.py."""
import json
import math
import sys

sys.path.insert(0, 'tools')
from hair_roblox import PATH, lock, strands, P, ball, cyl, dome, back_shell, ring, fringe, crown_tufts

H = {}


def mid(a, b, f=0.5):
    return [a[k] + (b[k] - a[k]) * f for k in range(3)]


def pompom(cx, cy, cz, R, n, w, c='hair', seed=0, skip=None):
    """a round cloud of curly hair: short curved locks radiating out from a hidden core (fibonacci sphere), never a smooth ball"""
    out = [ball([R * 1.8, R * 1.8, R * 1.8], [cx, cy, cz], c)]           # hidden core so no gaps show between the locks
    for k in range(n):
        yy = 1 - 2 * (k + 0.5) / n
        rr, a = math.sqrt(max(0.0, 1 - yy * yy)), k * 2.39996 + seed
        d = [math.cos(a) * rr, yy, math.sin(a) * rr]
        root = [cx + d[0] * R * 0.7, cy + d[1] * R * 0.7, cz + d[2] * R * 0.7]
        tw = [math.cos(a + 1.3) * 0.18, 0.12, math.sin(a + 1.3) * 0.18]      # each curl twists a little sideways
        tip = [cx + d[0] * R * 1.06 + tw[0] * R * 0.5, cy + d[1] * R * 1.06 + tw[1] * R * 0.5, cz + d[2] * R * 1.06 + tw[2] * R * 0.5]
        if skip and skip(tip):
            continue
        out.append(lock(root, tip, w, c, bend=0.7, out=d))
    return out


def tight_sides(y_root=0.46, y_tip=0.02, n=13, c='hair'):
    """short sides and back combed flat to the head (locks hug the skull, no flare)"""
    return ring(86, 274, n, y_root, y_tip, r_root=0.6, r_tip=0.615, w=0.4, bend=0.04, c=c)   # clear of the sideburns (no shared roots)


def sideburns(c='hair', y=0.06):
    return [lock(P(s * 72, 0.605, 0.42), P(s * 77, 0.62, y), 0.24, c, depth=0.1, bend=0.03) for s in (-1, 1)]


# Grandma: silver hair combed up from the nape and temples into a high twisted bun, a wide magenta headband with a bow (hat / hair2)
g = dome(h=0.8, y=0.42) + back_shell(h=0.98, y=0.16)
for a in range(-100, 101, 20):                                             # combed up from the hairline all round to the bun
    a2 = a + 180
    g += strands(P(a2, 0.62, -0.02), [math.sin(math.radians(a2)) * 0.18, 0.78, 0.18 - math.cos(math.radians(a2)) * 0.18], 0.44, bend=0.08)
for a in (-40, -20, 0, 20, 40):                                            # the front swept up and back to the bun, above the band
    g += strands(P(a, 0.6, 0.5), [math.sin(math.radians(a)) * 0.2, 0.86, 0.06], 0.46, bend=-0.12, out=[0, 1, -0.5])
for s in (-1, 1):                                                          # soft silver waves at the temples
    g += strands(P(s * 58, 0.6, 0.48), P(s * 84, 0.63, 0.12), 0.36, bend=0.25)
g += [ball([0.5, 0.46, 0.5], [0, 0.98, 0.2])]                                # the bun's core (covered by the twist)
for k in range(9):                                                         # the twisted bun: locks spiralling round the core
    a0, a1 = k * 40, k * 40 + 150
    r0 = [math.cos(math.radians(a0)) * 0.12, 0.84 + k * 0.035, 0.2 + math.sin(math.radians(a0)) * 0.12]
    r1 = [math.cos(math.radians(a1)) * 0.3, 0.98 + 0.12 * math.sin(k), 0.2 + math.sin(math.radians(a1)) * 0.3]
    g.append(lock(r0, r1, 0.3, bend=0.45, out=[math.cos(math.radians(a0 + 75)), 0.35, math.sin(math.radians(a0 + 75))]))
g += [cyl([1.36, 0.14, 1.36], [0, 0.42, 0.02], 'hat', rot=[-6, 0, 0], plain=True)]   # the headband (low, so the hair shows above it)
g += [ball([0.34, 0.26, 0.14], P(48, 0.68, 0.48), 'hat', rot=[0, -48, 30]), ball([0.34, 0.26, 0.14], P(70, 0.7, 0.46), 'hat', rot=[0, -70, -30]),
      ball([0.14, 0.14, 0.12], P(59, 0.72, 0.47), 'hair2')]                 # its bow, with a gold bead
H['gran_bun'] = g

# Bea: two big curly afro puffs high on the head (radiating curls), hair pulled up to them from the hairline, pink bobbles
b = dome(h=0.66, y=0.38) + back_shell(h=0.94, y=0.18)
for s in (-1, 1):
    pc = [s * 0.52, 0.92, 0.1]
    for a in ([-50, -30, -10] if s < 0 else [10, 30, 50]) + ([110, 140, 170] if s > 0 else [190, 220, 250]):   # pulled up into the puff
        b += strands(P(a, 0.62, 0.38 if abs(a) < 90 else 0.0), mid(pc, [0, 0.7, 0.1], 0.2), 0.42, bend=0.06)
    b += pompom(pc[0], pc[1], pc[2], 0.4, 72, 0.28, seed=s)
    b += [cyl([0.4, 0.13, 0.4], [s * 0.36, 0.7, 0.1], 'hair2', rot=[0, 0, -s * 34], plain=True),
          ball([0.2, 0.2, 0.2], [s * 0.3, 0.66, -0.16], 'hair2'), ball([0.2, 0.2, 0.2], [s * 0.3, 0.66, 0.36], 'hair2')]
b += [lock(P(a, 0.6, 0.5), P(a + 6, 0.64, 0.36), 0.26, bend=0.5) for a in (-46, -24, 24, 46)]   # baby curls on the hairline
H['afro_puffs'] = b

# Leo: a big blond quiff built from layered locks rising up off the forehead and rolling back, short combed sides
q = dome(h=0.62, y=0.36) + back_shell(h=0.92, y=0.18) + tight_sides() + sideburns()
q += [ball([1.04, 0.44, 0.9], [0, 0.74, -0.12])]                         # hidden core that fills the quiff (covered by locks)
for k, a in enumerate((-48, -32, -16, 0, 16, 32, 48)):                  # the front wave: up and a little forward
    x = math.sin(math.radians(a))
    q += strands([x * 0.42, 0.9 + 0.03 * math.cos(k * 1.7), -0.32], P(a, 0.6, 0.56), 0.54, bend=0.18, out=[x, 0.3, -1], n=2)
for k, a in enumerate((-44, -22, 0, 22, 44)):                           # rolling back over the top to the crown
    x = math.sin(math.radians(a))
    q += strands([x * 0.4, 0.93, -0.24], [x * 0.46, 0.66, 0.38], 0.54, bend=0.1, out=[x * 0.5, 1, 0], n=2)
H['quiff'] = q

# Mr. Henderson: thick ginger hair with a deep side parting, combed across the top in a big swoop, short sides, sideburns
h = dome(h=0.68, y=0.4) + back_shell(h=0.96, y=0.16) + tight_sides() + sideburns(y=0.0)
for k in range(8):                                                       # the swoop from the parting (his right) across to the left
    z = -0.5 + k * 0.14
    root = [-0.3, 0.7 - 0.5 * z * z, z * 0.9]
    tip = [math.sqrt(max(0.0, 0.62 ** 2 - z * z)), 0.42 - 0.04 * (k % 2), z]
    h += strands(root, tip, 0.48, bend=-0.12, out=[0.3, 1, 0], n=2)
h += strands([-0.34, 0.66, -0.46], [-0.6, 0.42, -0.2], 0.34, bend=0.06)   # the short side below the parting
H['side_swoop'] = h

# The Mayor: glossy slicked-back hair with volume on top: every lock combed from the hairline straight back over the crown
pm = dome(h=0.8, y=0.44, w=1.34, z=0.1) + back_shell(h=0.98, y=0.16) + sideburns()
pm += ring(84, 276, 13, 0.5, -0.02, r_root=0.6, r_tip=0.615, w=0.42, bend=0.04)
for k, a in enumerate((-48, -32, -16, 0, 16, 32, 48)):                  # combed back over the top, lifted at the front
    x = math.sin(math.radians(a))
    pm += strands(P(a, 0.6, 0.5), [x * 0.42, 0.8, 0.06], 0.5, bend=0.3, out=[x * 0.3, 1, -0.2], n=3)                 # hairline up to the crown
    pm += strands([x * 0.42, 0.82, -0.04], P(a + 180 if a < 0 else a - 180, 0.615, 0.22), 0.46, bend=0.06, out=[x * 0.3, 0.6, 1], n=1)   # crown down to the back
for k, a in enumerate((-30, -10, 10, 30)):                               # a second layer on the crown so the top looks full
    x = math.sin(math.radians(a))
    pm += strands([x * 0.3, 0.76, -0.3], [x * 0.38, 0.82, 0.3], 0.46, bend=0.2, out=[x * 0.3, 1, 0], n=2)
H['slick_back'] = pm

# The weather lady: long glossy red hair to the shoulders, a swept side fringe, the ends curling up (curled locks)
gc = dome(h=0.74, y=0.4, w=1.4) + back_shell(h=1.04, y=0.1, w=1.4, d=1.06)
gc += [ball([1.26, 1.3, 0.56], [0, -0.36, 0.42])]                       # hidden fill: the hair lies on the back of the neck and shoulders
gc += ring(72, 288, 15, 0.52, -0.5, r_root=0.62, r_tip=0.68, w=0.52, bend=0.06)
gc += fringe([-50, -34, -18, -2], y_tip=0.46, sweep=34, w=0.46, bend=0.35, lens=[0.0, 0.02, 0.04, 0.06])
for k in range(15):                                                      # the ends flip out and curl up
    a = 66 + k * 228 / 14
    gc.append(lock(P(a, 0.68, -0.42), P(a + 8, 0.8, -0.62), 0.46, bend=0.75, out=[math.sin(math.radians(a)), -0.4, -math.cos(math.radians(a))]))
H['glam_curls'] = gc

# Grandpa in 1979: a big round afro of radiating curls (face clear), sideburns, a red afro pick in the side
af = sideburns(y=-0.04) + pompom(0, 0.8, 0.28, 0.8, 130, 0.34, seed=0.4,
                                 skip=lambda t: (t[2] < -0.42 and t[1] < 1.02) or t[1] < 0.22)
af += [{'shape': 'block', 'size': [0.04, 0.5, 0.3], 'pos': [0.82, 1.18, 0.16], 'rot': [0, 0, -24], 'c': 'hat'},
       {'shape': 'ball', 'size': [0.22, 0.22, 0.22], 'pos': [0.94, 1.42, 0.16], 'c': 'hat'}]
H['afro_pick'] = af

if __name__ == '__main__':
    hair = json.load(open(PATH))
    hair.update(H)
    json.dump(hair, open(PATH, 'w'), indent=1)
    print('hair styles:', ', '.join(f'{k} ({len(v)} pieces)' for k, v in H.items()))
