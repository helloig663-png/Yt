"""Build stories/10_snowmen/story.json ("In This World, Snowmen Come Alive on the First Night of Winter").

Timing comes straight from the real voice (vo_adam_1.3x_words.json, Adam at 1.3x); make.sh re-times it anyway (captions, lip-sync envelope).
Map: shared/maps/snow_town.json (tools/gen_map_snow.py: its docstring lists the key spots). Props: snow_models.py.
usage: python3 stories/10_snowmen/build_story.py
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
from layers import coat, sleeves, ring   # noqa: E402

cast = json.load(open(os.path.join(HERE, 'cast_actors.json')))
NARR = open(os.path.join(HERE, 'narration.txt')).read().strip()
WORDS = json.load(open(os.path.join(HERE, 'vo_adam_1.3x_words.json')))

# ---------------------------------------------------------------- timing: the real voice
sentences = [s.strip() for s in re.findall(r'(?:\.\.\.|Mrs?\.|[^.?!])+[.?!]+"?\s*', NARR + ' ') if s.strip()]
word_t, sent_t = [], []
k = 0
for si, sen in enumerate(sentences):
    ws = sen.split()
    st = WORDS[k]['start']
    for w in ws:
        word_t.append((si, w, WORDS[k]['start']))
        k += 1
    sent_t.append((st, WORDS[k - 1]['end']))
assert k == len(WORDS), (k, len(WORDS))
END = WORDS[-1]['end'] + 1.4


def S(i, frac=0.0):
    a, b = sent_t[i]
    return round(a + (b - a) * frac, 3)


def E(i):
    return round(sent_t[i][1], 3)


def W(si, word, nth=0):
    n = 0
    for (s_, w, tt) in word_t:
        if s_ == si and re.sub(r"[^\w']", '', w).lower() == word.lower():
            if n == nth:
                return tt
            n += 1
    raise KeyError((si, word))


# ---------------------------------------------------------------- captions (chunks <= 3 words; key words yellow, danger red, cold cyan)
KEY = {'world', 'first', 'night', 'winter', 'snowman', 'alive', 'midnight', 'wake', 'melts', 'dress', 'chef', 'hat', 'bakes', 'cakes', 'police', 'cap',
       'tickets', 'sleds', "Patel's", 'bathrobe', 'sleeps', 'last', 'day', 'cries', 'sun', 'Melting', 'Day', 'mom', 'attached', 'goodbye', 'Me',
       'worst', 'year', 'falls', 'bucket', 'socks', 'Lumpy', "Lumpy's", 'Tess', 'giant', 'laughed', 'sick', 'street', 'dancing', 'sledding', 'snowballs',
       'ticket', 'sleeping', 'woke', 'head', 'pointed', 'Straight', 'across', "Holloway's", 'Holloway', 'outside', 'curtains', 'chimney', 'smokes',
       'witch', 'morning', 'pointing', 'around', 'back', 'second', 'third', 'every', 'weatherman', 'warm', 'front', 'tomorrow', 'Two', 'months',
       'early', 'crying', 'dripping', 'arm', 'walking', 'water', 'stop', 'door', 'knocked', 'open', 'four', 'sweaters', 'scarf', 'carpet', 'freezing',
       'Ice', 'basement', 'Snowmen', 'Hundreds', 'Skating', 'cards', 'fifty', 'cold', 'waved', 'tiny', 'red', 'Bartholomew', 'seven', 'sixty-three',
       'shrugged', 'Nobody', 'asked', 'afternoon', 'wagon', 'asleep', 'new', 'wrong', 'Not', 'everything', 'three', 'freezers'}
RED = {'melts', 'cries', 'melting', 'witch', 'dripping', 'fell', 'stop', 'early', 'goodbye', 'sick'}
CYAN = {'winter', 'cold', 'freezing', 'Ice', 'freezers', 'snow'}
chunks, cur = [], []
for (si, w, tt) in word_t:
    clean = re.sub(r"[^\w'!-]", '', w).rstrip('!')
    cur.append(('{r}' if clean in RED else '{g}' if clean in CYAN else '{y}' if clean in KEY else '') + w)
    if len(cur) == 1:
        c_t = tt
    if len(cur) >= 3 or (re.search(r'[.?!,":]$', w) and w not in ('Mr.', 'Mrs.')):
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
    return round(math.degrees(math.atan2(-(x1 - x0), -(z1 - z0))), 1)


def yaw_side(x0, z0, x1, z1):
    """yaw that puts an actor's / snowman's RIGHT side toward (x1, z1) (a snowman points with its right arm out to the side)"""
    return round(math.degrees(math.atan2(-(z1 - z0), x1 - x0)), 1)


def front_cam(x, z, yaw, dist, ch, side=0.0):
    f, r = fwd(yaw), rgt(yaw)
    return [round(x + f[0] * dist + r[0] * side, 3), ch, round(z + f[1] * dist + r[1] * side, 3)]


shots = []


def shot(name, t0, frm, to, fov=(48, 44), ease='inout', **fx_):
    s = {'id': name, 't': round(t0, 3), 'ease': ease, 'fov': list(fov), 'from': frm, 'to': to}
    s.update({k_: v for k_, v in fx_.items() if v is not None})
    shots.append(s)


def cam(pos, look):
    return {'pos': pos if isinstance(pos, dict) else [round(v, 3) for v in pos], 'look': look if isinstance(look, dict) else [round(v, 3) for v in look]}


def A(actor, y=4.5):
    return {'actor': actor, 'y': y}


actions, sfx = [], []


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


def walk(t, who, x, z, speed, h=None, yaw=None):
    kw = {'to': [round(x, 3), round(z, 3)], 'speed': speed}
    if h is not None:
        kw['h'] = h
    if yaw is not None:
        kw['yaw'] = yaw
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


def hide(t, prop):
    Pp(t, 'hide', prop)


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


def snow(t, d, at, size=(40, 40), n=260, h=18, speed=2.2):
    act(t, 'fx', kind='snowfall', at=[round(v, 3) for v in at], d=round(d, 3), size=list(size), n=n, h=h, speed=speed)


def drips(t, d, prop, points, n=24):
    act(t, 'fx', kind='drips', at={'prop': prop}, points=points, d=round(d, 3), n=n)


def tears(t, who, d):
    act(t, 'fx', kind='tears', at={'actor': who}, d=round(d, 3))


def attach(t, prop, who, bone='rhand', offset=(0, 0, 0), rot=(0, 0, 0), scale=None):
    kw = {'actor': who, 'bone': bone, 'offset': [round(v, 3) for v in offset], 'rot': list(rot)}
    if scale is not None:
        kw['scale'] = scale
    Pp(t, 'attach', prop, **kw)
    Pp(t, 'show', prop)


def kick(t, amp=0.3, d=0.35):
    act(t, 'camkick', amp=amp, d=d)


def wake_point(t, prop, kind_from, kind_to, head=-90, d_head=1.0, d_arm=0.6):
    """a snowman wakes (face), turns its head to its right side and points its right arm straight out at what is there"""
    model(t, prop, kind_to)
    limb(t + 0.1, prop, 'head', [0, head, 0], d=d_head, ease='inout')
    limb(t + 0.1 + d_head * 0.6, prop, 'armR', [0, 0, -22], d=d_arm, ease='out')


OFF = [3000, 3000]


def pworld(pos, yaw, local):
    """a point in a prop's local space -> world (props turn by yaw about Y)"""
    a = math.radians(yaw)
    return [round(pos[0] + local[0] * math.cos(a) + local[2] * math.sin(a), 3), round(pos[1] + local[1], 3),
            round(pos[2] - local[0] * math.sin(a) + local[2] * math.cos(a), 3)]


_zn = [0]


def zzz(t0, t1, mouth, k=1.0):
    """cartoon Zzz: little Zs drift up out of a sleeping snowman's mouth, small - bigger - biggest, again and again"""
    t = t0
    while t < t1 - 0.3:
        for j in range(3):
            pid = f'z{_zn[0] % 9}'
            _zn[0] += 1
            tj = t + j * 0.45
            if tj > t1:
                break
            p0 = [mouth[0] + 0.5 * k, mouth[1] + 0.4 * k, mouth[2]]
            pplace(tj, pid, p0, yaw=0, scale=(0.4 + 0.25 * j) * k)
            pmove(tj, pid, [p0[0] + (0.5 + 0.3 * j) * k, p0[1] + (1.5 + 0.4 * j) * k, p0[2]], 1.2, ease='out')
            hide(tj + 1.2, pid)
        t += 1.6

# ---------------------------------------------------------------- places (see tools/gen_map_snow.py)
X1, X2, X3, X4 = 800.0, 960.0, 1120.0, 1280.0
F = -27.0
REN_DOOR, HOLL_DOOR = -15.36, -15.36
HOUSE_H = (-12.0, 31.0)               # Mrs. Holloway's house (what every snowman points at)
LUMPY = (-9.6, -16.8)                 # Lumpy's spot on Ren's lawn
LY = 0.05                             # snowmen stand on the snow (lawn top 0)
LAWN = -0.15                          # actors on the snow lawn sink in a little
POLICE = (-62.0, -17.0)
CHEF = (-45.0, 18.0)
ROBE = (22.0, -17.5)
SIT = 0.1                             # living-room couch (seat top 2.3): Ren
SIT_MOM = 0.06
STAIRS_FOOT = (X3 + 31.0, 2.0)

# ---------------------------------------------------------------- actors
actors = {k_: copy.deepcopy(v) for k_, v in cast.items()}
T_ = 0.08


def npc(name, skin, fstyle, hair, hc, shirt, pants, shoes=(40, 36, 34), hat=None, scale=1.0, layers=None, spread=0.08):
    d = {'name': name, 'skin': list(skin), 'faceStyle': fstyle, 'face': 'smile', 'hair': hair, 'hairColor': list(hc),
         'shirt': shirt, 'pants': pants, 'shoes': list(shoes), 'num': None, 'scale': scale, 'armSpread': spread}
    if hat:
        d['hatColor'] = list(hat)
    if layers:
        d['layers'] = layers
    return d


def parka(c, trim):
    return coat({'color': list(c)}, length=2.1, open_w=0.0) + sleeves({'color': list(c)}, 1.7, cuff=list(trim), cuff_h=0.22) + [ring('torso', list(trim), 1.08, h=0.24, grow=0.04, w=1.6, d=0.9)]


actors['kid1'] = npc('Kid (red parka)', (222, 176, 136), 'sparkle', 'r_beanie', (90, 60, 40), {'style': 'long', 'color': [200, 40, 40]}, {'style': 'pants', 'color': [40, 50, 90]},
                     hat=(40, 120, 200), scale=0.8, layers=parka((200, 40, 40), (240, 240, 240)))
actors['kid2'] = npc('Kid (green coat)', (244, 214, 190), 'mia', 'r_pigtails', (200, 150, 70), {'style': 'long', 'color': [60, 150, 90]}, {'style': 'pants', 'color': [60, 40, 90]},
                     scale=0.78, layers=parka((60, 150, 90), (250, 220, 80)), spread=0.1)
actors['kid3'] = npc('Kid (orange jacket)', (110, 72, 50), 'smug', 'r_cap', (30, 22, 18), {'style': 'long', 'color': [240, 130, 40]}, {'style': 'jeans', 'color': [60, 80, 130]},
                     hat=(30, 30, 34), scale=0.82, layers=parka((240, 130, 40), (40, 40, 44)))
actors['n1'] = npc('Neighbour (parka)', (200, 150, 110), 'mustache', 'r_short', (60, 44, 34), {'style': 'long', 'color': [40, 80, 60]}, {'style': 'jeans', 'color': [50, 60, 90]},
                   scale=1.04, layers=parka((40, 80, 60), (200, 180, 140)))
actors['n2'] = npc('Neighbour (scarf)', (150, 100, 76), 'lady', 'r_ponytail', (40, 28, 22), {'style': 'long', 'color': [150, 60, 140]}, {'style': 'pants', 'color': [40, 40, 50]},
                   scale=1.0, layers=parka((150, 60, 140), (250, 250, 250)), spread=0.1)
for k_, a in actors.items():
    a['start'] = OFF + [0]

# ---------------------------------------------------------------- props
props = {}


def prop(pid, m, scale=1.0):
    props[pid] = {'model': m, 'pos': [3000, -50, 3000], 'yaw': 0, 'scale': scale, 'visible': False}


for pid, m in (('lumpy', 'lumpy_sleep'), ('police', 'police_sleep'), ('chef', 'chef_sleep'), ('robe', 'robe_sleep'), ('barth', 'barth_smile'),
               ('flop', 'lumpy_sad'), ('hdoor', 'holloway_door'), ('cdoor', 'cellar_door'), ('tv', 'tv_melt'), ('cal', 'calendar'),
               ('cakes', 'snow_cakes'), ('spoon', 'spoon'), ('pad', 'ticket_pad'), ('ticket', 'ticket'), ('ticket2', 'ticket'), ('sled', 'sled'), ('sled2', 'saucer'),
               ('ball1', 'snowball'), ('ball2', 'snowball'), ('balls', 'snowball_pile'), ('arm', 'stick_arm'), ('newarm', 'stick_arm'), ('mug', 'mug'),
               ('wagon', 'wagon'), ('boxes', 'freezer_boxes'), ('cards', 'cards_hand'), ('cards2', 'cards_table'), ('shovel', 'shovel'),
               ('puddle0', 'puddle'), ('carrot_puddle', 'puddle'), ('chefhat', 'hat_chef'), ('sun', 'sun')):
    prop(pid, m)
for j in range(9):
    prop(f'z{j}', 'letter_z')
for j in range(8):
    prop(f'trail{j}', 'puddle', 0.45)
    prop(f'wet{j}', 'wet_streak')
STREET_SM = [((-104.0, -17.0), 'plain_top_happy'), ((80.0, -17.0), 'plain_bobble_happy'), ((-81.0, 17.0), 'plain_fedora_happy'),
             ((15.0, 17.5), 'plain_none_happy'), ((57.0, 17.0), 'plain_derby_happy'), ((126.0, -17.0), 'plain_cloche_happy'), ((-127.0, 17.0), 'plain_bowler_happy')]
for j, (_, m) in enumerate(STREET_SM):
    prop(f'st{j}', m)
CELLAR_SM = []
import random
_R = random.Random(10)
_kinds = ['plain_top_happy', 'plain_bowler_laugh', 'plain_cloche_happy', 'plain_fedora_laugh', 'plain_bobble_happy', 'plain_derby_happy', 'plain_none_laugh',
          'chef_happy', 'police_happy', 'plain_top_laugh', 'plain_bobble_laugh', 'plain_cloche_laugh']
for j in range(34):
    on_rink = j < 22
    if on_rink:
        x, z = _R.uniform(X3 - 23, X3 + 5), _R.uniform(-17, 17)
    else:
        x, z = _R.choice([(_R.uniform(X3 + 10, X3 + 30), _R.uniform(10, 24)), (_R.uniform(X3 - 30, X3 + 6), _R.uniform(21.5, 25)),
                          (_R.uniform(X3 - 30, X3 + 6), _R.uniform(-25, -21.5))])
    sc = _R.uniform(0.5, 0.75)
    CELLAR_SM.append((x, z, sc, _kinds[j % len(_kinds)], on_rink, _R.uniform(0, 360)))
    prop(f'c{j}', _kinds[j % len(_kinds)], sc)
for j, (x_, z_) in enumerate(((X3 + 20 + 3.6 * math.cos(math.radians(a)), -6 + 3.6 * math.sin(math.radians(a))) for a in (45, 135, 225))):
    prop(f'card{j}', ['plain_fedora_happy', 'plain_bowler_laugh', 'plain_top_happy'][j], 0.5)

# ---------------------------------------------------------------- dialogue (lip sync): who says each quoted line, in order
SPEAKERS = ['mom', 'tess', 'wx', 'ren', 'holloway', 'holloway', 'holloway', 'holloway']
talk_spans, q_start = [], None
for k_, (si, w, tt) in enumerate(word_t):
    if q_start is None and w.startswith('"'):
        q_start = tt
    if q_start is not None and (w.endswith('"') or w.endswith('",') or w.endswith('!"') or w.endswith('."')) and (not w.startswith('"') or w.count('"') >= 2):
        end_w = WORDS[k_]['end']
        talk_spans.append((q_start, end_w + 0.1))
        q_start = None
assert len(talk_spans) == len(SPEAKERS), (len(talk_spans), talk_spans)

# ================================================================ THE PLAN
light(0, 'snownight')
smoke_on = []


def chimneys(t, d):
    """smoke from every chimney on the street except Mrs. Holloway's"""
    for c in json.load(open(os.path.join(ROOT, 'shared', 'maps', 'snow_town.json')))['chimneys']:
        if abs(c[0]) < 90:
            act(t, 'fx', kind='chimney', at=c, d=round(d, 3), n=46, size=0.9, life=4.5)


# ---------------------------------------------------------------- 0. HOOK: every snowman comes alive (a police snowman's eyes snap open in the falling snow)
t = S(0)
snow(0, E(1) + 0.3, [-30.0, 0.0, -5.0], size=(80, 50), n=420)
pplace(t, 'police', [POLICE[0], LY, POLICE[1]], yaw=180)
pplace(t, 'chef', [CHEF[0], LY, CHEF[1]], yaw=0)
pplace(t, 'lumpy', [LUMPY[0], LY, LUMPY[1]], yaw=270)
pplace(t, 'robe', [ROBE[0], LY, ROBE[1]], yaw=180)
pplace(t, 'hdoor', [-17.26, 0.8, 26.85], yaw=0)
for j, ((x, z), m) in enumerate(STREET_SM):
    pplace(t, f'st{j}', [x, LY, z], yaw=180 if z < 0 else 0)
tw = W(0, 'alive')
zzz(t + 0.2, tw - 0.2, pworld([POLICE[0], LY, POLICE[1]], 180, [1.4, 8.4, -0.9]), k=0.7)
shot('S01 in this world, on the first night of winter (snow falling past a sleeping giant snowman, push in on its face)', t,
     cam([POLICE[0] + 1.0, 7.4, POLICE[1] + 7.0], [POLICE[0], 7.4, POLICE[1]]), cam([POLICE[0] + 0.6, 7.5, POLICE[1] + 3.6], [POLICE[0], 7.5, POLICE[1]]), fov=(52, 44), ease='in')
model(tw - 0.1, 'police', 'police_happy'); fx(tw - 0.1, 'magic'); kick(tw - 0.05, 0.2, 0.3)
limb(tw, 'police', 'armL', [0, 0, 30], d=0.4); limb(tw, 'police', 'armR', [0, 0, -30], d=0.4)
shot('S01b ...every snowman comes alive (its eyes open, arms fly up: snap back)', tw - 0.08,
     cam([POLICE[0] + 0.5, 7.4, POLICE[1] + 4.0], [POLICE[0], 7.0, POLICE[1]]), cam([POLICE[0] + 3.0, 6.0, POLICE[1] + 11.0], [POLICE[0], 6.0, POLICE[1]]), fov=(48, 54), ease='snap')

# ---------------------------------------------------------------- 1. at midnight they wake up... until the snow melts (the street, heads turning, arms waving)
t = S(1)
for j in range(len(STREET_SM)):
    limb(t + 0.2 + j * 0.15, f'st{j}', 'armL', [0, 0, 40], d=0.5); limb(t + 0.8 + j * 0.15, f'st{j}', 'armL', [0, 0, -10], d=0.5)
model(t + 0.3, 'chef', 'chef_happy'); limb(t + 0.4, 'chef', 'head', [0, 30, 0], d=0.8)
fx(t, 'chime'); fx(t + 0.6, 'chime')
shot('S02 at midnight they wake up (high over the snowy street, snowmen waving on every lawn)', t,
     cam([-30.0, 6.0, -7.0], [-64.0, 5.0, -17.0]), cam([-33.0, 5.4, -7.6], [-64.0, 5.0, -17.0]), fov=(56, 52), ease='inout')
tm = W(1, 'melts')
shot('S02b ...until the snow melts (low: the chef snowman waking up, snow falling)', tm - 0.9,
     cam([CHEF[0] - 3.0, 3.0, CHEF[1] - 7.0], [CHEF[0], 4.6, CHEF[1]]), cam([CHEF[0] - 2.0, 3.6, CHEF[1] - 5.6], [CHEF[0], 4.8, CHEF[1]]), fov=(54, 48), ease='inout')

# ---------------------------------------------------------------- 2. a snowman becomes whatever you dress it as (daytime: a row of dressed snowmen)
t = S(2)
light(t, 'winter')
chimneys(t, E(7) - t)
model(t, 'police', 'police_sleep'); model(t, 'chef', 'chefbare_sleep'); limb(t, 'chef', 'head', [0, 0, 0], d=0.01)
limb(t, 'police', 'armL', [0, 0, 0], d=0.01); limb(t, 'police', 'armR', [0, 0, 0], d=0.01)
KX, KZ = CHEF[0] + 2.4, CHEF[1] - 2.6
ky = yaw_to(KX, KZ, *CHEF)
place(t, 'kid1', KX, KZ, ky, h=LAWN); anim(t, 'kid1', 'hold_up', E(2) - t, arms=True); face(t, 'kid1', 'happy')
th = S(2, 0.62)
HAND = [KX + fwd(ky)[0] * 1.3, 4.3, KZ + fwd(ky)[1] * 1.3]                # the hat held up in both hands, over the kid's head
pplace(t, 'chefhat', HAND, yaw=0, scale=0.8)
pmove(th - 0.6, 'chefhat', [CHEF[0] + 0.9, 6.0, CHEF[1] - 1.0], 0.3, ease='out')     # lifted up and over...
pmove(th - 0.3, 'chefhat', [CHEF[0], LY + 5.3, CHEF[1]], 0.3, ease='in')             # ...and down onto the head
hide(th, 'chefhat'); model(th, 'chef', 'chef_happy'); fx(th, 'pop'); sparkle(th, [CHEF[0], 6.0, CHEF[1]], n=18, color=[1, 1, 1])
shot('S03 here a snowman becomes whatever you dress it as (a kid puts the chef hat on: tilt from the hat up)', t,
     cam([CHEF[0] + 2.2, 5.0, CHEF[1] - 13.4], [CHEF[0] + 1.2, 4.2, CHEF[1] - 1.0]), cam([CHEF[0] + 1.8, 5.4, CHEF[1] - 11.8], [CHEF[0] + 0.8, 4.8, CHEF[1] - 0.8]), fov=(54, 50), ease='inout', orbit=-6)

# ---------------------------------------------------------------- 3. chef hat -> bakes snow cakes all night (night, stirring over a tray)
t = S(3)
light(t, 'snownight')
place(t, 'kid1', *OFF, 0)
model(t, 'chef', 'chef_happy')
pplace(t, 'cakes', [CHEF[0] + 1.2, 0.05, CHEF[1] - 2.2], yaw=0)
for j in range(4):
    limb(t + j * 0.5, 'chef', 'armR', [-30, 0, -40], d=0.25); limb(t + j * 0.5 + 0.25, 'chef', 'armR', [-30, 30, -40], d=0.25)
snow(t, E(5) - t + 0.3, [CHEF[0], 0.0, CHEF[1] - 4.0], size=(24, 20), n=200, h=14)
sparkle(W(3, 'cakes'), [CHEF[0] + 1.2, 0.9, CHEF[1] - 2.2], n=14, color=[1, 1, 1])
fx(t + 0.2, 'magic'); fx(W(3, 'cakes'), 'sparkle')
shot('S04 give it a chef hat and it bakes snow cakes all night (the chef stirring, the tray of cakes)', t,
     cam([CHEF[0] + 3.6, 4.2, CHEF[1] - 8.0], [CHEF[0] + 0.8, 3.2, CHEF[1]]), cam([CHEF[0] + 2.6, 3.0, CHEF[1] - 6.4], [CHEF[0] + 1.0, 1.4, CHEF[1] - 1.6]), fov=(56, 50), ease='inout')
props['cakes']['_note'] = 'the tray stands on a snow table at the chef'

# ---------------------------------------------------------------- 4. police cap -> writes tickets to sleds (a ticket slapped on a sled)
t = S(4)
model(t, 'police', 'police_happy')
SLED = (POLICE[0] - 5.8, POLICE[1] + 2.8)
pplace(t, 'sled', [SLED[0], 0.0, SLED[1]], yaw=100)
HAND_P = pworld([POLICE[0], LY, POLICE[1]], 180, [4.1, 6.6, -0.28])
pplace(t, 'pad', [HAND_P[0], HAND_P[1] - 0.5, HAND_P[2]], yaw=180)
tt_ = W(4, 'tickets')
pplace(tt_ - 0.5, 'ticket', [HAND_P[0], HAND_P[1] - 0.3, HAND_P[2] + 0.2], yaw=180)
pmove(tt_ - 0.5, 'ticket', [SLED[0], 0.92, SLED[1]], 0.6, ease='in', pitch=-90)
fx(tt_, 'stuck'); fx(t + 0.2, 'scratch')
shot('S05 give it a police cap and it writes tickets to sleds (low: the giant snowman over the sled, the ticket lands)', t,
     cam([POLICE[0] - 2.0, 4.0, POLICE[1] + 13.0], [POLICE[0] - 2.4, 4.4, POLICE[1] + 1.0]), cam([POLICE[0] - 3.6, 3.0, POLICE[1] + 10.0], [SLED[0], 1.2, SLED[1]]), fov=(60, 54), ease='inout')

# ---------------------------------------------------------------- 5. Mr. Patel's snowman wears a bathrobe, just sleeps on his lawn
t = S(5)
model(t, 'robe', 'robe_sleep')
limb(t, 'robe', 'head', [18, 0, 12], d=1.2)
fx(t + 0.3, 'snore'); fx(t + 1.6, 'snore')
zzz(t + 0.1, E(5), pworld([ROBE[0], LY, ROBE[1]], 180, [0.3, 4.2, -0.8]))
shot('S06 Mr. Patel\'s snowman wears a bathrobe and just sleeps (push in, its head lolling, snoring)', t,
     cam([ROBE[0] - 3.0, 4.4, ROBE[1] + 8.4], [ROBE[0], 3.6, ROBE[1]]), cam([ROBE[0] - 2.0, 4.6, ROBE[1] + 5.6], [ROBE[0], 4.2, ROBE[1]]), fov=(54, 46), ease='in')

# ---------------------------------------------------------------- 6. on the last day of winter, the whole town cries (kids crying at a puddle with a carrot and a hat in it)
t = S(6)
light(t, 'thaw')
pplace(t, 'puddle0', [40.0, 0.02, -18.0], scale=1.2)
pplace(t, 'arm', [40.6, 0.06, -17.6], yaw=40)
place(t, 'kid2', 38.2, -20.4, 190, h=LAWN); face(t, 'kid2', 'sad'); anim(t, 'kid2', 'sob', 3.0); tears(t, 'kid2', 3.0)
place(t, 'kid3', 41.8, -20.2, 170, h=LAWN); face(t, 'kid3', 'sad'); anim(t, 'kid3', 'sob', 3.0)
fx(t + 0.4, 'sob') if False else fx(t + 0.4, 'womp')
shot('S07 the last day of winter, the whole town cries (kids sobbing over a puddle with a stick arm in it)', t,
     cam([40.0, 3.8, -10.6], [40.0, 2.4, -19.4]), cam([40.0, 3.4, -11.8], [40.0, 2.6, -19.6]), fov=(58, 52), ease='inout')

# ---------------------------------------------------------------- 7. when the sun comes out, every snowman melts (the chef slumping in hot sun)
t = S(7)
for who in ('kid2', 'kid3'):
    place(t, who, *OFF, 0)
hide(t, 'cakes'); model(t, 'chef', 'chef_melt1_sad'); limb(t, 'chef', 'head', [0, 0, 0], d=0.01)
pplace(t, 'sun', [CHEF[0] + 6.0, 34.0, CHEF[1] + 44.0], scale=7); pmove(t, 'sun', [CHEF[0] + 6.0, 62.0, CHEF[1] + 44.0], E(7) - t, ease='out')
light(t, 'dusk'); light(t + 0.1, 'thaw', d=1.6)
tm = W(7, 'melts')
model(tm, 'chef', 'chef_melt2_sad'); fx(tm, 'drip'); fx(tm + 0.3, 'drip')
drips(t, E(7) - t + 0.4, 'chef', [[0.9, 2.6, -0.5], [-0.8, 3.0, -0.4], [0.4, 4.4, -0.6], [-0.3, 1.3, -1.2]], n=30)
shot('S08 when the sun comes out (looking up past the chef at the blazing sun)', t,
     cam([CHEF[0] + 1.0, 1.2, CHEF[1] - 7.0], [CHEF[0] + 5.0, 38.0, CHEF[1] + 44.0]), cam([CHEF[0] + 1.0, 1.4, CHEF[1] - 7.0], [CHEF[0] + 5.0, 58.0, CHEF[1] + 44.0]), fov=(72, 68), ease='inout')
shot('S08b ...every snowman melts (the chef slumping into a puddle)', tm - 0.35,
     cam([CHEF[0] - 2.4, 4.2, CHEF[1] - 9.4], [CHEF[0], 2.6, CHEF[1]]), cam([CHEF[0] - 2.0, 3.6, CHEF[1] - 8.0], [CHEF[0], 2.2, CHEF[1]]), fov=(58, 52), ease='out')

# ---------------------------------------------------------------- 8. we call it Melting Day (the calendar in the kitchen: MELTING DAY, MARCH 20)
t = S(8)
light(t, 'nightin')
pplace(t, 'cal', [X2 - 16.85, 3.4, -9.5], yaw=-90)
fx(t, 'pop')
shot('S09 we call it Melting Day (snap onto the calendar note: MELTING DAY, MARCH 20)', t,
     cam([X2 - 10.85, 5.4, -9.5], [X2 - 16.85, 5.4, -9.5]), cam([X2 - 12.75, 6.1, -9.0], [X2 - 16.85, 6.1, -9.0]), fov=(52, 46), ease='inout')

# ---------------------------------------------------------------- 9-10. Mom: "Don't get attached, Ren. Everything made of snow says goodbye."
t = S(9)
place(t, 'ren', X2 + 2.0, -4.0, 180, h=SIT); anim(t, 'ren', 'sit', E(10) - t + 0.5); face(t, 'ren', 'smile')
place(t, 'mom', X2 - 2.2, -4.0, 180, h=SIT_MOM); anim(t, 'mom', 'sit', E(10) - t + 0.5); face(t, 'mom', 'smile')
attach(t, 'mug', 'mom', 'rhand', (0, -0.9, -0.3))
pplace(t, 'tv', [X2, 0.2, 10.2], yaw=0)
shot('S10 my mom always says (the living room: Mom with her cocoa, Ren beside her on the couch, the Christmas tree)', t,
     cam([X2 + 0.0, 5.0, 6.0], [X2, 3.8, -4.0]), cam([X2 + 1.0, 4.8, 4.0], [X2 - 0.4, 3.8, -4.0]), fov=(58, 52), ease='inout')
tq = W(9, '"Don\'t') if False else S(9, 0.35)
turn(tq, 'mom', 225, d=0.5)
shot('S10b "Don\'t get attached, Ren." (Mom turned to him, close)', tq,
     cam(front_cam(X2 - 2.2, -4.0, 200, 5.4, 4.6, side=-0.6), A('mom', 3.9)), cam(front_cam(X2 - 2.2, -4.0, 200, 4.6, 4.4, side=-0.4), A('mom', 3.9)), fov=(44, 40), ease='in')
t = S(10)
face(t, 'ren', 'sad')
shot('S11 "Everything made of snow says goodbye." (Ren\'s face falls)', t,
     cam(front_cam(X2 + 2.0, -4.0, 160, 5.4, 4.4, side=0.5), A('ren', 3.9)), cam(front_cam(X2 + 2.0, -4.0, 160, 4.6, 4.2, side=0.4), A('ren', 3.9)), fov=(44, 40), ease='in')
face(W(10, 'goodbye.\"'.strip('."')) if False else S(10, 0.5), 'mom', 'sad')

# ---------------------------------------------------------------- 11-15. Me? I build the worst snowmen in town...
t = S(11)
light(t, 'winter')
hide(t, 'mug'); hide(t, 'tv'); hide(t, 'lumpy'); hide(t, 'sun')
for who in ('mom',):
    place(t, who, *OFF, 0)
place(t, 'ren', -13.0, -15.6, 180, h=LAWN); face(t, 'ren', 'smug')
shot('S12 Me? (snap onto Ren on his snowy lawn)', t - 0.05,
     cam([-13.0, 4.2, -8.6], A('ren', 4.0)), cam([-13.0, 4.1, -10.2], A('ren', 4.0)), fov=(50, 44), ease='snap')
kick(t, 0.12, 0.25)
t = S(12)
pplace(t, 'flop', [-9.4, LY, -16.6], yaw=180)
face(t, 'ren', 'happy'); anim(t, 'ren', 'hand_out', 2.0)
shot('S13 I build the worst snowmen in town (Ren proudly presents a sad lumpy snowman)', t,
     cam([-6.0, 3.6, -7.6], [-11.4, 2.8, -16.2]), cam([-6.6, 3.4, -8.6], [-11.2, 2.8, -16.2]), fov=(60, 54), ease='inout', orbit=8)
t = S(13)
pmove(t + 0.2, 'flop', [-9.4, LY, -16.6], 0.8, pitch=-88, ease='in')
fx(t + 0.95, 'thud'); smoke(t + 0.95, [-9.4, 0.6, -14.4], d=0.8, n=10, size=2.0, color=[0.92, 0.94, 0.98])
face(t + 1.0, 'ren', 'shock'); anim(t + 1.0, 'ren', 'facepalm', 1.4)
shot('S14 every year mine falls over before midnight (it topples on its face, a puff of snow)', t,
     cam([-6.0, 3.0, -8.6], [-10.4, 2.2, -15.6]), cam([-6.4, 2.6, -9.2], [-10.0, 1.4, -15.0]), fov=(60, 56), ease='inout')
t = S(14)
hide(t, 'flop')
pplace(t, 'lumpy', [LUMPY[0], LY, LUMPY[1]], yaw=180)
model(t, 'lumpy', 'lumpy_neutral')
place(t, 'ren', LUMPY[0] - 3.4, LUMPY[1] + 0.6, 150, h=LAWN); face(t, 'ren', 'smile'); anim(t, 'ren', 'shrug', 1.6)
shot('S15 no hat, so he got a bucket (tilt up Lumpy: the tin pail on his head)', t,
     cam([LUMPY[0] - 1.0, 3.2, LUMPY[1] + 8.6], [LUMPY[0] - 0.8, 2.6, LUMPY[1]]), cam([LUMPY[0] - 0.4, 4.0, LUMPY[1] + 6.6], [LUMPY[0] + 0.4, 3.9, LUMPY[1]]), fov=(56, 48), ease='inout')
ts = W(14, 'socks.') if False else S(14, 0.72)
shot('S15b ...and one of my socks (the sock scarf, the red toe hanging)', ts,
     cam([LUMPY[0] + 2.4, 3.0, LUMPY[1] + 5.2], [LUMPY[0] + 0.8, 2.4, LUMPY[1] - 0.6]), cam([LUMPY[0] + 2.0, 2.8, LUMPY[1] + 4.4], [LUMPY[0] + 0.8, 2.3, LUMPY[1] - 0.6]), fov=(52, 46), ease='in')
t = S(15)
face(t, 'ren', 'happy'); anim(t, 'ren', 'wave', 1.4)
model(t, 'lumpy', 'lumpy_smile')
fx(t + 0.2, 'ding')
shot('S16 I named him Lumpy (Ren and Lumpy side by side, Ren waving)', t,
     cam([LUMPY[0] - 1.6, 3.8, LUMPY[1] + 9.4], [LUMPY[0] - 1.6, 3.2, LUMPY[1]]), cam([LUMPY[0] - 1.6, 3.6, LUMPY[1] + 8.4], [LUMPY[0] - 1.6, 3.2, LUMPY[1]]), fov=(58, 54), ease='inout')

# ---------------------------------------------------------------- 16-18. Tess built a giant snowman in a police cap; she laughed: "Ren, your snowman looks sick."
t = S(16)
model(t, 'police', 'police_neutral')
place(t, 'tess', POLICE[0] + 3.0, POLICE[1] + 2.6, 150, h=LAWN); face(t, 'tess', 'happy'); anim(t, 'tess', 'cheer', 1.6)
shot('S17 Tess built a giant snowman in a police cap (low: tilt up from Tess to the giant)', t,
     cam([POLICE[0] + 7.0, 1.4, POLICE[1] + 9.0], A('tess', 3.2)), cam([POLICE[0] + 7.0, 1.6, POLICE[1] + 10.0], [POLICE[0], 8.0, POLICE[1]]), fov=(56, 62), ease='inout')
t = S(17)
TS = (LUMPY[0] - 6.4, LUMPY[1] + 2.4)
place(t, 'ren', LUMPY[0] + 2.6, LUMPY[1] + 0.8, 200, h=LAWN)
place(t, 'tess', TS[0], TS[1], yaw_to(TS[0], TS[1], LUMPY[0], LUMPY[1]), h=LAWN); face(t, 'tess', 'laugh'); anim(t, 'tess', 'laugh', E(18) - t + 0.3)
fx(t + 0.1, 'laugh')
shot('S18 she laughed (Tess doubled over at Lumpy)', t - 0.05,
     cam(front_cam(TS[0], TS[1], yaw_to(TS[0], TS[1], LUMPY[0], LUMPY[1]), 7.0, 3.6, side=1.4), A('tess', 3.0)), cam(front_cam(TS[0], TS[1], yaw_to(TS[0], TS[1], LUMPY[0], LUMPY[1]), 6.0, 3.4, side=1.0), A('tess', 3.0)), fov=(50, 46), ease='snap')
t = S(18)
anim(t, 'tess', 'pointlaugh', E(18) - t + 0.3)
face(t, 'ren', 'sad'); turn(t, 'ren', yaw_to(LUMPY[0] + 2.6, LUMPY[1] + 0.8, TS[0], TS[1]), d=0.4)
shot('S19 "Ren, your snowman looks sick." (over Tess\'s shoulder: Lumpy and Ren, both sad)', t,
     cam([TS[0] - 5.4, 4.8, TS[1] - 2.2], A('ren', 4.2)), cam([TS[0] - 5.0, 4.7, TS[1] - 2.1], A('ren', 4.2)), fov=(46, 42), ease='in')

# ---------------------------------------------------------------- 19. at midnight, the whole street came alive
t = S(19)
light(t, 'snownight')
for who in ('ren', 'tess'):
    place(t, who, *OFF, 0)
pplace(t, 'lumpy', [LUMPY[0], LY, LUMPY[1]], yaw=yaw_side(*LUMPY, *HOUSE_H))
model(t, 'lumpy', 'lumpy_sleep')
model(t, 'police', 'police_happy'); model(t, 'chef', 'chef_happy')
snow(t, E(37) - t, [-30.0, 0.0, -2.0], size=(90, 50), n=420)
for j in range(len(STREET_SM)):
    limb(t + 0.1 * j, f'st{j}', 'armR', [0, 0, 35], d=0.4); limb(t + 0.5 + 0.1 * j, f'st{j}', 'armL', [0, 0, -35], d=0.4)
fx(t, 'chime'); fx(t + 0.4, 'magic')
shot('S20 at midnight, the whole street came alive (crane down the snowy street, every snowman moving)', t,
     cam([8.0, 16.0, -4.0], [-50.0, 2.0, -12.0]), cam([4.0, 7.0, -6.0], [-56.0, 3.0, -16.0]), fov=(58, 54), ease='inout')

# ---------------------------------------------------------------- 20. dancing, sledding, throwing snowballs (three quick shots)
t = S(20)
td, tsl, tb = W(20, 'dancing,'.strip(',')) if False else S(20, 0.0), S(20, 0.33), S(20, 0.62)
for j, (x, z) in enumerate(((-29.0, -17.0), (-25.0, -17.6))):
    pid = ['st0', 'st1'][j]
    pplace(td, pid, [x, LY, z], yaw=180)
    for q in range(4):
        pmove(td + q * 0.25, pid, [x + (0.6 if q % 2 else -0.6), LY + (0.5 if q % 2 == 0 else 0.0), z], 0.25, yaw=180 + (30 if q % 2 else -30), ease='inout')
fx(td, 'whoosh'); fx(td + 0.1, 'cheer')
shot('S21 dancing (two snowmen hopping side to side)', td,
     cam([-27.0, 3.6, -8.4], [-27.0, 3.2, -17.2]), cam([-27.0, 3.4, -9.4], [-27.0, 3.2, -17.2]), fov=(58, 54), ease='linear', roll=[-4, 4])
pplace(tsl, 'sled', [-80.0, 1.2, 16.6], yaw=270)
pplace(tsl, 'c0', [-80.0, 1.6, 16.6], yaw=270, scale=0.55)
pmove(tsl, 'sled', [-68.0, 0.02, 16.6], 1.0, ease='in'); pmove(tsl, 'c0', [-68.0, 0.4, 16.6], 1.0, ease='in')
fx(tsl, 'whoosh')
shot('S21b sledding (a snowman on a sled shoots down the lawn)', tsl,
     cam([-64.0, 2.2, 18.8], [-78.0, 1.8, 16.6]), cam([-64.0, 2.2, 18.8], [-69.0, 1.6, 16.6]), fov=(60, 56), ease='linear')
pplace(tb, 'ball1', [-15.4, 4.6, -15.4]); pmove(tb, 'ball1', [-10.4, 4.0, -16.8], 0.45, ease='linear')
pplace(tb, 'balls', [-18.4, 0.02, -15.4])
pplace(tb, 'st2', [-17.4, LY, -15.6], yaw=270)
limb(tb - 0.2, 'st2', 'armR', [0, 60, 40], d=0.2); limb(tb, 'st2', 'armR', [0, -40, -20], d=0.15)
hide(tb + 0.47, 'ball1')
act(tb + 0.47, 'fx', kind='shards', at=[-10.2, 4.0, -16.8], d=0.6, n=24, color=[1, 1, 1])
fx(tb + 0.05, 'whoosh'); fx(tb + 0.47, 'thud')
shot('S21c throwing snowballs (a snowball flies into Lumpy\'s face: SPLAT)', tb,
     cam([-13.6, 4.4, -7.4], [-14.0, 3.6, -16.0]), cam([-12.6, 4.2, -8.6], [-10.4, 3.8, -16.8]), fov=(60, 50), ease='in')
kick(tb + 0.47, 0.15, 0.25)

# ---------------------------------------------------------------- 21. Tess's snowman gave Mr. Patel's snowman a ticket for sleeping
t = S(21)
hide(t, 'sled'); hide(t, 'c0'); hide(t, 'balls')
pplace(t, 'st2', [STREET_SM[2][0][0], LY, STREET_SM[2][0][1]], yaw=0)
for j, ((x, z), _) in enumerate(STREET_SM[:2]):
    pplace(t, f'st{j}', [x, LY, z], yaw=180)
PP = [ROBE[0] - 7.5, LY, ROBE[1] + 1.0]
pplace(t, 'police', PP, yaw=270)
H2 = pworld(PP, 270, [4.1, 6.6, -0.28])
pplace(t, 'pad', [H2[0], H2[1] - 0.5, H2[2]], yaw=270)
tk = W(21, 'ticket')
pplace(tk - 0.6, 'ticket2', [H2[0], H2[1] - 0.3, H2[2]], yaw=180)
pmove(tk - 0.6, 'ticket2', [ROBE[0] + 0.1, 2.6, ROBE[1] + 1.42], 0.6, ease='in')
zzz(t, E(21), pworld([ROBE[0], LY, ROBE[1]], 180, [0.3, 4.2, -0.8]))
fx(tk, 'stuck'); fx(t + 0.2, 'scratch'); fx(t + 1.0, 'snore')
shot('S22 Tess\'s snowman gave Mr. Patel\'s snowman a ticket (the giant writes, the bathrobe one snores)', t,
     cam([ROBE[0] - 3.6, 6.0, ROBE[1] + 19.0], [ROBE[0] - 3.6, 4.6, ROBE[1]]), cam([ROBE[0] - 3.4, 5.4, ROBE[1] + 16.0], [ROBE[0] - 3.4, 4.2, ROBE[1]]), fov=(58, 54), ease='inout')
shot('S22b ...for sleeping (insert: the ticket on the bathrobe: SLEEPING ON LAWN)', tk + 0.1,
     cam([ROBE[0] + 0.3, 3.6, ROBE[1] + 4.6], [ROBE[0] + 0.1, 3.4, ROBE[1] + 1.4]), cam([ROBE[0] + 0.2, 3.5, ROBE[1] + 3.6], [ROBE[0] + 0.1, 3.4, ROBE[1] + 1.4]), fov=(40, 34), ease='snap')

# ---------------------------------------------------------------- 22-23. And Lumpy? Lumpy woke up, slowly turned his head, and pointed.
t = S(22)
zzz(t - 0.1, W(23, 'woke'), pworld([LUMPY[0], LY, LUMPY[1]], yaw_side(*LUMPY, *HOUSE_H), [0.56, 3.3, -0.62]), k=0.8)
shot('S23 And Lumpy? (slow push in on Lumpy, alone, asleep, snow falling)', t - 0.1,
     cam(front_cam(*LUMPY, yaw_side(*LUMPY, *HOUSE_H), 7.0, 4.6), [LUMPY[0], 3.8, LUMPY[1]]),
     cam(front_cam(*LUMPY, yaw_side(*LUMPY, *HOUSE_H), 5.4, 4.2), [LUMPY[0], 3.8, LUMPY[1]]), fov=(48, 44), ease='in')
t = S(23)
tw_, th_, tp_ = W(23, 'woke'), W(23, 'turned'), W(23, 'pointed.'.strip('.'))
model(tw_, 'lumpy', 'lumpy_neutral'); fx(tw_, 'magic')
limb(th_, 'lumpy', 'head', [0, -90, 0], d=1.1, ease='inout'); fx(th_, 'creak')
shot('S24 Lumpy woke up, slowly turned his head (close: the coal eyes open, the head grinds round)', t,
     cam(front_cam(*LUMPY, yaw_side(*LUMPY, *HOUSE_H), 4.2, 4.0, side=0.6), [LUMPY[0], 3.6, LUMPY[1]]),
     cam(front_cam(*LUMPY, yaw_side(*LUMPY, *HOUSE_H), 3.6, 3.9, side=1.6), [LUMPY[0], 3.6, LUMPY[1]]), fov=(46, 42), ease='inout')
limb(tp_ - 0.1, 'lumpy', 'armR', [0, 0, -22], d=0.35, ease='out'); fx(tp_, 'sting')
shot('S24b ...and pointed (snap: his stick arm shoots out)', tp_ - 0.12,
     cam([-15.4, 4.6, -19.4], [LUMPY[0] + 1.0, 3.0, LUMPY[1] + 2.0]), cam([-15.0, 4.4, -19.0], [LUMPY[0] + 1.2, 3.0, LUMPY[1] + 2.4]), fov=(56, 50), ease='snap')
kick(tp_, 0.18, 0.3)

# ---------------------------------------------------------------- 24-25. straight across the street. At Mrs. Holloway's house.
t = S(24)
shot('S25 straight across the street (over Lumpy\'s shoulder, along his arm, across the road)', t,
     cam([LUMPY[0] - 1.6, 4.0, LUMPY[1] - 3.0], [HOUSE_H[0], 8.0, HOUSE_H[1]]), cam([LUMPY[0] - 1.2, 3.8, LUMPY[1] - 2.0], [HOUSE_H[0], 9.0, HOUSE_H[1]]), fov=(58, 46), ease='in')
t = S(25)
fx(t, 'sting'); fx(t + 0.2, 'wind')
shot('S26 at Mrs. Holloway\'s house (her dark house, every curtain shut: slow push, low)', t,
     cam([-12.0, 2.0, 4.0], [-12.0, 12.0, 27.0]), cam([-12.0, 2.4, 9.0], [-12.0, 13.0, 27.0]), fov=(60, 52), ease='inout')

# ---------------------------------------------------------------- 26-28. she never comes outside; curtains shut; chimney never smokes; the kids say she's a witch
t = S(26)
light(t, 'winter')
model(t, 'police', 'police_sleep'); model(t, 'chef', 'chef_sleep'); model(t, 'lumpy', 'lumpy_sleep')
limb(t, 'lumpy', 'head', [0, 0, 0], d=0.01); limb(t, 'lumpy', 'armR', [0, 0, 0], d=0.01)
pplace(t, 'police', [POLICE[0], LY, POLICE[1]], yaw=180); hide(t, 'pad'); hide(t, 'ticket'); hide(t, 'ticket2')
chimneys(t, E(28) - t + 0.5)
place(t, 'n1', -24.0, 10.6, 270, h=0.0); walk(t + 0.1, 'n1', -2.0, 10.6, 5.0); face(t, 'n1', 'smile')
shot('S27 Mrs. Holloway never comes outside in winter (a neighbour shovels past; her door stays shut)', t,
     cam([-6.0, 5.0, 0.0], [-13.0, 7.0, 27.0]), cam([-9.0, 5.4, 2.0], [-13.0, 7.0, 27.0]), fov=(62, 56), ease='inout', orbit=8)
attach(t, 'shovel', 'n1', 'rhand', (0, -1.0, -0.4))
t = S(27)
tc = W(27, 'chimney')
shot('S28 her curtains are always shut (close on the frosted window, plum curtains drawn)', t,
     cam([-6.0, 15.0, 17.0], [-4.0, 15.0, 27.0]), cam([-5.4, 15.0, 19.0], [-4.0, 15.0, 27.0]), fov=(46, 42), ease='in')
shot('S28b ...the only chimney that never smokes (tilt up the roofs: smoke from every chimney but hers)', tc - 0.2,
     cam([-6.0, 20.0, -14.0], [-6.0, 28.0, 32.0]), cam([-6.0, 24.0, -16.0], [-5.0, 31.0, 32.0]), fov=(72, 68), ease='inout')
t = S(28)
place(t, 'n1', *OFF, 0); hide(t, 'shovel')
place(t, 'kid1', -14.0, 10.0, 172, h=0.0); face(t, 'kid1', 'scared')
place(t, 'kid3', -11.4, 11.4, 182, h=0.0); face(t, 'kid3', 'smug'); anim(t, 'kid3', 'point', 3.0)
place(t, 'tess', -8.8, 10.0, 192, h=0.0); face(t, 'tess', 'scared')
fx(t + 0.3, 'whisper') if False else fx(t + 0.3, 'wind')
shot('S29 the kids say she\'s a witch who can\'t feel the cold (the kids huddled on the sidewalk, staring at her house)', t,
     cam([-11.4, 4.6, 20.6], [-11.4, 3.2, 10.4]), cam([-11.4, 4.4, 20.0], [-11.4, 3.2, 10.4]), fov=(72, 70), ease='inout')

# ---------------------------------------------------------------- 29-32. pointed all night; next morning still pointing; I turned him around; he turned right back
t = S(29)
light(t, 'snownight')
for who in ('kid1', 'kid3', 'tess'):
    place(t, who, *OFF, 0)
model(t, 'lumpy', 'lumpy_neutral'); limb(t, 'lumpy', 'head', [0, -90, 0], d=0.01); limb(t, 'lumpy', 'armR', [0, 0, -22], d=0.01)
snow(t, E(29) - t + 0.4, [LUMPY[0], 0.0, LUMPY[1]], size=(20, 20), n=240, h=12, speed=4.5)
shot('S30 Lumpy pointed all night (wide, the night ticking by: snow pouring down on him)', t,
     cam([LUMPY[0] - 7.6, 5.4, LUMPY[1] + 6.0], [LUMPY[0], 3.0, LUMPY[1]]), cam([LUMPY[0] - 6.4, 5.0, LUMPY[1] + 6.8], [LUMPY[0], 3.0, LUMPY[1]]), fov=(58, 54), ease='linear')
fx(t, 'tick'); fx(t + 0.5, 'tick'); fx(t + 1.0, 'tick')
t = S(30)
light(t, 'winter')
place(t, 'ren', REN_DOOR, -21.0, 180, h=0.8); walk(t + 0.1, 'ren', LUMPY[0] - 2.4, LUMPY[1] - 2.0, 6.0, h=LAWN); face(t, 'ren', 'smile')
face(t + 0.9, 'ren', 'shock')
fx(t, 'door')
shot('S31 the next morning, he was still pointing (Ren comes out: Lumpy still pointing)', t,
     cam([LUMPY[0] + 3.0, 3.2, LUMPY[1] + 7.0], [LUMPY[0] - 2.0, 3.6, LUMPY[1] - 2.0]), cam([LUMPY[0] + 2.4, 3.4, LUMPY[1] + 6.0], [LUMPY[0] - 1.0, 3.6, LUMPY[1] - 1.0]), fov=(58, 52), ease='inout')
t = S(31)
place(t, 'ren', LUMPY[0] - 2.2, LUMPY[1] - 1.6, yaw_to(LUMPY[0] - 2.2, LUMPY[1] - 1.6, *LUMPY), h=LAWN); anim(t, 'ren', 'shove', 1.2); face(t, 'ren', 'angry')
ylump = yaw_side(*LUMPY, *HOUSE_H)
pmove(t + 0.3, 'lumpy', [LUMPY[0], LY, LUMPY[1]], 0.7, yaw=ylump + 180, ease='inout'); fx(t + 0.3, 'drag')
shot('S32 I turned him around (Ren heaves him round)', t,
     cam([LUMPY[0] - 6.0, 4.0, LUMPY[1] + 4.0], [LUMPY[0] - 1.0, 3.2, LUMPY[1]]), cam([LUMPY[0] - 5.4, 3.8, LUMPY[1] + 3.6], [LUMPY[0] - 1.0, 3.2, LUMPY[1]]), fov=(56, 50), ease='inout')
t = S(32)
face(t, 'ren', 'shock'); anim(t, 'ren', 'scared', 1.4)
pmove(t + 0.15, 'lumpy', [LUMPY[0], LY, LUMPY[1]], 0.45, yaw=ylump, ease='inout'); fx(t + 0.15, 'whoosh'); kick(t + 0.5, 0.12, 0.25)
shot('S33 he turned right back (snap: Lumpy whips back round on his own)', t,
     cam([LUMPY[0] - 3.6, 3.8, LUMPY[1] + 3.0], [LUMPY[0], 3.6, LUMPY[1]]), cam([LUMPY[0] - 4.4, 4.0, LUMPY[1] + 3.6], [LUMPY[0] - 1.0, 3.4, LUMPY[1]]), fov=(50, 56), ease='snap')

# ---------------------------------------------------------------- 33-37. the second night, Tess's snowman; then the chef; then the bathrobe; the third night, every snowman
t = S(33)
light(t, 'snownight')
place(t, 'ren', *OFF, 0)
snow(t, E(37) - t + 0.5, [-20.0, 0.0, 0.0], size=(110, 60), n=420)
model(t, 'police', 'police_happy'); limb(t, 'police', 'armR', [0, 0, 0], d=0.01); limb(t, 'police', 'head', [0, 0, 0], d=0.01)
pplace(t, 'pad', [HAND_P[0], HAND_P[1] - 0.5, HAND_P[2]], yaw=180)
ts_ = W(33, 'stopped')
limb(ts_, 'police', 'armR', [0, 0, 30], d=0.3); pmove(ts_, 'pad', [HAND_P[0], 0.1, HAND_P[2]], 0.6, ease='in', pitch=-90); fx(ts_ + 0.6, 'thud')
model(ts_, 'police', 'police_neutral')
shot('S34 the second night, Tess\'s snowman stopped writing tickets (the ticket book drops into the snow)', t,
     cam([POLICE[0] - 1.0, 6.0, POLICE[1] + 12.0], [POLICE[0] - 2.0, 6.0, POLICE[1]]), cam([POLICE[0] - 2.4, 4.4, POLICE[1] + 9.6], [HAND_P[0], 2.4, HAND_P[2]]), fov=(60, 56), ease='inout')
t = S(34)
py = yaw_to(*POLICE, *HOUSE_H)
pmove(t, 'police', [POLICE[0], LY, POLICE[1]], 0.6, yaw=py, ease='inout'); hide(t, 'pad')
limb(t + 0.6, 'police', 'armR', [0, 90, 0], d=0.35, ease='out'); fx(t + 0.6, 'sting')
shot('S35 and pointed at Mrs. Holloway\'s house (the giant turns and points)', t,
     cam([POLICE[0] + 8.0, 5.0, POLICE[1] + 12.0], [POLICE[0], 6.0, POLICE[1]]), cam([POLICE[0] + 6.0, 5.4, POLICE[1] + 11.0], [POLICE[0] + 1.0, 6.4, POLICE[1]]), fov=(58, 52), ease='inout')
t = S(35)
cy_ = yaw_to(*CHEF, *HOUSE_H)
model(t, 'chef', 'chef_neutral')
pmove(t, 'chef', [CHEF[0], LY, CHEF[1]], 0.4, yaw=cy_, ease='inout'); limb(t + 0.2, 'chef', 'head', [0, 0, 0], d=0.2); limb(t + 0.4, 'chef', 'armR', [0, 90, 0], d=0.3, ease='out')
fx(t + 0.4, 'thunk')
shot('S36 then the chef (snap onto the chef pointing)', t - 0.05,
     cam(front_cam(*CHEF, cy_, 8.0, 4.6, side=-3.0), [CHEF[0], 4.0, CHEF[1]]), cam(front_cam(*CHEF, cy_, 7.0, 4.6, side=-3.4), [CHEF[0], 4.0, CHEF[1]]), fov=(56, 50), ease='snap')
t = S(36)
ry_ = yaw_to(*ROBE, *HOUSE_H)
model(t, 'robe', 'robe_neutral'); limb(t, 'robe', 'head', [0, 0, 0], d=0.2)
pmove(t, 'robe', [ROBE[0], LY, ROBE[1]], 0.4, yaw=ry_, ease='inout'); limb(t + 0.4, 'robe', 'armR', [40, 90, 0], d=0.3, ease='out')
fx(t + 0.4, 'thunk')
shot('S37 then the bathrobe (even the sleeper wakes and points)', t - 0.05,
     cam(front_cam(*ROBE, ry_, 8.0, 4.4, side=-3.0), [ROBE[0], 3.8, ROBE[1]]), cam(front_cam(*ROBE, ry_, 7.0, 4.4, side=-3.4), [ROBE[0], 3.8, ROBE[1]]), fov=(56, 50), ease='snap')
t = S(37)
NEAR = [(-30.0, -16.6), (-24.0, -17.2), (-1.0, -16.6), (5.0, -17.0), (11.0, -16.4), (-32.0, 17.0), (2.0, 16.8)]
for j, ((x, z), (_, m)) in enumerate(zip(NEAR, STREET_SM)):
    yy = yaw_to(x, z, *HOUSE_H)
    pplace(t, f'st{j}', [x, LY, z], yaw=yy); model(t, f'st{j}', m.replace('_happy', '_neutral'))
    limb(t, f'st{j}', 'armL', [0, 0, 0], d=0.01); limb(t, f'st{j}', 'head', [0, 0, 0], d=0.01); limb(t, f'st{j}', 'armR', [0, 90, 0], d=0.01)
fx(t, 'riser'); fx(E(37) - 0.4, 'sting')
shot('S38 by the third night, every snowman on our street was pointing at that house (crane up high: every arm aimed at one dark house)', t,
     cam([-12.0, 6.0, 15.0], [-12.0, 3.0, -16.0]), cam([-12.0, 24.0, 22.0], [-12.0, 0.0, -14.0]), fov=(66, 74), ease='inout')

# ---------------------------------------------------------------- 38-41. the weatherman: "Big warm front coming. Melting Day is tomorrow." Two whole months early.
t = S(38)
light(t, 'nightin')
place(t, 'ren', X2 + 2.0, -4.0, 180, h=SIT); anim(t, 'ren', 'sit', E(41) - t + 0.6); face(t, 'ren', 'smile')
place(t, 'mom', X2 - 2.2, -4.0, 180, h=SIT_MOM); anim(t, 'mom', 'sit', E(41) - t + 0.6); face(t, 'mom', 'smile')
pplace(t, 'tv', [X2, 0.2, 10.2], yaw=0)
fx(t + 0.1, 'ding')
shot('S39 then the weatherman said it (over the couch: Ren and Mom, the TV glowing orange)', t,
     cam([X2 + 0.6, 5.0, -10.0], [X2, 4.4, 10.0]), cam([X2 + 0.4, 4.8, -8.4], [X2, 4.6, 10.0]), fov=(56, 50), ease='in')
t = S(39)
light(t, 'nightin')
place(t, 'wx', X4 - 5.0, 2.0, 0, h=0.0); face(t, 'wx', 'happy'); anim(t, 'wx', 'hand_out', E(40) - t + 0.3)
shot('S40 "Big warm front coming." (the weatherman grinning in front of the MELTING DAY map)', t,
     cam([X4 - 4.0, 5.6, -7.0], A('wx', 4.6)), cam([X4 - 4.4, 5.4, -5.4], A('wx', 4.6)), fov=(50, 44), ease='in')
t = S(40)
place(t, 'wx', X4 - 5.0, 2.0, 0, h=0.0); anim(t, 'wx', 'point', E(40) - t + 0.3)
fx(W(40, 'tomorrow."'.strip('."')) if False else S(40, 0.6), 'sting')
shot('S41 "Melting Day is tomorrow." (wide: he points at the screen, sun and melting snowmen)', t,
     cam([X4 - 2.6, 5.4, -9.0], [X4 - 2.6, 5.6, 8.0]), cam([X4 - 2.2, 5.6, -7.6], [X4 - 1.8, 6.0, 8.0]), fov=(72, 66), ease='inout')
t = S(41)
pplace(t, 'cal', [X2 - 16.85, 3.4, -9.5], yaw=-90)
face(t, 'ren', 'shock')
shot('S42 two whole months early (the calendar: TODAY is January 20, the note says MARCH 20)', t,
     cam([X2 - 13.6, 5.4, -9.5], [X2 - 16.85, 5.4, -9.5]), cam([X2 - 14.6, 5.6, -9.5], [X2 - 16.85, 5.6, -9.5]), fov=(50, 42), ease='in')

# ---------------------------------------------------------------- 42-45. the sun came out; Tess was crying; Lumpy's head was dripping; his arm fell off
t = S(42)
light(t, 'thaw')
for who in ('ren', 'mom', 'wx'):
    place(t, who, *OFF, 0)
hide(t, 'tv'); hide(t, 'cal')
for j in range(len(STREET_SM)):
    hide(t, f'st{j}')
model(t, 'police', 'police_melt1_sad'); limb(t, 'police', 'head', [0, 0, 0], d=0.01); limb(t, 'police', 'armR', [0, 0, 0], d=0.01)
pplace(t, 'police', [POLICE[0], LY, POLICE[1]], yaw=180)
model(t, 'lumpy', 'lumpy_melt1_sad'); limb(t, 'lumpy', 'head', [0, -90, 0], d=0.01); limb(t, 'lumpy', 'armR', [0, 0, -22], d=0.01)
pplace(t, 'sun', [-20.0, 38.0, 70.0], scale=9); pmove(t, 'sun', [-20.0, 70.0, 70.0], E(42) - t + 0.6, ease='out')
light(t, 'dusk'); light(t + 0.1, 'thaw', d=E(42) - t)
fx(t, 'riser'); fx(t + 0.6, 'drip')
shot('S43 the next morning, the sun came out (the sun blazing over the roofs, icicles dripping)', t,
     cam([-10.0, 2.4, -8.0], [-15.0, 24.0, 60.0]), cam([-10.0, 2.8, -8.0], [-17.0, 40.0, 60.0]), fov=(72, 68), ease='inout')
t = S(43)
hide(t, 'sun')
place(t, 'tess', POLICE[0] + 2.4, POLICE[1] + 2.6, 160, h=LAWN); face(t, 'tess', 'sad'); anim(t, 'tess', 'sob', E(43) - t + 0.6); tears(t, 'tess', E(43) - t + 0.6)
drips(t, E(43) - t + 0.6, 'police', [[1.4, 4.0, -0.8], [-1.2, 4.6, -0.6], [0.5, 1.6, -1.8], [-1.6, 1.4, -1.2]], n=26)
fx(t + 0.2, 'womp')
shot('S44 Tess was crying (by her slumping giant, tears)', t,
     cam(front_cam(POLICE[0] + 2.4, POLICE[1] + 2.6, 160, 6.0, 3.6, side=1.2), A('tess', 3.2)), cam(front_cam(POLICE[0] + 2.4, POLICE[1] + 2.6, 160, 5.0, 3.4, side=1.0), A('tess', 3.2)), fov=(48, 44), ease='in')
t = S(44)
place(t, 'tess', *OFF, 0)
drips(t, E(47) - t, 'lumpy', [[0.4, 3.0, -0.7], [-0.5, 3.4, -0.4], [0.9, 2.0, 0.4], [-0.8, 1.2, -0.9]], n=30)
fx(t, 'drip'); fx(t + 0.4, 'drip')
shot('S45 Lumpy\'s head was dripping (close: drops running off his head and bucket)', t,
     cam([LUMPY[0] - 1.6, 4.0, LUMPY[1] + 4.6], [LUMPY[0] + 0.2, 3.2, LUMPY[1]]), cam([LUMPY[0] - 1.4, 3.6, LUMPY[1] + 3.8], [LUMPY[0] + 0.2, 2.8, LUMPY[1]]), fov=(48, 42), ease='in')
t = S(45)
ta = W(45, 'fell')
model(ta, 'lumpy', 'lumpy_melt2_sad')
ax, az = LUMPY[0] + rgt(ylump)[0] * 1.6, LUMPY[1] + rgt(ylump)[1] * 1.6
pplace(ta, 'arm', [ax, 2.4, az], yaw=ylump); pmove(ta, 'arm', [ax + rgt(ylump)[0] * 0.8, 0.08, az + rgt(ylump)[1] * 0.8], 0.4, ease='in')
fx(ta + 0.4, 'thud'); smoke(ta + 0.4, [ax, 0.3, az], d=0.6, n=8, size=1.2, color=[0.92, 0.94, 0.98])
shot('S46 his arm fell off (it drops into the slush)', t,
     cam([LUMPY[0] - 3.6, 2.6, LUMPY[1] + 5.4], [ax, 1.6, az]), cam([LUMPY[0] - 3.2, 2.0, LUMPY[1] + 5.0], [ax, 0.8, az]), fov=(56, 50), ease='inout')
kick(ta + 0.4, 0.1, 0.25)

# ---------------------------------------------------------------- 46-50. he started walking, across the street, a trail of water; "Lumpy, stop! You're melting!"; he didn't stop
t = S(46)
place(t, 'ren', LUMPY[0] - 3.6, LUMPY[1] - 1.4, 150, h=LAWN); face(t, 'ren', 'shock')
limb(t, 'lumpy', 'armR', [0, 0, 0], d=0.01); limb(t, 'lumpy', 'head', [0, 0, 0], d=0.5)
path = [(LUMPY[0], LUMPY[1]), (LUMPY[0] - 2.0, -11.0), (-15.36, 0.0), (-15.36, 11.6), (-15.36, 17.6)]
ty = yaw_to(LUMPY[0], LUMPY[1], -15.36, 17.6)
pmove(t + 0.1, 'lumpy', [path[1][0], LY, path[1][1]], S(47) - t - 0.1, yaw=ty, stomp=0.25, freq=2.4)
fx(t + 0.2, 'drag'); fx(t + 0.9, 'squish') if False else fx(t + 0.9, 'step')
shot('S47 and then he started walking (low: Lumpy shuffles off his spot, Ren behind him in shock)', t,
     cam([LUMPY[0] - 3.6, 1.4, LUMPY[1] + 7.6], [LUMPY[0], 2.4, LUMPY[1]]), cam([LUMPY[0] - 4.0, 1.6, LUMPY[1] + 8.4], [LUMPY[0] - 1.4, 2.4, -12.0]), fov=(62, 58), ease='inout')
t = S(47)
d47 = E(47) - t + 0.2
pmove(t, 'lumpy', [path[2][0], LY + 0.2, path[2][1]], d47 * 0.55, yaw=ty, stomp=0.25, freq=2.4)
pmove(t + d47 * 0.55, 'lumpy', [path[3][0], LY + 0.2, path[3][1]], d47 * 0.45, yaw=180 + 180, stomp=0.25, freq=2.4)
for j in range(8):
    f = j / 8
    tj = t + d47 * f
    if f < 0.55:
        u = f / 0.55
        px, pz = path[1][0] + (path[2][0] - path[1][0]) * u, path[1][1] + (path[2][1] - path[1][1]) * u
    else:
        u = (f - 0.55) / 0.45
        px, pz = path[2][0], path[2][1] + (path[3][1] - path[2][1]) * u
    py = 0.22 if abs(pz) < 13 else 0.02
    pplace(tj + 0.3, f'trail{j}', [px, py, pz], yaw=j * 40, scale=0.5)
    if j:                                                                        # the wet track joining it to the last puddle
        qx, qz = prev
        L = math.hypot(px - qx, pz - qz)
        pplace(tj + 0.3, f'wet{j}', [(px + qx) / 2, py, (pz + qz) / 2], yaw=yaw_to(qx, qz, px, pz), scale=round(max(0.4, L / 3.0), 3))
    prev = (px, pz)
fx(t, 'drip'); fx(t + 0.6, 'step'); fx(t + 1.2, 'step')
shot('S48 straight across the street, leaving a trail of water (high: the little snowman crossing the road, a trail of puddles behind him)', t,
     cam([-2.0, 16.0, -6.0], [-14.0, 0.0, 2.0]), cam([-4.0, 13.0, -2.0], [-15.0, 0.0, 8.0]), fov=(60, 56), ease='linear')
t = S(48)
place(t, 'ren', -13.0, -11.0, 190, h=0.0); walk(t, 'ren', -14.0, -3.0, 6.0); face(t, 'ren', 'scared'); anim(t, 'ren', 'yell', E(49) - t + 0.3)
shot('S49 "Lumpy, stop! You\'re melting!" (Ren running after him into the road, shouting)', t,
     cam([-14.0, 4.4, 4.0], A('ren', 4.0)), cam([-14.2, 4.4, 5.0], A('ren', 4.0)), fov=(54, 50), ease='linear')
t = S(50)
place(t, 'ren', -14.0, -1.0, 180, h=0.0); face(t, 'ren', 'sad')
pplace(t, 'lumpy', [-15.0, LY, 11.6], yaw=180)
pmove(t, 'lumpy', [-15.0, LY + 0.2, 16.4], E(50) - t + 0.3, yaw=180, stomp=0.2, freq=2.4)
shot('S50 he didn\'t stop (behind him: up her walkway toward the dark porch)', t,
     cam([-15.4, 3.4, 5.0], [-15.2, 4.0, 24.0]), cam([-15.4, 3.6, 7.6], [-15.2, 4.6, 24.0]), fov=(58, 52), ease='inout')

# ---------------------------------------------------------------- 51-55. the door; there she was; "Well, don't just stand there. Get him inside before he drips on my carpet."
t = S(51)
pplace(t, 'lumpy', [-15.0, 0.85, 25.15], yaw=180); limb(t, 'lumpy', 'armL', [0, -90, 0], d=0.4)
place(t, 'ren', -21.4, 21.0, 150, h=0.8); face(t, 'ren', 'scared')
tk_ = W(51, 'knocked')
for q in range(3):
    limb(tk_ + q * 0.28, 'lumpy', 'armL', [0, -80, 0], d=0.12); limb(tk_ + q * 0.28 + 0.14, 'lumpy', 'armL', [0, -93, 0], d=0.12)
    fx(tk_ + q * 0.28 + 0.12, 'knock')
shot('S51 he walked to Mrs. Holloway\'s door (on the porch: the little melting snowman at the big plum door)', t,
     cam([-15.4, 4.0, 11.0], [-15.2, 3.8, 25.0]), cam([-15.4, 3.8, 13.6], [-15.2, 3.8, 25.0]), fov=(58, 52), ease='inout')
shot('S51b ...and knocked with his last arm (close: the stick knuckles on the door)', tk_ - 0.1,
     cam([-11.4, 3.0, 24.2], [-14.6, 2.0, 26.2]), cam([-11.6, 3.0, 24.6], [-14.8, 2.0, 26.3]), fov=(60, 54), ease='in')
t = S(52)
limb(t + 0.1, 'hdoor', 'door', [0, -100, 0], d=1.4, ease='inout'); fx(t, 'creak')
face(t, 'ren', 'scared')
shot('S52 the door creaked open (from inside the dark: the door swings, light falls on Lumpy and Ren)', t,
     cam([-11.6, 4.2, 21.4], [-16.0, 4.0, 26.8]), cam([-11.8, 4.2, 22.0], [-16.0, 4.0, 26.8]), fov=(58, 54), ease='inout')
t = S(53)
limb(t, 'lumpy', 'armL', [0, 0, 0], d=0.5)
place(t, 'holloway', -15.6, 27.8, 0, h=0.7); face(t, 'holloway', 'neutral')
tsw = W(53, 'sweaters')
shot('S53 and there she was (tilt up from her fuzzy boots)', t,
     cam([-18.6, 3.0, 22.8], [-15.6, 3.0, 27.8]), cam([-18.4, 3.4, 23.2], [-15.6, 4.8, 27.8]), fov=(54, 48), ease='inout')
shot('S53b ...wearing four sweaters and a scarf (her face, glasses, red nose)', tsw - 0.3,
     cam([-16.8, 5.0, 22.8], A('holloway', 4.8)), cam([-16.6, 5.0, 23.6], A('holloway', 4.8)), fov=(46, 42), ease='in')
t = S(54)
face(t, 'holloway', 'angry'); anim(t, 'holloway', 'hand_out', 1.4)
shot('S54 "Well, don\'t just stand there." (her looking down at them, stern)', t,
     cam([-17.2, 2.0, 23.0], A('holloway', 4.8)), cam([-17.2, 1.8, 23.6], A('holloway', 4.8)), fov=(56, 50), ease='inout')
t = S(55)
anim(t, 'holloway', 'point', E(55) - t + 0.4); face(t, 'holloway', 'smile')
fx(t + 0.3, 'drip')
shot('S55 "Get him inside before he drips on my carpet." (two-shot: she waves them in, Lumpy dripping on her mat)', t,
     cam([-11.0, 4.2, 22.4], [-15.4, 3.4, 26.4]), cam([-11.2, 4.0, 22.8], [-15.4, 3.4, 26.4]), fov=(62, 56), ease='inout')

# ---------------------------------------------------------------- 56-58. freezing inside; ice on the walls; she opened the basement door
t = S(56)
light(t, 'icein')
for who in ('holloway',):
    place(t, who, X1 - 1.0, 4.0, 0, h=0.0)
hide(t, 'hdoor')
place(t, 'ren', X1 + 0.6, -12.6, 0, h=0.0); walk(t + 0.1, 'ren', X1 + 1.0, -8.0, 4.0); face(t, 'ren', 'scared'); anim(t, 'ren', 'shiver', 3.0)
pplace(t, 'lumpy', [X1 - 4.2, 0.25, -10.6], yaw=180)
fx(t, 'wind'); fx(t + 0.4, 'stuck')
shot('S56 her house was freezing (inside the door: Ren shivering, icicles everywhere)', t,
     cam([X1 + 2.0, 6.6, -3.0], A('ren', 4.2)), cam([X1 + 1.6, 6.2, -4.4], A('ren', 4.2)), fov=(60, 54), ease='inout')
t = S(57)
shot('S57 ice on the walls (glide along the iced wall under the dripping chandelier)', t,
     cam([X1 + 6.0, 9.0, -8.0], [X1 - 12.0, 8.0, 4.0]), cam([X1 + 4.0, 9.6, -2.0], [X1 - 12.0, 9.0, 8.0]), fov=(62, 58), ease='linear')
t = S(58)
pplace(t, 'cdoor', [X1 - 1.9, 0.2, 14.75], yaw=0)
place(t, 'holloway', X1 + 3.0, 12.0, 0, h=0.0); face(t, 'holloway', 'smile')
place(t, 'ren', X1 - 0.4, 6.0, 0, h=0.0); face(t, 'ren', 'scared')
to_ = S(58, 0.25)
limb(to_, 'cdoor', 'door', [0, 100, 0], d=1.0); fx(to_, 'creak')
tb_ = W(58, 'believe')
face(tb_ - 0.2, 'ren', 'shock')
shot('S58 when she opened the basement door (over Ren\'s shoulder: KEEP COLD, the door swings, blue light)', t,
     cam([X1 - 0.8, 6.0, -2.0], [X1 - 0.6, 4.4, 14.7]), cam([X1 - 0.6, 5.6, 0.0], [X1 - 0.6, 4.2, 14.7]), fov=(56, 50), ease='in')
shot('S58b ...I couldn\'t believe it (Ren\'s jaw drops: snap in)', tb_ - 0.25,
     cam(front_cam(X1 - 0.4, 6.0, 0, 4.0, 4.2), A('ren', 4.2)), cam(front_cam(X1 - 0.4, 6.0, 0, 3.2, 4.2), A('ren', 4.2)), fov=(44, 38), ease='snap')

# ---------------------------------------------------------------- 59-61. Snowmen. Hundreds of them. Skating, playing cards, hats from fifty years ago.
t = S(59)
for who in ('ren', 'holloway'):
    place(t, who, *OFF, 0)
hide(t, 'cdoor'); hide(t, 'lumpy')
for j, (x, z, sc, m, rink, yw) in enumerate(CELLAR_SM):
    pplace(t, f'c{j}', [x, 0.5 if rink else 0.2, z], yaw=yw, scale=sc)
    if rink:
        x2, z2 = x + 6.0 * math.cos(math.radians(yw)), z + 6.0 * math.sin(math.radians(yw))
        x2, z2 = min(max(x2, X3 - 24), X3 + 6), min(max(z2, -18), 18)
        pmove(t, f'c{j}', [x2, 0.5, z2], END - t, yaw=yw + 90, ease='linear')
for j in range(3):
    a = (45, 135, 225)[j]
    pplace(t, f'card{j}', [X3 + 20 + 3.6 * math.cos(math.radians(a)), 1.55, -6 + 3.6 * math.sin(math.radians(a))], yaw=yaw_to(X3 + 20 + 3.6 * math.cos(math.radians(a)), -6 + 3.6 * math.sin(math.radians(a)), X3 + 20, -6), scale=0.5)
pplace(t, 'cards2', [X3 + 20, 2.76, -6], yaw=0)
pplace(t, 'barth', [X3 + 28.0, 0.25, -22.0], yaw=yaw_to(X3 + 28, -22, X3 + 31, 2))
fx(t, 'sting'); fx(t + 0.3, 'magic')
shot('S59 Snowmen. (from the top of the stairs: the basement opens up below, blue and white)', t - 0.05,
     cam([X3 + 32.0, 15.0, 24.0], [X3 + 10.0, 4.0, 4.0]), cam([X3 + 31.0, 13.6, 22.0], [X3 - 4.0, 1.0, 0.0]), fov=(62, 66), ease='out')
t = S(60)
shot('S60 Hundreds of them. (crane up and back: the rink crowded with snowmen)', t,
     cam([X3 - 2.0, 9.0, 24.0], [X3 - 10.0, 1.0, 0.0]), cam([X3 + 4.0, 14.6, 26.0], [X3 - 12.0, 0.0, -2.0]), fov=(66, 70), ease='inout')
t = S(61)
tc_, th_ = W(61, 'playing'), W(61, 'wearing')
fx(t, 'whoosh'); fx(tc_, 'clink') if False else fx(tc_, 'flutter')
shot('S61 skating (low on the ice: snowmen gliding past)', t,
     cam([X3 + 10.0, 2.6, 1.0], [X3 - 20.0, 1.4, 0.0]), cam([X3 + 10.0, 2.6, -2.0], [X3 - 20.0, 1.4, -2.0]), fov=(58, 54), ease='linear')
shot('S61b playing cards (the card table, a laughing snowman with a hand of cards)', tc_ - 0.05,
     cam([X3 + 24.4, 4.0, -10.4], [X3 + 20.0, 2.4, -6.0]), cam([X3 + 23.8, 3.6, -9.8], [X3 + 20.0, 2.4, -6.0]), fov=(58, 52), ease='inout')
shot('S61c wearing hats from fifty years ago (along the hat racks: top hats, bowlers, a cloche)', th_ - 0.05,
     cam([X3 + 28.0, 6.6, -16.0], [X3 + 35.0, 6.4, -6.0]), cam([X3 + 28.0, 6.6, -12.0], [X3 + 35.0, 6.4, 2.0]), fov=(52, 48), ease='linear')

# ---------------------------------------------------------------- 62-63. "Every Melting Day, they find their way to me. And I keep them cold until next winter."
t = S(62)
place(t, 'holloway', X3 + 12.0, 12.0, 210, h=0.0); face(t, 'holloway', 'happy'); anim(t, 'holloway', 'hand_out', E(62) - t + 0.4)
place(t, 'ren', X3 + 15.8, 10.8, 240, h=0.0); face(t, 'ren', 'shock')
pplace(t, 'lumpy', [X3 + 18.0, 0.2, 6.0], yaw=240); model(t, 'lumpy', 'lumpy_melt2_shock')

shot('S62 "Every Melting Day, they find their way to me." (Mrs. Holloway, warm now, the snowmen behind her)', t,
     cam(front_cam(X3 + 12.0, 12.0, 210, 7.0, 4.6, side=-1.4), A('holloway', 4.6)),
     cam(front_cam(X3 + 12.0, 12.0, 210, 5.8, 4.6, side=-1.0), A('holloway', 4.6)), fov=(50, 46), ease='in')
t = S(63)
place(t, 'holloway', X3 - 28.2, -11.6, 270, h=0.0); place(t, 'ren', *OFF, 0); hide(t, 'lumpy'); anim(t, 'holloway', 'tap', E(63) - t + 0.4); face(t, 'holloway', 'smile')
shot('S63 "And I keep them cold until next winter." (she pats a humming chest freezer)', t,
     cam([X3 - 21.6, 5.0, -7.0], [X3 - 29.0, 3.6, -11.6]), cam([X3 - 22.4, 4.6, -7.8], [X3 - 29.0, 3.6, -11.6]), fov=(58, 52), ease='inout')
fx(t, 'hum') if False else fx(t + 0.3, 'rumble')

# ---------------------------------------------------------------- 64-68. One in the corner waved: Bartholomew
t = S(64)
place(t, 'holloway', *OFF, 0)
place(t, 'ren', X3 + 22.4, -15.6, yaw_to(X3 + 22.4, -15.6, X3 + 28.0, -22.0), h=0.0); face(t, 'ren', 'shock')
pplace(t, 'barth', [X3 + 28.0, 0.25, -22.0], yaw=yaw_to(X3 + 28.0, -22.0, X3 + 22.4, -15.6))
limb(t + 0.1, 'barth', 'armL', [0, 0, 40], d=0.25); limb(t + 0.35, 'barth', 'armL', [0, 0, 10], d=0.25); limb(t + 0.6, 'barth', 'armL', [0, 0, 40], d=0.25)
model(t, 'barth', 'barth_happy')
shot('S64 one in the corner waved (across the room: a tiny figure in the corner lamp light waves)', t,
     cam([X3 + 18.0, 6.0, -19.6], [X3 + 27.0, 1.4, -21.6]), cam([X3 + 18.8, 5.2, -19.8], [X3 + 27.2, 1.4, -21.6]), fov=(58, 50), ease='in')
t = S(65)
shot('S65 a tiny old snowman in a red scarf (low and close: Bartholomew, cane, glasses, cap)', t,
     cam([X3 + 25.6, 1.6, -18.8], [X3 + 28.0, 1.4, -22.0]), cam([X3 + 26.2, 1.7, -19.6], [X3 + 28.0, 1.5, -22.0]), fov=(46, 40), ease='in')
t = S(66)
place(t, 'ren', X3 + 20.4, -15.0, 135, h=0.0)
place(t, 'holloway', X3 + 25.2, -20.4, yaw_to(X3 + 25.2, -20.4, X3 + 27.0, -12.6), h=0.0); face(t, 'holloway', 'happy'); anim(t, 'holloway', 'hand_out', E(66) - t + 0.4)
shot('S66 "That\'s Bartholomew." (she kneels beside him, proud)', t,
     cam([X3 + 27.0, 4.0, -12.6], [X3 + 26.4, 2.8, -21.0]), cam([X3 + 27.0, 3.8, -13.6], [X3 + 26.4, 2.8, -21.0]), fov=(60, 54), ease='inout')
t = S(67)
shot('S67 "I built him when I was seven." (the 1970 snapshot on her hall wall: the little girl and her snowman)', t,
     cam([X1 - W1 / 2 + 3.6 if False else X1 - 13.0 + 3.4, 7.6, -10.0], [X1 - 13.0, 7.6, -10.0]), cam([X1 - 13.0 + 2.8, 7.6, -10.0], [X1 - 13.0, 7.6, -10.0]), fov=(42, 38), ease='in')
light(t, 'icein')
t = S(68)
model(t, 'barth', 'barth_laugh'); limb(t + 0.1, 'barth', 'head', [12, 0, 0], d=0.3); limb(t + 0.5, 'barth', 'head', [0, 0, 0], d=0.3)
fx(t + 0.2, 'laugh')
shot('S68 "He\'s sixty-three now." (Bartholomew chuckles and tips his cap)', t,
     cam([X3 + 28.2, 1.6, -19.6], [X3 + 28.0, 1.6, -22.0]), cam([X3 + 28.1, 1.6, -20.0], [X3 + 28.0, 1.6, -22.0]), fov=(40, 36), ease='in')

# ---------------------------------------------------------------- 69-71. I asked her why she never told anyone. She just shrugged. "Nobody ever asked."
t = S(69)
place(t, 'holloway', X3 + 25.0, -19.4, 90, h=0.0); face(t, 'holloway', 'smile')
place(t, 'ren', X3 + 21.0, -19.4, 270, h=0.0); face(t, 'ren', 'neutral'); anim(t, 'ren', 'hand_out', E(69) - t + 0.3)
shot('S69 I asked her why she never told anyone (two-shot, side on)', t,
     cam([X3 + 23.0, 4.8, -7.6], [X3 + 23.0, 3.8, -19.4]), cam([X3 + 23.0, 4.6, -8.6], [X3 + 23.0, 3.8, -19.4]), fov=(58, 54), ease='inout')
t = S(70)
anim(t, 'holloway', 'shrug', 1.4); face(t, 'holloway', 'neutral')
shot('S70 she just shrugged (on her)', t,
     cam([X3 + 22.0, 4.8, -15.6], A('holloway', 4.6)), cam([X3 + 22.4, 4.8, -16.2], A('holloway', 4.6)), fov=(48, 44), ease='in')
t = S(71)
face(t, 'holloway', 'smile')
shot('S71 "Nobody ever asked." (close, a small sad smile)', t,
     cam([X3 + 22.6, 5.0, -16.6], A('holloway', 4.9)), cam([X3 + 23.0, 5.0, -17.0], A('holloway', 4.9)), fov=(42, 38), ease='in')

# ---------------------------------------------------------------- 72-75. the whole street came; Tess's wagon; Mr. Patel carrying his, asleep; Lumpy got a new arm
t = S(72)
light(t, 'thaw')
for who in ('holloway', 'ren'):
    place(t, who, *OFF, 0)
hide(t, 'barth'); hide(t, 'cards2')
for j in range(len(CELLAR_SM)):
    hide(t, f'c{j}')
for j in range(3):
    hide(t, f'card{j}')
for j in range(8):
    hide(t, f'trail{j}'); hide(t, f'wet{j}')
place(t, 'n1', -24.0, -9.0, 140, h=0.0); walk(t + 0.1, 'n1', -21.0, 9.0, 5.0); face(t, 'n1', 'happy')
place(t, 'n2', -6.0, -9.6, 200, h=0.0); walk(t + 0.1, 'n2', -11.0, 9.0, 5.0); face(t, 'n2', 'happy')
place(t, 'kid1', -14.6, -11.0, 180, h=0.0); walk(t + 0.1, 'kid1', -16.0, 9.0, 6.0); face(t, 'kid1', 'laugh')
pplace(t, 'st3', [-2.4, 0.2, -9.0], yaw=180, scale=0.45); pmove(t + 0.1, 'st3', [-6.4, 0.2, 7.6], 3.2, yaw=200, stomp=0.15, freq=2.4)
fx(t + 0.2, 'cheer')
shot('S72 that afternoon, the whole street came (high: neighbours and snowmen crossing toward her house)', t,
     cam([2.0, 17.0, -19.0], [-13.0, 0.0, 6.0]), cam([1.0, 15.0, -18.0], [-13.0, 0.0, 8.0]), fov=(62, 58), ease='inout')
t = S(73)
for who in ('n1', 'n2', 'kid1'):
    place(t, who, *OFF, 0)
hide(t, 'st3')
place(t, 'tess', -29.1, -11.9, 270, h=0.0); walk(t + 0.1, 'tess', -19.1, -11.9, 3.2); face(t, 'tess', 'happy'); anim(t, 'tess', 'hold_side', E(73) - t + 0.5)
pplace(t, 'wagon', [-34.6, 0.2, -10.6], yaw=270); pmove(t + 0.1, 'wagon', [-24.6, 0.2, -10.6], (10.0 / 3.2), yaw=270)
pplace(t, 'police', [-34.6, 1.7, -10.6], yaw=270, scale=0.32); pmove(t + 0.1, 'police', [-24.6, 1.7, -10.6], (10.0 / 3.2), yaw=270)
model(t, 'police', 'police_happy')
for wl in ('wFL', 'wFR', 'wBL', 'wBR'):
    limb(t + 0.1, 'wagon', wl, [1150, 0, 0], d=10.0 / 3.2, ease='linear')
fx(t + 0.2, 'squeak')
shot('S73 Tess pulled her snowman over in a wagon (tracking beside her, the wheels turning)', t,
     cam([-28.0, 4.4, -1.4], [-30.6, 2.4, -11.0]), cam([-18.0, 4.4, -1.4], [-20.6, 2.4, -11.0]), fov=(62, 58), ease='linear')
t = S(74)
place(t, 'tess', *OFF, 0); hide(t, 'wagon'); hide(t, 'police')
place(t, 'patel', 22.0, -10.4, 270, h=0.0); walk(t + 0.1, 'patel', 14.0, -10.4, 2.6); face(t, 'patel', 'smile'); anim(t, 'patel', 'carry', E(74) - t + 0.6, arms=True)
attach(t, 'robe', 'patel', 'chest', (0, -1.3, -1.25), scale=0.34)
model(t, 'robe', 'robe_sleep'); limb(t, 'robe', 'head', [18, 0, 12], d=0.01); limb(t, 'robe', 'armR', [0, 0, 0], d=0.01)
fx(t + 0.5, 'snore')
shot('S74 Mr. Patel carried his, still asleep (he plods along cradling the snoring snowman)', t,
     cam([8.0, 4.4, -6.4], A('patel', 3.8)), cam([9.0, 4.4, -6.8], A('patel', 3.8)), fov=(56, 52), ease='linear')
t = S(75)
light(t, 'icein')
place(t, 'patel', *OFF, 0); hide(t, 'robe')
pplace(t, 'lumpy', [X3 + 24.0, 0.2, 10.0], yaw=180); model(t, 'lumpy', 'lumpy_happy')
place(t, 'ren', X3 + 19.6, 9.0, yaw_to(X3 + 19.6, 9.0, X3 + 24.0, 10.0), h=0.0); face(t, 'ren', 'happy'); anim(t, 'ren', 'hand_out', 1.4)
tn = S(75, 0.5)
limb(tn, 'lumpy', 'armR', [0, 0, 50], d=0.3); limb(tn + 0.3, 'lumpy', 'armR', [0, 0, 10], d=0.3); limb(tn + 0.6, 'lumpy', 'armR', [0, 0, 50], d=0.3)
fx(tn, 'sparkle'); sparkle(tn, [X3 + 25.0, 3.0, 10.0], n=16, color=[0.8, 0.9, 1.0])
shot('S75 Lumpy got a new arm (in the freezer basement, frozen solid again, he waves it at Ren)', t,
     cam([X3 + 22.4, 4.4, 21.0], [X3 + 22.6, 3.0, 11.0]), cam([X3 + 22.4, 4.2, 20.0], [X3 + 22.6, 3.0, 11.0]), fov=(60, 54), ease='inout')

# ---------------------------------------------------------------- 76-79. on Melting Day nobody cries; we walk our snowmen across the street; Mom was wrong; not everything says goodbye
t = S(76)
light(t, 'thaw')
place(t, 'ren', *OFF, 0); hide(t, 'lumpy')
place(t, 'kid2', -22.0, -9.4, 140, h=0.0); walk(t + 0.1, 'kid2', -18.0, -1.0, 4.0); face(t, 'kid2', 'laugh')
place(t, 'kid3', -9.0, -10.0, 220, h=0.0); walk(t + 0.1, 'kid3', -12.0, -1.0, 4.0); face(t, 'kid3', 'happy')
pplace(t, 'st4', [-24.6, 0.2, -9.0], yaw=180, scale=0.4); pmove(t + 0.1, 'st4', [-20.6, 0.2, -0.6], 2.8, yaw=200, stomp=0.12, freq=2.6)
pplace(t, 'st5', [-6.6, 0.2, -9.6], yaw=180, scale=0.4); pmove(t + 0.1, 'st5', [-9.6, 0.2, -0.6], 2.8, yaw=150, stomp=0.12, freq=2.6)
fx(t + 0.2, 'laugh')
shot('S76 now on Melting Day, nobody cries (kids laughing, little snowmen hopping along beside them)', t,
     cam([-15.0, 5.6, 15.0], [-15.0, 2.0, -4.0]), cam([-15.0, 5.2, 13.6], [-15.0, 2.0, -3.0]), fov=(70, 66), ease='inout')
t = S(77)
for who in ('kid2', 'kid3'):
    place(t, who, *OFF, 0)
hide(t, 'st4'); hide(t, 'st5')
place(t, 'ren', -16.8, -11.0, 180, h=0.0); walk(t + 0.1, 'ren', -16.8, 12.0, 4.0); face(t, 'ren', 'happy')
pplace(t, 'lumpy', [-12.6, 0.2, -11.0], yaw=180); model(t, 'lumpy', 'lumpy_happy'); limb(t, 'lumpy', 'head', [0, 0, 0], d=0.01); limb(t, 'lumpy', 'armL', [0, 0, 0], d=0.01); pmove(t + 0.1, 'lumpy', [-12.6, 0.2, 12.0], 23.0 / 4.0, yaw=180, stomp=0.2, freq=2.4)
place(t, 'tess', -21.6, -11.4, 180, h=0.0); walk(t + 0.1, 'tess', -21.6, 11.0, 4.0); face(t, 'tess', 'happy')
shot('S77 we just walk our snowmen across the street (behind them: Ren, Lumpy and Tess crossing to her door)', t,
     cam([-15.0, 4.6, -20.0], [-15.0, 3.0, 4.0]), cam([-15.0, 4.6, -16.0], [-15.0, 3.4, 10.0]), fov=(60, 54), ease='linear')
t = S(78)
place(t, 'mom', REN_DOOR, -17.4, 180, h=0.0); face(t, 'mom', 'happy'); attach(t, 'mug', 'mom', 'rhand', (0, -0.9, -0.3))
shot('S78 Mom was wrong (Mom on the porch with her cocoa, smiling)', t,
     cam(front_cam(REN_DOOR, -17.4, 180, 6.0, 4.6, side=0.6), A('mom', 4.0)), cam(front_cam(REN_DOOR, -17.4, 180, 5.0, 4.6, side=0.4), A('mom', 4.0)), fov=(46, 42), ease='in')
t = S(79)
light(t, 'icein')
for who in ('ren', 'tess', 'mom'):
    place(t, who, *OFF, 0)
hide(t, 'mug')
pplace(t, 'lumpy', [X3 + 24.0, 0.2, 10.0], yaw=0); model(t, 'lumpy', 'lumpy_happy'); limb(t, 'lumpy', 'head', [0, 0, 0], d=0.01)
pplace(t, 'barth', [X3 + 21.0, 0.2, 10.4], yaw=10); model(t, 'barth', 'barth_happy')
place(t, 'ren', X3 + 28.6, 10.6, 0, h=0.0); face(t, 'ren', 'happy'); anim(t, 'ren', 'wave', E(79) - t + 0.4)
limb(t + 0.2, 'lumpy', 'armR', [0, 0, 50], d=0.3); limb(t + 0.5, 'lumpy', 'armR', [0, 0, 10], d=0.3)
limb(t + 0.4, 'barth', 'armL', [0, 0, 40], d=0.25); limb(t + 0.7, 'barth', 'armL', [0, 0, 10], d=0.25)
for j, (x, z, sc, m, rink, yw) in enumerate(CELLAR_SM[:14]):
    pplace(t, f'c{j}', [x, 0.5 if rink else 0.2, z], yaw=yw, scale=sc)
shot('S79 not everything made of snow says goodbye (pull back from Ren, Lumpy and Bartholomew waving, the rink behind)', t,
     cam([X3 + 24.2, 4.0, 1.6], [X3 + 24.2, 3.0, 10.4]), cam([X3 + 23.8, 6.4, -6.0], [X3 + 23.8, 3.0, 10.4]), fov=(60, 64), ease='inout')

# ---------------------------------------------------------------- 80. this morning, Mrs. Holloway ordered three more freezers
t = S(80)
light(t, 'winter')
place(t, 'ren', *OFF, 0)
for j in range(14):
    hide(t, f'c{j}')
hide(t, 'lumpy'); hide(t, 'barth')
pplace(t, 'boxes', [-5.0, 0.02, 16.0], yaw=0)
pplace(t, 'hdoor', [-17.26, 0.8, 26.85], yaw=0); limb(t, 'hdoor', 'door', [0, -100, 0], d=0.01)
place(t, 'holloway', -10.9, 16.6, 0, h=0.0); face(t, 'holloway', 'happy'); anim(t, 'holloway', 'cheer', END - t)
tf_ = W(80, 'freezers.'.strip('.'))
fx(tf_, 'ding'); fx(tf_ + 0.3, 'laugh')
shot('S80 but this morning, Mrs. Holloway ordered (her porch, a delivery pallet)', t,
     cam([-9.4, 5.2, 7.6], A('holloway', 4.4)), cam([-9.8, 5.0, 9.0], A('holloway', 4.4)), fov=(54, 48), ease='inout')
shot('S80b ...three more freezers (snap: the stacked ARCTIC KING boxes, her cheering behind)', tf_ - 0.1,
     cam([-6.9, 4.4, 5.0], [-6.9, 4.0, 16.0]), cam([-6.9, 4.8, 1.6], [-6.9, 4.0, 16.0]), fov=(56, 62), ease='snap')
kick(tf_, 0.12, 0.25)

# ---------------------------------------------------------------- lip sync spans
for who, (a, b) in zip(SPEAKERS, talk_spans):
    act(a - 0.15, 'talk', actor=who, d=round(b - a + 0.15, 3))

# ---------------------------------------------------------------- camera polish: nothing sits still
for s_ in shots:
    if isinstance(s_['to']['look'], dict) and 'actor' in s_['to']['look']:
        s_['fov'] = [max(s_['fov'][0], 38), max(s_['fov'][1], 32)]
for k_, s_ in enumerate(sorted(shots, key=lambda q: q['t'])):
    if not any(x in s_ for x in ('orbit', 'hand', 'roll')):
        if isinstance(s_['to']['look'], dict):
            s_['orbit'] = 6 if k_ % 2 else -6
        else:
            s_['hand'] = 0.025

KICK = {'sting': (0.1, 0.35), 'thud': (0.1, 0.25), 'thunk': (0.08, 0.2)}
for e in sfx:
    if e['name'] in KICK:
        amp, d = KICK[e['name']]
        actions.append({'t': e['t'], 'a': 'camkick', 'amp': amp, 'd': d})

# poses end when the actor moves to a new place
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
for k_, s in enumerate(shots):
    nxt = shots[k_ + 1]['t'] if k_ + 1 < len(shots) else END
    s['d'] = round(max(0.3, nxt - s['t']), 3)
for p_ in props.values():
    p_.pop('_note', None)

base = json.load(open(os.path.join(ROOT, 'stories', '03_last_words', 'story.json')))
look = dict(base['look'])
look.update(sunDir=[-0.35, 0.85, 0.3], grade='saturate(1.08) contrast(1.08)')
story = {
    'id': '10_snowmen',
    'title': 'In This World, Snowmen Come Alive on the First Night of Winter ☃️',
    'duration': round(END, 2),
    'fps': 30,
    'map': 'snow_town',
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
