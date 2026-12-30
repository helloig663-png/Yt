"""Story 16 places, every one with its scene in it -> sheets/places_<n>.jpg.   usage (repo root): python3 stories/16_feelings_soup/places.py [group ...] [--sheets]
groups: lunch sad kitchen ward home town (each is one renderer, four run at once)"""
import json
import math
import os
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

D = 'stories/16_feelings_soup/'
sys.path[:0] = [D, 'tools']
from sets16 import BED, HIDE, POT, SEAT, TABLES, TERRACE, TOP, VEND  # noqa: E402

C = json.load(open(D + 'cast_actors.json')); HOLD, TEN = {}, ()
at = lambda x, z, yaw, h=0.0, face=None, scale=None, **pose: dict(pos=[x, z], yaw=yaw, h=h, face=face, pose=pose, scale=scale)
pr = lambda model, pos, yaw=0, scale=1.0, **k: dict(model=model, pos=list(pos), yaw=yaw, scale=scale, **k)
hold = lambda model, who, bone, off, rot, scale=1.0, **k: dict(model=model, scale=scale, attach={'actor': who, 'bone': bone, 'offset': off, 'rot': rot}, **k)
ps = lambda type_, at_, **k: {'a': 'fx', 'kind': 'ps', 'type': type_, 'at': at_, **k}
glow = lambda pos, c, i, r: dict(pr('chalk_dot', pos), scale=0.01, glow={'color': list(c), 'i': i, 'r': r, 'y': 0, 'halo': 0})
view = lambda label, light, cam, look, fov, who=None, props=None, acts=(), grade='auto', flash=False: dict(label=label, light=light, grade=grade, cam=cam, look=look, fov=fov, who=who or {}, props=props or {}, acts=list(acts), flash=flash)
STEAM = lambda x, y, z, n=14, s=0.5, c=(1, 0.95, 0.86): ps('steam', [x, y, z], n=n, box=[0.3 * s * 2, 0.05, 0.3 * s * 2], size=[0.2 * s * 2, 0.8 * s * 2], cols=[list(c)], op=0.3)


def seat(who, table, side, u, face='happy', **pose):
    """sitting at table k (TABLES), side -1 = looks to +Z, 1 = looks to -Z, u = along the table"""
    x, z = TABLES[table]; s = C[who].get('scale', 1); p = dict(rHx=1.5, lHx=1.5, rSx=0.75, rSz=-0.22, lSx=0.75, lSz=0.22); p.update(pose)
    return at(x + u, z + side * 2.35, 0 if side > 0 else 180, round(SEAT - 0.2 - 1.5 * s, 3), face, **p)


tray = lambda kind, table, side, u: pr('tray_' + kind, (TABLES[table][0] + u, TOP, TABLES[table][1] + side * 0.62), 0 if side < 0 else 180)
lunch = lambda kind, L: {f't{k}': tray(kind, *q) for k, q in enumerate(L)}
CROWD = {'bully1': (1, -1, -3.4), 'zuri': (1, -1, 0.0), 'bully2': (1, -1, 3.4), 'omar': (1, 1, 3.4), 'ida': (0, 1, -3.2), 'finn': (0, 1, 0.2), 'jonah': (0, -1, 2.6), 'mei': (4, -1, 0.4)}
PUD = lambda L: {f'p{k}': pr('puddle', (x, 0.21, z), 40 * k, s) for k, (x, z, s) in enumerate(L)}
OLD = [q for q in ('x',)]
WARD = lambda h=2.98, f='sad', **k: at(BED[0], BED[1] + 1.35, 0, h - 1.7 * 0.98 + 0.0, f, **{**dict(rHx=1.5, lHx=1.5, leanX=0.22, rSx=0.5, lSx=0.5), **k})
G = {
    'lunch': ('soup_school', [
        view('THE HAPPIEST FOOD IN SCHOOL', 'lunchday', [21.5, 9.2, 14.2], [-6.0, 2.6, -9.0], 66, {**{w: seat(w, *q) for w, q in CROWD.items()}, 'ren': seat('ren', 3, 1, -1.6), 'tyler': seat('tyler', 3, 1, 1.9), 'rosa': at(-4.0, -17.9, 180, 0, 'happy', rSx=0.9, lSx=0.9), 'cobb': at(21.4, 4.6, 100, 0, 'smile')}, {**lunch('happy', list(CROWD.values()) + [(3, 1, -1.6), (3, 1, 1.9)]), 'v': pr('vending', VEND[:3], VEND[3]), 'b': pr('mop_bucket', (22.2, 0.2, 7.4), 60), 'm': pr('mop', (22.4, 0.5, 7.5), 60)}),
        view('MISS ROSA', 'lunchday', [-1.6, 5.7, -9.6], [-4.0, 5.0, -17.4], 52, {'rosa': at(-4.0, -17.8, 180, 0, 'happy', rSx=1.25, rSz=-0.1, lSx=0.8)}, {'p': pr('soup_pot_happy', (-6.6, 3.5, -15.8), 20, 0.5), 't': pr('tray_happy', (-3.2, 3.5, -15.6), 180), 'u': pr('tray_happy', (-0.4, 3.5, -15.6), 180), 'l': hold('ladle', 'rosa', 'rhand', [0, 0.35, -0.3], [-60, 0, 0], 0.9)}, [STEAM(-6.6, 4.9, -15.8), ps('twinkle', [-6.6, 5.2, -15.8], n=16, box=[0.8, 0.5, 0.6])]),
        view('ONE SPOONFUL FELT LIKE A SNOW DAY', 'lunchday', [9.0, 5.4, -4.6], [9.6, 3.9, 3.0], 60, {'ren': seat('ren', 3, 1, -1.6, 'happy', rSx=1.1, rSz=-0.3), 'tyler': seat('tyler', 3, 1, 1.9, 'laugh')}, {**lunch('happy', [(3, 1, -1.6), (3, 1, 1.9)]), 's': hold('soup_spoon', 'ren', 'rhand', [0, 0.0, -0.2], [-70, 0, 0], 0.9)}, [STEAM(7.8, 3.8, 1.6, 10, 0.3), STEAM(11.3, 3.8, 1.6, 10, 0.3), ps('confall', [9.4, 8.6, 1.4], n=70, box=[5, 0.6, 3], cols=[[1, 1, 1], [0.86, 0.94, 1]], size=[0.12, 0.12], vel=[0, -0.9, 0])]),
        view('HE STOOD BY THE DOOR EVERY DAY', 'lunchday', [13.6, 4.9, -1.0], [22.0, 4.2, 3.2], 50, {'cobb': at(21.3, 4.4, 82, 0, 'smile', rSx=1.0, rSz=0.2), 'mei': seat('mei', 3, 1, 3.6)}, {'b': pr('mop_bucket', (22.3, 0.2, 7.2), 60), 'm': hold('mop', 'cobb', 'rhand', [0.1, -2.9, -0.35], [-57, 0, 0], 1.0)}),
        view('THE LUNCH-O-MATIC', 'lunchday', [1.0, 4.6, 3.4], [2.7, 4.3, -9.0], 60, {'stone': at(0.2, -8.6, 206, 0, 'cry', lSx=1.2, lSz=-0.7), 'ren': at(7.0, -3.4, 24, 0, 'shock')}, {'m': pr('lunch_machine', (4.4, 0.2, -10.6), 190), 'b': pr('tray_machine', (4.2, 1.75, -8.9), 190, 0.7)}, [ps('steam', [2.6, 8.0, -10.2], n=22, size=[0.5, 1.8], cols=[[0.6, 0.62, 0.64]], op=0.4)]),
        view('IT TASTES LIKE A CRUSH', 'lunchday', [9.0, 5.4, -4.6], [9.6, 3.9, 3.0], 60, {'ren_red': seat('ren_red', 3, 1, -1.6, 'smile', rSx=1.1, rSz=-0.3), 'tyler_red': seat('tyler_red', 3, 1, 1.9, 'laugh')}, {**lunch('crush', [(3, 1, -1.6), (3, 1, 1.9)]), 's': hold('soup_spoon', 'ren_red', 'rhand', [0, 0.0, -0.2], [-70, 0, 0], 0.9)}, [STEAM(7.8, 3.8, 1.6, 12, 0.35, (1, 0.66, 0.8)), STEAM(11.3, 3.8, 1.6, 12, 0.35, (1, 0.66, 0.8))])]),
    'sad': ('soup_school', [
        view('THE SOUP WAS SAD', 'lunchsad', [9.0, 5.4, -4.6], [9.6, 3.9, 3.0], 60, {'ren': seat('ren', 3, 1, -1.6, 'cry'), 'tyler': seat('tyler', 3, 1, 1.9, 'cry', neckX=-0.3), 'ida': seat('ida', 5, -1, -3.4, 'cry')}, {**lunch('sad', [(3, 1, -1.6), (3, 1, 1.9)])}, [STEAM(7.8, 3.8, 1.6, 10, 0.3, (0.7, 0.8, 1))]),
        view('COACH BRIGGS AND THE VENDING MACHINE', 'lunchsad', [-12.6, 5.0, 8.4], [-21.4, 4.3, 2.0], 54, {'briggs': at(-19.0, 2.4, 92, 0, 'cry', rSx=1.45, rSz=0.5, lSx=1.45, lSz=-0.5, neckY=-0.7)}, {'v': pr('vending', VEND[:3], VEND[3]), **PUD([(-17.6, 4.4, 0.5), (-15.0, 1.0, 0.7)])}),
        view('ON WEDNESDAY WE CAME IN RAINCOATS', 'lunchsad', [0.6, 5.6, -12.6], [0.0, 3.4, 2.0], 66, {'ren_rain': at(-0.4, -3.6, 4, 0, 'cry', rSx=1.0, rSz=-0.2, lSx=1.0, lSz=0.2), 'tyler_rain': at(3.4, -1.2, 10, 0, 'cry', rSx=1.0, rSz=-0.2, lSx=1.0, lSz=0.2), 'zuri_rain': at(-3.9, -0.2, 354, 0, 'cry', rSx=1.0, rSz=-0.2, lSx=1.0, lSz=0.2), 'briggs_rain': at(1.6, 4.4, 4, 0, 'cry', rSx=1.0, rSz=-0.2, lSx=1.0, lSz=0.2)}, {**{f'h{k}': hold('tray_sad', w, 'torso', [0, -0.5, -1.72], [0, 180, 0], 0.92) for k, w in enumerate(('ren_rain', 'tyler_rain', 'zuri_rain', 'briggs_rain'))}, **PUD([(-0.6, -6.2, 0.9), (3.6, -4.6, 0.8), (-3.4, -4.0, 0.7), (1.2, 0.6, 1.0), (-1.5, 8.0, 1.2)])}),
        view('WE TRIED EVERYTHING', 'lunchsad', [-4.0, 7.8, -5.4], [-4.1, 4.0, -16.4], 58, {'rosa': at(-4.0, -17.8, 180, 0, 'cry'), 'clown': at(-6.9, -12.6, 312, 0, 'happy', lSx=0.4, rSz=2.4), 'ren': at(-1.3, -12.6, 40, 0, 'scared', rSx=1.2, rSz=-0.3, lSx=1.2, lSz=0.3)}, {'f': hold('bouquet', 'ren', 'torso', [0, -1.2, -1.7], [-10, 0, 0], 0.95), 'd': pr('puppy_sit', (-4.3, 3.5, -15.7), 180, 0.95)})]),
    'kitchen': ('soup_school', [
        view("MISS ROSA'S KITCHEN", 'dawnkitchen', [15.6, 7.0, -18.4], [-3.0, 3.6, -29.0], 68, {}, {'p': pr('soup_pot', POT, 20, 0.62), 'c': pr('clock_5', (5.0, 8.0, -34.8), 180, 1.1), 'v': pr('board_veg', (12.0, 3.32, -24.4), 90)}),
        view('"STILL EMPTY"', 'dawnkitchen', [3.0, 6.1, -30.6], [-0.4, 4.2, -24.4], 56, {'rosa': at(0.0, -23.0, 0, 0, 'sad', neckX=-0.35, rSx=0.7, lSx=0.7)}, {'p': pr('soup_pot', POT, 20, 0.62)}),
        view('I HID BEHIND THE SACKS', 'dawnkitchen', [-16.6, 4.6, -26.0], [-8.0, 3.0, -29.6], 60, {'ren': at(-11.9, -31.3, 262, -0.9, 'scared', neckY=0.5), 'rosa': at(-1.6, -30.6, 200, 0, 'sad', neckX=-0.35, rSx=0.6)}, {'p': pr('soup_pot', POT, 20, 0.62)}),
        view('WHO ARE YOU COOKING FOR?', 'dawnkitchen', [-0.8, 6.3, -31.4], [0.2, 4.2, -24.0], 58, {'ren_apron': at(-1.3, -23.1, 354, 0, 'sad', rSx=1.25, rSz=-0.3, neckX=-0.2), 'rosa': at(3.0, -22.9, 14, 0, 'smile', rSx=0.4)}, {'p': pr('soup_pot_plain', POT, 20, 0.62), 'l': hold('ladle', 'ren_apron', 'rhand', [0, 0.4, -0.1], [-65, 0, 0], 0.85)}),
        view('AND I STIRRED AGAIN', 'dawnkitchen', [-1.0, 6.5, -31.0], [0.0, 4.2, -24.4], 54, {'ren_apron': at(-0.4, -23.1, 0, 0, 'happy', rSx=1.25, rSz=-0.2, neckX=-0.2), 'rosa': at(3.4, -22.9, 20, 0, 'happy')}, {'p': dict(pr('soup_pot_happy', POT, 20, 0.62), glow={'color': [255, 190, 90], 'i': 9, 'r': 11, 'y': 3.0, 'halo': 0}), 'l': hold('ladle', 'ren_apron', 'rhand', [0, 0.4, -0.1], [-65, 0, 0], 0.85)}, [STEAM(0, 4.6, -26.5, 26, 0.9, (1, 0.86, 0.6)), ps('twinkle', [0, 5.4, -26.5], n=34, box=[1.1, 1.0, 0.9]), ps('motes', [0, 5.6, -26.2], n=50, box=[2.2, 1.6, 1.6], cols=[[1, 0.8, 0.4]])]),
        view('EVERY MORNING AT FIVE', 'dawnkitchen', [1.4, 6.0, -31.8], [0.0, 4.4, -24.0], 56, {'cobb': at(-1.5, -23.1, 350, 0, 'happy', rSx=1.2, rSz=-0.25), 'rosa': at(1.7, -23.1, 12, 0, 'happy', lSx=1.0, neckY=0.5)}, {'p': dict(pr('soup_pot_crush', POT, 20, 0.62), glow={'color': [255, 130, 170], 'i': 8, 'r': 11, 'y': 3.0, 'halo': 0}), 'l': hold('ladle', 'cobb', 'rhand', [0, 0.4, -0.1], [-65, 0, 0], 0.85)}, [STEAM(0, 4.6, -26.5, 24, 0.9, (1, 0.7, 0.8))])]),
    'ward': ('soup_hospital', [
        view('THREE WEEKS, NOT ONE VISITOR', 'warddusk', [-6.4, 6.6, -7.6], [1.4, 3.4, 3.6], 66, {'cobb_bed': WARD(f='sad', neckY=-0.5)}, {'m': pr('heart_monitor', (3.9, 2.9, 6.5), 20), 'i': pr('iv_stand', (-2.9, 0.2, 3.9), 0), 'c': pr('crutches', (8.4, 0.2, 5.6), 40)}),
        view('"IT TASTES LIKE SOMEBODY NOTICED."', 'warddusk', [2.4, 5.7, -3.2], [-0.2, 4.6, 4.4], 50, {'cobb_bed': WARD(f='cry', rSx=1.3, rSz=-0.3, lSx=0.9, lSz=0.3), 'ren': at(-3.6, 0.4, 210, 0, 'smile')}, {'b': hold('bowl_happy', 'cobb_bed', 'torso', [0, -0.6, -1.5], [12, 180, 0], 0.95), 'm': pr('heart_monitor', (3.9, 2.9, 6.5), 20), 's': hold('soup_spoon', 'cobb_bed', 'rhand', [0, 0, -0.2], [-80, 0, 0], 0.8)}, [STEAM(0, 4.3, 3.2, 14, 0.4, (1, 0.9, 0.7))]),
        view('THE WHOLE SCHOOL', 'wardday', [0.4, 8.6, -8.4], [0.0, 3.0, 3.0], 84, {'cobb_bed': WARD(f='happy', rSz=2.4, rSx=0.3), 'rosa': at(-4.0, 3.2, 270, 0, 'happy'), 'ren': at(-4.1, -0.6, 250, 0, 'happy', rSz=2.5), 'tyler': at(-7.3, 1.2, 248, 0, 'laugh'), 'stone': at(4.6, 3.4, 90, 0, 'cry'), 'briggs': at(8.0, 1.6, 100, 0, 'cry'), 'ida': at(3.6, -2.6, 150, 0, 'happy', lSz=-2.4), 'zuri': at(0.0, -3.4, 180, 0, 'happy'), 'omar': at(-3.6, -4.0, 200, 0, 'happy'), 'mei': at(7.0, -2.0, 140, 0, 'happy'), 'finn': at(-7.0, -2.8, 230, 0, 'happy')}, {'g': pr('get_well', (0, 8.6, 7.7), 0, 0.9), 'n': pr('banner_cobb', (0, 9.6, 7.74), 0, 1.0), 'm': pr('heart_monitor', (3.9, 2.9, 6.5), 20), 'f': pr('bouquet', (-3.9, 3.3, 6.4), 0, 0.8)}, [ps('confall', [0, 9.8, 1], n=80, box=[7, 0.4, 5])])]),
    'home': ('soup_home', [
        view("REN'S DINNER TASTES LIKE NOTHING", 'homenight', [5.4, 6.6, -5.8], [-1.4, 3.2, 1.4], 64, {'ren': at(-3.4, 0.4, 270, SEAT - 1.7, 'neutral', rHx=1.5, lHx=1.5, rSx=0.8, lSx=0.8, rSz=-0.2, lSz=0.2)}, {'d': pr('dinner_plain', (-1.3, 3.22, 0.4), 90)}),
        view("GRANDMA'S COOKIES", 'granday', [57.0, 5.6, -6.2], [60.4, 4.2, 2.4], 60, {'gran': at(61.6, 3.4, 10, 0, 'laugh', rSx=1.1, lSx=1.1), 'ren': at(58.0, 3.2, 345, 0, 'laugh')}, {'c': hold('cookies', 'gran', 'torso', [0, -0.7, -1.8], [0, 0, 0], 0.9), 'd': pr('cookies', (60.0, 3.24, 0.4), 0, 0.9)}),
        view('LIKE A PARKING GARAGE', 'garage', [150.4, 4.6, -9.0], [148.0, 4.0, 3.0], 60, {'ren': at(148.4, 0.6, 4, 0.0, 'sad', rSx=1.1, rSz=-0.55, lSx=1.1, lSz=0.55)}, {'b': hold('bowl_machine', 'ren', 'torso', [0, -0.35, -1.75], [0, 0, 0], 1.15), 'p': pr('puddle', (145.0, 0.21, -2.6), 30, 1.0), 'c': pr('car', (138.6, 0.2, 13.6), 90) })]),
    'town': ('soup_town', [
        view('THE PIZZA GUY GOT DUMPED', 'softday', [6.6, 6.0, -2.4], [-1.6, 3.6, 10.0], 62, {'pizza': at(-0.2, 5.6, 330, 0.15, 'cry', rSx=1.2, rSz=-0.3, lSx=1.2, lSz=0.3), 'briggs': at(-5.7, 9.4, 270, 0.15 + SEAT - 1.55 * 1.16 - 0.1, 'cry', rHx=1.5, lHx=1.5, rSx=0.9, lSx=0.9), 'gran': at(5.9, 8.0, 90, 0.15 + SEAT - 1.55 * 0.92 - 0.1, 'cry', rHx=1.5, lHx=1.5), 'stone': at(0.5, 8.0, 270, 0.15 + SEAT - 1.55 * 1.08 - 0.1, 'cry', rHx=1.5, lHx=1.5, rSx=0.9), 'mom': at(-0.3, 9.4, 90, 0.15 + SEAT - 1.55 - 0.1, 'cry', rHx=1.5, lHx=1.5)}, {'z': pr('pizza16', (3.2, 3.22, 8.0), 0, 0.9), 'y': pr('pizza16', (-3.0, 3.22, 9.4), 30, 0.9), 'x': hold('pizza_box16', 'pizza', 'torso', [0, -0.75, -1.95], [0, 0, 0], 0.72)}),
        view('LIKE A CLOWN CRYING IN THE RAIN', 'postrain', [-9.4, 4.8, -7.4], [-13.4, 4.0, 5.0], 56, {'clown': at(-13.2, 2.6, 350, -0.1, 'cry', rSx=0.6, lSx=0.2)}, {'p': pr('puddle', (-11.0, 0.1, -0.4), 30, 1.1)}, [{'a': 'fx', 'kind': 'rain', 'at': [-13, 0.1, 0], 'size': [30, 20], 'h': 17, 'n': 1300}])]),
}
STEP, W, H = 2.0, 540, 960
SHEETS = [('1', 'THE CAFETERIA', ['lunch']), ('2', 'THE SOUP IS SAD', ['sad']), ('3', "MISS ROSA'S KITCHEN", ['kitchen']), ('4', 'THE HOSPITAL AND THE FIRST TEN SECONDS', ['ward', 'home', 'town'])]


def story(g):
    m, V = G[g]; s = json.load(open('stories/13_series117_part2/story.json')); s.pop('voiceEnv', None); acts, shots, actors, props = [], [], {}, {}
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
        for a in v['acts']:
            a = dict(a); acts.append({**a, 't': round(t + a.pop('dt', 0), 3), 'd': STEP - 0.01})
    s.update(id='places_' + g, map=m, frame=[W, H], actors=actors or {'ren': {**C['ren'], 'start': [600, 400, 0]}}, props=props, shots=shots, duration=STEP * len(V) + 0.1, actions=sorted(acts, key=lambda a: a['t']), captions=[], captionChunks=[], sfx=[])
    return s


def main():
    want = [a for a in sys.argv[1:] if a in G] or ([] if '--sheets' in sys.argv else list(G)); run = []
    for g in want:
        d = f'preview/.places/so_{g}'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); json.dump(story(g), open(d + '/story.json', 'w'))
        while sum(p.poll() is None for p in run) >= 4:
            next(p for p in run if p.poll() is None).wait(timeout=600)
        run.append(subprocess.Popen(['node', 'preview/render.mjs', '--story', d + '/story.json', '--stills', ','.join(str(STEP * i + 1.6) for i in range(len(G[g][1]))), '--stillsDir', d], stdout=subprocess.DEVNULL, stderr=open(d + '/err.txt', 'w')))
    for p in run:
        p.wait()
    for g in want:
        e = open(f'preview/.places/so_{g}/err.txt').read().strip()
        if e:
            print(g, e[:400])
    f = lambda z: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', z)
    for name, title, gs in SHEETS:
        tiles = [(g, i, v['label']) for g in gs for i, v in enumerate(G[g][1])]
        if not all(os.path.exists(f'preview/.places/so_{g}/still_{STEP * i + 1.6:.2f}.jpg') for g, i, _ in tiles):
            continue
        n = len(tiles); cols = 4 if n in (4, 8) else 3; tw, th = 480, 853
        rows = math.ceil(n / cols); im = Image.new('RGB', (cols * (tw + 14) + 14, 74 + rows * (th + 50) + 6), (18, 15, 24)); d = ImageDraw.Draw(im); d.text((im.width // 2, 40), title, font=f(36), fill=(255, 255, 255), anchor='mm')
        for k, (g, i, l) in enumerate(tiles):
            x, y = 14 + (k % cols) * (tw + 14), 74 + (k // cols) * (th + 50)
            im.paste(Image.open(f'preview/.places/so_{g}/still_{STEP * i + 1.6:.2f}.jpg').convert('RGB').resize((tw, th), Image.LANCZOS), (x, y)); d.text((x + tw // 2, y + th + 24), l, font=f(19), fill=(232, 226, 242), anchor='mm')
        im.save(f'{D}sheets/places_{name}.jpg', quality=91); print('sheet', name, n, 'pictures')


if __name__ == '__main__':
    main()
