"""Build stories/09_gold_rain/story.json from the approved narration + a shot/action plan ("In This World, Rain Is Gold").

Timing is estimated until make.sh re-times everything to the real voice (tools/retime_to_vo.py with vo_adam_1.4x_words.json).
Map: shared/maps/gold_town.json (tools/gen_map_gold.py; its docstring lists the key spots). Props: stories/09_gold_rain/models.py.
usage: python3 stories/09_gold_rain/build_story.py
"""
import copy
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from layers import coat, sleeves, skirt, ring, buttons, apron, flat_collar   # noqa: E402

cast = json.load(open(os.path.join(HERE, 'cast_actors.json')))
NARR = open(os.path.join(HERE, 'narration.txt')).read().strip()

# ---------------------------------------------------------------- timing estimate
sentences = re.findall(r'(?:\.\.\.|Mrs?\.|[^.?!])+[.?!]+"?\s*', NARR + ' ')
sentences = [s.strip() for s in sentences if s.strip()]
K = 1 / (3.9 * 6.8)
word_t, sent_t = [], []
t = 0.0
for si, sen in enumerate(sentences):
    st = t
    for w in sen.split():
        clean = re.sub(r"[^\w']", '', w)
        word_t.append((si, w, round(t, 3)))
        t += (len(clean) + 2.5) * K
        if re.search(r'[.?!]"?$', w) and w not in ('Mr.', 'Mrs.'):
            t += 0.28
        elif w.endswith(',') or w.endswith(':'):
            t += 0.12
    sent_t.append((st, t))
END = t + 1.0


def S(i, frac=0.0):
    a, b = sent_t[i]
    return round(a + (b - a) * frac, 3)


def E(i):
    return round(sent_t[i][1], 3)


def find(phrase):
    for i, s in enumerate(sentences):
        if s.startswith(phrase):
            return i
    raise KeyError(phrase)


def W(si, word, nth=0):
    """time of a word in sentence index si"""
    k = 0
    for (wi_s, w, tt) in word_t:
        if wi_s == si and re.sub(r"[^\w']", '', w).lower() == word.lower():
            if k == nth:
                return tt
            k += 1
    raise KeyError((si, word))


# ---------------------------------------------------------------- captions (chunks <= 3 words; key words yellow, danger red)
KEY = {'gold', 'rains', 'coins', 'cookies', 'yellow', 'town', 'catch', 'family', 'worked', 'weather', 'lady', 'famous', 'seventy', 'percent',
       'umbrellas', 'upside', 'down', 'baker', 'driveway', 'bike', 'week', 'mayor', 'statue', 'Twenty', 'feet', 'tall', 'weird', 'Sale', 'sign',
       'rich', 'city', 'Me', 'plastic', 'doorknob', 'Grandma', 'locks', 'curtains', 'Bea', 'basement', 'Nothing', 'falls', 'sky', 'free',
       'school', 'Basement', 'Boy', 'Leo', 'friend', 'sneakers', 'backpack', 'net', 'car', 'coin', 'never', 'hundred', 'biggest', 'storm',
       'history', 'grinned', 'thousand', 'night', 'dented', 'cars', 'stopped', 'sleep', 'window', 'saw', 'hook', 'giant', 'golden', 'line',
       'tree', 'sniffing', 'Henderson', 'roof', 'sack', 'let', 'go', 'clouds', 'kicking', 'morning', 'lawn', 'surprised', 'photo', 'wheelbarrow',
       'grandpa', '1979', 'whispered', 'fishing', 'bait', 'stomach', 'pile', 'ran', 'rain', 'first', 'counting', 'jealous', 'exploded',
       'ceiling', 'hugged', 'Up', 'legs', 'mine', 'either', 'pool', 'square', 'head', 'pajamas', 'screaming', 'Even', 'street', 'Nobody',
       'touches', 'again', 'Candy', 'bucket', 'changed'}
RED = {'weird', 'Sale', 'hook', 'giant', 'sniffing', 'roof', 'kicking', 'fishing', 'bait', 'stomach', 'exploded', 'screaming', 'dropped', 'Nobody'}
chunks, cur = [], []
for (si, w, tt) in word_t:
    clean = re.sub(r"[^\w'!-]", '', w).rstrip('!')
    cur.append(('{r}' if clean in RED else '{y}' if clean in KEY else '') + w)
    if len(cur) == 1:
        c_t = tt
    if len(cur) >= 3 or (re.search(r'[.?!,":]$', w) and w not in ('Mr.',)):
        chunks.append({'t': c_t, 'text': ' '.join(cur)})
        cur = []
if cur:
    chunks.append({'t': c_t, 'text': ' '.join(cur)})


# ---------------------------------------------------------------- helpers
def fwd(yaw):
    r = math.radians(yaw)
    return (-math.sin(r), -math.cos(r))


def rgt(yaw):
    r = math.radians(yaw)
    return (math.cos(r), -math.sin(r))


def yaw_to(x0, z0, x1, z1):
    """yaw that faces from (x0, z0) toward (x1, z1)"""
    return round(math.degrees(math.atan2(-(x1 - x0), -(z1 - z0))), 1)


def add3(a, b):
    return [round(a[i] + b[i], 3) for i in range(3)]


def front_cam(x, z, yaw, dist, ch, side=0.0, minimum=5.6):
    f, r = fwd(yaw), rgt(yaw)
    dist = max(dist, minimum)
    return [round(x + f[0] * dist + r[0] * side, 3), ch, round(z + f[1] * dist + r[1] * side, 3)]


shots = []


def shot(name, t0, frm, to, fov=(48, 44), ease='inout', **fx_):
    s = {'id': name, 't': round(t0, 3), 'ease': ease, 'fov': list(fov), 'from': frm, 'to': to}
    s.update({k: v for k, v in fx_.items() if v is not None})
    shots.append(s)


def cam(pos, look):
    return {'pos': pos if isinstance(pos, dict) else [round(v, 3) for v in pos], 'look': look if isinstance(look, dict) else [round(v, 3) for v in look]}   # pos may track an actor


def A(actor, y=4.5):
    return {'actor': actor, 'y': y}


actions = []


def act(t, a, **kw):
    e = {'t': round(t, 3), 'a': a}
    e.update(kw)
    actions.append(e)


def face(t, who, f):
    act(t, 'face', actor=who, face=f)


def anim(t, who, name, d, arms=False):
    if arms:
        act(t, 'anim', actor=who, name=name, d=round(d, 3), arms=True)
    else:
        act(t, 'anim', actor=who, name=name, d=round(d, 3))


def place(t, who, x, z, yaw, h=0.0):
    act(t - 0.02, 'place', actor=who, pos=[round(x, 3), round(z, 3)], yaw=yaw, h=h)


def walk(t, who, x, z, speed, h=None, yaw=None, arc=None):
    kw = {'to': [round(x, 3), round(z, 3)], 'speed': speed}
    if h is not None:
        kw['h'] = h
    if yaw is not None:
        kw['yaw'] = yaw
    if arc:
        kw['arc'] = arc
    act(t, 'walk', actor=who, **kw)


def turn(t, who, yaw, d=0.4):
    act(t, 'turn', actor=who, yaw=yaw, d=d)


def Pp(t, a, prop, **kw):
    e = {'t': round(t, 3), 'a': a, 'prop': prop}
    e.update(kw)
    actions.append(e)


def pplace(t, prop, pos, yaw=0, scale=None, show=True, pitch=None):
    kw = {'pos': [round(v, 3) for v in pos], 'yaw': yaw}
    if scale is not None:
        kw['scale'] = scale
    if pitch is not None:
        kw['pitch'] = pitch
    Pp(t - 0.02, 'place', prop, **kw)
    if show:
        Pp(t, 'show', prop)


def pmove(t, prop, to, d, yaw=None, ease='linear', stomp=None, pitch=None, freq=None):
    kw = {'to': [round(v, 3) for v in to], 'd': round(d, 3), 'ease': ease}
    if yaw is not None:
        kw['yaw'] = yaw
    if stomp:
        kw['stomp'] = stomp
        kw['freq'] = freq or 3.2
    if pitch is not None:
        kw['pitch'] = pitch
    Pp(t, 'move', prop, **kw)


def model(t, prop, m):
    Pp(t, 'model', prop, model=m)


def limb(t, prop, name, r, d=0.3, ease='inout'):
    Pp(t, 'limb', prop, limb=name, rot=list(r), d=d, ease=ease)


sfx = []


def fx(t, name):
    sfx.append({'t': round(t, 3), 'name': name})


def light(t, preset, d=0.01):
    act(t, 'light', preset=preset, d=d)


def smoke(t, at, d=1.2, n=12, size=None, color=None, radius=None):
    kw = {'size': size} if size else {}
    if color:
        kw['color'] = color
    if radius:
        kw['radius'] = radius
    act(t, 'fx', kind='smoke', at=at, d=d, n=n, **kw)


def sparkle(t, at, n=16, radius=0.6, color=None, d=0.9):
    kw = {'color': color} if color else {}
    act(t, 'fx', kind='sparkle', at=at, d=d, n=n, radius=radius, **kw)


def attach(t, prop, who, bone='rhand', offset=(0, 0, 0), rot=(0, 0, 0), scale=None, upright=False):
    kw = {'actor': who, 'bone': bone, 'offset': [round(v, 3) for v in offset], 'rot': list(rot)}
    if upright:
        kw['upright'] = True
    if scale is not None:
        kw['scale'] = scale
    Pp(t, 'attach', prop, **kw)
    Pp(t, 'show', prop)


def hide(t, prop):
    Pp(t, 'hide', prop)


def kick(t, amp=0.3, d=0.35):
    act(t, 'camkick', amp=amp, d=d)


def lift(t, who, x, z, h1, d, yaw=None):
    """move an actor straight up or down (hanging from the hook): a 'walk' of a hair sideways with an arc, so no walk cycle"""
    walk(t, who, x + 0.06, z, round(0.06 / max(d, 0.05), 4), h=h1, yaw=yaw, arc=0.001)


def rain(t, d, at, size=(40, 40), n=500, kind='coinrain', h=34, stay=999, until=None, landed=False, model=None):
    kw = {'kind': kind, 'at': [round(v, 3) for v in at], 'd': round(d, 3), 'size': list(size), 'n': n, 'h': h, 'stay': stay}
    if model:
        kw['model'] = model
    if until is not None:
        kw['until'] = round(until, 3)
    if landed:
        kw['landed'] = True
    act(t, 'fx', **kw)


def scatter(t, stay, x=4.0, w=104.0, n=950):
    """the street left covered in coins after a storm: scattered one by one over the road and both sidewalks (never in clumps)"""
    rain(t, 0.1, [x, 0.2, 0.0], size=(w, 15.4), n=n, stay=stay, landed=True)                 # the road (top 0.2, |z| < 7.95)
    for z in (-10.75, 10.75):                                                                # the sidewalks (top 0.4)
        rain(t, 0.1, [x, 0.4, z], size=(w, 4.3), n=n // 4, stay=stay, landed=True)


def splash(t, at, size=1.4, n=160, height=5):
    act(t, 'fx', kind='splash', at=at, d=1.4, size=size, n=n, height=height)


def debris(t, at, d, n=70, up=13.0, spread=5.0, push=(0, 0), pieces=None, land=None, ground=0.0):
    """3D pieces (shingles, snapped planks...) bursting out, tumbling, settling on a roof slope / the ground (engine fx 'debris')"""
    kw = {'kind': 'debris', 'at': [round(v, 3) for v in at], 'd': round(d, 3), 'n': n, 'up': up, 'spread': spread, 'push': list(push), 'ground': ground}
    if pieces:
        kw['pieces'] = pieces
    if land:
        kw['land'] = land
    act(t, 'fx', **kw)


def shards(t, at, n=30, d=1.0, color=None):
    kw = {'color': color} if color else {}
    act(t, 'fx', kind='shards', at=at, d=d, n=n, **kw)


OFF = [3000, 3000]

# ---------------------------------------------------------------- places (see tools/gen_map_gold.py)
X1, X2, X3, X4, X5, X6 = 800.0, 960.0, 1120.0, 1280.0, -275.0, 1720.0
F = -27.0
REN_DOOR, HEN_DOOR, LEO_DOOR = -15.36, 30.64, 76.64
POOL = (103.5, -31.5)               # pool centre; water surface y 1.2
INS = (420.0, 420.0)                # an empty spot for insert close-ups (knobs, the photo): inside the sky dome (r 900)
SIT_B = {'ren': -0.4, 'bea': 0.04, 'leo': -0.4, 'grandma': -0.48}     # basement couch / chair seat top 1.8: h = seat - 0.2 - 2 x scale
SIT_L = {'grandma': 0.02, 'bea': 0.54}                                  # living-room couch seat top 2.3
ROCK_H = -0.08                                                          # Grandma in her rocking chair (seat + cushion top 2.2)
REN_L = (X2 - 6.4, 2.2)                                                 # Ren standing beside Grandma's rocking chair, turned to her

# ---------------------------------------------------------------- actors
actors = {k: copy.deepcopy(v) for k, v in cast.items() if k not in ('wx_unused',)}
T_ = 0.08


def npc(name, skin, face, hair, hc, shirt, pants, shoes=(40, 36, 34), hat=None, scale=1.0, layers=None, spread=0.08):
    d = {'name': name, 'skin': list(skin), 'faceStyle': face, 'face': 'smile', 'hair': hair, 'hairColor': list(hc),
         'shirt': shirt, 'pants': pants, 'shoes': list(shoes), 'num': None, 'scale': scale, 'armSpread': spread}
    if hat:
        d['hatColor'] = list(hat)
    if layers:
        d['layers'] = layers
    return d


actors['baker'] = npc('The baker', (236, 196, 166), 'baker', 'chef_hat', (90, 60, 40), {'style': 'long', 'color': [250, 250, 250]},
                      {'style': 'pants', 'color': [60, 60, 70], 'color2': [250, 250, 250], 'pattern': 'gingham'}, hat=(252, 252, 252), scale=1.06,
                      layers=apron([250, 250, 250], [200, 60, 60]))
actors['t1'] = npc('Townsman 1', (210, 160, 120), 'mustache', 'r_cap', (60, 40, 30), {'style': 'tee', 'color': [60, 140, 90]}, {'style': 'jeans', 'color': [70, 90, 140]}, hat=(200, 60, 50), scale=1.06)
actors['t2'] = npc('Townswoman 1', (120, 80, 56), 'lady', 'r_buns', (40, 28, 22), {'style': 'long', 'color': [230, 120, 160], 'color2': [255, 255, 255], 'pattern': 'polka'},
                   {'style': 'longskirt', 'color': [90, 60, 140]}, scale=1.04, layers=skirt({'color': [90, 60, 140]}, length=1.3, flare=8), spread=0.14)
actors['t3'] = npc('Townsman 2', (236, 204, 176), 'confident', 'r_swept', (140, 100, 60), {'style': 'long', 'color': [200, 200, 210], 'color2': [90, 110, 160], 'pattern': 'plaid', 'color3': [90, 110, 160]},
                   {'style': 'pants', 'color': [90, 70, 50]}, scale=1.08)
actors['t4'] = npc('Townswoman 2', (196, 150, 110), 'mia', 'r_ponytail', (170, 90, 40), {'style': 'tee', 'color': [250, 200, 60]}, {'style': 'jeans', 'color': [60, 80, 130]}, hat=(240, 80, 80), scale=1.02)
actors['t5'] = npc('Grandpa next door', (230, 190, 160), 'elder', 'r_horseshoe', (210, 210, 214), {'style': 'long', 'color': [120, 160, 200]}, {'style': 'pants', 'color': [150, 130, 100]}, scale=1.04)
actors['k1'] = npc('Kid 1', (150, 100, 70), 'sparkle', 'r_messy', (40, 28, 22), {'style': 'tee', 'color': [230, 70, 70]}, {'style': 'shorts', 'color': [50, 60, 110]}, scale=0.9)
actors['k2'] = npc('Kid 2', (240, 206, 176), 'smug', 'r_pigtails', (230, 190, 90), {'style': 'tee', 'color': [120, 90, 220]}, {'style': 'shorts', 'color': [240, 200, 220]}, hat=(255, 90, 160), scale=0.88)
actors['k3'] = npc('Kid 3', (196, 140, 100), 'anime', 'r_spiky', (30, 24, 24), {'style': 'hoodie', 'color': [60, 160, 120]}, {'style': 'jeans', 'color': [60, 70, 100]}, scale=0.92)
actors['k4'] = npc('Kid 4', (110, 72, 50), 'lashes', 'r_curly', (30, 22, 18), {'style': 'tee', 'color': [250, 170, 60]}, {'style': 'shorts', 'color': [40, 120, 200]}, scale=0.9)
for k in actors:
    actors[k]['start'] = [OFF[0], OFF[1], 0]
    actors[k]['face'] = actors[k].get('face', 'smile')
    actors[k]['num'] = None

# ---------------------------------------------------------------- props
UMB = [((226, 52, 62), (250, 250, 250)), ((60, 120, 220), (250, 220, 60)), ((60, 170, 90), (250, 250, 250))]
props = {
    'hook': {'model': 'hook', 'pos': [OFF[0], 0, OFF[1]], 'yaw': 0},
    'roofhole': {'model': 'roof_hole', 'pos': [34.0, 25.2, -38.0], 'yaw': 0, 'pitch': 0, 'visible': False},
    'ceilhole': {'model': 'ceiling_hole', 'pos': [X3 - 2.0, 12.18, -2.0], 'yaw': 0, 'visible': False},
    'view': {'model': 'basement_view', 'pos': [X1 + 4.5, 7.3, -11.8], 'yaw': 0},
    'sale1': {'model': 'for_sale', 'pos': [-62.0, 0.2, -15.5], 'yaw': 0},
    'sale2': {'model': 'for_sale', 'pos': [126.0, 0.2, -15.5], 'yaw': 0},
    'sale3': {'model': 'for_sale', 'pos': [38.0, 0.2, -15.5], 'yaw': 0, 'visible': False},
    'car': {'model': 'car_red', 'pos': [-34.0, 0.2, 4.5], 'yaw': 90},
    'cardent': {'model': 'car_dented', 'pos': [-34.0, 0.2, 4.5], 'yaw': 90, 'visible': False},
    'crates': {'model': 'crates', 'pos': [X1 + 5.7, 0.2, -8.6], 'yaw': 0},
    'bike1': {'model': 'bike_gold', 'pos': [OFF[0], 0, OFF[1]]}, 'bike2': {'model': 'bike_gold', 'pos': [OFF[0], 0, OFF[1]]},
    'umb1': {'model': 'umbrella_up', 'colors': {'main': list(UMB[0][0]), 'accent': list(UMB[0][1])}, 'pos': [OFF[0], 0, OFF[1]]},
    'umb2': {'model': 'umbrella_up', 'colors': {'main': list(UMB[1][0]), 'accent': list(UMB[1][1])}, 'pos': [OFF[0], 0, OFF[1]]},
    'umb3': {'model': 'umbrella_up', 'colors': {'main': list(UMB[2][0]), 'accent': list(UMB[2][1])}, 'pos': [OFF[0], 0, OFF[1]]},
    'bucket1': {'model': 'bucket_gold', 'colors': {'main': [70, 150, 230], 'accent': [210, 236, 255]}, 'pos': [OFF[0], 0, OFF[1]]},
    'beabucket': {'model': 'bucket', 'colors': {'main': [255, 118, 168], 'accent': [255, 210, 226]}, 'pos': [OFF[0], 0, OFF[1]]},
    'net': {'model': 'net', 'pos': [OFF[0], 0, OFF[1]]},
    'tv': {'model': 'tv_70', 'pos': [X2, 0.2, 10.2], 'yaw': 0},
    'curtains': {'model': 'curtains_shut', 'pos': [X2 - 16.6, 2.3, -1.0], 'yaw': -90, 'visible': False},
    'knobp': {'model': 'knob_plastic', 'pos': [INS[0], 0.2, INS[1]], 'yaw': 0},
    'knobg': {'model': 'knob_gold', 'pos': [INS[0] + 20, 0.2, INS[1]], 'yaw': 0},
    'photo': {'model': 'photo_1979', 'pos': [OFF[0], 0, OFF[1]]},
    'photo2': {'model': 'photo_1979', 'pos': [OFF[0], 0, OFF[1]], 'visible': False},
    'coinhand': {'model': 'coin_hand', 'pos': [OFF[0], 0, OFF[1]]},
    'sack_h': {'model': 'coin_sack', 'pos': [OFF[0], 0, OFF[1]], 'scale': 0.62},
    'sack_l': {'model': 'coin_sack', 'pos': [X3 + 11.5, 0.2, 5.0], 'scale': 0.8},
    'leopile': {'model': 'coin_pile', 'pos': [X3 + 5.0, 0.2, 7.6], 'scale': 1.3},
    'deskpile': {'model': 'coin_pile', 'pos': [X3 + 8.0, 3.6, 8.6], 'scale': 0.42},
    'plinth': {'model': 'statue_base', 'pos': [X5, 0.24, 0], 'yaw': 0},
    'pile_st': {'model': 'coin_pile', 'pos': [OFF[0], 0, OFF[1]], 'scale': 1.0},
    'spill1': {'model': 'coin_spill', 'pos': [-6.0, 0.2, 2.0], 'visible': False}, 'spill2': {'model': 'coin_spill', 'pos': [6.0, 0.2, -3.0], 'visible': False},
    'spill3': {'model': 'coin_spill', 'pos': [22.0, 0.2, 3.0], 'visible': False}, 'spill4': {'model': 'coin_spill', 'pos': [-20.0, 0.2, -4.0], 'visible': False},
    'spill5': {'model': 'coin_spill', 'pos': [34.0, 0.2, -16.0], 'visible': False},
}
SACK_ON = (0, -1.55, -1.15)       # a sack hugged against the chest (attach to 'chest')

# ---------------------------------------------------------------- dialogue (lip sync): who says each quoted line, in order
SPEAKERS = ['wx', 'bea', 'grandma', 'wx', 'leo', 'grandma', 'grandma', 'leo', 'ren', 'leo', 'ren']
talk_spans, q_start = [], None
for k, (si, w, tt) in enumerate(word_t):
    if q_start is None and w.startswith('"'):
        q_start = tt
    if q_start is not None and (w.endswith('"') or w.endswith('",')) and (not w.startswith('"') or w.count('"') >= 2):
        nxt = word_t[k + 1][2] if k + 1 < len(word_t) else tt + 0.6
        talk_spans.append((q_start, min(nxt, tt + 0.9)))
        q_start = None
assert len(talk_spans) == len(SPEAKERS), (len(talk_spans), talk_spans)

# ================================================================ THE PLAN (sentence by sentence)
i = {k: find(v) for k, v in {
    'hook': 'In this world', 'real': 'Real gold coins', 'yellow': 'And when the clouds', 'except': 'Everyone except', 'worked': 'You see, nobody',
    'wx': 'The weather lady is', 'umb': 'People hold', 'baker': 'The baker', 'bike': 'Kids get', 'mayor': 'And the mayor built', 'tall': 'Twenty feet tall',
    'weird': 'The only weird', 'sale': 'Every time it rains', 'rich': 'Everyone says', 'me': 'Me?', 'knob': 'I live in', 'locks': 'Every time the clouds',
    'bea': 'Bea always asks', 'free': 'And Grandma always', 'school': 'At school', 'except_leo': 'Except Leo', 'friend': "Leo's my best",
    'stuff': 'He has gold', 'gives': 'After every storm', 'never': 'I never take', 'said': 'Then the weather lady said', 'hundred': '"Tomorrow, one hundred',
    'biggest': 'The biggest storm', 'grin': 'Leo grinned', 'catching': '"I\'m catching', 'most': 'The most in town', 'night': 'That night',
    'stopped': 'Then it stopped.', 'sleep': "And I couldn't", 'looked': 'So I looked', 'saw': "And that's when", 'something': 'Something was coming',
    'ahook': 'A hook.', 'giant': 'A giant golden', 'swung': 'It swung slowly', 'over': 'Then it stopped over Mr', 'through': 'It went straight',
    'cameup': 'And came back up', 'didnt': "He didn't let go", 'kicking': 'He went up into', 'morning': 'The next morning', 'told': 'I told Grandma',
    'surprised': "She didn't look", 'photo': 'She just pulled', 'grandpa': '"That\'s your grandpa', 'y1979': '1979.', 'either': "He didn't move",
    'whisper': 'Then she whispered', 'fishing': "It's fishing", 'bait': 'And the gold is the bait', 'stomach': 'My stomach', 'because': 'Because the hook',
    'pile': 'And the biggest pile', 'leo': 'Leo.', 'ran': 'I ran out', 'counting': 'Leo was in his room', 'jealous': '"You\'re just', 'exploded': 'Then the roof',
    'snag': 'The hook came straight', 'hugged': 'Leo hugged', 'upwent': 'Up he went', 'grabbed': 'I grabbed', 'leoq': '"Leo!', 'letgo': 'Let go of the gold',
    'mine': '"It\'s mine', 'mygpa': '"My grandpa', 'looked_down': 'Leo looked down', 'hele': 'Then he let go', 'pool': 'We fell', 'around': 'The hook swung around',
    'square': 'Then it stopped over the town', 'biggest2': 'Over the biggest', 'statue': "And the mayor's statue", 'pjs': 'The mayor came out',
    'now': 'Now when the clouds', 'even': 'Even Leo', 'lies': 'The gold just lies', 'nobody': 'Nobody touches', 'again': 'Then last night',
    'notgold': 'But not gold', 'candy': 'Candy.', 'watched': 'And from the basement', 'end': 'I guess the sky'}.items()}
i['tall2'] = [k for k, s in enumerate(sentences) if s == 'Twenty feet tall.'][1]

# Leo carries his net during the storm scenes, his sack of a thousand coins sits in his room
light(0, 'goldstorm')

# ---------------------------------------------------------------- 0. HOOK: in this world, when it rains, it rains gold
t = S(i['hook'])
rain(t - 0.5, 26.0, [-2.0, 0.2, 4.0], size=(60, 50), n=700, until=E(i['except']))
place(t, 't1', 12.0, 2.0, 200); attach(t, 'umb1', 't1', 'rhand', (0, 0.1, 0), upright=True); anim(t, 't1', 'hold_side', 9.0); face(t, 't1', 'happy')
place(t, 't2', -8.0, -6.0, 160); attach(t, 'bucket1', 't2', 'rhand', (0, -1.0, -0.4)); anim(t, 't2', 'cheer', 9.0); face(t, 't2', 'laugh')
place(t, 't4', 22.0, -3.0, 220); attach(t, 'umb2', 't4', 'rhand', (0, 0.1, 0), upright=True); anim(t, 't4', 'hold_side', 9.0); face(t, 't4', 'happy')
fx(t, 'rumble'); fx(t + 0.3, 'coins')
shot('S01 in this world (looking straight up into the yellow clouds, coins falling at the lens)', t - 0.5,
     cam([-16.0, 1.6, 6.0], [-15.0, 40.0, -2.0]), cam([-16.0, 2.0, 6.0], [-14.0, 30.0, -8.0]), fov=(70, 66), ease='linear', roll=[-6, -2])
tg = W(i['hook'], 'gold')
shot('S01b ...it rains gold (crane down onto the street: the town catching coins)', tg - 0.35,
     cam([4.0, 18.0, 28.0], [8.0, 4.0, -6.0]), cam([2.0, 10.0, 24.0], [8.0, 4.0, -6.0]), fov=(62, 56), ease='snap')
kick(tg - 0.3, 0.25, 0.3)

# ---------------------------------------------------------------- 1. real gold coins, the size of cookies (macro: coins land and bounce on the sidewalk)
t = S(i['real'])
rain(t - 0.6, 4.0, [-40.0, 0.4, -10.5], size=(8, 4.2), n=40, h=12, stay=4, model='coin_rain_hero')
fx(t, 'clink'); fx(t + 0.35, 'clink'); fx(t + 0.7, 'clink'); fx(t + 1.1, 'clink')
shot('S02 real gold coins, the size of cookies (macro on the sidewalk, coins landing and bouncing)', t,
     cam([-38.6, 1.0, -7.6], [-40.0, 0.3, -10.6]), cam([-39.0, 0.8, -8.4], [-40.0, 0.25, -10.6]), fov=(50, 44), ease='out')

# ---------------------------------------------------------------- 2. when the clouds turn yellow, the whole town runs outside to catch them
t = S(i['yellow'])
place(t, 't1', *OFF, 0); place(t, 't4', *OFF, 0); hide(t, 'umb1'); hide(t, 'umb2')
light(t, 'goldstorm')                       # the same yellow storm sky as the opening (no blue-to-gold change mid-sequence)
place(t, 't3', 30.64, F + 2.5, 0); walk(t + 0.3, 't3', 30.64, -12.0, 7.5); face(t, 't3', 'happy')
place(t, 't5', -58.0 + 3.0, F + 2.5, 0); walk(t + 0.6, 't5', -56.0, -11.0, 6.0); face(t, 't5', 'happy')
place(t, 'k1', 80.0 - 6.0, F + 3.0, 0); walk(t + 0.2, 'k1', 70.0, -11.5, 9.0); face(t, 'k1', 'laugh')
fx(t, 'door'); fx(t + 0.5, 'cheer')
shot('S03 the clouds turn yellow (low on the road, the whole street runs out of its doors)', t,
     cam([20.0, 3.0, 9.0], [28.0, 8.0, -24.0]), cam([24.0, 5.0, 9.0], [28.0, 10.0, -24.0]), fov=(66, 60), ease='inout', orbit=-8)

# ---------------------------------------------------------------- 3. everyone except my family (Ren's plain house, curtains shut)
t = S(i['except'])
place(t, 't3', *OFF, 0); place(t, 'k1', *OFF, 0)
# neighbours run along the sidewalk across the foreground with their buckets; behind them Ren's grey house stays shut
place(t - 0.05, 't2', -21.0, -11.2, 270); walk(t + 0.1, 't2', -1.0, -11.2, 12.0); face(t, 't2', 'laugh')
place(t - 0.05, 't5', -26.0, -10.0, 270); walk(t + 0.35, 't5', -2.0, -10.0, 11.0); face(t, 't5', 'happy')
fx(t + 0.2, 'whoosh')
shot('S04 everyone except my family (push in on the only house nobody runs out of)', t,
     cam([-12.0, 4.0, 7.0], [-12.0, 6.4, -27.0]), cam([-12.0, 5.0, 1.5], [-12.0, 7.0, -27.0]), fov=(62, 54), ease='inout')

# ---------------------------------------------------------------- 4. nobody here has worked a day in years (Mr. Henderson lounging on his porch in the gold)
t = S(i['worked'])
for who in ('t1', 't2', 't4', 't3', 't5', 'k1'):
    place(t, who, *OFF, 0)
hide(t, 'umb1'); hide(t, 'umb2'); hide(t, 'bucket1')
light(t, 'day')
place(t, 'henderson', 27.0, -15.0, 180); anim(t, 'henderson', 'arms_out', 3.0); face(t, 'henderson', 'happy')
pplace(t, 'pile_st', [30.6, 0.2, -15.6], scale=0.7)
fx(t + 0.3, 'snore')
shot('S05 nobody has worked a day in years (Mr. Henderson with his feet up, a heap of gold beside him)', t,
     cam([25.0, 5.4, -5.0], A('henderson', 4.4)), cam([26.0, 5.0, -7.0], A('henderson', 4.4)), fov=(56, 48), ease='inout', orbit=8)

# ---------------------------------------------------------------- 5. the weather lady, the most famous person in town: "Tomorrow, seventy percent chance of gold!"
t = S(i['wx'])
place(t, 'henderson', *OFF, 0); hide(t, 'pile_st')
light(t, 'nightin')
place(t, 'wx', X4 - 4.0, 2.0, 0, h=0.2); face(t, 'wx', 'happy'); anim(t, 'wx', 'wave', 1.2)
shot('S06 the weather lady, the most famous person in town (studio wide, lights up, she waves)', t,
     cam([X4 + 5.0, 6.0, -5.6], A('wx', 4.4)), cam([X4 + 2.0, 5.4, -4.0], A('wx', 4.6)), fov=(62, 54), ease='out')
tq = talk_spans[0][0]
anim(tq, 'wx', 'point', 2.0, arms=True)
shot('S06b "Tomorrow, seventy percent chance of gold!" (her and the forecast behind her)', tq - 0.15,
     cam(front_cam(X4 - 4.0, 2.0, 0, 6.2, 5.2, 2.6), A('wx', 4.9)), cam(front_cam(X4 - 4.0, 2.0, 0, 5.8, 5.2, 1.6), A('wx', 4.9)), fov=(48, 42), ease='snap')
fx(tq, 'ding')

# ---------------------------------------------------------------- 6. people hold their umbrellas upside down
t = S(i['umb'])
place(t, 'wx', *OFF, 0)
light(t, 'goldstorm')
rain(t - 0.3, 5.0, [-34.0, 0.2, 2.0], size=(30, 20), n=260, stay=0.3)
for k, (who, x, z, yw) in enumerate((('t1', -39.0, -9.4, 170), ('t2', -33.5, -10.0, 190), ('t4', -28.0, -9.6, 180))):
    place(t, who, x, z, yw); attach(t, f'umb{k + 1}', who, 'rhand', (0, 0.1, 0), upright=True); anim(t, who, 'hold_side', 5.0); face(t, who, 'happy')
fx(t + 0.2, 'coins')
shot('S07 people hold their umbrellas upside down (low, the bowls filling with coins)', t,
     cam([-27.0, 5.2, 2.4], [-28.6, 2.5, -9.6]), cam([-39.0, 5.2, 2.4], [-37.4, 2.5, -9.6]), fov=(54, 54), ease='linear')

# ---------------------------------------------------------------- 7. the baker paved her whole driveway in coins
t = S(i['baker'])
for who in ('t1', 't2', 't4'):
    place(t, who, *OFF, 0)
hide(t, 'umb1'); hide(t, 'umb2'); hide(t, 'umb3')
light(t, 'day')
place(t, 'baker', 14.0, 18.0, 180); face(t, 'baker', 'happy'); anim(t, 'baker', 'arms_out', 2.4)
shot('S08 the baker paved her whole driveway in coins (crane up over the gold drive)', t,
     cam([12.0, 3.0, 4.0], A('baker', 4.2)), cam([10.0, 14.0, 4.0], [14.0, 0.5, 22.0]), fov=(58, 60), ease='inout')

# ---------------------------------------------------------------- 8. kids get a new bike every week
t = S(i['bike'])
place(t, 'baker', *OFF, 0)
place(t, 'k2', -2.0, -11.0, 270); walk(t + 0.05, 'k2', 8.0, -11.0, 5.0); face(t, 'k2', 'laugh')
pplace(t, 'bike1', [-2.0 - 0.2, 0.2, -13.6], yaw=270); pmove(t + 0.05, 'bike1', [7.8, 0.2, -13.6], 10.0 / 5.0)
place(t, 'k3', 4.0, -7.4, 230); anim(t, 'k3', 'cheer', 2.5); face(t, 'k3', 'happy'); pplace(t, 'bike2', [7.2, 0.2, -6.6], yaw=180)
fx(t + 0.3, 'ding')
shot('S09 kids get a new bike every week (tracking with a kid wheeling a gold bike)', t,
     cam([0.0, 3.6, -1.5], A('k2', 3.2)), cam([6.0, 3.6, -1.0], A('k2', 3.2)), fov=(56, 50), ease='linear')

# ---------------------------------------------------------------- 9-10. the mayor's solid gold statue in the town square, twenty feet tall
t = S(i['mayor'])
place(t, 'k2', *OFF, 0); place(t, 'k3', *OFF, 0); hide(t, 'bike1'); hide(t, 'bike2')
place(t, 'mayor_statue', X5, 0.0, 0, h=3.64); anim(t, 'mayor_statue', 'arms_out', 60.0, arms=True); face(t, 'mayor_statue', 'smug')
fx(t + 0.2, 'chime')
shot('S10 the mayor built a solid gold statue of himself (tilt up from the plaque)', t,
     cam([X5 + 0.6, 3.8, -10.0], [X5, 3.2, -3.9]), cam([X5 + 0.6, 5.2, -25.0], [X5, 12.5, 0.0]), fov=(50, 62), ease='inout')
t = S(i['tall'])
place(t, 'ren', X5 + 4.6, -6.5, 20); face(t, 'ren', 'shock'); anim(t, 'ren', 'lookup', 2.0)
fx(t, 'whoosh')
shot('S11 twenty feet tall (low and wide, Ren tiny at its foot)', t - 0.1,
     cam([X5 + 9.0, 1.2, -20.0], [X5, 12.0, 0.0]), cam([X5 + 7.0, 1.0, -24.0], [X5, 13.0, 0.0]), fov=(64, 66), ease='snap', roll=[4, 2])

# ---------------------------------------------------------------- 11-13. the only weird thing? one more For Sale sign every time it rains
t = S(i['weird'])
place(t, 'ren', *OFF, 0)
light(t, 'day')
fx(t, 'womp')
shot('S12 the only weird thing? (slow push along the quiet sidewalk)', t,
     cam([-48.0, 4.6, -3.0], [-62.0, 4.0, -18.0]), cam([-52.0, 4.4, -6.0], [-62.0, 3.8, -18.0]), fov=(56, 50))
t = S(i['sale'])
tfs = W(i['sale'], 'Sale')
shot('S13 one more For Sale sign (snap onto the sign)', tfs - 0.6,
     cam([-60.0, 4.2, -9.0], [-62.2, 3.8, -15.6]), cam([-60.6, 4.0, -11.0], [-62.2, 3.8, -15.6]), fov=(50, 42), ease='snap')
fx(tfs - 0.6, 'whoosh')
twe = W(i['sale'], 'street')
shot('S13b ...on our street (another one down the road)', twe - 0.4,
     cam([118.0, 5.0, -4.0], [126.0, 4.0, -16.0]), cam([120.0, 5.0, -6.0], [126.0, 4.0, -16.0]), fov=(52, 46), ease='out')
t = S(i['rich'])
place(t, 't3', 120.0, -10.0, 90); place(t, 't4', 117.0, -9.4, 270); face(t, 't3', 'smug'); face(t, 't4', 'happy')
anim(t, 't3', 'shrug', 1.6); anim(t + 0.8, 't4', 'nod', 1.4)
shot('S14 everyone says they got rich and moved to the city (two neighbours by the sign, shrugging)', t,
     cam([118.6, 5.2, -1.0], [118.6, 4.2, -9.7]), cam([118.6, 5.0, -2.0], [118.6, 4.2, -9.7]), fov=(58, 52), orbit=-10)

# ---------------------------------------------------------------- 14-15. Me? The only house in town with a plastic doorknob
t = S(i['me'])
place(t, 't3', *OFF, 0); place(t, 't4', *OFF, 0)
place(t - 0.2, 'ren', REN_DOOR + 2.4, -12.0, 180); face(t, 'ren', 'smile'); anim(t, 'ren', 'wave', 1.0)
fx(t, 'pop')
shot('S15 Me? (Ren on his cracked front path, the plain grey house behind)', t - 0.1,
     cam([REN_DOOR + 2.6, 5.0, -5.2], A('ren', 4.6)), cam([REN_DOOR + 2.6, 4.8, -6.4], A('ren', 4.6)), fov=(50, 44), ease='snap')
t = S(i['knob'])
tgk = W(i['knob'], 'only')
shot('S16 every other door in town: a gold knob', tgk - 0.3,
     cam([INS[0] + 20 + 0.9, 1.75, INS[1] - 3.2], [INS[0] + 20 + 0.85, 1.75, INS[1] - 0.4]), cam([INS[0] + 20 + 0.9, 1.75, INS[1] - 2.6], [INS[0] + 20 + 0.85, 1.75, INS[1] - 0.4]), fov=(44, 38), ease='out')
fx(tgk, 'sparkle')
tpk = W(i['knob'], 'plastic')
shot('S16b ...and Ren\'s: a cheap cream plastic one', tpk - 0.35,
     cam([INS[0] + 0.9, 1.75, INS[1] - 3.0], [INS[0] + 0.85, 1.75, INS[1] - 0.4]), cam([INS[0] + 0.9, 1.75, INS[1] - 2.3], [INS[0] + 0.85, 1.75, INS[1] - 0.4]), fov=(44, 36), ease='snap')
fx(tpk, 'squeak')

# ---------------------------------------------------------------- 16. Grandma locks the doors, shuts the curtains, takes us down to the basement
t = S(i['locks'])
place(t, 'ren', *OFF, 0)
light(t, 'goldstorm')
place(t, 'grandma', X2 - 15.0, -4.2, 90); face(t, 'grandma', 'neutral')
place(t, 'bea', X2 - 4.0, 0.0, 270); place(t, 'ren', X2 - 2.0, -1.6, 270); face(t, 'bea', 'sad'); face(t, 'ren', 'neutral')
tcu = W(i['locks'], 'curtains')
anim(tcu - 0.4, 'grandma', 'yell', 0.8, arms=True)
Pp(tcu, 'show', 'curtains'); fx(tcu, 'rustle')
light(tcu, 'day')
shot('S17 Grandma locks the doors, shuts the curtains (the gold light snaps off)', t,
     cam([X2 - 16.2, 5.6, -10.8], A('grandma', 4.6)), cam([X2 - 16.0, 5.4, -10.2], A('grandma', 4.6)), fov=(60, 54), orbit=-6)
fx(t + 0.1, 'lock')
ttk = W(i['locks'], 'takes')
light(ttk - 0.1, 'nightin')
tb = ttk - 0.2                     # they are already down there on the cut (no empty-room beat)
place(tb, 'grandma', X1 + 7.0, 3.7, 0, h=SIT_B['grandma']); anim(tb, 'grandma', 'sit', 30.0); face(tb, 'grandma', 'neutral')
place(tb, 'bea', X1 - 4.4, 6.3, 0, h=SIT_B['bea']); anim(tb, 'bea', 'sit', 30.0); face(tb, 'bea', 'sad')
place(tb, 'ren', X1 - 0.4, 6.3, 0, h=SIT_B['ren']); anim(tb, 'ren', 'sit', 30.0); face(tb, 'ren', 'neutral')
fx(ttk, 'creak')
# a diagonal from the front-left corner (over the boxes): all three in frame, Bea and Ren on the couch, Grandma in her armchair, the bulb above
shot('S17b ...takes me and Bea down to the basement until it stops (the bare bulb, the three of them)', tb,
     cam([X1 - 9.0, 6.8, -9.0], [X1 - 0.2, 3.4, 4.0]), cam([X1 - 8.2, 6.5, -8.0], [X1 - 0.2, 3.4, 4.0]), fov=(66, 62), ease='out', hand=0.03)

# ---------------------------------------------------------------- 17-18. Bea: "Why can't we catch gold too?"  Grandma: "Nothing falls from the sky for free."
t = S(i['bea'])
shot('S18 Bea always asks (Bea on the old couch)', t,
     cam(front_cam(X1 - 4.4, 6.3, 0, 6.0, 4.0, 0.6), A('bea', 3.4)), cam(front_cam(X1 - 4.4, 6.3, 0, 5.6, 3.9, 0.4), A('bea', 3.4)), fov=(44, 40), ease='inout')
tq = talk_spans[1][0]
face(tq, 'bea', 'sad'); anim(tq, 'bea', 'shrug', 1.4, arms=True)
t = S(i['free'])
tq = talk_spans[2][0]
face(t, 'grandma', 'neutral')
shot('S19 Grandma always says the same thing (in her armchair, the bulb overhead)', t,
     cam(front_cam(X1 + 7.0, 3.7, 0, 6.4, 4.8, -0.8), A('grandma', 4.5)), cam(front_cam(X1 + 7.0, 3.7, 0, 5.8, 4.8, -0.4), A('grandma', 4.5)), fov=(46, 40), ease='inout')
shot('S19b "Nothing falls from the sky for free." (close, she means it)', tq + 0.6,
     cam(front_cam(X1 + 7.0, 3.7, 0, 5.6, 4.9, 0.6), A('grandma', 4.6)), cam(front_cam(X1 + 7.0, 3.7, 0, 5.6, 4.9, 0.2), A('grandma', 4.6)), fov=(42, 36), ease='snap')
fx(W(i['free'], 'free') + 0.2, 'sting')

# ---------------------------------------------------------------- 19. At school, they call me Basement Boy
t = S(i['school'])
for who in ('grandma', 'bea', 'ren'):
    place(t, who, *OFF, 0)
light(t, 'day')
place(t, 'ren', X6, -4.0, 180); face(t, 'ren', 'sad'); anim(t, 'ren', 'sad', 2.6)
for who, x, z, yw in (('k1', X6 - 3.0, 1.0, 160), ('k2', X6 + 3.0, 0.4, 200), ('k3', X6 - 2.2, 3.4, 170), ('k4', X6 + 2.4, 3.2, 190)):
    place(t, who, x, z, yw); face(t, who, 'laugh'); anim(t + 0.2, who, 'pointlaugh', 2.6)
fx(t + 0.3, 'laugh')
shot('S20 they call me Basement Boy (the hallway, kids pointing and laughing at Ren)', t,
     cam([X6 + 3.4, 8.0, 9.0], [X6 - 0.4, 3.6, -2.4]), cam([X6 + 3.2, 7.6, 8.0], [X6 - 0.4, 3.6, -2.4]), fov=(62, 56), orbit=6)
shot('S20b ...Basement Boy (Ren, close, looking down)', W(i['school'], 'Basement') - 0.1,
     cam(front_cam(X6, -4.0, 180, 5.8, 4.8, 0.8), A('ren', 4.5)), cam(front_cam(X6, -4.0, 180, 5.6, 4.6, 0.4), A('ren', 4.5)), fov=(44, 38), ease='snap')

# ---------------------------------------------------------------- 20-21. Except Leo. Leo's my best friend.
t = S(i['except_leo'])
for who in ('k1', 'k2', 'k3', 'k4'):
    place(t, who, *OFF, 0)
place(t, 'leo', X6 + 3.0, 6.0, 210); walk(t + 0.05, 'leo', X6 + 2.8, -4.0, 8.0); face(t, 'leo', 'happy')
turn(t + 1.3, 'leo', 90, d=0.3)
face(t, 'ren', 'smile'); turn(t + 1.0, 'ren', 270, d=0.3)
fx(t + 0.2, 'step'); fx(t + 0.5, 'step')
shot('S21 except Leo (he strides up the hall to Ren)', t,
     cam([X6 - 1.0, 5.4, -12.0], A('leo', 4.4)), cam([X6 - 1.2, 5.2, -11.0], [X6 + 1.4, 4.4, -4.0]), fov=(58, 52))
t = S(i['friend'])
anim(t, 'leo', 'wave', 1.0); face(t, 'ren', 'happy')
shot('S22 Leo\'s my best friend (the two of them, a high five grin)', t,
     cam([X6 + 1.4, 5.0, -11.4], [X6 + 1.4, 4.4, -4.0]), cam([X6 + 1.4, 4.8, -10.6], [X6 + 1.4, 4.4, -4.0]), fov=(52, 46), orbit=-8)

# ---------------------------------------------------------------- 22. gold sneakers, a gold backpack, a net as big as a car
t = S(i['stuff'])
tsn = W(i['stuff'], 'sneakers')
shot('S23 gold sneakers (down at his feet)', tsn - 0.5,
     cam([X6 + 1.4, 0.7, -9.6], [X6 + 2.8, 0.4, -4.0]), cam([X6 + 1.5, 0.7, -9.0], [X6 + 2.8, 0.4, -4.0]), fov=(50, 44), ease='snap')
fx(tsn - 0.4, 'sparkle')
tbp = W(i['stuff'], 'backpack')
turn(tbp - 0.5, 'leo', 0, d=0.3)
shot('S23b a gold backpack (he turns to show it off)', tbp - 0.5,
     cam([X6 + 3.4, 4.8, 3.6], [X6 + 2.8, 4.2, -4.0]), cam([X6 + 3.2, 4.6, 2.8], [X6 + 2.8, 4.2, -4.0]), fov=(48, 42), ease='snap')
tnet = W(i['stuff'], 'net')
light(tnet - 0.4, 'day')
place(tnet - 0.4, 'leo', -29.0, -11.6, 200); place(tnet - 0.4, 'ren', -38.0, -11.6, 160); face(tnet - 0.4, 'leo', 'smug'); face(tnet - 0.4, 'ren', 'shock')
attach(tnet - 0.4, 'net', 'leo', 'rhand', (0, 0.4, -0.2)); anim(tnet - 0.4, 'leo', 'hold_up', 3.0)
shot('S23c ...and a net as big as a car (on the street, next to a car for size)', tnet - 0.4,
     cam([-36.0, 10.0, 19.0], [-31.0, 6.0, -8.0]), cam([-35.0, 10.6, 17.0], [-30.0, 6.4, -8.0]), fov=(64, 60), ease='out')

# ---------------------------------------------------------------- 23-24. he tries to give me a coin; I never take it
t = S(i['gives'])
hide(t, 'net')
light(t, 'day')
place(t, 'leo', -10.0, -11.6, 90); place(t, 'ren', -13.0, -11.6, 270); face(t, 'leo', 'happy'); face(t, 'ren', 'smile')
anim(t + 0.3, 'leo', 'hand_out', 3.6); attach(t + 0.3, 'coinhand', 'leo', 'rhand', (0, -0.15, -0.35))
spill = [Pp(t, 'show', 'spill4')]
shot('S24 after every storm he tries to give me a coin (on the sidewalk, coins all over the road)', t,
     cam([-11.5, 4.6, -4.0], [-11.5, 4.0, -11.6]), cam([-11.5, 4.4, -5.6], [-11.5, 4.0, -11.6]), fov=(54, 48), orbit=8)
t = S(i['never'])
face(t, 'ren', 'smile'); anim(t, 'ren', 'headshake', 1.2)
shot('S25 I never take it (Ren shakes his head, smiling)', t,
     cam([-9.0, 4.8, -9.0], A('ren', 4.6)), cam([-9.4, 4.7, -9.4], A('ren', 4.6)), fov=(46, 40), ease='snap')
fx(t + 0.3, 'womp')

# ---------------------------------------------------------------- 25-27. the weather lady said it: "Tomorrow, one hundred percent chance of gold!" The biggest storm in history.
t = S(i['said'])
place(t, 'leo', *OFF, 0); place(t, 'ren', *OFF, 0); hide(t, 'coinhand'); hide(t, 'spill4')
light(t, 'nightin')
place(t, 'wx', X4 - 4.0, 2.0, 0, h=0.2); face(t, 'wx', 'shock'); anim(t, 'wx', 'shock', 1.6)
model(t, 'studioscreen', 'none') if False else None
shot('S26 then the weather lady said it (slow push, she gasps at her own screen)', t,
     cam([X4 + 2.6, 5.6, -5.6], A('wx', 4.6)), cam([X4 + 0.6, 5.2, -4.0], A('wx', 4.8)), fov=(56, 48), ease='in')
fx(t + 0.2, 'riser')
tq = talk_spans[3][0]
face(tq, 'wx', 'happy'); anim(tq, 'wx', 'cheer', 2.0)
shot('S27 "Tomorrow, one hundred percent chance of gold!" (snap close)', tq - 0.1,
     cam(front_cam(X4 - 4.0, 2.0, 0, 5.8, 5.2, 0.8), A('wx', 4.9)), cam(front_cam(X4 - 4.0, 2.0, 0, 5.6, 5.0, 0.4), A('wx', 4.9)), fov=(44, 36), ease='snap', roll=[-3, 0])
kick(tq + 0.1, 0.25, 0.3)
t = S(i['biggest'])
place(t, 'wx', *OFF, 0)
light(t, 'day')
model(t - 0.02, 'tv', 'tv_100')
place(t, 'grandma', X2 - 2.6, -4.6, 180, h=SIT_L['grandma']); anim(t, 'grandma', 'sit', 3.0); face(t, 'grandma', 'shock')
place(t, 'bea', X2 + 2.6, -4.6, 180, h=SIT_L['bea']); anim(t, 'bea', 'sit', 3.0); face(t, 'bea', 'happy')
fx(t, 'rumble')
shot('S28 the biggest storm in history (push in on the TV: 100%, the family watching)', t,
     cam([X2 + 1.0, 6.4, -10.6], [X2, 4.0, 10.2]), cam([X2 + 0.4, 4.8, 2.0], [X2, 4.0, 10.2]), fov=(60, 50), ease='in')

# ---------------------------------------------------------------- 28-30. Leo grinned: "I'm catching a thousand coins, Ren. The most in town."
t = S(i['grin'])
place(t, 'grandma', *OFF, 0); place(t, 'bea', *OFF, 0)
light(t, 'day')
place(t, 'leo', -10.0, -11.6, 90); place(t, 'ren', -13.0, -11.6, 270); face(t, 'leo', 'smug'); face(t, 'ren', 'neutral')
attach(t, 'net', 'leo', 'rhand', (0, 0.4, -0.2)); anim(t, 'leo', 'hold_up', 0.3)
shot('S29 Leo grinned (close, his big showy grin)', t,
     cam([-14.4, 5.0, -9.0], A('leo', 4.6)), cam([-14.0, 4.9, -9.4], A('leo', 4.6)), fov=(44, 38), ease='snap')
fx(t + 0.1, 'ding')
tq = talk_spans[4][0]
face(tq, 'leo', 'happy'); anim(tq, 'leo', 'point', 1.4, arms=True)
shot('S30 "I\'m catching a thousand coins, Ren. The most in town." (the two of them, Leo with his giant net)', tq - 0.1,
     cam([-11.5, 6.6, -1.0], [-11.5, 5.4, -11.6]), cam([-11.5, 6.0, -2.6], [-11.5, 5.4, -11.6]), fov=(60, 54), orbit=-8)

# ---------------------------------------------------------------- 31-32. that night the gold came down so hard it dented cars. Then it stopped.
t = S(i['night'])
place(t, 'leo', *OFF, 0); place(t, 'ren', *OFF, 0); hide(t, 'net')
light(t, 'goldnight')
rain(t - 0.4, E(i['night']) - t + 0.6, [-34.0, 0.2, 3.0], size=(40, 34), n=1100, h=40, stay=0.0)
for k in range(5):
    fx(t + 0.25 + k * 0.42, 'thunk' if k % 2 else 'clink')
tdn = W(i['night'], 'dented')
Pp(tdn - 0.25, 'hide', 'car'); Pp(tdn - 0.25, 'show', 'cardent'); fx(tdn - 0.25, 'crash'); kick(tdn - 0.25, 0.35, 0.3)
shot('S31 that night the gold came down so hard (the street pounded by gold at night)', t - 0.4,
     cam([-48.0, 10.0, 18.0], [-34.0, 2.0, 3.0]), cam([-45.0, 7.0, 15.0], [-34.0, 2.4, 3.0]), fov=(62, 56), ease='linear', hand=0.04)
shot('S31b ...it dented cars (on the car, the roof caving in)', tdn - 0.45,
     cam([-50.0, 11.0, 10.5], [-34.5, 2.6, 4.5]), cam([-48.0, 10.0, 9.6], [-34.5, 2.6, 4.5]), fov=(44, 40), ease='snap')
t = S(i['stopped'])
scatter(t, 0.9 + E(i['stopped']) - t)                     # coins scattered over the whole street
fx(t, 'silence')
shot('S32 then it stopped (silence: the street buried in gold, high and still)', t,
     cam([20.0, 22.0, 20.0], [6.0, 0.0, -2.0]), cam([18.0, 24.0, 18.0], [6.0, 0.0, -2.0]), fov=(60, 58), ease='linear')

# ---------------------------------------------------------------- 33-35. I couldn't sleep; I looked out the basement window; that's when I saw it
t = S(i['sleep'])
light(t, 'nightin')
place(t, 'grandma', X1 + 7.0, 3.7, 0, h=SIT_B['grandma']); anim(t, 'grandma', 'sit', 30.0); face(t, 'grandma', 'sleep')
place(t, 'bea', X1 - 4.4, 6.3, 0, h=SIT_B['bea']); anim(t, 'bea', 'sit', 30.0); face(t, 'bea', 'sleep')
place(t, 'ren', X1 - 0.4, 6.3, 0, h=SIT_B['ren']); anim(t, 'ren', 'sit', 2.0); face(t, 'ren', 'neutral')
fx(t, 'snore'); fx(t + 0.3, 'tick')
shot('S33 I couldn\'t sleep (Ren wide awake between his sleeping family)', t,
     cam(front_cam(X1 - 0.4, 6.3, 0, 7.4, 4.8, 1.6), A('ren', 3.8)), cam(front_cam(X1 - 0.4, 6.3, 0, 6.6, 4.6, 1.0), A('ren', 3.8)), fov=(56, 48), ease='in')
t = S(i['looked'])
place(t, 'ren', X1 + 5.7, -8.6, 0, h=3.0); face(t, 'ren', 'neutral'); anim(t, 'ren', 'lookup', 3.0)
pplace(t, 'crate', [X1 + 4.5, 0.2, -8.8], yaw=0) if False else None
shot('S34 so I looked out the basement window (Ren on a box, up at the little window)', t,
     cam([X1 - 0.6, 5.6, 0.0], [X1 + 5.7, 6.4, -10.0]), cam([X1 + 1.0, 6.0, -2.0], [X1 + 5.7, 7.2, -10.0]), fov=(60, 52), ease='inout')
t = S(i['saw'])
face(t, 'ren', 'shock'); anim(t, 'ren', 'shock', 1.2, arms=True)
light(t, 'goldnight')
shot('S35 that\'s when I saw it (from outside, his face in the window, snap in)', t,
     cam([X1 + 5.9, 8.6, -16.0], A('ren', 4.7)), cam([X1 + 5.85, 8.6, -14.8], A('ren', 4.7)), fov=(44, 36), ease='snap')
fx(t + 0.05, 'sting'); kick(t + 0.05, 0.3, 0.3)

# ---------------------------------------------------------------- 36-38. something coming down out of the clouds. A hook. A giant golden hook on a line as thick as a tree.
t = S(i['something'])
place(t, 'ren', *OFF, 0); place(t, 'grandma', *OFF, 0); place(t, 'bea', *OFF, 0)
pplace(t, 'hook', [10.0, 90.0, -6.0], yaw=0); pmove(t, 'hook', [10.0, 52.0, -6.0], E(i['giant']) - t + 0.5, ease='out')
fx(t, 'rumble')
shot('S36 something coming down out of the clouds (low on the lawn by the basement window, looking up)', t,
     cam([-24.0, 1.0, -14.0], [6.0, 60.0, -6.0]), cam([-24.0, 1.0, -14.0], [8.0, 56.0, -6.0]), fov=(66, 62), ease='linear', roll=[8, 5])
t = S(i['ahook'])
shot('S37 A hook. (snap zoom onto the gleaming bend)', t - 0.1,
     cam([0.0, 44.0, 14.0], [10.0, 58.0, -6.0]), cam([3.0, 48.0, 8.0], [10.0, 58.0, -6.0]), fov=(48, 34), ease='snap')
fx(t, 'whoosh'); kick(t, 0.25, 0.3)
t = S(i['giant'])
shot('S38 a giant golden hook on a line as thick as a tree (tilt up the line into the clouds)', t,
     cam([-6.0, 50.0, 18.0], [10.0, 56.0, -6.0]), cam([-6.0, 54.0, 18.0], [14.0, 110.0, -6.0]), fov=(56, 62), ease='inout')

# ---------------------------------------------------------------- 39-41. it swung over the street, stopping over every roof, sniffing; stopped over Mr. Henderson's house; straight through his roof
t = S(i['swung'])
d39 = E(i['swung']) - t
pplace(t, 'hook', [-58.0, 34.0, -36.0], yaw=0)
for k, x in enumerate((-58.0, -12.0, 34.0)):
    pmove(t + k * d39 / 3, 'hook', [x, 34.0, -36.0], d39 / 3 * 0.55, ease='inout')
    pmove(t + k * d39 / 3 + d39 / 3 * 0.6, 'hook', [x + 1.0, 33.0, -36.0], d39 / 3 * 0.35, ease='inout')
fx(t + 0.2, 'creak'); fx(t + d39 * 0.4, 'creak')
shot('S39 it swung slowly over the street, stopping over every roof, like it was sniffing (high, tracking along the roofs)', t,
     cam([-60.0, 30.0, 22.0], [-58.0, 28.0, -36.0]), cam([24.0, 30.0, 22.0], [30.0, 28.0, -36.0]), fov=(62, 60), ease='inout')
t = S(i['over'])
pmove(t, 'hook', [40.0, 33.6, -36.0], 0.6, ease='inout')
fx(t + 0.4, 'sting')
shot('S40 then it stopped over Mr. Henderson\'s house (hanging dead still over his roof)', t,
     cam([40.0, 10.0, 8.0], [38.0, 30.0, -36.0]), cam([40.0, 12.0, 4.0], [38.0, 30.0, -36.0]), fov=(60, 54), ease='in')
t = S(i['through'])
Pp(t + 0.3, 'place', 'roofhole', pos=[40.0, 25.4, -36.0], yaw=0, roll=-34.7)
pmove(t + 0.05, 'hook', [40.0, 14.0, -36.0], 0.35, ease='in')
Pp(t + 0.32, 'show', 'roofhole'); fx(t + 0.32, 'wallbreak'); fx(t + 0.4, 'debris'); kick(t + 0.32, 0.7, 0.55)
# the roof bursts: real shingles, snapped battens and rafter ends, plaster chunks fly up, tumble and come down on the roof slope and the
# lawn (they are still lying there the next morning); a thick dust cloud rolls out of the hole
HROOF = {'box': [33.4, 47.6, -45.2, -25.8], 'y': [40.5, 25.215, -0.6925, 0.0, 0.0]}
debris(t + 0.32, [40.0, 25.8, -36.0], E(i['morning']) - t + 0.2, n=90, up=14.0, spread=6.0, push=(1.6, 1.2), land=HROOF, pieces=[
    {'size': [1.0, 0.1, 0.62], 'color': [110, 50, 40], 'share': 5},                # shingles
    {'size': [0.2, 0.16, 1.7], 'color': [156, 116, 72], 'mat': 'Wood', 'share': 2},   # snapped battens
    {'size': [0.34, 0.3, 2.4], 'color': [140, 100, 62], 'mat': 'Wood', 'share': 1},   # rafter ends
    {'size': [0.6, 0.22, 0.5], 'color': [226, 222, 212], 'share': 1}])             # ceiling plaster
DUST = [0.46, 0.38, 0.3]
smoke(t + 0.32, [40.0, 26.5, -36.0], d=2.4, n=46, size=3.0, color=DUST, radius=3.2); smoke(t + 0.5, [41.5, 27.0, -34.0], d=2.0, n=30, size=2.4, color=[0.36, 0.3, 0.25], radius=2.6)
shards(t + 0.32, [40.0, 26.0, -36.0], n=26, color=[90, 60, 50])
shot('S41 it went straight through his roof (wide, the roof bursts)', t,
     cam([46.0, 14.0, 10.0], [40.0, 24.0, -36.0]), cam([47.0, 14.6, 12.0], [40.0, 24.0, -36.0]), fov=(60, 62), ease='out')

# ---------------------------------------------------------------- 42-44. came back up with Mr. Henderson hanging on to his sack; he didn't let go; up into the clouds, kicking
t = S(i['cameup'])
HX, HZ = 40.0, -36.0
place(t, 'henderson', HX, HZ, 180, h=8.0); anim(t, 'henderson', 'hang_sack', 30.0); face(t, 'henderson', 'angry')
# his hands grip the bottom of the sack (the arms angle in to it), the hook's bend runs through the sack's tied neck
attach(t, 'sack_h', 'henderson', 'root', (0, 4.9, -0.42))
attach(t, 'hook', 'henderson', 'root', (0, 5.95, -0.42))
lift(t, 'henderson', HX, HZ, 30.0, E(i['cameup']) - t, yaw=180)
fx(t, 'wallbreak'); fx(t + 0.3, 'scream')
shot('S42 it came back up with Mr. Henderson hanging on to his sack of gold', t,
     cam([46.0, 22.0, -8.0], [HX, 28.0, HZ]), cam([46.0, 30.0, -8.0], [HX, 34.0, HZ]), fov=(58, 54), ease='inout')
t = S(i['didnt'])
shot('S43 he didn\'t let go (close on his face, clinging on)', t,
     cam([HX + 0.4, 34.0, HZ + 6.0], A('henderson', 5.2)), cam([HX + 0.4, 36.0, HZ + 5.6], A('henderson', 5.2)), fov=(46, 40), ease='inout')
lift(t, 'henderson', HX, HZ, 36.0, E(i['didnt']) - t, yaw=180)
t = S(i['kicking'])
lift(t, 'henderson', HX, HZ, 110.0, E(i['kicking']) - t + 0.5, yaw=180)
fx(t + 0.2, 'scream'); fx(t + 0.6, 'whoosh')
shot('S44 he went up into the clouds, kicking (from the street, he shrinks into the yellow clouds)', t,
     cam([30.0, 2.0, 6.0], [HX, 40.0, HZ]), cam([30.0, 2.0, 6.0], [HX, 70.0, HZ]), fov=(60, 56), ease='in')

# ---------------------------------------------------------------- 45. the next morning, a For Sale sign on his lawn
t = S(i['morning'])
place(t, 'henderson', *OFF, 0); hide(t, 'sack_h'); Pp(t, 'detach', 'hook', pos=[OFF[0], 0, OFF[1]]); hide(t, 'hook')
light(t, 'day')
Pp(t, 'show', 'sale3')
fx(t, 'chime')
shot('S45 the next morning, a For Sale sign on his lawn (the sign, the torn roof behind)', t,
     cam([40.0, 3.6, -4.0], [38.0, 6.0, -15.5]), cam([39.0, 3.6, -6.4], [36.0, 9.0, -20.0]), fov=(58, 62), ease='inout')

# ---------------------------------------------------------------- 46-48. I told Grandma everything. She didn't look surprised. She pulled out an old photo.
t = S(i['told'])
light(t, 'day')
model(t - 0.02, 'tv', 'tv_70')
place(t, 'grandma', X2 - 10.5, 0.7, 180, h=ROCK_H); anim(t, 'grandma', 'sit', 40.0); face(t, 'grandma', 'neutral')
Y_RG = yaw_to(*REN_L, X2 - 10.5, 5.0)
place(t, 'ren', *REN_L, Y_RG); face(t, 'ren', 'shock'); anim(t, 'ren', 'yell', 1.4, arms=True)
fx(t + 0.2, 'whoosh')
shot('S46 I told Grandma everything (Ren pouring it all out, Grandma by her rocking chair)', t,
     cam([X2 - 13.0, 5.6, 8.0], [X2 - 8.6, 4.2, 2.0]), cam([X2 - 12.4, 5.4, 7.4], [X2 - 8.6, 4.2, 2.0]), fov=(58, 52), orbit=6)
t = S(i['surprised'])
shot('S47 she didn\'t look surprised (Grandma, calm)', t,
     cam(front_cam(X2 - 10.5, 0.7, 180, 5.8, 5.0, 1.0), A('grandma', 4.7)), cam(front_cam(X2 - 10.5, 0.7, 180, 5.6, 5.0, 0.6), A('grandma', 4.7)), fov=(44, 40), ease='inout')
t = S(i['photo'])
anim(t, 'grandma', 'hold', 6.0, arms=True); attach(t, 'photo', 'grandma', 'rhand', (0, -0.3, -0.6), rot=(10, 180, 0), scale=1.0)
face(t, 'ren', 'neutral')
tph = W(i['photo'], 'man')
fx(t + 0.3, 'rustle')
shot('S48 she pulled out an old photo (she holds it up)', t,
     cam(front_cam(X2 - 10.5, 0.7, 180, 6.2, 4.6, -1.6), A('grandma', 3.8)), cam(front_cam(X2 - 10.5, 0.7, 180, 5.8, 4.4, -1.2), A('grandma', 3.6)), fov=(50, 44))
pplace(tph - 0.3, 'photo2', [INS[0] + 60, 2.0, INS[1]], yaw=0, scale=1.6)
shot('S48b a man standing next to a wheelbarrow full of gold (the old photo, close)', tph - 0.3,
     cam([INS[0] + 60, 2.0, INS[1] - 3.4], [INS[0] + 60, 2.0, INS[1]]), cam([INS[0] + 60, 2.0, INS[1] - 2.9], [INS[0] + 60, 2.0, INS[1]]), fov=(48, 44), ease='out')

# ---------------------------------------------------------------- 49-51. "That's your grandpa. 1979. He didn't move to the city either."
tq = talk_spans[5][0]
face(tq, 'grandma', 'sad')
shot('S49 "That\'s your grandpa." (Grandma, quiet)', tq - 0.15,
     cam(front_cam(X2 - 10.5, 0.7, 180, 5.6, 5.0, 0.8), A('grandma', 4.7)), cam(front_cam(X2 - 10.5, 0.7, 180, 5.6, 5.0, 0.4), A('grandma', 4.7)), fov=(42, 38), ease='snap')
t79 = S(i['y1979'])
shot('S50 1979. (the photo again: the date on it)', t79 - 0.1,
     cam([INS[0] + 60, 1.4, INS[1] - 2.6], [INS[0] + 60, 1.2, INS[1]]), cam([INS[0] + 60, 1.2, INS[1] - 2.2], [INS[0] + 60, 1.0, INS[1]]), fov=(40, 34), ease='snap')
t = S(i['either'])
face(t, 'ren', 'shock')
shot('S51 he didn\'t move to the city either (Ren, it sinks in)', t,
     cam([X2 - 9.4, 4.8, 6.2], A('ren', 4.6)), cam([X2 - 9.2, 4.7, 5.6], A('ren', 4.6)), fov=(44, 38), ease='in')
fx(t + 0.3, 'heartbeat')

# ---------------------------------------------------------------- 52-54. she whispered: "The sky isn't giving us gold, Ren. It's fishing. And the gold is the bait."
t = S(i['whisper'])
light(t, 'nightin', d=0.8)
hide(t, 'photo')
face(t, 'grandma', 'neutral')
shot('S52 then she whispered (lights dim, slow push to her face)', t,
     cam(front_cam(X2 - 10.5, 0.7, 200, 6.6, 5.0, 1.0), A('grandma', 4.7)), cam(front_cam(X2 - 10.5, 0.7, 200, 5.6, 4.9, 0.4), A('grandma', 4.7)), fov=(46, 36), ease='in')
t = S(i['fishing'])
shot('S53 "It\'s fishing." (the hook, the line going up into the clouds - memory)', t - 0.1,
     cam([-2.0, 50.0, 18.0], [14.0, 60.0, -4.0]), cam([-2.0, 50.0, 16.0], [14.0, 62.0, -4.0]), fov=(52, 46), ease='snap')
pplace(t - 0.12, 'hook', [14.0, 52.0, -4.0], yaw=0); light(t - 0.12, 'goldnight')
fx(t, 'sting')
t = S(i['bait'])
pplace(t - 0.1, 'pile_st', [14.0, 0.2, -4.0], scale=1.4)
pmove(t, 'hook', [14.0, 6.0, -4.0], E(i['bait']) - t, ease='in')
shot('S54 and the gold is the bait (a heap of gold on the street, the hook dropping toward it)', t - 0.1,
     cam([8.0, 3.0, 10.0], [14.0, 8.0, -4.0]), cam([9.0, 2.6, 8.0], [14.0, 10.0, -4.0]), fov=(60, 56), ease='inout')

# ---------------------------------------------------------------- 55-58. My stomach dropped. The hook goes for the biggest pile. The biggest pile in town: a thousand coins. Leo.
t = S(i['stomach'])
hide(t, 'hook'); hide(t, 'pile_st')
light(t, 'nightin')
place(t, 'ren', *REN_L, Y_RG); face(t, 'ren', 'scared'); anim(t, 'ren', 'scared', 1.6)
shot('S55 my stomach dropped (the camera drops with it)', t,
     cam([X2 - 9.4, 6.4, 6.2], A('ren', 4.6)), cam([X2 - 9.4, 3.6, 6.2], A('ren', 4.4)), fov=(46, 42), ease='whip', roll=[0, 6])
fx(t, 'womp')
t = S(i['because'])
light(t, 'goldnight')
pplace(t, 'hook', [-12.0, 40.0, 0.0], yaw=0); pmove(t, 'hook', [8.0, 30.0, 0.0], E(i['because']) - t, ease='inout')
pplace(t, 'pile_st', [8.0, 0.2, 0.0], scale=1.6); Pp(t, 'show', 'spill1')
shot('S56 the hook always goes for the biggest pile (it swings past the small heaps to the big one)', t,
     cam([-10.0, 16.0, 26.0], [2.0, 14.0, 0.0]), cam([-4.0, 13.0, 24.0], [8.0, 12.0, 0.0]), fov=(62, 58))
t = S(i['pile'])
hide(t, 'hook'); hide(t, 'pile_st'); hide(t, 'spill1')
light(t, 'nightin')
fx(t + 0.3, 'coins')
shot('S57 the biggest pile in town was a thousand coins (Leo\'s room: the heap glittering)', t,
     cam([X3 - 1.0, 6.0, -5.0], [X3 + 5.0, 1.6, 7.6]), cam([X3 + 0.6, 5.0, -1.0], [X3 + 5.0, 1.6, 7.6]), fov=(58, 50), ease='in')
t = S(i['leo'])
light(t, 'nightin')
face(t, 'ren', 'shock')
shot('S58 Leo. (snap zoom on Ren)', t - 0.1,
     cam([X2 - 10.4, 4.8, 7.6], A('ren', 4.7)), cam([X2 - 9.2, 4.7, 5.6], A('ren', 4.7)), fov=(46, 32), ease='snap')
fx(t, 'sting'); kick(t, 0.35, 0.35)

# ---------------------------------------------------------------- 59. I ran out into the rain for the first time in my life
t = S(i['ran'])
light(t, 'goldnight')
rain(t - 0.3, E(i['ran']) - t + 0.6, [30.0, 0.2, 0.0], size=(60, 30), n=500, h=36, stay=0.0)
place(t, 'ren', -15.36, -19.0, 0); walk(t + 0.05, 'ren', -15.36, -9.0, 12.0); walk(t + 0.9, 'ren', 30.0, -3.0, 13.0)
face(t, 'ren', 'scared')
fx(t, 'door'); fx(t + 0.4, 'coins'); fx(t + 0.5, 'step'); fx(t + 0.8, 'step'); fx(t + 1.1, 'step')
shot('S59 I ran out into the rain for the first time in my life (tracking with Ren down the gold-paved street)', t,
     cam({'actor': 'ren', 'off': [5.0, 3.8, 6.0]}, A('ren', 3.8)), cam({'actor': 'ren', 'off': [7.0, 3.6, 2.4]}, A('ren', 3.8)), fov=(60, 56), ease='linear', hand=0.05)

# ---------------------------------------------------------------- 60-61. Leo was in his room, counting. "You're just jealous, Basement Boy."
t = S(i['counting'])
light(t, 'nightin')
place(t, 'leo', X3 + 8.0, 5.0, 180, h=-0.25); anim(t, 'leo', 'sit', 30.0); anim(t, 'leo', 'count', 3.0, arms=True); face(t, 'leo', 'happy')
place(t, 'ren', X3 - 3.0, -7.0, 330); face(t, 'ren', 'scared')
fx(t + 0.2, 'clink'); fx(t + 0.6, 'clink'); fx(t + 1.0, 'clink')
shot('S60 Leo was in his room, counting (over the desk: coins stacked high)', t,
     cam([X3 + 9.4, 7.2, 8.6], A('leo', 3.9)), cam([X3 + 9.0, 6.8, 8.2], A('leo', 3.9)), fov=(58, 52), ease='in')
tq = talk_spans[7][0]
Y_LR = yaw_to(X3 + 6.0, 2.6, X3 - 3.0, -7.0)
place(tq - 0.12, 'leo', X3 + 6.0, 2.6, Y_LR); anim(tq - 0.2, 'leo', 'shrug', 1.2, arms=True); face(tq, 'leo', 'smug')
shot('S61 "You\'re just jealous, Basement Boy." (he turns in his gold chair)', tq - 0.15,
     cam(front_cam(X3 + 6.0, 2.6, Y_LR, 6.0, 5.0, 0.6), A('leo', 4.5)), cam(front_cam(X3 + 6.0, 2.6, Y_LR, 5.7, 4.9, 0.3), A('leo', 4.5)), fov=(46, 40), ease='snap')

# ---------------------------------------------------------------- 62-64. the roof exploded; the hook came through the ceiling and snagged Leo's sack; Leo hugged it
t = S(i['exploded'])
place(t, 'ren', X3 - 4.0, -6.6, 20); face(t, 'ren', 'shock')
place(t, 'leo', X3 - 2.0, 1.4, 200); face(t, 'leo', 'shock'); anim(t, 'leo', 'shock', 1.0)
Pp(t + 0.1, 'show', 'ceilhole'); fx(t + 0.1, 'wallbreak'); fx(t + 0.2, 'debris'); kick(t + 0.1, 0.7, 0.6)
smoke(t + 0.1, [X3 - 2.0, 11.0, -2.0], d=1.8, n=26, size=3.0); shards(t + 0.12, [X3 - 2.0, 11.6, -2.0], n=45, color=[230, 226, 214])
shot('S62 then the roof exploded (wide: the ceiling bursts open over them)', t,
     cam([X3 + 6.0, 6.6, -10.0], [X3 - 2.0, 8.0, -2.0]), cam([X3 + 6.6, 6.0, -10.6], [X3 - 2.0, 7.0, -2.0]), fov=(66, 62), ease='out', roll=[0, -5])
t = S(i['snag'])
place(t, 'leo', X3 - 2.0, 1.4, 200); anim(t, 'leo', 'hug', 30.0); face(t, 'leo', 'angry')
attach(t, 'sack_h', 'leo', 'chest', SACK_ON)
pplace(t, 'hook', [X3 - 2.0, 30.0, 1.4 + 1.6], yaw=200)
pmove(t, 'hook', [X3 - 2.0, 4.4, 1.4 - 1.0], E(i['snag']) - t - 0.2, ease='in')
fx(t, 'whoosh'); fx(E(i['snag']) - 0.25, 'thunk')
shot('S63 the hook came straight through the ceiling and snagged Leo\'s sack', t,
     cam([X3 + 5.0, 3.6, -7.0], [X3 - 2.0, 6.0, 0.6]), cam([X3 + 4.6, 3.4, -6.0], [X3 - 2.0, 4.4, 0.6]), fov=(60, 54), ease='in')
t = S(i['hugged'])
attach(t - 0.05, 'hook', 'leo', 'chest', (0, -1.55 + 1.75, -1.15))
shot('S64 Leo hugged it (close, clutching the sack, the hook through its neck)', t,
     cam([X3 - 6.6, 5.2, 5.3], A('leo', 4.6)), cam([X3 - 6.2, 5.0, 5.0], A('leo', 4.6)), fov=(48, 42), ease='snap')

# ---------------------------------------------------------------- 65-66. Up he went. I grabbed his legs, and up I went too.
t = S(i['upwent'])
lift(t, 'leo', X3 - 2.0, 1.4, 6.0, E(i['upwent']) - t + 0.2, yaw=200)
fx(t, 'whoosh'); face(t, 'leo', 'scared')
shot('S65 up he went (low, he rises off the floor)', t,
     cam([X3 + 3.0, 1.6, -6.0], A('leo', 3.0)), cam([X3 + 3.0, 2.0, -6.0], A('leo', 5.0)), fov=(58, 58), ease='in')
t = S(i['grabbed'])
walk(t, 'ren', X3 - 2.0, 1.4, 14.0, yaw=200)
tup = W(i['grabbed'], 'up')
anim(t + 0.4, 'ren', 'reach_up', 30.0); face(t, 'ren', 'brace')
lift(tup - 0.1, 'leo', X3 - 2.0, 1.4, 13.5, E(i['grabbed']) - tup + 0.4, yaw=200)
lift(tup - 0.1, 'ren', X3 - 2.0, 1.4, 7.6, E(i['grabbed']) - tup + 0.4, yaw=200)
place(t + 0.45, 'ren', X3 - 2.0, 1.4, 200, h=1.2)
fx(t + 0.4, 'thud'); fx(tup, 'whoosh')
shot('S66 I grabbed his legs, and up I went too (both rise through the hole)', t,
     cam([X3 + 6.0, 3.0, -8.0], A('leo', 5.0)), cam([X3 + 6.0, 6.0, -8.0], [X3 - 2.0, 11.0, 1.4]), fov=(62, 64), ease='inout')

# ---------------------------------------------------------------- 67-70. high over the roofs: "Leo! Let go of the gold!" "It's mine!" "My grandpa didn't let go either!"
LX, LZ, LH = POOL[0] - 1.0, POOL[1], 30.0
t = S(i['leoq'])
light(t - 0.2, 'goldnight')
place(t - 0.25, 'leo', LX, LZ, 180, h=LH); anim(t, 'leo', 'hug', 30.0); face(t, 'leo', 'angry')
place(t - 0.25, 'ren', LX, LZ, 180, h=LH - 5.2); anim(t, 'ren', 'reach_up', 30.0); face(t, 'ren', 'scared')
lift(t, 'leo', LX, LZ, LH + 1.0, E(i['mygpa']) - t, yaw=180); lift(t, 'ren', LX, LZ, LH - 4.2, E(i['mygpa']) - t, yaw=180)
fx(t, 'wind')
shot('S67 "Leo! Let go of the gold!" (dangling high over the town, the pool far below)', t - 0.1,
     cam([LX + 9.0, LH - 4.0, LZ + 14.0], [LX, LH - 1.0, LZ]), cam([LX + 7.0, LH - 3.0, LZ + 11.0], [LX, LH, LZ]), fov=(58, 52), ease='inout', hand=0.05)
tq = talk_spans[8][0]
face(tq, 'ren', 'brace')
shot('S67b "Let go of the gold!" (Ren yelling up)', W(i['letgo'], 'Let') - 0.1,
     cam([LX + 1.6, LH + 0.6, LZ + 6.0], A('ren', 4.6)), cam([LX + 1.4, LH + 0.8, LZ + 5.6], A('ren', 4.6)), fov=(46, 40), ease='snap')
tq = talk_spans[9][0]
face(tq, 'leo', 'angry'); anim(tq, 'leo', 'headshake', 0.9, arms=False)
shot('S68 "It\'s mine!" (Leo, hugging his gold)', tq - 0.1,
     cam([LX - 6.4, LH + 5.4, LZ + 1.6], A('leo', 4.7)), cam([LX - 6.0, LH + 5.4, LZ + 1.4], A('leo', 4.7)), fov=(48, 42), ease='snap')
tq = talk_spans[10][0]
face(tq, 'ren', 'sad')
shot('S69 "My grandpa didn\'t let go either!" (Ren, close, pleading)', tq - 0.1,
     cam([LX + 2.0, LH + 1.0, LZ + 6.4], A('ren', 4.6)), cam([LX + 1.6, LH + 1.0, LZ + 5.8], A('ren', 4.6)), fov=(44, 36), ease='in')
fx(tq, 'heartbeat')

# ---------------------------------------------------------------- 71-73. Leo looked down at me. Then he let go. We fell straight into his pool.
t = S(i['looked_down'])
anim(t, 'leo', 'lookdown', 30.0, arms=False); face(t, 'leo', 'sad')
shot('S70 Leo looked down at me (over Ren\'s shoulder, up at Leo)', t,
     cam([LX - 6.2, LH + 2.6, LZ + 2.4], A('leo', 4.8)), cam([LX - 5.8, LH + 2.8, LZ + 2.2], A('leo', 4.8)), fov=(50, 44), ease='inout')
t = S(i['hele'])
tlet = t + 0.25
Pp(tlet, 'detach', 'sack_h', pos=[OFF[0], 0, OFF[1]]); hide(tlet, 'sack_h'); Pp(tlet, 'detach', 'hook', pos=[OFF[0], 0, OFF[1]]); hide(tlet, 'hook')
anim(tlet, 'leo', 'flail', 30.0); anim(tlet, 'ren', 'flail', 30.0); face(tlet, 'leo', 'scared'); face(tlet, 'ren', 'scared')
tpool = S(i['pool']) + 0.45
walk(tlet, 'leo', POOL[0] - 2.0, POOL[1] + 1.4, round(0.8 / max(tpool - tlet, 0.2), 3), h=0.3, arc=0.001, yaw=180)
walk(tlet, 'ren', POOL[0] + 2.2, POOL[1] - 1.4, round(1.0 / max(tpool - tlet, 0.2), 3), h=0.3, arc=0.001, yaw=180)
fx(tlet, 'whoosh'); fx(tlet + 0.1, 'scream')
shot('S71 then he let go (they drop out of frame)', t,
     cam([LX + 6.0, LH - 1.0, LZ + 10.0], [LX, LH - 2.0, LZ]), cam([LX + 6.0, LH - 6.0, LZ + 10.0], [LX, LH - 10.0, LZ]), fov=(56, 60), ease='in')
t = S(i['pool'])
splash(tpool, [POOL[0], 1.25, POOL[1]], size=2.2, n=200, height=8); fx(tpool, 'splash'); kick(tpool, 0.7, 0.6)
place(tpool + 0.05, 'leo', POOL[0] - 2.0, POOL[1] + 1.4, 180, h=-3.6); place(tpool + 0.05, 'ren', POOL[0] + 2.2, POOL[1] - 1.4, 180, h=-3.6)
lift(tpool + 0.35, 'leo', POOL[0] - 2.0, POOL[1] + 1.4, -2.6, 0.8, yaw=180); lift(tpool + 0.35, 'ren', POOL[0] + 2.2, POOL[1] - 1.4, -2.6, 0.8, yaw=180)
face(tpool + 0.6, 'leo', 'shock'); face(tpool + 0.6, 'ren', 'shock')
shot('S72 we fell straight into his pool (high above the pool, SPLASH)', t - 0.2,
     cam([POOL[0] + 10.0, 22.0, POOL[1] + 12.0], [POOL[0], 6.0, POOL[1]]), cam([POOL[0] + 8.0, 14.0, POOL[1] + 10.0], [POOL[0], 2.0, POOL[1]]), fov=(60, 56), ease='in')

# ---------------------------------------------------------------- 74-78. the hook swung around, sniffing; the town square; the biggest pile of gold; twenty feet tall; the statue goes up head first
t = S(i['around'])
place(t, 'leo', *OFF, 0); place(t, 'ren', *OFF, 0)
light(t, 'goldnight')
pplace(t, 'hook', [60.0, 40.0, -20.0], yaw=0); pmove(t, 'hook', [-20.0, 42.0, -8.0], E(i['around']) - t, ease='inout')
fx(t, 'creak')
shot('S73 the hook swung around, sniffing (it sweeps back over the rooftops)', t,
     cam([30.0, 26.0, 26.0], [40.0, 36.0, -16.0]), cam([10.0, 26.0, 26.0], [-10.0, 36.0, -10.0]), fov=(62, 60), ease='inout')
t = S(i['square'])
pplace(t, 'hook', [X5 - 30.0, 44.0, 0.0], yaw=0); pmove(t, 'hook', [X5, 34.0, -2.2], E(i['square']) - t, ease='out')
fx(t + 0.4, 'sting')
shot('S74 then it stopped over the town square (wide over the plaza at night)', t,
     cam([X5 + 10.0, 20.0, -42.0], [X5, 22.0, 0.0]), cam([X5 + 6.0, 16.0, -36.0], [X5, 24.0, 0.0]), fov=(62, 58), ease='inout')
t = S(i['biggest2'])
shot('S75 over the biggest pile of gold in town (the gold mayor gleaming)', t,
     cam([X5 - 6.0, 10.0, -16.0], [X5, 13.0, 0.0]), cam([X5 - 4.0, 12.0, -14.0], [X5, 15.0, 0.0]), fov=(56, 50), orbit=10)
t = S(i['tall2'])
pmove(t, 'hook', [X5, 17.0, -2.2], E(i['tall2']) - t + 0.1, ease='in')
shot('S76 twenty feet tall (low, the hook lowering to his head)', t,
     cam([X5 + 7.0, 1.4, -18.0], [X5, 14.0, 0.0]), cam([X5 + 6.0, 1.2, -20.0], [X5, 16.0, 0.0]), fov=(62, 60), ease='snap')
t = S(i['statue'])
attach(t, 'hook', 'mayor_statue', 'root', (0, 13.4, -2.2))
lift(t + 0.15, 'mayor_statue', X5, 0.0, 120.0, E(i['statue']) - t + 0.5, yaw=0)
fx(t, 'stone'); fx(t + 0.2, 'rumble'); kick(t, 0.5, 0.5); smoke(t + 0.1, [X5, 4.0, 0.0], d=1.6, n=20, size=3.0)
shot('S77 and the mayor\'s statue went up into the clouds, head first', t,
     cam([X5 + 14.0, 4.0, -26.0], [X5, 18.0, 0.0]), cam([X5 + 14.0, 4.0, -26.0], [X5, 46.0, 0.0]), fov=(64, 62), ease='in')

# ---------------------------------------------------------------- 79. the mayor came out in his pajamas, screaming
t = S(i['pjs'])
place(t, 'mayor_statue', *OFF, 0); Pp(t, 'detach', 'hook', pos=[OFF[0], 0, OFF[1]]); hide(t, 'hook')
place(t, 'mayor_pj', X5 + 2.0, 26.0, 180); walk(t + 0.05, 'mayor_pj', X5 + 1.0, 10.0, 7.0); face(t, 'mayor_pj', 'scared')
anim(t + 0.05, 'mayor_pj', 'yell', 2.6, arms=True)
fx(t + 0.1, 'scream'); fx(t + 0.1, 'door')
shot('S78 the mayor came out in his pajamas, screaming (down the town hall steps)', t,
     cam([X5 + 1.0, 4.6, 2.0], A('mayor_pj', 5.4)), cam([X5 + 1.0, 4.8, 0.0], A('mayor_pj', 5.4)), fov=(52, 46), ease='out', hand=0.05)

# ---------------------------------------------------------------- 80-83. now the whole town goes down to the basement. Even Leo. The gold just lies in the street. Nobody touches it.
t = S(i['now'])
place(t, 'mayor_pj', *OFF, 0)
light(t, 'nightin')
for who, x, z in (('grandma', X1 + 7.0, 3.7), ('bea', X1 - 4.4, 6.3), ('ren', X1 - 0.4, 6.3)):
    place(t, who, x, z, 0, h=SIT_B[who]); anim(t, who, 'sit', 30.0); face(t, who, 'neutral')
place(t, 'leo', X1 + 3.4, -0.7, 340); face(t, 'leo', 'neutral')                 # standing by the couch, dripping
place(t, 't1', X1 - 9.0, 2.0, 150); place(t, 't2', X1 + 11.0, 0.0, 210); place(t, 't5', X1 + 10.0, -3.0, 200); place(t, 'k1', X1 - 4.6, -1.4, 170)
for who in ('t1', 't2', 't5', 'k1'):
    face(t, who, 'neutral')
fx(t, 'rumble')
shot('S79 now the whole town goes down to the basement (Ren\'s basement, packed)', t,
     cam([X1 + 3.0, 7.0, -9.0], [X1, 3.0, 4.0]), cam([X1 + 1.0, 6.4, -8.0], [X1, 3.0, 4.0]), fov=(66, 60), orbit=-6)
t = S(i['even'])
face(t, 'leo', 'smile'); anim(t, 'leo', 'shrug', 1.2, arms=True)
shot('S80 even Leo (soaked and sheepish, next to Ren)', t,
     cam(front_cam(X1 + 3.4, -0.7, 340, 6.4, 5.0, 0.0), A('leo', 4.6)), cam(front_cam(X1 + 3.4, -0.7, 340, 5.8, 4.9, 0.0), A('leo', 4.6)), fov=(50, 42), ease='snap')
t = S(i['lies'])
light(t, 'goldstorm')
scatter(t, E(i['lies']) - t + 0.3)                        # the street covered, coins scattered
rain(t, E(i['nobody']) - t + 0.4, [4.0, 0.2, 0.0], size=(50, 40), n=300, stay=0)
shot('S81 the gold just lies in the street (the empty street, gold everywhere)', t,
     cam([-24.0, 3.0, 6.0], [10.0, 1.0, -2.0]), cam([-14.0, 3.0, 5.0], [16.0, 1.0, -2.0]), fov=(62, 58), ease='linear')
t = S(i['nobody'])
pplace(t, 'pile_st', [6.0, 0.2, -11.6], scale=0.8)
shot('S82 nobody touches it (a heap of gold on the sidewalk, not a soul around)', t,
     cam([2.0, 2.4, -4.0], [6.0, 0.8, -11.6]), cam([3.0, 2.0, -5.4], [6.0, 0.8, -11.6]), fov=(54, 48), ease='inout')
fx(t + 0.4, 'wind')

# ---------------------------------------------------------------- 84-86. then last night it rained again. But not gold. Candy.
t = S(i['again'])
for who in ('grandma', 'bea', 'ren', 'leo', 't1', 't2', 't5', 'k1'):
    place(t, who, *OFF, 0)
hide(t, 'pile_st')
light(t, 'goldnight')
fx(t, 'rumble')
shot('S83 then last night, it rained again (the yellow clouds roll in over the night street)', t,
     cam([-10.0, 6.0, 14.0], [0.0, 40.0, -30.0]), cam([-10.0, 6.0, 12.0], [0.0, 44.0, -30.0]), fov=(62, 60), ease='linear')
t = S(i['notgold'])
rain(t, END - t, [-8.0, 0.2, -6.0], size=(46, 34), n=700, kind='candyrain', h=34)
shot('S84 but not gold (looking up into the falling colours)', t,
     cam([-8.0, 1.6, 4.0], [-8.0, 40.0, -8.0]), cam([-8.0, 1.8, 4.0], [-6.0, 32.0, -12.0]), fov=(68, 64), ease='linear', roll=[-4, -2])
t = S(i['candy'])
fx(t, 'pop'); fx(t + 0.2, 'pop')
rain(t - 0.9, 1.4, [-8.0, 0.2, -10.6], size=(5, 3), n=70, kind='candyrain', h=12)
shot('S85 Candy. (macro: candy landing on the sidewalk)', t - 0.1,
     cam([-6.8, 1.0, -7.8], [-8.0, 0.3, -10.6]), cam([-7.0, 0.8, -8.4], [-8.0, 0.3, -10.6]), fov=(48, 40), ease='snap')

# ---------------------------------------------------------------- 87. from the basement window I watched Bea run outside with her bucket
t = S(i['watched'])
light(t, 'nightin')
place(t, 'ren', X1 + 5.7, -8.6, 0, h=3.0); face(t, 'ren', 'shock'); anim(t, 'ren', 'lookup', 2.0)
shot('S86 from the basement window (Ren at the glass, candy falling outside)', t,
     cam([X1 + 5.9, 8.6, -16.0], A('ren', 4.7)), cam([X1 + 5.85, 8.6, -15.0], A('ren', 4.7)), fov=(46, 40), ease='in')
rain(t, END - t, [X1 + 4.5, 7.3, -18.0], size=(16, 10), n=160, kind='candyrain', h=20)
tbea = W(i['watched'], 'Bea')
light(tbea - 0.2, 'goldnight')
place(tbea - 0.2, 'bea', -15.36, -18.0, 0); walk(tbea - 0.1, 'bea', -10.0, -4.0, 8.0); face(tbea - 0.2, 'bea', 'laugh')
attach(tbea - 0.2, 'beabucket', 'bea', 'rhand', (0, -0.9, -0.3), scale=0.7); anim(tbea - 0.1, 'bea', 'hold_up', 30.0, arms=True)
fx(tbea, 'door'); fx(tbea + 0.3, 'laugh')
shot('S86b ...Bea run outside with her bucket (low from the lawn, she runs into the candy rain)', tbea - 0.2,
     cam([-22.0, 1.2, -10.0], A('bea', 2.6)), cam([-20.0, 1.2, -8.0], A('bea', 2.8)), fov=(60, 54), ease='linear')

# ---------------------------------------------------------------- 88. I guess the sky changed its bait. (the hook lowering behind her)
t = S(i['end'])
place(t, 'bea', -10.0, -4.0, 180); anim(t, 'bea', 'hold_up', 30.0, arms=True); face(t, 'bea', 'laugh')
pplace(t, 'hook', [-10.0, 70.0, -14.0], yaw=0); pmove(t, 'hook', [-10.0, 20.0, -14.0], END - t + 0.5, ease='out')
fx(t + 0.3, 'creak'); fx(END - 1.4, 'sting')
shot('S87 I guess the sky changed its bait (Bea laughing in the candy rain, the hook sliding down behind her)', t,
     cam([-10.0, 3.0, 8.0], [-10.0, 12.0, -14.0]), cam([-10.0, 2.4, 4.0], [-10.0, 16.0, -14.0]), fov=(62, 56), ease='inout')

# ---------------------------------------------------------------- lip sync spans
for who, (a, b) in zip(SPEAKERS, talk_spans):
    act(a - 0.25, 'talk', actor=who, d=round(b - a + 0.25, 3))

# ---------------------------------------------------------------- camera polish: nothing sits still
for s_ in shots:
    if isinstance(s_['to']['look'], dict) and 'actor' in s_['to']['look']:
        s_['fov'] = [max(s_['fov'][0], 40), max(s_['fov'][1], 30)]
for k, s_ in enumerate(sorted(shots, key=lambda q: q['t'])):
    if not any(x in s_ for x in ('orbit', 'hand', 'roll')):
        if isinstance(s_['to']['look'], dict):
            s_['orbit'] = 7 if k % 2 else -7
        else:
            s_['hand'] = 0.025

# ---------------------------------------------------------------- impact kicks on every hit the sound makes
KICK = {'sting': (0.1, 0.35), 'stone': (0.1, 0.3), 'heartbeat': (0.04, 0.25), 'thunk': (0.08, 0.2), 'thud': (0.1, 0.25)}
for e in sfx:
    if e['name'] in KICK:
        amp, d = KICK[e['name']]
        actions.append({'t': e['t'], 'a': 'camkick', 'amp': amp, 'd': d})

# ---------------------------------------------------------------- poses end when the actor moves to a new place
places_t = {}
for a_ in actions:
    if a_['a'] == 'place' and 'actor' in a_:
        places_t.setdefault(a_['actor'], []).append(a_['t'])
for a_ in actions:
    if a_['a'] == 'anim':
        for pt in places_t.get(a_['actor'], []):
            if a_['t'] + 0.05 < pt < a_['t'] + a_['d'] + 0.2:
                a_['d'] = round(max(0.1, pt - a_['t'] - 0.22), 3)

# ---------------------------------------------------------------- assemble
shots.sort(key=lambda s: s['t'])
for k, s in enumerate(shots):
    nxt = shots[k + 1]['t'] if k + 1 < len(shots) else END
    s['d'] = round(max(0.3, nxt - s['t']), 3)

base = json.load(open(os.path.join(ROOT, 'stories', '03_last_words', 'story.json')))
look = dict(base['look'])
look.update(sunDir=[-0.35, 0.85, 0.3], grade='saturate(1.1) contrast(1.1)')
story = {
    'id': '09_gold_rain',
    'title': 'In This World, Rain Is Gold 🌧️',
    'duration': round(END, 2),
    'fps': 30,
    'map': 'gold_town',
    'bgm': 'file',
    'lighting': {'clockTime': 14.5},
    'look': look,
    'actors': actors,
    'props': props,
    'shots': shots,
    'actions': sorted(actions, key=lambda a: a['t']),
    'sfx': sorted(sfx, key=lambda e: e['t']),
    'captionChunks': chunks,
    'captions': [],
}
json.dump(story, open(os.path.join(HERE, 'story.json'), 'w'), indent=1, ensure_ascii=False)
print(f"{len(sentences)} sentences, {len(word_t)} words, {END:.1f}s, {len(shots)} shots, {len(actions)} actions, {len(sfx)} sfx")
lens = [s['d'] for s in shots]
print(f"shot length avg {sum(lens) / len(lens):.2f}s  min {min(lens):.2f}  max {max(lens):.2f}")
