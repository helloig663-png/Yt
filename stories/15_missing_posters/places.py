"""Story 15 places, every one with its scene in it -> sheets/places_<n>.jpg.   usage (repo root): python3 stories/15_missing_posters/places.py [group ...] [--sheets]
groups: street home room room2 hide hat (each is one renderer, three run at once)"""
import json
import math
import os
import random
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

D = 'stories/15_missing_posters/'
sys.path[:0] = [D, 'tools']
from cast import HOLD  # noqa: E402
from house import CLOCK, DOOR, FRAME, U, WIN  # noqa: E402
from mp_props import win_shards  # noqa: E402

C = json.load(open(D + 'cast_actors.json'))
at = lambda x, z, yaw, h=0.0, face=None, scale=None, **pose: dict(pos=[x, z], yaw=yaw, h=h, face=face, pose=pose, scale=scale)
pr = lambda model, pos, yaw=0, scale=1.0, **k: dict(model=model, pos=list(pos), yaw=yaw, scale=scale, **k)
hold = lambda model, who, bone, off, rot, scale=1.0, **k: dict(model=model, scale=scale, attach={'actor': who, 'bone': bone, 'offset': off, 'rot': rot}, **k)
ps = lambda type_, at_, **k: {'a': 'fx', 'kind': 'ps', 'type': type_, 'at': at_, **k}
glow = lambda pos, c, i, r: dict(pr('chalk_dot', pos), scale=0.01, glow={'color': list(c), 'i': i, 'r': r, 'y': 0, 'halo': 0})
TOWN, REN = pr('street_posters_town', (0, 0, 0)), pr('street_posters_ren', (0, 0, 0))
CURT = {'curtL': {'scale': [0.34, 1, 1]}, 'curtR': {'scale': [0.34, 1, 1]}}
WINDOW, BROKEN = pr('ren_window', WIN), pr('ren_window_broken', WIN, limbs=CURT)
DOORP = pr('ren_door', DOOR)
CLK = lambda t: pr(f'clock_{t}', CLOCK, 170, glow={'color': [255, 70, 36], 'i': 1.0, 'r': 6, 'y': 0.9, 'halo': 0})      # its red digits light the wall
HAT = lambda who='barlow', **k: hold('big_hat', who, 'torso', [0, -1.5, -1.5], [10, 0, 0], 0.92, **k)
HP = HOLD['barlow']['pose']
UP, GR, SW = U - 0.2, 0.8, 0.15                                                       # actor heights: upstairs, ground floor, sidewalk
view = lambda label, light, cam, look, fov, who=None, props=None, acts=(), grade='auto', flash=False: dict(label=label, light=light, grade=grade, cam=cam, look=look, fov=fov, who=who or {}, props=props or {}, acts=list(acts), flash=flash)


def burst():
    r, o = random.Random(4), {}
    for k, (m, (x, y, z)) in enumerate(win_shards()):
        d = r.uniform(0.8, 7.0); o[f'g{k}'] = dict(pr(m, (WIN[0] + x * (1 + 0.1 * d), WIN[1] + y + 0.35 * d - 0.09 * d * d, WIN[2] - d), r.uniform(-80, 80)), pitch=r.uniform(-70, 70), roll=r.uniform(-60, 60))
    return o


def fallen(names, y, r, a0=0.0, spread=6.283):
    o = {}
    for k, n in enumerate(names):
        a = a0 + spread * k / len(names); o[n] = at(round(r * math.sin(a), 2), round(r * math.cos(a), 2), math.degrees(a), y - 0.2, 'scared' if k % 2 else 'shock', neckX=0.9, **({'rSz': 2.5, 'lSz': -2.4} if k % 3 == 0 else {'rSz': 2.6} if k % 3 == 1 else {'lSz': -2.6}))
    return o


TEN = ['nana', 'gramps', 'dino', 'star', 'bath', 'mask', 'gamer', 'barber', 'teach', 'mail']
OPEN = {'door': {'rot': [0, 82, 0]}}
LIT = glow((-1.6, U + 6.4, -49.4), (255, 176, 96), 22, 15)                                     # the hallway's light behind him in the doorway
CROWD = (('star', -5.6, -34.5, 176, UP, 'laugh'), ('dino', -2.4, -34.9, 178, UP, 'happy'), ('nana', -5.9, -37.9, 172, UP, 'smile'), ('bath', -2.7, -37.5, 180, UP, 'happy'), ('barber', -5.7, -41.0, 170, UP, 'neutral'), ('mask', -2.3, -40.6, 176, UP, 'neutral'),
         ('mail', -5.9, -44.3, 168, UP, 'shock'), ('teach', 0.1, -43.8, 180, UP, 'happy'), ('gamer', -10.3, -39.3, 152, UP + 2.4, 'neutral'), ('gramps', -10.3, -43.1, 152, UP + 2.4, 'shock'))
G = {
    'street': ('poster_town', [
        view('POSTERS GO UP BEFORE YOU DISAPPEAR', 'postday', [-23.4, 4.6, -4.4], [-17.2, 5.7, -9.6], 64, {'ren': at(-21.0, -9.9, 262, SW, 'neutral', neckX=0.1)}, {'p': TOWN}),
        view('MAIN STREET', 'postday', [-14.5, 6.2, -5.0], [30, 7.4, 5.6], 72, {}, {'p': TOWN}),
        view('THEN: MY FACE, EVERYWHERE', 'postday', [-6.4, 3.4, -1.6], [26, 8.6, 1.4], 72, {'ren': at(1.8, 0.9, 98, -0.1, 'shock', rSz=0.3, lSz=-0.3)}, {'p': REN}),
        view('EVERY MORNING HE TORE OFF THE LAST LINE', 'postday', [14.2, 4.7, -1.8], [20.9, 4.7, -8.6], 56, {'barlow': at(22.6, -7.4, 78, SW, 'smile', lSx=1.5, lSz=0.05, rSx=0.7, rSz=-0.1)}, {'p': REN, 'h': hold('big_hat', 'barlow', 'rhand', [0.0, -0.4, -1.0], [-30, 0, 0], 0.92), 's': hold('poster_strip', 'barlow', 'lhand', [-0.62, -0.75, 0.1], [-90, 90, 0], 0.8)}),
        view('EVERY NIGHT SHE HUNG THEM AGAIN', 'postnight', [-24.6, 4.7, -3.0], [-19.2, 5.1, -8.6], 62, {'goldie': at(-20.4, -8.7, 268, SW, 'neutral', rSx=2.0, rSz=-0.25, lSx=2.35, lSz=0.2, neckX=0.12)}, {'p': pr('poster_ren_whole', (-18.06, 5.6, -8.6), 90), 'b': glow((-23.4, 7.2, -5.2), (255, 196, 130), 9, 13)}),
        view('THE LAST POSTER', 'postday', [-4.2, 4.6, -0.6], [1.7, 4.9, 9.0], 60, {'ren': at(3.2, 6.6, 118, SW, 'smile', lSx=1.5, lSz=-0.2, neckX=0.1)}, {'l': pr('poster_barlow_whole', (0, 5.2, 8.16), 0)})]),
    'home': ('poster_town', [
        view("REN'S HOUSE", 'postday', [9.0, 5.2, 7.5], [-1.0, 14.4, -30], 72, {}, {'w': dict(WINDOW, limbs=CURT)}),
        view('AT NIGHT', 'postnight', [-12.4, 6.0, -11.0], [-3.6, 11.4, -30], 72, {'mom': at(-4.9, -32.6, 180, GR, 'sad')}, {'w': WINDOW, 'f': pr('goldie_frame', FRAME, 200, 0.62), 'b': glow((-5, 19, -37), (255, 190, 120), 26, 20)}),
        view('MOM STILL WAITS BY THE WINDOW', 'postnight', [-3.4, 6.0, -23.6], [-4.9, 5.7, -33], 50, {'mom': at(-4.9, -32.3, 182, GR, 'sad', neckX=0.08)}, {'f': pr('goldie_frame', FRAME, 180, 0.62), 'b': glow((-3.0, 6.0, -30.9), (255, 176, 100), 4, 7)}),
        view('WHERE SHE WAITS EVERY NIGHT', 'hallnight', [0.4, 6.8, -44.2], [-5.2, 5.2, -31], 68, {'mom': at(-3.9, -32.9, 172, GR, 'sad', neckY=0.6)}, {'f': pr('goldie_frame', FRAME, 330, 0.62)}),
        view("HE GUARDS YOUR DOOR ALL NIGHT", 'hallnight', [-3.0, U + 4.6, -53.2], [-1.75, U + 3.9, -46.6], 80, {'barlow': at(-1.7, -47.7, 8, UP, 'smile', **HP)}, {'d': DOORP, 'h': HAT(), 'b': glow((1.0, U + 6.2, -52.2), (255, 200, 140), 8, 11)}),
        view('THE HALLWAY', 'hallnight', [5.4, U + 5.2, -50.3], [-9.5, U + 4.0, -49.2], 70, {'barlow': at(-2.2, -48.6, 292, UP, 'smile', **HP)}, {'d': DOORP, 'h': HAT()})]),
    'room': ('poster_town', [
        view("REN'S BEDROOM", 'bednight', [1.6, U + 6.6, -32.0], [-8.6, U + 3.8, -43.4], 74, {'ren': at(-4.4, -38.4, 222, UP, 'scared')}, {'w': WINDOW, 'd': DOORP, 'c': CLK('859')}),
        view('SOMETHING SCRATCHED', 'bednight', [-2.4, U + 5.7, -45.2], [-5.6, U + 5.0, -30.6], 70, {'ren': at(-2.8, -37.4, 172, UP, 'scared')}, {'w': WINDOW, 'd': DOORP, 'c': CLK('859')}),
        view('ONE MINUTE LEFT', 'bednight', [-5.6, U + 3.9, -39.8], [-6.5, U + 3.35, -44.8], 40, {}, {'w': WINDOW, 'd': DOORP, 'c': CLK('859'), 'b': glow((-5.2, U + 4.4, -41.6), (255, 190, 140), 2.5, 6)}),
        view('A HAND ON THE GLASS', 'bednight', [-3.0, U + 5.5, -39.6], [-5.1, U + 4.9, -30.3], 52, {'ren': at(-7.0, -35.2, 194, UP, 'shock'), 'goldie': at(-5.2, -28.75, 0, 10.15, 'neutral', rSx=2.3, rSz=0.05, lSx=0.3)}, {'w': dict(WINDOW, limbs=CURT), 'd': DOORP, 'p': pr('poster_ren_whole', (-5.0, 16.35, -30.12), 0, 0.98), 'b': glow((-4.4, 18.0, -34.6), (170, 194, 255), 5, 8)}),
        view('LAST SEEN WITH ...', 'bednight', [-5.0, 15.9, -34.4], [-5.0, 15.9, -30.1], 50, {}, {'w': dict(WINDOW, limbs=CURT), 'd': DOORP, 'p': pr('poster_ren_whole', (-5.0, 16.35, -30.12), 0, 0.98), 'b': glow((-4.2, 17.4, -34.4), (226, 224, 255), 4.5, 8)}),
        view('BEHIND ME, THE DOOR UNLOCKED', 'bednight', [-6.6, 16.9, -26.6], [-3.4, 16.0, -40], 56, {'ren': at(-5.7, -33.8, 178, UP, 'scared', neckY=0.35), 'barlow_night': at(-1.7, -45.0, 182, UP, 'smile', **HP)}, {'w': dict(WINDOW, limbs=CURT), 'd': dict(DOORP, limbs=OPEN), 'h': HAT('barlow_night'), 'l': LIT, 'b': glow((-5.4, 18.6, -31.4), (170, 194, 255), 2.4, 6)})]),
    'room2': ('poster_town', [
        view('THE HAT HAS NO BOTTOM', 'bednight', [-3.0, U + 6.0, -33.4], [-3.3, U + 4.0, -43], 50, {'barlow_night': at(-3.2, -42.4, 178, UP, 'smile', rSx=1.0, rSz=-0.3, lSx=1.0, lSz=0.3, neckX=0.0)}, {'w': dict(WINDOW, limbs=CURT), 'd': dict(DOORP, limbs=OPEN), 'h': hold('big_hat_void', 'barlow_night', 'torso', [0, -1.0, -2.1], [134, 0, 0], 0.9, glow={'color': [120, 70, 255], 'i': 3, 'r': 8, 'y': -0.7, 'halo': 0}), 'l': LIT}, [ps('enigma', {'actor': 'barlow_night', 'y': 3.6, 'f': 2.4, 'r': 0}, n=50)]),
        view('GOLDIE!', 'bednight', [-3.0, U + 3.6, -31.4], [-4.9, U + 5.0, -41], 66, {'barlow_night': at(-4.8, -40.4, 176, UP, 'shock', rSz=1.4, lSz=-1.5, leanX=-0.12), 'goldie': at(-4.7, -41.55, 178, UP + 3.0, 'angry', rSx=1.5, rSz=-0.4, lSx=1.5, lSz=0.4, rHx=0.9, lHx=0.9), 'ren': at(-9.6, -35.0, 250, UP, 'shock', rSx=0.6, lSx=0.6)}, {'w': BROKEN, 'd': dict(DOORP, limbs=OPEN), 'h': dict(pr('big_hat', (-0.6, U + 3.2, -38.6), 40, 0.92), pitch=40, roll=30), 'l': LIT, 'b': glow((-3.6, U + 8.0, -33.4), (150, 180, 255), 9, 12), **burst()}, [ps('sparks', [-5, U + 5, -34], n=30)]),
        view('BOOTS LAST', 'bednight', [-3.7, U + 4.2, -32.6], [-4.7, U + 2.8, -41], 56, {'ren': at(-7.2, -41.4, 206, UP, 'shock', neckX=-0.3), 'goldie': at(-2.4, -42.0, 160, UP, 'angry', neckX=-0.3)}, {'w': BROKEN, 'd': dict(DOORP, limbs=OPEN), 'h': pr('big_hat_boots', (-4.7, U + 0.1, -38.4), 20, 0.95), 'l': LIT, 'b': glow((-3.4, U + 6.4, -35.0), (170, 190, 255), 7, 11)}, [ps('enigma', [-4.7, U + 2.2, -38.4], n=70)]),
        view('THEY ALL FELL OUT', 'bednight', [-0.9, U + 9.1, -31.0], [-5.0, U + 1.7, -39.4], 94, {n: at(x, z, y, h, f) for n, x, z, y, h, f in CROWD}, {'d': dict(DOORP, limbs=OPEN), 'h': dict(pr('big_hat', (0.9, U + 1.3, -32.2), 0, 0.95), pitch=168), 'l': LIT, 'b': glow((-4.4, U + 8.2, -36.0), (255, 204, 150), 15, 17)})]),
    'hide': ('poster_hide', [
        view("GOLDIE'S TREEHOUSE", 'hidenight', [2.2, 17.3, 8.6], [-1.6, 17.2, -5], 70, {'goldie': at(0.4, -1.0, 168, 12.1, 'neutral', lSx=1.0, neckY=0.2)}, {'r': hold('tape_roll', 'goldie', 'lhand', [-0.2, -0.3, -0.8], [-80, 0, 0], 0.9), 'b': glow((1.8, 18.6, 3.0), (255, 190, 120), 5, 9)}),
        view('SHE KEPT AN EYE ON US', 'hidenight', [-6.0, 17.4, 6.4], [-3.0, 16.5, 0.2], 58, {'goldie': at(-2.2, 1.0, 100, 12.1, 'sad', rSx=1.2, rSz=-0.2)}, {'b': glow((-4.4, 18.6, 4.4), (255, 190, 120), 4, 9)})]),
    'hat': ('poster_hat', [
        view('INSIDE THE HAT', 'hatdeep', [3.0, 44.0, 7.0], [-1.6, 6, -3.4], 76, fallen(TEN, 19.9, 12.0, 0.3), {'l': glow((0, 33, 0), (255, 206, 160), 60, 30)}),
        view('TEN PEOPLE, LOOKING UP', 'hatdeep', [-6.0, 24.6, 6.0], [4.4, 22.4, -11], 78, fallen(TEN, 19.9, 12.4, 0.3), {'l': glow((0, 31, 0), (255, 200, 150), 150, 36), 'm': glow((0, 14, 0), (130, 96, 255), 50, 22)}),
        view('... AND HE LOOKS IN', 'hatdeep', [1.0, 20.4, 3.4], [-0.2, 60, -0.4], 76, {'barlow_night': at(0, -43, 180, 60, 'smile', scale=9.0, rootX=-1.45)}, {'l': glow((2, 42, 10), (255, 190, 130), 170, 44), 'm': glow((0, 27, 0), (130, 96, 255), 26, 26)})]),
}
STEP, W, H = 2.0, 540, 960
SHEETS = [('1', 'THE STREET', ['street']), ('2', "REN'S HOUSE", ['home']), ('3', "REN'S BEDROOM", ['room']), ('4', "NINE O'CLOCK", ['room2']), ('5', "GOLDIE'S TREEHOUSE AND THE INSIDE OF THE HAT", ['hide', 'hat'])]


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
        d = f'preview/.places/mp_{g}'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); json.dump(story(g), open(d + '/story.json', 'w'))
        while sum(p.poll() is None for p in run) >= 3:
            next(p for p in run if p.poll() is None).wait(timeout=600)
        run.append(subprocess.Popen(['node', 'preview/render.mjs', '--story', d + '/story.json', '--stills', ','.join(str(STEP * i + 1.6) for i in range(len(G[g][1]))), '--stillsDir', d], stdout=subprocess.DEVNULL, stderr=open(d + '/err.txt', 'w')))
    for p in run:
        p.wait()
    for g in want:
        e = open(f'preview/.places/mp_{g}/err.txt').read().strip()
        if e:
            print(g, e[:400])
    f = lambda z: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', z)
    for name, title, gs in SHEETS:
        tiles = [(g, i, v['label']) for g in gs for i, v in enumerate(G[g][1])]
        if not all(os.path.exists(f'preview/.places/mp_{g}/still_{STEP * i + 1.6:.2f}.jpg') for g, i, _ in tiles):
            continue
        n = len(tiles); cols = 4 if n == 4 else 5 if n == 5 else 3; tw, th = 480, 853
        rows = math.ceil(n / cols); im = Image.new('RGB', (cols * (tw + 14) + 14, 74 + rows * (th + 50) + 6), (18, 15, 24)); d = ImageDraw.Draw(im); d.text((im.width // 2, 40), title, font=f(36), fill=(255, 255, 255), anchor='mm')
        for k, (g, i, l) in enumerate(tiles):
            x, y = 14 + (k % cols) * (tw + 14), 74 + (k // cols) * (th + 50)
            im.paste(Image.open(f'preview/.places/mp_{g}/still_{STEP * i + 1.6:.2f}.jpg').convert('RGB').resize((tw, th), Image.LANCZOS), (x, y)); d.text((x + tw // 2, y + th + 24), l, font=f(19), fill=(232, 226, 242), anchor='mm')
        im.save(f'{D}sheets/places_{name}.jpg', quality=91); print('sheet', name, n, 'pictures')


if __name__ == '__main__':
    main()
