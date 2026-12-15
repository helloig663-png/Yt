"""Series 117 hair/hats -> shared/hair.json (head-centre studs, front = -Z). Run from the repo root."""
import json
import math

H = json.load(open('shared/hair.json'))


def b(size, pos, c, rot=None, shape='ball', **kw):
    d = {'shape': shape, 'size': size, 'pos': pos, 'c': c}
    if rot:
        d['rot'] = rot
    d.update(kw)
    return d


def rim(c, r=0.57, y=0.16, a0=-110, a1=110, step=18, size=(0.34, 0.5, 0.26)):
    """hair that hugs the back half of the head, ear to ear"""
    return [b(list(size), [math.sin(math.radians(a)) * r, y, math.cos(math.radians(a)) * r], c, rot=[0, a, 0])
            for a in range(a0, a1 + 1, step)]


# (old propeller beanie, kept for reference)
# Milo: a classic Roblox propeller beanie (red / yellow / blue / green quarters) over dark curls poking out at the sides
RED, YEL, BLU, GRN = [222, 52, 52], [250, 206, 40], [44, 110, 220], [70, 180, 80]
H['propeller_curls'] = (
    [b([0.36, 0.36, 0.36], [math.sin(math.radians(a)) * 0.6, 0.08 + 0.05 * math.cos(math.radians(a * 2)), math.cos(math.radians(a)) * 0.6], 'hair')
     for a in range(-120, 121, 20)]                                                     # curls round the back and over the ears
    + [b([0.3, 0.3, 0.3], [-0.42, 0.3, -0.5], 'hair'), b([0.26, 0.26, 0.26], [-0.2, 0.36, -0.58], 'hair')]   # a curl peeking out at the front
    + [b([1.36, 0.8, 1.36], [0, 0.42, 0.04], BLU),                                      # beanie dome
       b([1.38, 0.1, 1.38], [0, 0.5, 0.04], RED, shape='cyl'),                         # red and yellow rings round it
       b([1.18, 0.1, 1.18], [0, 0.68, 0.04], YEL, shape='cyl')]
    + [b([1.4, 0.14, 1.4], [0, 0.2, 0.04], [250, 250, 250], shape='cyl'),               # white band
       b([0.12, 0.34, 0.12], [0, 0.92, 0.04], [60, 60, 66], shape='cyl'),               # stem
       b([0.2, 0.12, 0.2], [0, 1.1, 0.04], YEL, shape='cyl'),                           # hub
       b([1.2, 0.05, 0.24], [0.0, 1.13, 0.04], RED, shape='block', rot=[0, 25, 8]),     # propeller blades
       b([1.2, 0.05, 0.24], [0.0, 1.13, 0.04], BLU, shape='block', rot=[0, -65, -8])])

# Draven: short dark hair under a black sweatband (the crimson-tipped spikes are 3D cones in his layers)
H['sweatband_spikes'] = [
    b([1.38, 0.62, 1.4], [0, 0.34, 0.08], 'hair'),
    b([0.14, 0.4, 0.34], [-0.61, 0.0, -0.02], 'hair', shape='block'), b([0.14, 0.4, 0.34], [0.61, 0.0, -0.02], 'hair', shape='block'),   # sideburns
    b([1.3, 0.2, 1.3], [0, 0.4, 0.02], 'hat', shape='cyl'),                                    # sweatband
    b([0.34, 0.16, 0.05], [0, 0.4, -0.665], 'hair2', shape='block'),                           # crimson stripe on the band
]

# Mr Sable: a black mortarboard (square board, gold tassel) over slicked silver hair and a low knot at the nape
H['mortarboard'] = rim('hair', y=0.14) + [
    b([1.3, 0.5, 1.32], [0, 0.32, 0.06], 'hair'),
    b([0.46, 0.4, 0.4], [0, -0.06, 0.66], 'hair'),                                             # low knot
    b([1.32, 0.34, 1.32], [0, 0.52, 0.04], 'hat', shape='cyl'),                                # skull cap
    b([1.86, 0.08, 1.86], [0, 0.72, 0.04], 'hat', shape='block', rot=[0, 45, 0], noShadow=True),   # the board
    b([0.14, 0.06, 0.14], [0, 0.78, 0.04], 'hair2', shape='cyl'),                              # button
    b([0.05, 0.05, 0.7], [0.3, 0.775, 0.34], 'hair2', shape='block', rot=[0, 45, 0]),          # cord to the corner
    b([0.05, 0.5, 0.05], [0.56, 0.52, 0.6], 'hair2', shape='block'),                           # hanging tassel
    b([0.12, 0.2, 0.12], [0.56, 0.22, 0.6], 'hair2', shape='cyl'),
]

def curly_mass():
    """thick springy curls: three staggered rows of overlapping curls round the sides and back, a dense crown under the hat,
    and a curly fringe across the forehead under the brim (user: the thin rim looked like hair loss)"""
    out = []
    for row, (y, r, sz, a_max) in enumerate(((-0.1, 0.6, 0.36, 100), (0.12, 0.64, 0.4, 112), (0.28, 0.63, 0.36, 124))):
        step = 13
        for k, a in enumerate(range(-a_max, a_max + 1, step)):
            j = ((k * 37 + row * 11) % 7 - 3) * 0.012                        # a little jitter so it reads as curls, not beads
            aa = math.radians(a + (row % 2) * step / 2)
            out.append(b([sz, sz * 0.95, sz], [math.sin(aa) * (r + j), y + j, math.cos(aa) * (r + j)], 'hair'))
    out.append(b([1.34, 0.7, 1.34], [0, 0.28, 0.08], 'hair'))                  # the dense middle
    for k, x in enumerate((-0.44, -0.27, -0.1, 0.08, 0.25, 0.42)):            # fringe under the brim
        out.append(b([0.27, 0.27, 0.2], [x, 0.34 - 0.04 * (k % 2), -0.55], 'hair'))
    return out


# Milo (magic academy): an oversized floppy wizard hat (midnight blue, gold band, a yellow star) over thick dark curls
STAR = [252, 214, 60]
tip = [([1.5, 0.36, 1.5], [0, 0.6, 0.04], 0, 'hat'), ([1.2, 0.36, 1.2], [0, 0.92, 0.08], -6, 'hat'), ([0.92, 0.36, 0.92], [0.04, 1.22, 0.14], -12, 'hat'),
       ([0.66, 0.34, 0.66], [0.12, 1.5, 0.2], -22, 'hat'), ([0.44, 0.32, 0.44], [0.26, 1.74, 0.26], -40, 'hat'), ([0.28, 0.3, 0.28], [0.46, 1.88, 0.3], -70, 'hat'),
       ([0.18, 0.28, 0.18], [0.66, 1.86, 0.32], -110, 'hat')]
H['wizard_floppy'] = (
    curly_mass()
    + [b([2.3, 0.08, 2.3], [0, 0.36, 0.04], 'hat', shape='cyl', rot=[-4, 0, 0], noShadow=True)]          # wide floppy brim, tipped back a little
    + [b(s_, p_, c, rot=[0, 0, r] if r else None, shape='cyl') for s_, p_, r, c in tip]
    + [b([1.54, 0.16, 1.54], [0, 0.48, 0.04], 'hair2', shape='cyl'),                                       # gold band
       b([0.3, 0.3, 0.08], [0, 0.82, -0.6], STAR, shape='ball', rot=[-8, 0, 0]),                            # star on the front
       b([0.2, 0.2, 0.2], [0.8, 1.8, 0.33], STAR)])                                                         # a pompom star at the tip

json.dump(H, open('shared/hair.json', 'w'), indent=1)
print('hair:', len(H['propeller_curls']), len(H['sweatband_spikes']), len(H['mortarboard']))
