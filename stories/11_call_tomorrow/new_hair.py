"""Story 11 "Call From Tomorrow" hair -> shared/hair.json (head-centre studs, front = -Z). Run from the repo root after tools/hair_roblox.py."""
import json
import math
import sys

sys.path.insert(0, 'tools')
from hair_roblox import PATH, lock, strands, P, ball, cyl, dome, back_shell, ring, fringe

H = {}

# Mom: long hair twisted up at the back of her head and held in a big tortoiseshell claw clip, a side parting,
# two loose face-framing strands hanging down past her cheeks
m = dome(h=0.72, y=0.42) + back_shell(h=0.86, y=0.24)
m += [ball([1.1, 0.6, 0.5], [0, 0.0, 0.46])]                                    # hidden fill: the nape
for a in range(-150, 151, 20):                                                 # everything combed back to the twist at the back
    if abs(a) < 40:
        continue
    m += strands(P(a, 0.6, 0.5 if abs(a) < 100 else 0.3), [math.sin(math.radians(a)) * 0.16, 0.5, 0.6], 0.42, bend=0.12, n=1)
m += fringe([-30, -14, 4, 22, 40], y_root=0.74, y_tip=0.5, r_root=0.16, sweep=26, w=0.42, bend=0.3)   # side-parted top swept to her left
for k in range(7):                                                             # the twist: a fat roll going up the back of her head
    y = 0.16 + k * 0.1
    m += [ball([0.5 - 0.03 * k, 0.26, 0.4], [0.06 * math.sin(k * 1.4), y, 0.66 - 0.02 * k], rot=[0, 0, 28 * ((k % 2) * 2 - 1)])]
m += [ball([0.62, 0.36, 0.34], [0, 0.82, 0.62]),                                   # the twisted top, spilling over the clip
      ball([0.46, 0.28, 0.3], [0.18, 0.88, 0.6]), ball([0.42, 0.26, 0.28], [-0.18, 0.86, 0.6])]
for s in (-1, 1):                                                              # the claw clip: two jaws across the twist
    m += [cyl([0.2, 0.74, 0.22], [0, 0.62 + s * 0.13, 0.84], 'hat', rot=[0, 0, 90], plain=True)]
for k in range(6):                                                             # its teeth biting into the twist
    m += [ball([0.08, 0.3, 0.1], [-0.3 + k * 0.12, 0.62, 0.86], 'hat', plain=True)]
for s in (-1, 1):                                                              # the loose face-framing strands
    m += [lock(P(s * 46, 0.62, 0.5), P(s * 50, 0.68, -0.32), 0.24, bend=0.35, out=[s * 1, 0, -0.3])]
H['claw_clip'] = m

# Dad: a flat-top: short hair brushed straight up into a flat, squared-off top, grey at the temples
d = back_shell(h=0.82, y=0.1) + [ball([1.22, 0.62, 1.16], [0, 0.6, 0.08])]           # hidden core under the brushed-up hair
for k in range(26):                                                             # brushed straight up all round, ending level
    a_ = -180 + k * 360 / 26
    r0 = 0.6
    root, tip = P(a_, r0, 0.28 if abs(a_) > 60 else 0.42), P(a_, r0 + 0.02, 0.92)
    d += [lock(root, tip, 0.4, 'hair2' if 60 < abs(a_) < 100 else 'hair', bend=0.02, out=[math.sin(math.radians(a_)), 0, -math.cos(math.radians(a_))])]
for k in range(14):                                                             # the flat top: short bristles lying level
    a_ = k * 137.5
    r = 0.52 * math.sqrt((k + 0.5) / 14)
    d += [ball([0.34, 0.1, 0.34], [math.sin(math.radians(a_)) * r, 0.9, 0.08 - math.cos(math.radians(a_)) * r])]
H['flat_top'] = d

# Bea: two high pigtails sticking out at the sides with big pink bows, short straight bangs
b = dome(h=0.72, y=0.42) + back_shell(h=0.96, y=0.18)
b += fringe([-48, -30, -12, 6, 24, 42], y_root=0.72, y_tip=0.4, r_root=0.24, w=0.4, bend=0.2, lens=[0.0, 0.03, -0.02])
b += ring(64, 296, 12, 0.6, 0.18, r_root=0.6, r_tip=0.64, w=0.4, bend=0.18)
for s in (-1, 1):                                                              # the pigtails: bunches of locks bursting out and down
    root = [s * 0.62, 0.66, 0.16]
    b += [ball([0.3, 0.3, 0.3], root), ball([0.6, 0.7, 0.7], [s * 0.94, 0.34, 0.16])]   # tie + the bunch's hidden core
    for k in range(5):
        a = -40 + k * 20
        tip = [s * (1.16 + 0.12 * math.cos(math.radians(a))), 0.1 + 0.14 * math.sin(math.radians(a * 2)), 0.16 + 0.36 * math.sin(math.radians(a))]
        b += [lock(root, tip, 0.38, bend=-0.4, out=[0, 1, 0])]
    b += [ball([0.24, 0.3, 0.3], [s * 0.72, 0.72, 0.16], 'hat', plain=True)]           # the bow: a knot and two loops front and back
    for t in (-1, 1):
        b += [ball([0.16, 0.36, 0.44], [s * 0.74, 0.74, 0.16 + t * 0.3], 'hat', rot=[t * 24, 0, 0], plain=True),
              ball([0.1, 0.34, 0.14], [s * 0.74, 0.46, 0.16 + t * 0.14], 'hat', rot=[t * 20, 0, 0], plain=True)]   # ribbon tails
H['bow_pigtails'] = b

# Milo: a hi-top fade: a tall block of tight coils (short twists all over it), faded short at the sides, big red headphones over it
h = back_shell(h=0.78, y=0.06) + [ball([1.22, 0.4, 1.16], [0, 0.46, 0.08]), ball([1.04, 0.9, 1.0], [0, 0.96, 0.04])]   # fade + hidden hi-top core
for k in range(22):                                                            # short twists standing up round the hi-top
    a_ = k * 360 / 22
    for y0 in (0.6, 0.94):
        h += [lock(P(a_ + (8 if y0 > 0.7 else 0), 0.5, y0), P(a_ + (8 if y0 > 0.7 else 0), 0.53, y0 + 0.48), 0.24, bend=0.15,
                   out=[math.sin(math.radians(a_)), 0, -math.cos(math.radians(a_))])]
for k in range(12):                                                            # coils on the top
    a_ = k * 137.5
    r = 0.4 * math.sqrt((k + 0.5) / 12)
    h += [ball([0.24, 0.16, 0.24], [math.sin(math.radians(a_)) * r, 1.4, 0.04 - math.cos(math.radians(a_)) * r])]
for s in (-1, 1):                                                              # the headphones: ear cups + padded band over the hi-top
    h += [cyl([0.62, 0.24, 0.62], [s * 0.7, 0.0, 0.08], 'hat', rot=[0, 0, 90], plain=True),
          cyl([0.5, 0.08, 0.5], [s * 0.84, 0.0, 0.08], 'hair2', rot=[0, 0, 90], plain=True)]
for k in range(15):                                                            # the padded band, following the arc (tangent)
    th = math.radians(2 + k * 176 / 14)
    phi = math.degrees(math.atan2(0.74 * math.sin(th), 1.38 * math.cos(th)))
    h += [cyl([0.16, 0.34, 0.22], [math.cos(th) * 0.74, 0.04 + math.sin(th) * 1.38, 0.08], 'hat', rot=[0, 0, phi], plain=True)]
H['hightop_phones'] = h

if __name__ == '__main__':
    hair = json.load(open(PATH))
    hair.update(H)
    json.dump(hair, open(PATH, 'w'), indent=1)
    print('hair styles:', ', '.join(f'{k} ({len(v)} pieces)' for k, v in H.items()))
