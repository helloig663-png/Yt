"""Series 117: Kai's hair, sculpted as one mesh (tools/hair_sculpt.py) -> shared/hair.json 'kai_swept'. Run from the repo root.
Copper hair, parted on his right: a long fringe sweeps across the forehead and falls past his left temple, the other side is tucked
behind the ear (that's where the quill sits), tousled layers down to the nape."""
import math
import sys

import numpy as np

sys.path.insert(0, 'tools')
from hair_sculpt import Sculpt, polar, save

sin, cos, rad = math.sin, math.cos, math.radians


def kai():
    S = Sculpt(seed=21)
    S.cap(lambda a: float(np.interp(a, [-180, -140, -100, -66, -44, 0, 40, 58, 74, 96, 140, 180], [-0.44, -0.42, -0.3, -0.1, 0.5, 0.52, 0.52, 0.34, -0.02, -0.12, -0.42, -0.44])), th=0.05)
    S.blob([-0.03, 0.56, 0.08], [1.18, 0.62, 1.12])
    S.blob([0, 0.0, 0.34], [1.24, 1.05, 0.72])
    P = 0.2                                                                        # the parting (his right)
    # the fringe: lifts off the parting, rolls across the forehead, falls past the left temple
    for k, (z, a1, a2, y2, a3, y3, w) in enumerate(((-0.42, -14, -30, 0.5, -50, 0.4, 0.15), (-0.32, -26, -44, 0.46, -60, 0.18, 0.17), (-0.2, -40, -58, 0.4, -68, -0.04, 0.18), (-0.06, -56, -72, 0.36, -80, -0.24, 0.18))):
        S.clump([('xyz', P, 0.62, z), ('xyz', P - 0.22, 0.62, z - 0.03), (a1, 0.58), (a2, y2), (a3, y3)], w, 0.085, (0.07, 0.17, 0.17, 0.13, 0.07), root=0.5, tip=0.14, belly=0.48, ridges=2, groove=0.1)
    # two short wisps breaking away from it over the brow
    S.clump([('xyz', P - 0.02, 0.62, -0.36), (2, 0.58), (-14, 0.44)], 0.1, 0.055, (0.1, 0.13, 0.07), root=0.6, tip=0.08, ridges=1)
    S.clump([('xyz', P + 0.02, 0.62, -0.36), (30, 0.58), (44, 0.44)], 0.11, 0.06, (0.08, 0.11, 0.05), root=0.6, tip=0.1, ridges=1)
    # his right side: combed off the parting and tucked back behind the ear
    for k in range(4):
        z = -0.38 + 0.17 * k
        S.clump([('xyz', P, 0.62, z), (50 + 14 * k, 0.6, 0.08), (74 + 13 * k, 0.3 - 0.03 * k, 0.05), (100 + 11 * k, 0.02 - 0.1 * k, 0.05)], 0.16, 0.07, (0.06, 0.12, 0.1, 0.05), root=0.55, tip=0.2, belly=0.45)
    # the crown: big soft layers from the parting over to the left and back, ends flicking out
    for k in range(6):
        z = -0.1 + 0.13 * k
        S.clump([('xyz', P, 0.64, z), ('xyz', P - 0.3, 0.84 - 0.02 * k, z + 0.04), ('xyz', -0.52, 0.62 - 0.03 * k, z + 0.08), (-84 - 13 * k, 0.16, 0.12), (-88 - 13 * k, -0.14 - 0.03 * k, 0.17 + 0.03 * (k % 2))],
                0.17, 0.09, hug=False, root=0.55, tip=0.14, belly=0.5, out=[-0.7, 0.7, 0.05 * k])
    for k in range(7):                                                             # over the crown and down the back
        u = (k - 3) / 3
        S.clump([('xyz', P * 0.7 + u * 0.24, 0.72, 0.1), ('xyz', u * 0.42, 0.74 - 0.06 * u * u, 0.42), ('xyz', u * 0.56, 0.4, 0.74 - 0.18 * u * u), ('xyz', u * 0.6, 0.06, 0.78 - 0.2 * u * u)],
                0.17, 0.09, hug=False, root=0.5, tip=0.2, belly=0.5, out=[u * 0.6, 0.5, 1])
    for row, (y0, y1, n, l0, l1) in enumerate(((0.16, -0.36, 9, 0.09, 0.1), (0.42, -0.16, 8, 0.13, 0.13))):   # layered back: the long under-layer, then a shorter one melting into it
        for k in range(n):
            a = 98 + (k + 0.5 * row) * 166 / (n - 0.5) + 5 * sin(k * 2.1 + row)
            y = y1 + 0.1 * sin(k * 2.7 + row)
            S.clump([(a, y0, l0 - 0.02), (a + 2, (y0 + y1) / 2, l0 + 0.03), (a + 4, y + 0.14, l1), (a + 4 + 7 * sin(k * 1.9), y, l1 - 0.02 + 0.035 * (k % 2))],
                    0.19, 0.09, hug=False, root=0.5, tip=0.12, belly=0.5, ridges=3, out=[sin(rad(a)), 0.1, -cos(rad(a))])
    # tousled tufts that break the outline on top
    for x, y, z, dx, dy, dz in ((-0.1, 0.78, 0.2, -0.16, 0.24, 0.16), (-0.3, 0.74, 0.02, -0.26, 0.17, 0.0), (0.12, 0.76, 0.34, 0.1, 0.2, 0.22)):
        S.clump([('xyz', x, y - 0.1, z), ('xyz', x + dx * 0.4, y + dy * 0.7, z + dz * 0.4), ('xyz', x + dx, y + dy, z + dz)], 0.15, 0.075, hug=False, root=0.95, tip=0.1, belly=0.3, out=[-dx, 0.6, -dz])
    # the quill: one white feather lying along the head above his right ear, the vane sweeping up behind
    F = Sculpt(res=0.014, k=0.01, seed=2)
    F.clump([('xyz', 0.79, 0.2, -0.1), ('xyz', 0.84, 0.34, 0.2), ('xyz', 0.9, 0.56, 0.52), ('xyz', 0.93, 0.86, 0.76)], 0.15, 0.022, hug=False, root=0.25, tip=0.1, belly=0.55, ridges=2, groove=0.12, out=[1, -0.1, 0])
    N = Sculpt(res=0.014, k=0.01, seed=2)
    N.clump([('xyz', 0.72, 0.02, -0.5), ('xyz', 0.77, 0.14, -0.24), ('xyz', 0.83, 0.33, 0.18), ('xyz', 0.905, 0.6, 0.55)], 0.024, 0.03, hug=False, root=0.8, tip=0.5, ridges=0, out=[1, -0.1, 0])
    I = Sculpt(res=0.012, k=0.01, seed=2)
    I.clump([('xyz', 0.7, -0.05, -0.62), ('xyz', 0.725, 0.03, -0.48)], 0.03, 0.03, hug=False, root=0.4, tip=0.9, ridges=0, out=[1, 0, 0])
    return [S.piece('hair'), F.piece([250, 250, 252], plain=True), N.piece([232, 214, 170], plain=True), I.piece([44, 36, 46], plain=True)]


if __name__ == '__main__':
    save({'kai_swept': kai()})
