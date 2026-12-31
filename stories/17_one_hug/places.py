"""Story 17 places, every one with its scene in it -> sheets/places_<n>.jpg.   usage (repo root): python3 stories/17_one_hug/places.py [group ...] [--sheets]
groups: street night hall finch wild old school (each is one renderer, four run at once)"""
import json
import math
import os
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

D = 'stories/17_one_hug/'
sys.path[:0] = [D, 'tools']
from sets17 import DOOR_F, DOOR_H, DOOR_R, FRAME_F, HOLE, NAIL, OLDPINE  # noqa: E402

C = json.load(open(D + 'cast_actors.json')); HOLD, TEN = {}, ()
at = lambda x, z, yaw, h=0.0, face=None, scale=None, **pose: dict(pos=[x, z], yaw=yaw, h=h, face=face, pose=pose, scale=scale)
pr = lambda model, pos, yaw=0, scale=1.0, **k: dict(model=model, pos=list(pos), yaw=yaw, scale=scale, **k)
hold = lambda model, who, bone, off, rot, scale=1.0, **k: dict(model=model, scale=scale, attach={'actor': who, 'bone': bone, 'offset': off, 'rot': rot}, **k)
ps = lambda type_, at_, **k: {'a': 'fx', 'kind': 'ps', 'type': type_, 'at': at_, **k}
glow = lambda pos, c, i, r: dict(pr('chalk_dot', pos), scale=0.01, glow={'color': list(c), 'i': i, 'r': r, 'y': 0, 'halo': 0})
view = lambda label, light, cam, look, fov, who=None, props=None, acts=(), grade='auto', flash=False: dict(label=label, light=light, grade=grade, cam=cam, look=look, fov=fov, who=who or {}, props=props or {}, acts=list(acts), flash=flash)
storm = lambda n=2600: ps('dust', [0, 0, 0], n=n, field=[24, 14, 24], vel=[15, -5, 3.5], jit=1.6, turb=0.8, tf=1.4, size=[0.15, 0.15], cols=[[1, 1, 1], [0.88, 0.94, 1]], op=0.95, add=0)
flakes = lambda x, y, z, n=2200: ps('dust', [x, y, z], n=n, box=[13, 7, 13], vel=[13, -4.6, 1], life=[0.9, 1.7], jit=1.4, turb=0.7, size=[0.15, 0.15], cols=[[1, 1, 1], [0.86, 0.92, 1]], op=0.95, add=0)
gust = lambda x, y, z, n=16: ps('fog', [x, y, z], n=n, box=[14, 3.2, 12], vel=[8, -0.4, 1.5], life=[2, 3.4], size=[4, 8], cols=[[0.62, 0.72, 0.92], [0.8, 0.88, 1]], op=0.3)
def carry(who, x, z, yaw, face='smile', kid='ren_frozen', kface='sleep', d=1.2, top=2.85, **k):
    """who carries kid across both arms (the kid lies on the back, head at who's right side)"""
    r = lambda a: (-math.sin(math.radians(a)), -math.cos(math.radians(a))); F, A = r(yaw), r(yaw + 90); L = 2.2
    return {who: at(x, z, yaw, 0, face, rSx=0.72, lSx=0.72, rSz=0.06, lSz=-0.06, neckX=-0.16, **k), kid: at(x + F[0] * d + A[0] * L, z + F[1] * d + A[1] * L, yaw + 90, top, kface, rootX=1.5, rSx=0.12, lSx=0.1, rHx=0.25, lHx=0.12)}
falling = lambda x, z, w=50, n=260: {'a': 'fx', 'kind': 'snowfall', 'at': [x, 0, z], 'size': [w, w], 'h': 20, 'n': n, 'flake': 0.15}
heart = lambda who, k='full', i=5: dict(hold('hug_' + k, who, 'torso', [0, 0.42, -0.62], [0, 0, 0], 0.9), **({'glow': {'color': [255, 170, 70], 'i': i, 'r': 9, 'y': 0, 'halo': 0}} if k == 'full' else {}))
hearts = lambda **k: {'h' + w: heart(w, v) for w, v in k.items()}
S = lambda who: C[who].get('scale', 1)
sit = lambda who, x, z, yaw, top, face, **p: at(x, z, yaw, round(top - 0.2 - 1.5 * S(who), 3), face, **{**dict(rHx=1.5, lHx=1.5), **p})
kneel = lambda who, x, z, yaw, y, face, **p: at(x, z, yaw, round(y - 1.5 * S(who), 3), face, **{**dict(rHx=-1.5, lHx=-1.5), **p})
HILL = lambda z: 14 * (0.5 - 0.5 * math.cos(math.pi * min(1, max(0, (z + 10) / 40)))); SLOPE = lambda z: math.degrees(math.atan(14 * math.pi / 80 * math.sin(math.pi * min(1, max(0, (z + 10) / 40)))))
def shovel(x, z, yaw, scale=0.92, model='shovel17_full'):
    """in his right hand, the blade in the snow in front of him"""
    a = math.radians(yaw); F, R = (-math.sin(a), -math.cos(a)), (math.cos(a), -math.sin(a)); P = lambda r, f, y: (x + R[0] * r + F[0] * f, y, z + R[1] * r + F[1] * f)
    o, q = P(1.6, 2.15, 2.62), P(0.3, 4.6, 0.45); u = [q[k] - o[k] for k in range(3)]
    return pr(model, [round(v, 3) for v in o], round(math.degrees(math.atan2(-u[0], -u[2])), 2), scale, pitch=round(math.degrees(math.atan2(math.hypot(u[0], u[2]), -u[1])), 2))
DR, DF, DH = pr('door_ren', DOOR_R, 180), pr('door_finch', DOOR_F, 0), pr('door_ren', DOOR_H, 0)
MN, FR = pr('mitten_nail', NAIL, 180), pr('mitten_frame', FRAME_F, 0)
FG = glow((120.0, 7.6, 5.4), (255, 206, 130), 15, 14)
sled = lambda n, x, z: {n: pr('sled17', (x, HILL(z) + 0.12, z), 0, 1.0, pitch=-SLOPE(z))}
G = {
    'street': ('hug_street', [
        view('NOBODY OWNS A COAT', 'snowday', [-21.0, 6.8, 5.0], [6.0, 2.6, -5.6], 60, {'ida': at(-10.5, 1.2, 60, 0, 'happy', rSx=0.5), 'omar': at(-6.6, -2.4, 90, 0, 'laugh', rSz=2.3), 'lady': at(-12.0, -9.6, 270, 0, 'smile', rSx=1.2), 'gent': at(-8.4, -9.6, 90, 0, 'smile', rSx=1.2), 'zuri': at(1.4, 3.0, 80, 0, 'laugh')}, {'r': DR, 'f': DF}, [falling(-4, 0)]),
        view("REN'S HOUSE", 'snowday', [0.6, 5.6, -13.0], [-0.3, 5.0, -29.0], 60, {'mom': at(1.8, -24.6, 150, 0, 'happy', rSz=1.25, lSz=-1.25), 'ren': at(-2.3, -22.4, 236, 0, 'smug', rSx=2.7)}, {'r': DR, **hearts(mom='full', ren='low')}),
        view('SHOVELING SNOW IN A TANK TOP', 'snowday', [-1.6, 4.6, 7.6], [2.5, 3.9, 19.0], 58, {'finch': at(1.8, 17.8, 24, 0, 'happy', rSx=0.75, lSx=1.0, leanX=-0.12)}, {'f': DF, 'hf': heart('finch', i=2), 's': shovel(1.8, 17.8, 24)}, [falling(0, 16, 30)]),
        view('ICE CREAM. ON HIS PORCH.', 'stormcoming', [-0.6, 5.6, 19.4], [-6.2, 3.7, 26.0], 52, {'finch': sit('finch', -5.4, 25.5, 0, 1.9, 'happy', rSx=1.35, rSz=-0.3)}, {'f': DF, 'hf': heart('finch', i=2), 'c': hold('ice_cone', 'finch', 'rhand', [0, -0.12, -0.3], [-78, 0, 0], 0.8), 't': pr('ice_tub', (-8.4, 2.57, 25.5), 20, 0.8)}, [falling(-5, 24, 30, 420)]),
        view('FROM SIXTY FEET AWAY', 'snowday', [-3.6, 4.9, -23.6], [0.6, 3.6, 4.0], 54, {'ren': at(-1.2, -15.0, 150, 0, 'shock', rSx=0.6, lSx=1.6, neckY=-0.9), 'finch': at(1.6, 21.0, 4, 0, 'laugh', rSx=2.7)}, {'f': DF, 'hf': heart('finch', i=2), 'b1': pr('snowball', (0.4, 6.0, -8.0), 0, 1.0), 'p': pr('snowball_pile', (2.8, 0.2, -17.0), 20, 0.8)})]),
    'night': ('hug_street', [
        view('TEN STEPS FROM MY OWN DOOR', 'blizzard', [-3.4, 4.6, -3.2], [0.9, 4.2, -20.0], 60, {'ren_frozen': kneel('ren_frozen', 0.0, -10.6, 172, 0.35, 'scared', leanX=-0.35, rSx=0.7, lSx=0.9, neckX=0.3)}, {'r': DR, 'hr': heart('ren_frozen', 'out')}, [storm(), gust(2, 4, -10)]),
        view('SOMEBODY PICKED ME UP', 'blizzard', [1.8, 4.9, -3.6], [-0.3, 4.2, -13.0], 58, {**carry('finch', -0.4, -13.0, 194)}, {'r': DR, 'hf': hold('hug_full', 'finch', 'torso', [0, 0.42, -0.62], [0, 0, 0], 0.9), 'hg': glow((0.4, 4.6, -10.2), (255, 160, 70), 5, 13)}, [storm(), gust(2, 4, -12)])]),
    'hall': ('hug_inside', [
        view('MOM OPENED THE DOOR', 'warmhall', [1.2, 6.4, 6.5], [0.5, 4.3, -3.0], 68, {**carry('finch', -0.4, -1.9, 184, kid='ren_cold'), 'mom': at(4.2, -4.6, 118, 0, 'cry', rSx=0.9, lSx=0.9)}, {'d': dict(DH, yaw=274), 'm': MN, 'hf': heart('finch', i=2)}, [flakes(0, 5, -22), gust(0, 4, -22)])]),
    'finch': ('hug_inside', [
        view("REN'S ROOM", 'coldmorning', [64.6, 7.0, -4.4], [55.6, 4.4, 2.4], 66, {'ren_toes': sit('ren_toes', 57.6, 1.4, 270, 2.3, 'scared', neckX=-0.35, rSx=0.7, lSx=0.7)}, {'c': pr('days_364', (53.12, 6.9, 1.4), 270, 1.0), 'h': heart('ren_toes', 'low')}),
        view('WE HAD THE OTHER ONE', 'warmhall', [0.4, 5.8, 3.6], [2.0, 4.7, -7.0], 54, {'ren': at(1.0, -3.2, 340, 0, 'scared', neckX=0.12)}, {'d': DH, 'm': dict(MN, glow={'color': [255, 200, 120], 'i': 5, 'r': 7, 'y': 0.8, 'halo': 0})}),
        view('I LOOKED THROUGH HIS WINDOW', 'finchnight', [121.0, 6.6, -21.4], [119.8, 5.2, 2.0], 50, {'ren': at(119.0, -11.6, 176, 0, 'scared', rSx=1.2, lSx=1.2, rSz=0.2, lSz=-0.2)}, {'f': FR, 'fg': FG}, [falling(120, -20, 24, 300)]),
        view('NO FIRE. NO HEATER.', 'finchnight', [112.6, 7.4, -6.4], [125.0, 3.2, 3.4], 70, {}, {'f': FR, 'fg': FG, 't': pr('thermo17', (128.93, 5.2, -5.6), 90, 0.8)}),
        view('LIKE IT WAS WORTH A MILLION DOLLARS', 'finchnight', [118.6, 5.9, 1.2], [120.05, 6.2, 8.0], 46, {}, {'f': FR, 'fg': FG})]),
    'wild': ('hug_wild', [
        view('MY TEACHER SWIMS IN JANUARY', 'snowday', [5.4, 5.6, -11.4], [-0.8, 2.6, 0.6], 58, {'teach': at(0.3, -0.8, 340, -2.7, 'laugh', rSz=2.4, lSz=-1.3), 'bear': at(-4.6, 4.0, 320, 0.1, 'happy', rSz=1.3, lSz=-1.3)}, {**hearts(teach='full', bear='full')}),
        view('SLEDDING IN T-SHIRTS', 'snowday', [76.2, 7.6, -7.4], [69.6, 7.0, 16.0], 60, {'jonah': sit('jonah', 71.4, 8.0, 0, HILL(8) + 0.95, 'laugh', rSz=2.3, lSz=-2.3, leanX=0.25), 'mei': sit('mei', 66.6, 14.0, 0, HILL(14) + 0.95, 'laugh', rSz=2.3, lSz=-2.3, leanX=0.25), 'finn': at(70.4, 27.0, 0, HILL(27) - 0.2, 'happy', rSz=2.4)}, {**sled('a', 71.4, 8.0), **sled('b', 66.6, 14.0)}, [falling(70, 8, 40)])]),
    'old': ('hug_wild', [
        view('FORTY YEARS AGO', 'oldstorm', [-6.4, 4.6, 297.2], [0.5, 3.0, 302.0], 46, {'fyoung': sit('fyoung', 0.9, 302.9, 20, 0.5, 'scared', rSx=1.25, rSz=-0.4, lSx=1.1, lSz=0.3, neckX=-0.2, neckY=0.5), 'girl': sit('girl', 0.4, 301.45, 112, 1.64, 'sleep', rSx=0.5, lSx=0.5, neckY=-0.6, neckX=-0.15)}, {'h': hold('hug_full', 'fyoung', 'torso', [0, 0.42, -0.62], [0, 0, 0], 0.9), 'hg': glow((-2.4, 3.8, 299.0), (255, 160, 70), 7, 13)}, [storm(), gust(0, 4, 300)], flash=True),
        view('UNTIL THE SUN CAME UP', 'oldsunrise', [6.9, 4.2, 294.9], [0.4, 3.2, 301.0], 48, {'fyoung': kneel('fyoung', 1.0, 301.6, 40, 0.2, 'happy', rSx=1.35, rSz=-0.4, lSx=1.3, lSz=0.4, neckY=-0.8, neckX=-0.1), 'girl': at(-0.1, 300.29, 220, 0, 'happy', rSx=1.3, lSx=1.3, rSz=-0.3, lSz=0.3, neckY=0.8)}, {**hearts(fyoung='full')}, flash=True)]),
    'school': ('hug_school', [
        view('IN FRONT OF MY WHOLE SCHOOL', 'snowday', [0.4, 6.4, -17.0], [0.0, 5.6, 6.0], 58, {'mom': at(-3.0, -4.6, 300, 0, 'happy', rSz=1.3, lSz=-1.3), 'ren': at(3.0, -4.4, 40, 0, 'smug'), 'ida': at(-6.4, 4.2, 330, 0.0, 'laugh', rSx=1.2), 'omar': at(6.8, 3.0, 40, 0, 'laugh'), 'zuri': at(3.0, 8.0, 10, 0, 'smile')}, {**hearts(mom='full', ren='full')}, [falling(0, -4, 40)])]),
}
STEP, W, H = 2.0, 540, 960
SHEETS = [('1', 'THE STREET', ['street']), ('2', 'THE BLIZZARD', ['night', 'hall']), ('3', "TWO HOUSES, TWO MITTENS", ['finch']), ('4', 'THIS WORLD, AND FORTY YEARS AGO', ['wild', 'old', 'school'])]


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
        d = f'preview/.places/hug_{g}'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); json.dump(story(g), open(d + '/story.json', 'w'))
        while sum(p.poll() is None for p in run) >= 4:
            next(p for p in run if p.poll() is None).wait(timeout=600)
        run.append(subprocess.Popen(['node', 'preview/render.mjs', '--story', d + '/story.json', '--stills', ','.join(str(STEP * i + 1.6) for i in range(len(G[g][1]))), '--stillsDir', d], stdout=subprocess.DEVNULL, stderr=open(d + '/err.txt', 'w')))
    for p in run:
        p.wait()
    for g in want:
        e = open(f'preview/.places/hug_{g}/err.txt').read().strip()
        if e:
            print(g, e[:400])
    f = lambda z: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', z)
    for name, title, gs in SHEETS:
        tiles = [(g, i, v['label']) for g in gs for i, v in enumerate(G[g][1])]
        if not all(os.path.exists(f'preview/.places/hug_{g}/still_{STEP * i + 1.6:.2f}.jpg') for g, i, _ in tiles):
            continue
        n = len(tiles); cols = 4 if n in (4, 8) else 3; tw, th = 480, 853
        rows = math.ceil(n / cols); im = Image.new('RGB', (cols * (tw + 14) + 14, 74 + rows * (th + 50) + 6), (18, 15, 24)); d = ImageDraw.Draw(im); d.text((im.width // 2, 40), title, font=f(36), fill=(255, 255, 255), anchor='mm')
        for k, (g, i, l) in enumerate(tiles):
            x, y = 14 + (k % cols) * (tw + 14), 74 + (k // cols) * (th + 50)
            im.paste(Image.open(f'preview/.places/hug_{g}/still_{STEP * i + 1.6:.2f}.jpg').convert('RGB').resize((tw, th), Image.LANCZOS), (x, y)); d.text((x + tw // 2, y + th + 24), l, font=f(19), fill=(232, 226, 242), anchor='mm')
        im.save(f'{D}sheets/places_{name}.jpg', quality=91); print('sheet', name, n, 'pictures')


if __name__ == '__main__':
    main()
