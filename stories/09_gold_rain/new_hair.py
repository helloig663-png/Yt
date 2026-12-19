"""Story 09 hair/hats -> shared/hair.json (head-centre studs, front = -Z). Run from the repo root after tools/hair_roblox.py."""
import json
import math
import sys

sys.path.insert(0, 'tools')
from hair_roblox import PATH, lock, strands, P, ball, cyl, dome, back_shell, ring, fringe, crown_tufts

H = {}


def rim(c='hair', r=0.575, y=0.18, a0=-110, a1=110, step=15, size=(0.36, 0.52, 0.26)):
    """short hair hugging the back half of the head, ear to ear (overlapping flattened balls: never flares out)"""
    return [ball(list(size), [math.sin(math.radians(a)) * r, y, math.cos(math.radians(a)) * r], c, rot=[0, a, 0]) for a in range(a0, a1 + 1, step)]


# Grandma: a tall wrapped headscarf (hat colour) with a big knot at the front (hair2), silver curls peeking out at the temples
wrap = [ball([1.4, 0.8, 1.42], [0, 0.5, 0.06], 'hat'),                                  # the wrap over the skull
        ball([1.24, 0.7, 1.2], [0, 0.86, 0.14], 'hat'),                                  # the tall crown of the wrap
        ball([0.9, 0.5, 0.9], [0.04, 1.14, 0.18], 'hat'),
        cyl([1.44, 0.2, 1.44], [0, 0.4, 0.06], 'hat'),                                   # the band round the forehead
        ball([0.5, 0.36, 0.3], [-0.18, 0.86, -0.56], 'hat', rot=[0, 0, 30]),          # the knot's two wings
        ball([0.5, 0.36, 0.3], [0.2, 0.9, -0.54], 'hat', rot=[0, 0, -34]),
        ball([0.26, 0.24, 0.22], [0.01, 0.84, -0.62], 'hair2')]   # the knot's middle
wrap += [cyl([1.47, 0.07, 1.47], [0, 0.46, 0.06], 'hair2', rot=[-6, 0, 0], plain=True),          # an orange stripe winding round the wrap
         cyl([1.3, 0.07, 1.3], [0, 0.82, 0.12], 'hair2', rot=[8, 0, 0], plain=True)]
for s in (-1, 1):                                                                       # silver curls at the temples
    wrap += [ball([0.24, 0.26, 0.22], P(s * 70, 0.62, 0.3)), ball([0.22, 0.24, 0.2], P(s * 82, 0.62, 0.14)), ball([0.2, 0.22, 0.2], P(s * 62, 0.63, 0.4))]
H['gran_wrap'] = wrap

# Bea: two big round afro puffs high on the head with yellow bobbles (hair2), a soft curly hairline, centre parting
puffs = dome(h=0.66, y=0.36, w=1.34) + back_shell(h=0.94, y=0.18, w=1.32)
puffs += [ball([0.26, 0.24, 0.24], P(a, 0.63, 0.5)) for a in (-56, -34, -12, 12, 34, 56)]          # little curls on the hairline
puffs += [ball([0.28, 0.28, 0.26], P(a, 0.64, 0.12)) for a in range(90, 271, 30)]                  # curls round the nape
for s in (-1, 1):
    cx, cy, cz = s * 0.5, 0.86, 0.06
    puffs.append(ball([0.86, 0.82, 0.86], [cx, cy, cz]))
    for k in range(10):                                                                  # a bumpy cloud of curls over the puff
        a, e = k * 2.4, (k % 3 - 1) * 0.5
        puffs.append(ball([0.32, 0.3, 0.32], [cx + math.cos(a) * 0.38 * math.cos(e), cy + math.sin(e) * 0.38, cz + math.sin(a) * 0.38 * math.cos(e)]))
    puffs += [cyl([0.46, 0.12, 0.46], [cx * 0.8, 0.6, cz], 'hair2', rot=[0, 0, s * -28], plain=True),     # the band
              ball([0.22, 0.22, 0.22], [cx * 0.62 - s * 0.02, 0.56, -0.24], 'hair2'), ball([0.22, 0.22, 0.22], [cx * 0.62 - s * 0.02, 0.56, 0.32], 'hair2')]  # bobbles
H['afro_puffs'] = puffs

# Leo: a big blond swept-up quiff (locks curling up and back over the forehead), short sides, gold shades (hair2 frame, hat lenses) on top
q = dome(h=0.62, y=0.36) + back_shell(h=0.9, y=0.18) + rim(y=0.24, size=(0.38, 0.6, 0.26))
q += [ball([1.12, 0.46, 0.62], [0, 0.76, -0.3]), ball([0.96, 0.4, 0.7], [0, 0.78, 0.04])]   # the volume of the quiff
for a in (-42, -24, -6, 12, 30):
    q += strands(P(a, 0.56, 0.5), [math.sin(math.radians(a)) * 0.3, 0.9, -0.36], 0.46, bend=-0.3, out=[0, 1, -0.6])   # the quiff rising off the forehead
    q.append(lock([math.sin(math.radians(a)) * 0.3, 0.88, -0.38], [math.sin(math.radians(a)) * 0.34, 0.74, 0.12], 0.4, bend=-0.2, out=[0, 1, 0]))   # rolling back over
q += [lock(P(s * 74, 0.6, 0.42), P(s * 80, 0.625, 0.06), 0.22, depth=0.12, bend=0.05) for s in (-1, 1)]
H['quiff_shades'] = q

# Mr. Henderson: a ginger horseshoe round a shiny bald crown with three long strands combed over the top
co = rim(y=0.14, r=0.57, a0=-86, a1=86, step=12, size=(0.32, 0.46, 0.22))
co += [{'shape': 'block', 'size': [0.62, 0.05, 0.11], 'pos': [0.04, 0.6, d], 'rot': [0, 4 * k, 0], 'c': 'hair'} for k, d in enumerate((-0.26, -0.02, 0.22))]   # the comb-over across the top
co += [{'shape': 'block', 'size': [0.2, 0.05, 0.11], 'pos': [-0.32, 0.58, d], 'rot': [0, 0, 22], 'c': 'hair'} for d in (-0.26, -0.02, 0.22)]                  # draped down the far side
H['combover'] = co

# The Mayor: a tall glossy black pompadour rolled up off the forehead, slicked tight at the sides, no silver (it read as stickers)
pm = dome(h=0.7, y=0.42, w=1.32) + back_shell(h=0.98, y=0.16, w=1.3)                      # slicked tight and smooth at the sides and back
pm += [ball([1.14, 0.64, 0.7], [0, 0.88, -0.32]), ball([1.04, 0.5, 1.0], [0, 0.78, 0.06])]       # the roll, sitting on the head
H['pompadour'] = pm

# The weather lady: big glossy red TV curls to the shoulders, a side part with a swoop over one brow
gc = dome(h=0.74, y=0.4, w=1.4) + back_shell(h=1.04, y=0.1, w=1.4, d=1.06)
gc += ring(66, 294, 15, 0.52, -0.6, r_root=0.62, r_tip=0.8, w=0.52, bend=0.2)                    # full hair falling to the shoulders
gc += fringe([-50, -34, -18], y_tip=0.44, sweep=30, w=0.46, bend=0.35)                         # swept side fringe
for k in range(13):                                                                              # big soft curls at the ends
    a = 70 + k * 220 / 12
    gc.append(ball([0.5, 0.46, 0.5], P(a, 0.78, -0.66 + 0.06 * math.sin(k * 1.3))))
H['glam_curls'] = gc

# Grandpa in 1979: a big round afro with an afro pick (hat colour, fist handle) stuck in the side
af = [ball([1.76, 1.46, 1.66], [0, 0.8, 0.3])]
n = 90
for k in range(n):                                                                        # a dense coat of small curls (fibonacci sphere)
    yy = 1 - 2 * (k + 0.5) / n
    rr, a = math.sqrt(1 - yy * yy), k * 2.39996
    p = [math.cos(a) * rr * 0.86, 0.8 + yy * 0.72, 0.3 + math.sin(a) * rr * 0.8]
    if (p[2] < -0.25 and p[1] < 1.0) or p[1] < 0.25:                                     # keep the face and neck clear
        continue
    af.append(ball([0.3, 0.28, 0.3], p))
af += [lock(P(s * 78, 0.6, 0.42), P(s * 82, 0.625, -0.02), 0.26, depth=0.12, bend=0.05) for s in (-1, 1)]   # sideburns
af += [{'shape': 'block', 'size': [0.04, 0.5, 0.3], 'pos': [0.74, 1.12, 0.18], 'rot': [0, 0, -24], 'c': 'hat'},
       {'shape': 'ball', 'size': [0.22, 0.22, 0.22], 'pos': [0.86, 1.38, 0.18], 'c': 'hat'}]
H['afro_pick'] = af

if __name__ == '__main__':
    hair = json.load(open(PATH))
    hair.update(H)
    json.dump(hair, open(PATH, 'w'), indent=1)
    print('hair styles:', ', '.join(f'{k} ({len(v)} pieces)' for k, v in H.items()))
