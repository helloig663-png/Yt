"""Story 10 "Snowmen" hair/hats -> shared/hair.json (head-centre studs, front = -Z). Run from the repo root after tools/hair_roblox.py."""
import json
import math
import sys

sys.path.insert(0, 'tools')
sys.path.insert(0, 'stories/09_gold_rain')
from hair_roblox import PATH, lock, strands, P, ball, cyl, dome, back_shell, ring, fringe
from new_hair import pompom, tight_sides, sideburns

H = {}

# Mom: shoulder-length wavy hair with a centre parting, the ends flipping into soft curls, a red knit headband at the hairline
m = dome(h=0.74, y=0.4, w=1.4) + back_shell(h=1.04, y=0.1, w=1.4, d=1.06)
m += [ball([1.3, 1.2, 0.76], [0, -0.3, 0.38])] + [ball([0.34, 0.8, 0.9], [s * 0.56, -0.26, 0.08]) for s in (-1, 1)]   # hidden fills (neck, sides)
m += ring(70, 290, 17, 0.52, -0.46, r_root=0.62, r_tip=0.68, w=0.5, bend=0.12, jitter=0.3)
for s in (-1, 1):                                                           # centre parting: locks combed down to each side
    m += fringe([s * 6, s * 22, s * 40, s * 58], y_root=0.74, y_tip=0.44, r_root=0.12, sweep=s * 22, w=0.44, bend=0.3, lens=[0.0, 0.04, 0.0, -0.06])
for k in range(17):                                                         # the ends curl up and out
    a = 70 + k * 220 / 16
    m.append(lock(P(a, 0.7, -0.38), P(a + 10, 0.8, -0.6), 0.44, bend=0.8, out=[math.sin(math.radians(a)), -0.4, -math.cos(math.radians(a))]))
m += [cyl([1.4, 0.2, 1.4], [0, 0.5, 0.06], 'hat', rot=[-6, 0, 0], plain=True)]   # the knit headband round the head at the hairline
H['waves_band'] = m

# Tess: long box braids down her back with gold beads at the ends, a centre crown, fluffy pink earmuffs on a band over the top
t = dome(h=0.7, y=0.42) + back_shell(h=0.98, y=0.14)
t += [ball([1.2, 0.8, 0.46], [0, -0.3, 0.44])]                                # hidden fill on the back of the neck
for a in range(-48, 49, 16):                                                # braids combed straight back from the hairline
    t += [lock(P(a, 0.6, 0.48), [math.sin(math.radians(a)) * 0.5, 0.74, 0.32], 0.2, bend=0.08, out=[math.sin(math.radians(a)) * 0.4, 1, 0])]
for k in range(19):                                                         # the braids hanging down the back
    a = 76 + k * 208 / 18
    ln = 1.2 + 0.12 * math.sin(k * 1.9)
    root, tip = P(a, 0.6, 0.6), P(a + 4 * math.sin(k), 0.7 + 0.04 * (k % 3), 0.6 - ln)
    t.append(lock(root, tip, 0.16, depth=0.15, bend=0.05))
    t.append(ball([0.13, 0.15, 0.13], [tip[0] * 1.02, tip[1] + 0.04, tip[2] * 1.02], 'hair2', plain=True))   # gold bead on the end
for s in (-1, 1):                                                           # earmuffs: fluffy puffs over the ears, band over the top
    t += pompom(s * 0.66, -0.02, 0.06, 0.24, 40, 0.16, c='hat', seed=s)
    t += [ball([0.12, 0.42, 0.42], [s * 0.6, -0.02, 0.06], 'hat')]
for k in range(12):                                                         # the band over the top: short rod segments on a half circle
    th = math.radians(8 + k * 164 / 11)
    t += [cyl([0.1, 0.2, 0.12], [math.cos(th) * 0.72, 0.06 + math.sin(th) * 0.8, 0.06], 'hat', rot=[0, 0, math.degrees(th)], plain=True)]
H['braids_muffs'] = t

# Mr. Patel: short grey hair at the back and sides under a brown trapper hat: a snug crown, a thick fur roll round the forehead,
# fur ear flaps folded up at the sides, tied on top with a cord
p = back_shell(h=0.92, y=0.12)
p += [ball([1.32, 0.86, 1.32], [0, 0.6, 0.06], 'hat')]                          # the crown, snug on the head
for k in range(13):                                                         # the fur roll round the forehead: soft overlapping puffs
    a = -84 + k * 14
    p += [ball([0.44, 0.4, 0.34], P(a, 0.66, 0.5 + 0.02 * math.sin(k * 2.1)), 'hair2', rot=[0, -a, 0], plain=True)]
for s_ in (-1, 1):                                                          # ear flaps folded up the sides: fur pads with a leather edge
    p += [ball([0.26, 0.6, 0.7], [s_ * 0.66, 0.62, 0.16], 'hat'), ball([0.22, 0.5, 0.58], [s_ * 0.72, 0.64, 0.16], 'hair2', plain=True)]
H['ushanka'] = p

# Mrs. Holloway: wild white hair pulled up into a big frizzy cloud bun, wisps escaping at the temples, two knitting needles through it
h = dome(h=0.72, y=0.42) + back_shell(h=0.98, y=0.16)
for a in range(-170, 171, 20):                                              # pulled up from the hairline all round to the bun
    h += strands(P(a, 0.62, 0.0 if abs(a) > 90 else 0.42), [math.sin(math.radians(a)) * 0.2, 0.84, 0.16 - math.cos(math.radians(a)) * 0.2], 0.4, bend=0.1, n=1)
h += [ball([1.0, 0.76, 1.0], [0, 1.12, 0.14])]                                # the bun's core (covered by the twist)
for k in range(16):                                                         # a big twisted bun: locks spiralling round the core
    a0, a1 = k * 45, k * 45 + 160
    r0 = [math.cos(math.radians(a0)) * 0.16, 0.86 + k * 0.03, 0.14 + math.sin(math.radians(a0)) * 0.16]
    r1 = [math.cos(math.radians(a1)) * 0.5, 1.08 + 0.12 * math.sin(k * 1.3), 0.14 + math.sin(math.radians(a1)) * 0.5]
    h.append(lock(r0, r1, 0.36, bend=0.45, out=[math.cos(math.radians(a0 + 75)), 0.35, math.sin(math.radians(a0 + 75))]))
for s, c in ((-1, 'hat'), (1, 'hair2')):                                    # the knitting needles, crossed through the bun, ball ends
    rot = [0, 0, s * 58]
    h += [cyl([1.5, 0.07, 0.07], [0, 1.16, 0.14 + s * 0.06], c, rot=rot, plain=True)]
    d = [math.cos(math.radians(s * 58)) * 0.75, math.sin(math.radians(s * 58)) * 0.75]
    h += [ball([0.16, 0.16, 0.16], [d[0], 1.16 + d[1], 0.14 + s * 0.06], c, plain=True)]
H['cloud_bun_needles'] = h

# The weatherman: glossy TV-anchor hair, a deep side parting and a big front wave rolling over to his left, grey temples
w = dome(h=0.68, y=0.4) + back_shell(h=0.96, y=0.16) + tight_sides() + sideburns()
w += [ball([1.0, 0.4, 0.86], [0.06, 0.74, -0.1])]                            # hidden core under the wave
for k in range(8):                                                          # the wave: from the parting (his right) up and over
    z = -0.4 + k * 0.11
    root = [-0.3, 0.7, z]
    tip = [0.5 * math.sqrt(max(0.0, 1 - (z / 0.62) ** 2)) + 0.06, 0.62 + 0.12 * (1 - abs(z)), z - 0.04]
    w += strands(root, tip, 0.5, bend=-0.35, out=[0.2, 1, -0.2], n=2)
H['anchor_wave'] = w

if __name__ == '__main__':
    hair = json.load(open(PATH))
    hair.update(H)
    json.dump(hair, open(PATH, 'w'), indent=1)
    print('hair styles:', ', '.join(f'{k} ({len(v)} pieces)' for k, v in H.items()))
