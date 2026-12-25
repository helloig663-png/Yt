"""Part 3 places, every one with its scene in it -> sheets/places_<n>.jpg.   usage (repo root): python3 stories/14_series117_part3/places.py [group ...] [--sheets]
groups: court hall hallway office blast out wood ago ago2 valley (each is one renderer; three run at once). The quick maps come from sets.py: court hall hallway tower stones 'star valley'."""
import json
import math
import os
import random
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

D = 'stories/14_series117_part3/'
sys.path[:0] = [D, 'tools']
from forest import perch  # noqa: E402
from p3_props import shards  # noqa: E402
from stones_set import LIGHTS, SEVENTH, SX, SZ, TABLE, TOP, VX  # noqa: E402
from tower_set import CZ, F, OX  # noqa: E402

C = json.load(open('stories/series117/cast_actors.json'))
at = lambda x, z, yaw, h=0.0, face=None, **pose: dict(pos=[x, z], yaw=yaw, h=h, face=face, pose=pose)
pr = lambda model, pos, yaw=0, scale=1.0, **k: dict(model=model, pos=list(pos), yaw=yaw, scale=scale, **k)
ps = lambda type_, at_, **k: {'a': 'fx', 'kind': 'ps', 'type': type_, 'at': at_, **k}
burn_fx = lambda prop, k=1.0: [ps('flame', {'burn': prop}, n=round(90 * k)), ps('embers', {'burn': prop}, n=round(60 * k), box=[0.02] * 3, vel=[0.1, 1.3, 0], jit=0.5, life=[0.8, 1.9], size=[0.06, 0.015]), ps('smoke', {'burn': prop}, n=round(26 * k), box=[0.05, 0.02, 0.05], size=[0.15, 0.9], vel=[0.12, 1.1, 0], op=0.3),
                               ps('ash', {'burn': prop}, n=round(40 * k), box=[0.02] * 3, vel=[0.25, 1.0, 0.1], jit=0.45, life=[1.0, 2.2], size=[0.09, 0.07])]
SOV = pr('sky_sovereign', (0, -96, 152), 0, 5.0)
DOOR, WIN = pr('office_door', (OX, F + 0.015, 104.1)), pr('office_window', (OX, F + 2.29, 129.5))
OPEN = {'winL': {'rot': [0, 100, 0]}, 'winR': {'rot': [0, -100, 0]}}
PAINT, CLOTH = pr('old_painting', (OX - 11.25, F + 10.05, 116.8), 270), pr('dust_cloth', (OX - 11.2, F + 10.05, 116.8), 270)
BOWS = lambda who: dict(model='hunter_bow_drawn', scale=1.0, attach={'actor': who, 'bone': 'lhand', 'offset': [0, 0, 0], 'rot': [-90, 0, 0]})
run = dict(rHx=0.9, lHx=-0.9, rSx=-1.0, lSx=1.0, leanX=-0.24)
HW = -300.0
view = lambda label, light, grade, cam, look, fov, who=None, props=None, acts=(), flash=False: dict(label=label, light=light, grade=grade, cam=cam, look=look, fov=fov, who=who or {}, props=props or {}, acts=list(acts), flash=flash)


def blast():
    rnd = random.Random(5); out = {}
    for k, (m, (x, y, z)) in enumerate(shards()):
        d = rnd.uniform(2.0, 14.0); a = rnd.uniform(0.9, 1.7); px = x * (1 + 0.17 * d * a) + rnd.uniform(-0.5, 0.5)
        if d > 7 and abs(px) < 2.6:                                                                                 # past him, not through him
            px = math.copysign(rnd.uniform(2.6, 4.4), px)
        out[f's{k}'] = dict(pr(m, (OX + px, max(F + 0.6, F + y + 0.42 * d - 0.03 * d * d + rnd.uniform(-0.3, 0.9)), 104.6 + d), rnd.uniform(-80, 80)), pitch=rnd.uniform(-70, 70), roll=rnd.uniform(-60, 60))
    return out


def on(name, q):
    x, y, z = perch(name, q, OX, CZ, flip=True); return x, z, y


sx, sz, sy = on('stag', 0.62); rx, rz, ry = on('raven', 0.55)
GLOWDOOR = {**pr('office_door_glow', (OX, F, 104.12)), 'glow': {'color': [255, 140, 60], 'i': 30, 'r': 26, 'y': 4.6, 'halo': 0}}
KEYGLOW = {'color': [130, 70, 255], 'i': 5, 'r': 7, 'y': 0.6, 'halo': 1.5}
G = {
    'court': ('court', [
        view('THE SKY TURNS RED', 'redsky', 'crimson', [0.4, 4.6, -20], [0, 38, 72], 73, {'healer': at(-2.9, 0.6, 186, 0, 'shock', neckX=0.4), 'reader': at(3.4, -0.4, 172, 0, 'shock', neckX=0.4, rSx=0.8), 's_harm2': at(0.9, 6.6, 178, 0, 'shock', neckX=0.4)}, {'sov': SOV}),
        view('DRAVEN: HIS GOD HAS HEARD HIM', 'redsky', 'crimson', [-3.4, 2.1, -5.5], [-1.9, 15.5, 40], 74, {'draven': at(-2.6, 2.2, 6, 0, 'smug')}, {'sov': SOV}, [ps('embers', {'actor': 'draven', 'y': 2.6, 'f': 0.2, 'r': -1.5}, n=40, box=[0.5, 0.3, 0.5])])]),
    'hall': ('hall', [
        view('EVERY DESTRUCTION MARK BURNS', 'redgreat', 'crimson', [411.6, 4.3, -6.2], [419.6, 6.0, 9.0], 66, {'smash1': at(416.6, 2.2, 28, 0, 'brace', lSx=1.25, lSz=0.5, rSx=1.2, rSz=-0.75, neckX=-0.25), 'smash2': at(421.6, 6.4, 40, 0, 'shock', lSx=0.9, lSz=0.35, rSx=0.8, rSz=-0.4), 'healer': at(425.4, 3.4, 70, 0, 'scared', rSz=0.3)},
             acts=[ps('embers', {'actor': 'smash1', 'y': 3.6, 'f': 1.3, 'r': 0}, n=110, box=[0.6, 0.5, 0.6], size=[0.12, 0.04]), ps('embers', {'actor': 'smash2', 'y': 3.4, 'f': 1.1, 'r': -0.6}, n=70, box=[0.5, 0.4, 0.5])])]),
    'hallway': ('hallway', [
        view("REN RUNS, KAI DOESN'T LOOK UP", 'redhall', 'crimson', [HW - 1.9, 4.4, -26.5], [HW + 1.4, 5.0, -2], 62, {'ren_bandaged': at(HW - 1.2, -13.5, 4, 0, 'scared', **run), 'kai': at(HW + 4.6, -6.4, 62, 0, 'neutral', neckX=-0.3, rSx=0.9, lSx=0.9), 'smash2': at(HW - 1.9, 8.0, 0, 0, 'angry', **run), 'smash1': at(HW + 1.7, 11.0, 0, 0, 'angry', **{**run, 'rHx': -0.9, 'lHx': 0.9, 'rSx': 1.0, 'lSx': -1.0})}),
        view('A HAND PULLS HIM INTO THE DARK', 'redpass', 'crimson', [HW + 1.2, 5.6, 5.2], [HW - 7.6, 4.7, 13.0], 58, {'ren_bandaged': at(HW - 4.6, 12.0, 330, 0, 'shock', leanX=0.2, rSx=0.7, rSz=0.7, lSx=0.5, lSz=-0.8), 'sable': at(HW - 8.4, 12.9, 262, 0, 'neutral', rSx=1.45, rSz=-0.12, lSx=0.2)},
             {'v': dict(pr('chalk_dot', (HW - 9.9, 7.4, 11.9)), glow={'color': [150, 96, 255], 'i': 26, 'r': 12, 'y': 0, 'halo': 0})})]),
    'office': ('tower', [
        view("MR SABLE'S OFFICE", 'office', 'crimson', [OX + 1.6, F + 6.3, 106.0], [OX - 0.4, F + 5.6, 128], 74, {'sable': at(OX + 2.9, 117.2, 10, 6.0, 'neutral'), 'ren_bandaged': at(OX - 2.2, 113.6, 196, 6.0, 'scared')}, {'win': WIN, 'pt': PAINT, 'door': DOOR}),
        view('THREE BOLTS, ONE LOCK', 'office', 'crimson', [OX + 2.4, F + 5.0, 117.4], [OX + 0.2, F + 4.9, 104], 60, {'sable': at(OX - 2.6, 107.0, 14, 6.0, 'neutral', rSx=1.2, rSz=-0.25)}, {'win': WIN, 'pt': PAINT, 'door': DOOR}),
        view('WHAT HE HAS HIDDEN FOR YEARS', 'office', 'crimson', [OX + 0.6, F + 6.4, 115.4], [OX - 12, F + 7.9, 116.9], 66, {'ren_bandaged': at(OX - 6.2, 118.6, 78, 6.0, 'scared')}, {'win': WIN, 'pt': PAINT, 'door': DOOR}),
        view('WHAT HE KEPT', 'office', 'violet', [OX + 6.4, F + 6.2, 115.5], [OX + 12.4, F + 6.0, 115.55], 58, {}, {'win': WIN, 'pt': PAINT, 'door': DOOR}),
        view('THE SILVER KEY', 'office', 'violet', [OX + 0.1, F + 5.5, 106.2], [OX + 0.02, F + 4.7, 118.0], 49, {'sable_nokey': at(OX + 2.55, 118.2, 78, 6.0, 'neutral', rSx=1.25, rSz=0.12), 'ren_bandaged': at(OX - 2.5, 118.0, 282, 6.0, 'neutral', lSx=1.2, lSz=-0.12)}, {'win': WIN, 'pt': PAINT, 'door': DOOR, 'key': pr('silver_key', (OX + 0.03, F + 5.0, 116.9), 4, 0.9, glow=KEYGLOW)}, [ps('enigma', [OX + 0.03, F + 5.4, 116.9], n=30)])]),
    'blast': ('tower', [
        view('THE LIGHT FINDS THEM', 'office', 'ember', [OX + 1.9, F + 4.6, 118.6], [OX, F + 4.7, 104], 60, {'sable': at(OX - 3.0, 111.2, 330, 6.0, 'shock', leanX=0.1)}, {'win': WIN, 'pt': PAINT, 'door': DOOR, 'glow': GLOWDOOR}, [ps('embers', [OX, F + 4, 105], n=70, box=[2.6, 4, 0.4], vel=[0, 0.5, 2.2])]),
        view('THE DOOR EXPLODES', 'officeblast', 'ember', [OX - 1.9, F + 2.7, 124.4], [OX + 0.1, F + 5.6, 104], 68, {'sable_nokey': at(OX, 113.4, 0, 6.0, 'angry', rSz=1.5, lSz=-1.5), 'ren_bandaged': at(OX + 2.5, 118.6, 8, 6.0, 'shock', rSx=0.6, lSx=0.5)}, {'win': WIN, 'pt': PAINT, 'claw': dict(pr('light_claw', (OX + 2.2, F + 7.0, 107.0), 20, 1.6), pitch=-17, roll=8, opacity=0.85), **blast()},
             [ps('splinters', [OX, F + 4.6, 105], n=150, dt=1.0, size=[0.2, 0.16]), ps('papers', [OX + 3, F + 4, 113], n=30, box=[5, 2, 5], vel=[0.4, 0.9, 3.2]), ps('embers', [OX, F + 4, 107], n=120, box=[3.5, 3.5, 4], vel=[0.2, 1.2, 3.0], size=[0.12, 0.04]), ps('smoke', [OX, F + 1, 105.5], n=24, box=[3.2, 0.6, 1.5], size=[1.2, 4.5], vel=[0, 0.7, 1.4], op=0.4, cols=[[0.4, 0.2, 0.12], [0.25, 0.13, 0.1]])]),
        view('"GO!"', 'officeblast', 'ember', [OX - 3.6, F + 4.3, 106.6], [OX + 0.8, F + 4.9, 121], 62, {'sable_nokey': at(OX + 0.6, 113.6, 10, 6.0, 'angry', rSz=1.45, lSz=-1.45, neckX=0.05), 'ren_bandaged': at(OX - 2.3, 121.0, 14, 6.0, 'scared', leanX=0.1)}, {'win': dict(WIN, limbs=OPEN), 'pt': PAINT},
             [ps('embers', [OX, F + 4, 110], n=80, box=[4, 3.5, 5], vel=[0.2, 1.0, 2.0], size=[0.1, 0.04]), ps('papers', [OX, F + 4, 116], n=22, box=[4, 2, 5], vel=[0.2, 0.8, 3.0])])]),
    'out': ('tower', [
        view('OUT OF THE WINDOW', 'redback', 'crimson', [OX + 5.6, 3.4, 147.5], [OX - 0.4, 11.4, 130], 64, {'ren_bandaged': at(OX + 0.4, 135.4, 184, 5.6, 'scared', rSz=1.9, lSz=-1.8, rHx=0.8, lHx=-0.5, leanX=-0.15)}, {'win': dict(WIN, limbs=OPEN)}, [ps('embers', [OX, F + 6, 131], n=60, box=[2.6, 3, 1], vel=[0, 0.8, 1.5])]),
        view('THE FOREST HAS A FACE', 'redback', 'crimson', [OX + 1.6, 4.0, 180], [OX - 0.2, 9.6, 213], 58, {'ren_bandaged': at(OX - 1.4, 189.5, 180, -0.1, 'scared', **run)}),
        view('IT SWALLOWS HIM', 'redwood', 'crimson', [OX - 0.9, 4.0, 229], [OX + 0.2, 7.6, 184], 66, {'ren_bandaged': at(OX + 0.6, 205.0, 180, -0.1, 'scared', **run)})]),
    'wood': ('tower', [
        view('RIBS, THORNS, BONES', 'forestnight', 'arcane', [OX + 0.4, 3.4, 222], [OX - 0.8, 5.8, 243], 70, {'ren_bandaged': at(OX - 0.6, 235, 8, -0.2, 'scared', neckY=0.4)}),
        view('TOO QUIET', 'forestnight', 'arcane', [OX + 3.4, 3.4, CZ - 8.4], [OX - 1.6, 6.6, CZ + 8], 68, {'ren_bandaged': at(OX + 0.4, CZ + 1.4, 12, -0.2, 'scared', neckY=-0.4)}),
        view('THE HUNTERS WERE WAITING', 'forestnight', 'arcane', [OX + 3.0, 2.7, CZ + 11.4], [OX - 0.6, 8.8, CZ - 8], 68,
             {'ren_bandaged': at(OX + 0.3, CZ + 2.6, 4, -0.2, 'scared', neckX=0.35), 'hunter_stag': at(sx, sz, 176, sy - 0.2, None, lSx=1.25, lSz=0.05, rSx=1.2, rSz=-0.5, twist=0.3, leanX=0.12, neckX=-0.3), 'hunter_raven': at(rx, rz, 188, ry - 0.2, None, lSx=1.2, lSz=-0.1, rSx=1.1, rSz=-0.5, twist=0.3, leanX=0.12, neckX=-0.3)},
             {'b1': BOWS('hunter_stag'), 'b2': BOWS('hunter_raven'), 'm1': dict(pr('chalk_dot', (OX + 5, 12, CZ + 8)), glow={'color': [150, 184, 255], 'i': 40, 'r': 34, 'y': 0, 'halo': 0})})]),
    'ago': ('stones', [
        view('LONG AGO: SEVEN PATHS', 'day', 'longago', [0, 4.4, SZ + 29], [0, 10.6, SZ - 6], 74, {'eni_girl': at(0, SZ - 6.4, 180, 5.2, 'serious'), 'eni_boy': at(-2.35, SZ - 2.2, 177, 2.5, 'serious'), 'eni_little': at(2.3, SZ - 2.3, 183, 2.5, 'serious')}, {'st': pr('stone7', SEVENTH, 180), **{f'sign{k}': pr('sky_sign_' + q, (SX + x, y, SZ - 78), 180, s) for k, (q, x, y, s) in enumerate((('hunt', -14.5, 63, 0.9), ('erudition', 14.5, 63, 0.9), ('preservation', -25, 54, 0.85), ('abundance', 25, 54, 0.85), ('destruction', -33, 43.5, 0.8), ('harmony', 33, 43.5, 0.8), ('enigmata', 0, 73, 1.3)))}}, flash=True),
        view('THE PATH OF MEMORY', 'day', 'longago', [-0.2, 5.5, SZ + 7.6], [0.1, 9.0, SZ - 6.4], 56, {'eni_girl': at(0, SZ - 5.6, 180, 5.2, 'serious', rSz=2.7, rSx=0.15), 'eni_boy': at(-3.1, SZ - 2.0, 172, 3.4, 'serious', lSx=1.7, rSz=2.2), 'eni_little': at(3.0, SZ - 2.2, 188, 3.4, 'serious', lSx=1.15, lSz=0.42, rSz=2.2)},
             {'st': pr('stone7', SEVENTH, 180), 'cards': dict(model='eye_cards', scale=1.25, attach={'actor': 'eni_boy', 'bone': 'lhand', 'offset': [0, -0.02, 0.12], 'rot': [-100, 0, 0]}), 'doll': dict(model='eni_doll', scale=1.25, attach={'actor': 'eni_little', 'bone': 'lhand', 'offset': [0.3, 0.1, -0.62], 'rot': [-66, 0, 0]})},
             [ps('enigma', {'actor': w, 'y': y, 'f': 0.3, 'r': r}, n=50) for w, y, r in (('eni_girl', 6.6, 1.0), ('eni_boy', 5.9, 1.9), ('eni_little', 5.9, 1.9))], flash=True)]),
    'ago2': ('stones', [
        view('THE SEVENTH PAGE BURNS', 'agofire', 'longfire', [SX + 1.9, 6.9, TABLE[2] + 5.9], [SX + 0.62, 2.75, TABLE[2] + 0.1], 50, {}, {'st': pr('stone7_dead', SEVENTH, 180), 'bk': pr('oldbook_burn', (SX - 0.2, 2.24, TABLE[2]), 180, 0.95), 'bk2': pr('oldbook_burn', (SX - 4.4, 2.24, TABLE[2] + 0.1), 192, 0.75), 'bk3': pr('oldbook_burn', (SX + 3.9, 2.24, TABLE[2] - 0.2), 168, 0.75)},
             [dict(a='burn', prop='bk', dt=0.25, d=3.4), dict(a='burn', prop='bk2', dt=0.0, d=3.0), dict(a='burn', prop='bk3', dt=0.45, d=3.2)] + burn_fx('bk') + burn_fx('bk2', 0.6) + burn_fx('bk3', 0.6), flash=True),
        view('THE WHOLE WORLD FORGETS', 'day', 'longago', [SX - 0.4, 4.4, SZ + 19.5], [SX + 0.2, 7.0, SZ - 7], 56, {'reader': at(SX - 2.3, SZ + 9.4, 184, -0.2, 'blank'), 'healer': at(SX + 2.3, SZ + 8.6, 176, -0.2, 'blank'), 's_harm2': at(SX - 0.1, SZ + 2.6, 180, 1.6, 'blank')}, {'st': pr('stone7_broken', SEVENTH, 180)}, [ps('memory', {'actor': w, 'y': 5.3, 'f': 0, 'r': 0}, n=60, to=[SX, 16, SZ - 14]) for w in ('reader', 'healer', 's_harm2')], flash=True),
        view('"BECAUSE I WAS THERE"', 'agonight', 'longago', [SX - 12.9, 4.2, SZ + 20.6], [SX - 11.3, 4.0, SZ + 9.4], 47, {'sable_boy': at(SX - 13.0, SZ + 10.4, 236, -0.2, 'scared', rSx=1.1, rSz=0.1), 'eni_girl': at(SX - 9.0, SZ + 9.8, 118, -0.2, 'serious', lSx=1.1, lSz=-0.1, leanX=-0.04)}, {'st': pr('stone7_dead', SEVENTH, 180), 'key': pr('silver_key', (SX - 11.0, 3.6, SZ + 11.5), 172, 0.85, glow=KEYGLOW)}, [ps('enigma', [SX - 11.0, 4.0, SZ + 11.5], n=26)], flash=True)]),
    'valley': ('star_valley', [
        view('HUNTED BY SIX GODS', 'altarnight', 'longago', [VX, 17, -34], [VX, 29, 60], 73, {}, {**{f'l{k}': dict(pr('mark_light', q), glow={'color': [92, 24, 255], 'i': 0, 'halo': 3.8, 'y': 0, 'haloOpacity': 1.0}) for k, q in enumerate(LIGHTS)}, 'b0': pr('sov_beam', (LIGHTS[5][0], LIGHTS[5][1] - 1, LIGHTS[5][2]), 0, 0.9), 'b1': pr('sov_beam', (LIGHTS[9][0], LIGHTS[9][1] - 1, LIGHTS[9][2]), 0, 0.8)})]),
}
STEP, W, H = 2.0, 540, 960
SHEETS = [('1', 'PART 3: THE RED MORNING', ['court', 'hall', 'hallway']), ('2', "PART 3: MR SABLE'S OFFICE", ['office', 'blast']), ('3', 'PART 3: THE WAY OUT', ['out', 'wood']), ('4', 'PART 3: LONG AGO', ['ago', 'valley', 'ago2'])]


def story(g):
    m, V = G[g]
    s = json.load(open('stories/13_series117_part2/story.json')); s.pop('voiceEnv', None)
    acts, shots, actors, props = [], [], {}, {}
    for i, v in enumerate(V):
        t = STEP * i; act = lambda dt, a, **k: acts.append({'t': round(t + dt, 3), 'a': a, **k})
        act(0, 'light', preset=v['light'], d=0.01); act(0, 'grade', name=v['grade'], d=0.01); act(0, 'flashback', on=v['flash'])
        shots.append({'id': str(i), 't': t, 'd': STEP, 'ease': 'linear', 'fov': [v['fov']] * 2, 'from': {'pos': v['cam'], 'look': v['look']}, 'to': {'pos': v['cam'], 'look': v['look']}})
        for w, q in v['who'].items():
            actors.setdefault(w, {**C[w], 'start': [600, 400, 0]})
            act(0, 'place', actor=w, pos=q['pos'], yaw=q['yaw'], h=q['h'])
            if q['face']:
                act(0, 'face', actor=w, face=q['face'])
            if q['pose']:
                act(0, 'anim', actor=w, name='pose', d=STEP, pose=q['pose'], ramp=0.001, snap=True)
            act(STEP - 0.01, 'place', actor=w, pos=[600, 400], yaw=0, h=0)
        for p, q in v['props'].items():
            pid = f'{p}_{i}'; q = dict(q); limbs, turn = q.pop('limbs', {}), {k: q.pop(k) for k in ('pitch', 'roll') if k in q}
            props[pid] = {**q, 'visible': False}; act(0, 'show', prop=pid); act(STEP - 0.01, 'hide', prop=pid)
            if turn:
                act(0, 'place', prop=pid, pos=q['pos'], yaw=q['yaw'], **turn)
            for l, r in limbs.items():
                act(0, 'limb', prop=pid, limb=l, d=0.01, **r)
        for a in v['acts']:
            a = dict(a); own = isinstance(a.get('at'), dict) and 'burn' in a['at']
            if a['a'] == 'burn':
                acts.append({**a, 't': round(t + a.pop('dt'), 3), 'prop': f"{a['prop']}_{i}", 'to': 1}); continue
            acts.append({**a, **({'at': {'burn': f"{a['at']['burn']}_{i}"}} if own else {}), 't': round(t + a.pop('dt', 0), 3), 'd': STEP - 0.01})
    s.update(id='places_' + g, map='_p3_' + m, frame=[W, H], actors=actors or {'ren_bandaged': {**C['ren_bandaged'], 'start': [600, 400, 0]}}, props=props, shots=shots, duration=STEP * len(V) + 0.1, actions=sorted(acts, key=lambda a: a['t']), captions=[], captionChunks=[], sfx=[])
    return s


def main():
    want = [a for a in sys.argv[1:] if a in G] or ([] if '--sheets' in sys.argv else list(G))
    ps_ = []
    for g in want:
        d = f'preview/.places/p3_{g}'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); json.dump(story(g), open(d + '/story.json', 'w'))
        while sum(p.poll() is None for p in ps_) >= 3:
            next(p for p in ps_ if p.poll() is None).wait(timeout=600)
        ps_.append(subprocess.Popen(['node', 'preview/render.mjs', '--story', d + '/story.json', '--stills', ','.join(str(STEP * i + 1.6) for i in range(len(G[g][1]))), '--stillsDir', d], stdout=subprocess.DEVNULL, stderr=open(d + '/err.txt', 'w')))
    for p in ps_:
        p.wait()
    f = lambda z: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', z)
    for name, title, gs in SHEETS:
        tiles = [(g, i, v['label']) for g in gs for i, v in enumerate(G[g][1])]
        if not all(os.path.exists(f'preview/.places/p3_{g}/still_{STEP * i + 1.6:.2f}.jpg') for g, i, _ in tiles):
            continue
        n = len(tiles); cols = 4 if n > 6 or n == 4 else 3 if n != 5 else 5; tw, th = 480, 853
        rows = math.ceil(n / cols); im = Image.new('RGB', (cols * (tw + 14) + 14, 74 + rows * (th + 50) + 6), (18, 15, 24)); d = ImageDraw.Draw(im); d.text((im.width // 2, 40), title, font=f(36), fill=(255, 255, 255), anchor='mm')
        for k, (g, i, l) in enumerate(tiles):
            x, y = 14 + (k % cols) * (tw + 14), 74 + (k // cols) * (th + 50)
            im.paste(Image.open(f'preview/.places/p3_{g}/still_{STEP * i + 1.6:.2f}.jpg').convert('RGB').resize((tw, th), Image.LANCZOS), (x, y)); d.text((x + tw // 2, y + th + 24), l, font=f(21), fill=(232, 226, 242), anchor='mm')
        im.save(f'{D}sheets/places_{name}.jpg', quality=91); print('sheet', name, n, 'pictures')


if __name__ == '__main__':
    main()
