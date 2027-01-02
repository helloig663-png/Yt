"""Story 18 places, every one with its scene in it -> sheets/places_<n>.jpg.   usage (repo root): python3 stories/18_kind_flowers/places.py [group ...] [--sheets]
groups: day yard night dawn inside moss (each is one renderer, four run at once)"""
import json
import math
import os
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

D = 'stories/18_kind_flowers/'
sys.path[:0] = [D, 'tools']
from sets18 import CHART, DESKS, DOOR_M, DOOR_MI, DOOR_R, MAP18, STEP_R  # noqa: E402
from flowers import MIX, meadow, one, steps  # noqa: E402

C = json.load(open(D + 'cast_actors.json')); HOLD, TEN = {}, ()
at = lambda x, z, yaw, h=0.0, face=None, scale=None, **pose: dict(pos=[x, z], yaw=yaw, h=h, face=face, pose=pose, scale=scale)
pr = lambda model, pos, yaw=0, scale=1.0, **k: dict(model=model, pos=list(pos), yaw=yaw, scale=scale, **k)
hold = lambda model, who, bone, off, rot, scale=1.0, **k: dict(model=model, scale=scale, attach={'actor': who, 'bone': bone, 'offset': off, 'rot': rot}, **k)
ps = lambda type_, at_, **k: {'a': 'fx', 'kind': 'ps', 'type': type_, 'at': at_, **k}
glow = lambda pos, c, i, r: dict(pr('chalk_dot', pos), scale=0.01, glow={'color': list(c), 'i': i, 'r': r, 'y': 0, 'halo': 0})
view = lambda label, light, cam, look, fov, who=None, props=None, blooms=(), acts=(), grade='auto', flash=False: dict(blooms=list(blooms), label=label, light=light, grade=grade, cam=cam, look=look, fov=fov, who=who or {}, props=props or {}, acts=list(acts), flash=flash)
S = lambda who: C[who].get('scale', 1)
sit = lambda who, x, z, yaw, top, face, **p: at(x, z, yaw, round(top - 0.2 - 1.5 * S(who), 3), face, **{**dict(rHx=1.5, lHx=1.5), **p})
kneel = lambda who, x, z, yaw, y, face, **p: at(x, z, yaw, round(y - 1.5 * S(who), 3), face, **{**dict(rHx=-1.5, lHx=-1.5), **p})
DR, DM, DI = pr('door_ren18', DOOR_R, 180), pr('door_moss', DOOR_M, 90), pr('door_moss', DOOR_MI, 0)
road = lambda x, z: not (abs(z) > 11.9)
fl = lambda who, kind, bone='rhand', s=0.8, rot=(-90, 0, 0), off=(0, -0.95, -0.35), **k: hold('fl_' + kind, who, bone, list(off), list(rot), s, **k)
warm = lambda x, y, z, i=14, r=16: glow((x, y, z), (255, 196, 120), i, r)
CROWD = ['bell_pj', 'teach_pj', 'tim_pj', 'gran_pj', 'mail_pj', 'big_pj', 'jog_pj', 'otto_pj', 'dino_pj']
trail_home = steps([(-16.6, -18.0), (-16, -12), (-13, -9.4), (8, -8.8), (20, -3.0), (44, 0.6), (64, 0.2), (76, 0)], kinds=MIX, per=(5, 8), size=0.82, spread=1.15, gait=0.85, seed=5, sun=0.03)
def doors(n=14, seed=3):
    """the last morning: a trail from every front door, all of them to Mr Moss"""
    out = []
    for k, (x, s) in enumerate([(-122, -1), (-88, -1), (-48, -1), (-16, -1), (16, -1), (48, -1), (-122, 1), (-88, 1), (-48, 1), (-16, 1), (17, 1), (48, 1)]): z = s * (18.6 if (x, s) != (17, 1) else 12); out += steps([(x, z), (x + 0.5, s * 10.5), (x + 5, s * 6.0), (min(62, x + 24), s * (2.6 + 0.5 * (k % 4) - 1)), (63, s * 0.6), (76, s * 0.3)], per=(1, 3), size=0.84, spread=0.85, gait=0.8, seed=seed + k, sun=0.02)
    return out
G = {
    'day': ('kind_street', [
        view('FLOWERS GROW WHERE KIND PEOPLE WALK', 'kindday', [-11.4, 7.0, -3.4], [8.0, 2.2, -5.6], 60, {'bell': at(-0.4, -6.9, 80, 0, 'happy', rSx=0.5, lSx=-0.4, rHx=-0.4, lHx=0.4), 'mail': at(9.4, 1.4, 104, 0, 'smile', rSx=2.6), 'jog': at(24, -2.0, 80, 0, 'happy', rSx=0.9, lSx=-0.9, rHx=-0.6, lHx=0.6)}, {}, steps([(46, -5.4), (20, -5.0), (1.2, -6.8)], per=(7, 10), size=0.82, spread=1.5, gait=0.9, seed=2, sun=0.03) + steps([(40, 4), (10.8, 1.8)], per=(2, 3), size=0.8, kinds=['forget', 'daisy'], seed=7)),
        view("MRS BELL'S BAKERY", 'kindday', [20.6, 5.2, -3.6], [14.6, 5.4, 14.0], 62, {'bell': at(17.4, 7.6, 20, 0, 'happy', rSx=2.5, rSz=0.2), 'gran': at(11.8, 8.2, 330, 0, 'happy', rSx=1.0), 'dino_pj': at(14.6, 6.9, 350, 0, 'laugh', rSx=2.4)}, {'b': hold('bread18', 'gran', 'rhand', [0.3, -1.3, -0.5], [-57, 0, 0], 0.6)}, steps([(20.6, 12.4), (19.4, 9.4), (18.0, 8.8)], per=(6, 8), size=0.8, spread=1.1, seed=3) + steps([(0, 9.8), (11, 10.2)], per=(5, 7), size=0.8, spread=1.1, seed=4)),
        view('SAVE A LIFE, AND IT IS TALLER THAN A BUS', 'kindday', [-14.6, 5.0, 8.6], [0.4, 7.0, -1.8], 68, {'mail': at(-5.6, 1.4, 112, 0, 'happy', rSx=2.6), 'dino_pj': at(-7.6, 2.9, 130, 0, 'laugh', rSx=2.5, lSx=2.5)}, {'bus': pr('city_bus', (9.5, 0.62, -2.0), 90, 1.0)}, [one('sunflower', -2.9, 2.2, 3.15, yaw=130)] + meadow([-5.2, -1.4, 0.2, 4.0], 16, seed=5, size=0.8)),
        view('MY TEACHER NEEDS A LAWN MOWER', 'kindday', [-33.0, 5.6, 8.6], [-20.0, 3.2, 1.4], 62, {'teach': at(-22.6, 4.4, 76, 0, 'laugh', rSx=1.15, lSx=1.15, rHx=-0.3, lHx=0.3)}, {'m': pr('mower18', (-26.1, 0.2, 5.25), 76, 1.0), 'r': DR}, steps([(14, 0.0), (-20.6, 4.0)], per=(6, 8), size=0.85, spread=1.3, gait=0.9, seed=6, sun=0.03) + meadow([-32.4, -28.4, 2.4, 7.6], 34, seed=8, size=0.6))]),
    'yard': ('kind_street', [
        view('ONE FLOWER ON MY DOORSTEP. ONE.', 'kindday', [-14.4, 4.6, -9.8], [-16.0, 2.5, -19.4], 46, {'ren': at(-16.7, -19.3, 190, 0.4, 'confused', neckX=-0.4, rSx=0.15)}, {'d': DR, 'f': pr('fl_daisy', (-15.5, 0.8, -17.3), 205, 1.0, pitch=-84)}),
        view('MR MOSS', 'kindday', [60.0, 4.3, 1.5], [72.0, 4.7, 0.0], 44, {'moss': at(69.4, 0.0, 96, 0, 'angry', rSx=0.15, lSx=0.1)}, {'d': DM, 's': pr('sign18', (64.4, 0.2, -4.4), 100, 1.0), 'l': pr('lantern18', (77.6, 5.0, -3.7), 0, 1.1)}),
        view('EVERYBODY SIGNED IT', 'kindday', [-5.4, 5.3, -3.0], [3.4, 4.3, -3.4], 56, {'bell': at(1.2, -3.2, 92, 0, 'serious', rSx=1.15, lSx=1.15), 'tim': at(2.4, -0.6, 100, 0, 'angry', rSx=2.7), 'big': at(5.4, -2.6, 90, 0, 'angry'), 'gran': at(3.6, -5.9, 84, 0, 'serious'), 'mail': at(6.4, -5.6, 88, 0, 'serious'), 'teach': at(6.6, 0.4, 94, 0, 'serious')}, {'l': pr('list18', (-0.62, 3.35, -3.2), 90, 1.1)}),
        view('"GET OFF MY GRASS!"', 'kindday', [45.4, 6.8, 0.6], [70.0, 3.7, 0.2], 54, {'moss': at(69.4, 0.2, 92, 0, 'angry', rSx=2.7, lSx=2.6), 'tim': at(56.4, 2.5, 92, 0, 'scared', rSx=2.3, lSx=2.3, rHx=0.7, lHx=-0.7), 'ren': at(57.4, -2.3, 88, 0, 'scared', rSx=0.9, lSx=-0.9, rHx=-0.6, lHx=0.6)}, {'d': DM, 's': pr('sign18', (64.4, 0.2, 5.0), 82, 1.0), 'l': pr('lantern18', (77.6, 5.0, -3.7), 0, 1.1)})]),
    'night': ('kind_street', [
        view('NOT ONE FLOWER. HUNDREDS.', 'kindnight', [-23.6, 8.2, -12.4], [14.0, 2.4, -3.0], 64, {'ren_slip': at(-16.6, -10.6, 262, 0, 'shock', rSx=0.3, lSx=0.3)}, {'d': DR}, trail_home),
        view('THEY STOPPED AT ONE DOOR. HIS.', 'kindnight', [55.0, 5.0, 2.6], [80.0, 4.3, -0.6], 52, {'ren_slip': at(63.4, 2.4, 274, 0, 'shock', rSx=0.2, lSx=0.2)}, {'d': dict(DM, yaw=180), 'g': pr('doorglow18', (79.6, 0.62, 1.9), 90), 'l': pr('lantern18', (77.6, 5.0, -3.7), 0, 1.1, glow={'color': [255, 190, 110], 'i': 16, 'r': 18, 'y': 0.5, 'halo': 0.7}), 'w': warm(77.8, 4.2, 0, 30, 20)}, trail_home),
        view('HE FED THE CATS', 'kindnight', [20.0, 3.3, 2.0], [26.8, 2.3, 8.6], 50, {'moss_night': kneel('moss_night', 28.4, 8.4, 70, 0.3, 'smile', rSx=0.7, neckX=-0.15)}, {'c1': pr('cat_eat_o', (25.4, 0.35, 8.5), 270, 1.0), 'b': pr('cat_bowl', (26.4, 0.35, 8.5), 0, 1.1), 'c2': pr('cat_sit', (24.4, 0.35, 10.2), 300, 1.0), 'c3': pr('cat_grey', (23.6, 0.35, 6.9), 330, 1.0), 'l': pr('lantern18', (24.9, 0.35, 5.9), 0, 0.9, glow={'color': [255, 190, 110], 'i': 15, 'r': 15, 'y': 0.5, 'halo': 0.7})}, steps([(60, 8.6), (31, 8.8)], per=(4, 6), seed=9, spread=1.0) + meadow([27.6, 32, 9.8, 11.8], 14, seed=10)),
        view('HE FIXED OUR BIKES', 'kindnight', [-34.6, 4.6, -3.0], [-29.4, 2.7, -10.0], 52, {'moss_night': kneel('moss_night', -28.6, -11.2, 128, 0.3, 'smile', rSx=1.2, lSx=0.9, neckX=-0.1)}, {'b': pr('kid_bike', (-30.2, 0.35, -8.7), 60, 0.92), 'w': hold('wrench18', 'moss_night', 'rhand', [0, -1.0, -0.4], [-80, 0, 0], 0.9), 'o': pr('oilcan18', (-32.9, 0.35, -11.0), 30, 0.9), 'l': pr('lantern18', (-32.2, 0.35, -8.3), 0, 1.0, glow={'color': [255, 190, 110], 'i': 15, 'r': 15, 'y': 0.5, 'halo': 0.7})}, steps([(0, -8.6), (-25.0, -10.4)], per=(4, 6), seed=12, spread=1.0) + meadow([-27.4, -24, -12, -7.0], 16, seed=13))]),
    'dawn': ('kind_street', [
        view('THE WHOLE TOWN WAS OUTSIDE IN PAJAMAS', 'kinddawn', [-3.4, 6.2, -2.0], [14.0, 4.0, -1.6], 62, {'bell_pj': at(5.6, -6.0, 110, 0, 'shock', rSx=2.4, lSx=2.4), 'teach_pj': at(9.6, 2.0, 80, 0, 'shock', rSx=1.0), 'tim_pj': at(4.6, 2.0, 76, 0, 'shock', rSx=2.3), 'gran_pj': at(11.0, -7.6, 110, 0, 'happy', rSx=1.4, lSx=1.4), 'mail_pj': at(13.0, -3.4, 92, 0, 'shock'), 'big_pj': at(17.6, 1.2, 84, 0, 'shock', rSx=2.5, lSx=2.5), 'jog_pj': at(17.4, -6.4, 100, 0, 'happy', rSx=1.2), 'otto_pj': at(22.0, -2.2, 90, 0, 'confused'), 'dino_pj': at(5.4, -2.0, 92, 0, 'laugh', rSx=2.7, lSx=2.7)}, {'r': DR}, doors()),
        view('ONE TRAIL FROM EVERY DOOR', 'kinddawn', [-40.0, 23.0, 7.0], [34.0, 0.0, -1.0], 54, {'ren_slip': at(-16, 0.6, 262, 0, 'shock', rSx=1.0, lSx=1.0)}, {'r': DR, 'd': dict(DM, yaw=170)}, doors()),
        view('I FINALLY TURNED AROUND', 'kinddawn', [70.4, 5.0, 2.2], [56.0, 2.6, -0.6], 60, {'ren_slip': at(64.6, 0.2, 268, 0, 'shock', rSx=0.5, lSx=0.3)}, {'sk': hold('sack_empty', 'ren_slip', 'rhand', [0.3, -2.7, 0.0], [0, 0, 0], 0.7)}, doors()),
        view('SIXTY-THREE PEOPLE AT HIS DOOR', 'kindmorn', [63.6, 8.2, 4.6], [77.4, 3.7, -0.4], 58, {'moss_well': at(76.6, 0.0, 92, 0.5, 'sad', rSx=0.9), 'ren_slip': at(74.8, -3.6, 236, 0, 'happy', rSx=0.5), 'bell_pj': at(72.4, 3.4, 246, 0, 'happy', rSx=1.0, lSx=1.0), 'teach_pj': at(69.4, -2.8, 270, 0, 'happy', rSx=1.2), 'tim_pj': at(73.0, -0.8, 270, 0, 'happy', rSx=1.3), 'big_pj': at(67.6, 1.4, 270, 0, 'smile', rSx=1.0, lSx=1.0), 'gran_pj': at(71.6, -6.4, 270, 0, 'happy', rSx=1.2), 'dino_pj': at(74.6, 2.0, 250, 0, 'laugh', rSx=2.3)}, {'d': dict(DM, yaw=180), 'g': pr('doorglow18', (79.6, 0.62, 1.9), 90), 'f1': fl('teach_pj', 'tulip'), 'f2': fl('tim_pj', 'daisy'), 'f3': fl('gran_pj', 'rose'), 'f4': fl('dino_pj', 'poppy', s=0.9), 'bl': hold('blanket18', 'big_pj', 'rhand', [-1.3, -1.4, -0.2], [-57, 0, 0], 0.7), 'p': hold('bowl_happy', 'bell_pj', 'rhand', [-1.2, -1.3, -0.3], [-57, 0, 0], 1.1), 'mb': hold('moss_band', 'moss_well', 'head', [0, 0, 0], [0, 0, 0], 1.0)}, doors() + meadow([67, 79, -9, 10], 130, seed=20, size=0.8, keep=lambda x, z: abs(z) > 2.2))]),
    'inside': ('kind_in', [
        view("THAT NIGHT I COULDN'T SLEEP", 'kindbed', [4.9, 5.4, 5.6], [-3.2, 3.6, -3.2], 62, {'ren_slip': sit('ren_slip', -2.3, -1.0, 270, 2.25, 'confused', neckY=-0.9, rSx=0.2)}, {}, []),
        view('FLOWER FRIDAY', 'kindclass', [58.6, 8.4, -9.4], [60.6, 4.6, 6.0], 72, {'teach': at(64.0, 7.9, 10, 0, 'happy', rSx=1.0, rSz=-0.9), 'ren': sit('ren', 60.0, -5.6, 180, 1.84, 'sad', neckX=-0.2), 'zuri': sit('zuri', 54.0, -5.6, 180, 1.84, 'laugh', rSx=2.7, lSx=2.7), 'mei': sit('mei', 66.0, -5.6, 180, 1.84, 'happy'), 'tim': sit('tim', 60.0, -0.6, 180, 1.84, 'happy', rSx=2.6), 'omar': sit('omar', 54.0, -0.6, 180, 1.84, 'happy'), 'ida': sit('ida', 66.0, -0.6, 180, 1.84, 'smile')}, {'c': pr('chart18', CHART, 0)}),
        view('HE SWEPT THE WHOLE SCHOOL', 'classnight', [65.6, 6.4, 8.6], [58.6, 3.4, 2.6], 60, {'moss_night': at(57.2, 4.4, 244, 0, 'smile', rSx=1.05, lSx=0.75)}, {'b': pr('broom', (58.6, 4.7, 3.3), 214, 0.8, pitch=22), 'l': pr('lantern18', (60.0, 2.8, 1.4), 0, 1.0, glow={'color': [255, 190, 110], 'i': 16, 'r': 17, 'y': 0.5, 'halo': 0.6})}, steps([(69.0, -7.6), (63, -7.4), (57.0, -7.4), (57.0, 3.0)], per=(4, 6), seed=15, size=0.8, spread=0.7))]),
    'moss': ('kind_in', [
        view("IT WASN'T FULL OF CATS", 'mossroom', [126.4, 5.3, -6.6], [129.6, 2.6, 2.0], 62, {'moss_sick': sit('moss_sick', 131.2, 1.4, 30, 0.3, 'sad', neckX=-0.1, rSx=0.3)}, {'s': pr('sack_open', (128.2, 0.25, 0.4), 10, 1.0), 'm': pr('map18', MAP18, 90)}, []),
        view('SIXTY-THREE RED CROSSES', 'mossroom', [131.4, 5.8, 0.9], [138.8, 5.6, 1.2], 56, {}, {'m': pr('map18', MAP18, 90)}, []),
        view('EVERY FLOWER HE EVER PICKED UP', 'mossroom', [131.2, 6.6, -6.6], [128.4, 4.9, 8.0], 62, {'ren_slip': at(127.9, 2.6, 190, 0, 'shock', rSx=0.3)}, {'m': pr('map18', MAP18, 90)}, [])]),
}
STEP, W, H = 4.0, 540, 960
SHEETS = [('1', 'THE KINDEST STREET IN THE WORLD', ['day', 'yard']), ('2', 'THE NIGHT, AND THE MORNING AFTER', ['night', 'dawn']), ('3', 'INSIDE', ['inside', 'moss'])]


def story(g):
    m, V = G[g]; s = json.load(open('stories/13_series117_part2/story.json')); s.pop('voiceEnv', None); acts, shots, actors, props, blooms = [], [], {}, {}, []
    for i, v in enumerate(V):
        t = STEP * i; act = lambda dt, a, **k: acts.append({'t': round(t + dt, 3), 'a': a, **k})
        act(0, 'light', preset=v['light'], d=0.01); act(0, 'grade', name=v['grade'], d=0.01); act(0, 'flashback', on=v['flash'])
        shots.append({'id': str(i), 't': t, 'd': STEP, 'ease': 'linear', 'fov': [v['fov']] * 2, 'from': {'pos': v['cam'], 'look': v['look']}, 'to': {'pos': v['cam'], 'look': v['look']}})
        for w, q in v['who'].items():
            a = w if not q['scale'] else w + '_big'
            actors.setdefault(a, {**C[w], **({'scale': q['scale']} if q['scale'] else {}), 'start': [600, 400, 0]}); act(0, 'place', actor=a, pos=q['pos'], yaw=q['yaw'], h=q['h'])
            if q['face']:
                act(0, 'face', actor=a, face=q['face'])
            pose = {**(HOLD[w]['pose'] if w in TEN and w in HOLD and not q['pose'] else {}), **q['pose']}
            if pose:
                act(0, 'anim', actor=a, name='pose', d=STEP, pose=pose, ramp=0.001, snap=True)
            if w in TEN and w in HOLD and not q['pose']:
                for k, h in enumerate(HOLD[w]['attach']):
                    props[f'{w}_h{k}_{i}'] = {'model': h['model'], 'scale': h['scale'], 'attach': {'actor': a, 'bone': h['bone'], 'offset': h['offset'], 'rot': h['rot']}, 'visible': False}; act(0, 'show', prop=f'{w}_h{k}_{i}'); act(STEP - 0.01, 'hide', prop=f'{w}_h{k}_{i}')
            act(STEP - 0.01, 'place', actor=a, pos=[600, 400], yaw=0, h=0)
        for p, q in v['props'].items():
            pid = f'{p}_{i}'; q = dict(q); limbs, turn = q.pop('limbs', {}), {k: q.pop(k) for k in ('pitch', 'roll') if k in q}
            props[pid] = {**q, 'visible': False}; act(0, 'show', prop=pid); act(STEP - 0.01, 'hide', prop=pid)
            if turn:
                act(0, 'place', prop=pid, pos=q['pos'], yaw=q['yaw'], **turn)
            for l, r in limbs.items():
                act(0, 'limb', prop=pid, limb=l, d=0.01, **r)
        blooms += [(list(b) + [None] * 11)[:7] + [t + 0.04, t + STEP - 0.25] + [(list(b) + [None] * 11)[9] or 0, (list(b) + [None] * 11)[10] or 0] for b in v['blooms']]
        for a in v['acts']:
            a = dict(a); acts.append({**a, 't': round(t + a.pop('dt', 0), 3), 'd': STEP - 0.01})
    s.update(id='places_' + g, map=m, frame=[W, H], actors=actors or {'ren': {**C['ren'], 'start': [600, 400, 0]}}, props=props, shots=shots, blooms=blooms, duration=STEP * len(V) + 0.1, actions=sorted(acts, key=lambda a: a['t']), captions=[], captionChunks=[], sfx=[])
    return s


def main():
    want = [a for a in sys.argv[1:] if a in G] or ([] if '--sheets' in sys.argv else list(G)); run = []
    for g in want:
        d = f'preview/.places/kind_{g}'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); json.dump(story(g), open(d + '/story.json', 'w'))
        while sum(p.poll() is None for p in run) >= 4:
            next(p for p in run if p.poll() is None).wait(timeout=600)
        run.append(subprocess.Popen(['node', 'preview/render.mjs', '--story', d + '/story.json', '--stills', ','.join(str(STEP * i + 3.6) for i in range(len(G[g][1]))), '--stillsDir', d], stdout=subprocess.DEVNULL, stderr=open(d + '/err.txt', 'w')))
    for p in run:
        p.wait()
    for g in want:
        e = open(f'preview/.places/kind_{g}/err.txt').read().strip()
        if e:
            print(g, e[:400])
    f = lambda z: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', z)
    for name, title, gs in SHEETS:
        tiles = [(g, i, v['label']) for g in gs for i, v in enumerate(G[g][1])]
        if not all(os.path.exists(f'preview/.places/kind_{g}/still_{STEP * i + 3.6:.2f}.jpg') for g, i, _ in tiles):
            continue
        n = len(tiles); cols = 4 if n in (4, 8) else 3; tw, th = 480, 853
        rows = math.ceil(n / cols); im = Image.new('RGB', (cols * (tw + 14) + 14, 74 + rows * (th + 50) + 6), (18, 15, 24)); d = ImageDraw.Draw(im); d.text((im.width // 2, 40), title, font=f(36), fill=(255, 255, 255), anchor='mm')
        for k, (g, i, l) in enumerate(tiles):
            x, y = 14 + (k % cols) * (tw + 14), 74 + (k // cols) * (th + 50)
            im.paste(Image.open(f'preview/.places/kind_{g}/still_{STEP * i + 3.6:.2f}.jpg').convert('RGB').resize((tw, th), Image.LANCZOS), (x, y)); d.text((x + tw // 2, y + th + 24), l, font=f(19), fill=(232, 226, 242), anchor='mm')
        im.save(f'{D}sheets/places_{name}.jpg', quality=91); print('sheet', name, n, 'pictures')


if __name__ == '__main__':
    main()
