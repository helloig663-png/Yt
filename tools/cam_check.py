"""QA helpers for camera placement (import from a python -c snippet):
  check(name, pos)                     -> clearance from tree trunks / canopies in the woods
  frame(name, pos, look, fov, points)  -> screen position of points in a 9:16 frame (|x|,|y| <= 1 is on screen)
MAP env var picks shared/maps/<MAP>.json (default dragon_town)."""
import json, math, os, sys
parts = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'shared', 'maps', os.environ.get('MAP', 'dragon_town') + '.json')))['parts']
trunks = [(p['pos'][0], p['pos'][2], p['size'][1] / 2, p['size'][0]) for p in parts if p['name'] == 'WoodsTrunk']
leaves = [(p['pos'], p['size'][0] / 2) for p in parts if p['name'] == 'WoodsLeaves']
def check(name, pos):
    x, y, z = pos
    tr = min(((math.hypot(x - a, z - b) - r), a, b) for a, b, r, h in trunks)
    lv = min((math.dist(pos, c) - r) for c, r in leaves)
    print(f'{name}: nearest trunk surface {tr[0]:.2f} at ({tr[1]:.1f},{tr[2]:.1f}); canopy {lv:.2f}' + ('  <-- INSIDE' if tr[0] < 0.3 or lv < 0.2 else ''))
def frame(name, pos, look, fov, pts):
    """screen coords (-1..1) of points for a 9:16 portrait camera"""
    import numpy as np
    p, l = np.array(pos, float), np.array(look, float)
    f = l - p; f /= np.linalg.norm(f)
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    th = math.tan(math.radians(fov / 2)); tw = th * 9 / 16
    out = []
    for k, q in pts.items():
        d = np.array(q, float) - p
        z = d @ f
        out.append(f'{k}:({(d @ r) / z / tw:+.2f},{(d @ u) / z / th:+.2f},d{z:.1f})' if z > 0 else f'{k}:behind')
    print(name, ' '.join(out))
