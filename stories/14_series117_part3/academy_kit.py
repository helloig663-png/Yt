"""The Part 1 academy generator (tools/gen_map_academy.py) is one long script; this takes single functions and colours out of it, so new sets and props are built with
exactly the same pieces.   env = kit(add, names...)  ->  env['banner'](...), env['STONE'] ... ; every part goes through YOUR add(shape, size, pos, color, mat, rot=, name=, **kw)."""
import ast
import math
import os
import random
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
SRC = open(os.path.join(ROOT, 'tools', 'gen_map_academy.py')).read()
FUNCS = ('vcyl', 'cone', 'ring_seg', 'dark', 'banner', 'arch_window', 'hoop', 'ehoop', 'floor_mark', 'wall_mark', 'torch', 'candle', 'crystal', 'brazier', 'sovereign')
CONSTS = ('STONE', 'NAVY', 'PCOL', 'PATHS6')


def kit(add, seed=117):
    from path_marks import symbol, COL
    env = {'add': add, 'math': math, 'random': random, 'R': random.Random(seed), 'symbol': symbol, 'PATH_COL': COL, 'AMBIENT': [], 'SPIN': [], 'PARTICLES': []}
    for node in ast.parse(SRC).body:
        seg = lambda: ast.get_source_segment(SRC, node)
        if isinstance(node, ast.FunctionDef) and node.name in FUNCS:
            exec(seg(), env)
        elif isinstance(node, ast.Assign):
            names = [n.id for q in node.targets for n in ast.walk(q) if isinstance(n, ast.Name)]
            if names and names[0] in CONSTS:
                exec(seg(), env)
    return env


def sky_sovereign():
    """the Destruction Sovereign of Parts 1-2 (same design and proportions), sculpted so it can fill the sky: p3_sovereign.py -> 'sov_sky'. Standing at the origin, facing -Z,
    hem at y 0, 63 tall. No fog on it. The symbol, the core and the halo shine; the robe takes the light of the scene."""
    from path_marks import COL
    c = COL['destruction']
    rnd = random.Random(4)
    S = lambda i, y, col, mat='SmoothPlastic', **kw: {'shape': 'Sculpt', 'size': [10, 10, 10], 'pos': [0, y, 0], 'color': list(col), 'mat': mat, 'ref': 'sov_sky', 'refI': i, 'nofog': True, 'noShadow': True, **kw}
    B = lambda shape, size, pos, col, rot=None, **kw: {'shape': shape, 'size': [round(v, 3) for v in size], 'pos': [round(v, 3) for v in pos], 'color': list(col), 'mat': 'Neon', 'nofog': True, 'noShadow': True, **({'rot': [round(v, 2) for v in rot]} if rot else {}), **kw}
    out = [S(0, 20.5, (52, 48, 104)), S(1, 20.5, (86, 88, 168)), S(2, 20.5, (190, 192, 240)), S(3, 20.5, (232, 96, 48)), S(4, 30.0, (196, 104, 74)), S(5, 30.0, (255, 150, 70), 'Neon'), S(6, 49.8, c, 'Neon'), S(7, 49.8, (255, 236, 206), 'Neon')]
    out.append(B('Cylinder', (4.2, 5.0, 5.0), (0, 40.2, 0), (30, 26, 58), rot=(0, 0, 90)))                                    # the neck, in the dark
    hy, hz, HR = 53.3, 5.0, 12.5                                                                                             # the halo behind the head
    out += [B('Torus', (2 * HR, 2 * HR, 2 * HR), (0, hy, hz), c, tube=0.02, seg=96), B('Torus', (2 * HR - 2.6, 2 * HR - 2.6, 2 * HR - 2.6), (0, hy, hz - 0.3), (255, 226, 170), tube=0.008, seg=96),
            B('Torus', (2 * HR + 0.8, 2 * HR + 0.8, 2 * HR + 0.8), (0, hy, hz + 0.6), c, tube=0.075, seg=96, transp=0.84)]
    for k in range(36):
        th, long_ = math.radians(k * 10 + 5), k % 2 == 0
        L, w = (7.2, 1.5) if long_ else (3.0, 0.9)
        r = HR + 0.2 + L / 2
        out.append(B('Cone', (L, w, w), (math.cos(th) * r, hy + math.sin(th) * r, hz), c, rot=(0, 0, math.degrees(th)), sides=4))
        if long_:
            out.append(B('Cone', (L * 0.8, w * 0.42, w * 0.42), (math.cos(th) * (r - 0.4), hy + math.sin(th) * (r - 0.4), hz - 0.45), (255, 226, 170), rot=(0, 0, math.degrees(th)), sides=4))
    for _ in range(300):                                                                                                    # stars caught in the folds
        u, a = rnd.random() ** 0.8, rnd.uniform(0, 2 * math.pi)
        r = 7.6 + (1 - u) ** 1.2 * 11.5
        s = 0.7 if rnd.random() < 0.08 else rnd.uniform(0.16, 0.36)
        out.append(B('Ball', (s, s, s), (math.cos(a) * r, 1 + u * 36, math.sin(a) * r * 0.76), rnd.choice([(255, 255, 255), (220, 230, 255), (255, 200, 170)])))
    return out
