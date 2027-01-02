"""close-ups of the flowers.   python3 stories/18_kind_flowers/flower_test.py kinds|grow|trail|lo [light] -> scratch sheet"""
import json, os, subprocess, sys, shutil, math
sys.path[:0] = ['tools']
from look_kit import Kit
from PIL import Image, ImageDraw, ImageFont
mode = sys.argv[1]; light = sys.argv[2] if len(sys.argv) > 2 else 'day'; out = sys.argv[3] if len(sys.argv) > 3 else f'/tmp/claude-0/s/090513980590/scratchpad/fl_{mode}.jpg'
K = Kit('_flower_test', ground=(600, 600)); kinds = ['daisy', 'tulip', 'rose', 'sunflower', 'poppy', 'cosmos', 'forget', 'lavender']; top = dict(daisy=1.1, tulip=1.7, rose=1.5, sunflower=3.5, poppy=1.45, cosmos=1.55, forget=0.8, lavender=0.95)
for x, z in ((-14, 16), (10, 20), (22, 14), (-26, 20), (0, 26), (34, 22), (46, 18), (58, 24), (70, 16), (82, 20)): K.tree(x, z, 1.2)
K.grass([-30, 100, -8, 24], density=2.2, h=0.4, wild=0.0); K.save()
s = json.load(open('stories/13_series117_part2/story.json')); s.pop('voiceEnv', None); ren = json.load(open('shared/characters.json'))['ren']; B, shots = [], []; W, H = 540, 720
def shot(cam, look, fov, t=None): i = len(shots); shots.append({'id': str(i), 't': i * 2.0, 'd': 2.0, 'ease': 'linear', 'fov': [fov] * 2, 'from': {'pos': cam, 'look': look}, 'to': {'pos': cam, 'look': look}})
if mode in ('kinds', 'lo'):
    for k, kd in enumerate(kinds):
        x = k * 10.0; z = 0; n = 3
        for j, (dx, dz, y, c) in enumerate(((0, 0, 0, None), (-0.9, 0.8, 40, None), (0.95, 1.0, -50, None))): sc = 1.0; B.append([x + dx * (1.8 if kd == 'sunflower' else 1), 0, z + dz, y, sc, kd, None])
        h = top[kd]; d = (5.0 if kd == 'sunflower' else 1.9 if kd == 'forget' else 2.3); shot([x + 0.5 * d * 0.4, h + 0.35 * d, z - d], [x, h * 0.86, z], 36 if kd != 'sunflower' else 42)
        if mode == 'kinds': shot([x + 0.12 * d, h + 0.2 * d, z - d * 0.45], [x, h - 0.02, z - 0.03], 34)
    if mode == 'lo': [q.update(bloomNear=-50) for q in shots]
elif mode == 'grow':
    for k, kd in enumerate(kinds):
        for j in range(5): B.append([k * 10.0 + j * 1.3 - 2.6 if kd != 'sunflower' else k * 10 + j * 1.9 - 3.8, 0, 0, 0, 1, kd, None, k * 2 + 1.6 - (0.14, 0.32, 0.48, 0.64, 1.9)[j] * (1.5 if kd == 'sunflower' else 1)])
        h = top[kd]; d = 5.2 if kd != 'sunflower' else 10; shot([k * 10.0, h * 0.5 + 1.6, -d], [k * 10.0, h * 0.5, 0], 52)
elif mode == 'trail':
    import random; R = random.Random(4)
    for i in range(900): a = i * 0.033; x = 30 * math.sin(a * 0.12) ; B.append([R.uniform(-3, 3) + 3 * math.sin(i * 0.02), 0, i * 0.026 - 2, R.uniform(0, 360), R.uniform(0.75, 1.15), R.choice(kinds[:3] + kinds[4:] + (['sunflower'] if i % 9 == 0 else [])), None])
    shot([0.5, 4.6, -9], [0, 1.0, 6], 56); shot([1.5, 1.6, -5], [0, 1.0, 4], 50); shot([0, 11, -12], [0, 0, 8], 54)
s.update(id='fl', map='_flower_test', frame=[W, H], actors={'ren': {**ren, 'start': [-1.6, 6, 180]}} if mode == 'trail' else {'ren': {**ren, 'start': [400, 400, 0]}}, props={}, shots=shots, duration=2.0 * len(shots) + 0.1, blooms=B, actions=[{'t': 0, 'a': 'light', 'preset': light, 'd': 0.01}], captions=[], captionChunks=[], sfx=[])
run = []; N = min(3, len(shots)); d = f'preview/.review/fl_{mode}'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); json.dump(s, open(d + '/story.json', 'w'))
for k in range(N): run.append(subprocess.Popen(['node', 'preview/render.mjs', '--story', d + '/story.json', '--stills', ','.join(str(i * 2 + 1.6) for i in range(k, len(shots), N)), '--stillsDir', d], stdout=subprocess.DEVNULL))
[p.wait() for p in run]; c = 4; n = len(shots); im = Image.new('RGB', (c * 500, math.ceil(n / c) * 667))
for i in range(n): im.paste(Image.open(f'{d}/still_{i * 2 + 1.6:.2f}.jpg').resize((500, 667)), (i % c * 500, i // c * 667))
im.save(out, quality=90); print(out, im.size)
