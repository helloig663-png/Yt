"""Build stories/06_memory_pawn/story.json from the approved narration + a shot/action plan.

Timing here is estimated (Adam sped up ~1.3x is about 3.9 words/s). Once the real voiceover arrives, tools/retime_to_vo.py
warps every shot/action/sfx to the voice and sets exact word captions.
Map: shared/maps/memory_town.json (tools/gen_map_memory.py; its docstring lists the key spots).
usage: python3 stories/06_memory_pawn/build_story.py
"""
import copy
import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
cast = json.load(open(os.path.join(HERE, 'cast_actors.json')))
NARR = open(os.path.join(HERE, 'narration.txt')).read().strip()

# ---------------------------------------------------------------- timing estimate
sentences = re.findall(r'(?:\.\.\.|Mr\.|[^.?!])+[.?!]+"?\s*', NARR + ' ')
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
        if re.search(r'[.?!]"?$', w) and w != 'Mr.':
            t += 0.28
        elif w.endswith(',') or w.endswith(':'):
            t += 0.12
    sent_t.append((st, t))
END = t + 0.8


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


def W(phrase, word, nth=0):
    si = find(phrase)
    k = 0
    for (wi_s, w, tt) in word_t:
        if wi_s == si and re.sub(r"[^\w']", '', w).lower() == word.lower():
            if k == nth:
                return tt
            k += 1
    raise KeyError(word)


# ---------------------------------------------------------------- captions (chunks <= 4 words; key words yellow, danger red)
KEY = {'memories', 'memory', 'Gus', "Gus's", 'pawn', 'jars', 'jar', 'light', 'Happy', 'gold', 'Sad', 'blue', 'Scary', 'red',
       'everybody', 'baker', 'wedding', 'truck', 'wife', 'morning', 'Kids', 'five', 'bucks', 'beach', 'grandma', 'knee', 'limps',
       'rule', 'Never', 'shatters', 'forever', 'forget', 'Me', 'best', 'friend', 'Mia', 'seat', 'Weird', 'Friday', 'froze',
       'brighter', 'tag', 'REN', 'Best', 'hundred', 'dollars', 'Vale', 'richest', 'thirty', 'smile', 'cane', "o'clock", 'two',
       'hours', 'piggy', 'Thirty-seven', 'lemonade', 'Nine', 'thirty', 'fifty-nine', 'cash', 'again', 'Golden', 'double', 'sale',
       'me', 'treehouse', 'lunch', 'Six', 'years', 'winter', 'hospital', 'crying', 'surgery', 'save', 'knew', 'window', 'showed',
       'Mia!', 'confused', 'know', 'every', 'day', 'Except', 'Someday', 'wrong', 'Four', 'three', 'Five'}
RED = {'shatters', 'gone', 'forever', 'froze', 'smashed', 'crying', 'surgery', 'Never', 'cane', 'double'}
chunks, cur = [], []
for (si, w, tt) in word_t:
    clean = re.sub(r"[^\w'!-]", '', w).rstrip('!')
    cur.append(('{r}' if clean in RED else '{y}' if clean in KEY else '') + w)
    if len(cur) == 1:
        c_t = tt
    if len(cur) >= 3 or re.search(r'[.?!,":]$', w):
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


def add3(a, b):
    return [round(a[i] + b[i], 3) for i in range(3)]


def front_cam(x, z, yaw, dist, ch, side=0.0):
    """a camera in front of someone standing at (x, z) facing yaw; side > 0 = to their right"""
    f, r = fwd(yaw), rgt(yaw)
    dist = max(dist, 5.6)          # 9:16 is narrow: never closer than head-and-shoulders
    return [round(x + f[0] * dist + r[0] * side, 3), ch, round(z + f[1] * dist + r[1] * side, 3)]


shots = []


def shot(name, t0, frm, to, fov=(48, 44), ease='inout', shake=None, **fx):
    s = {'id': name, 't': round(t0, 3), 'ease': ease, 'fov': list(fov), 'from': frm, 'to': to}
    if shake:
        s['shake'] = shake
    s.update(fx)
    shots.append(s)


def cam(pos, look):
    return {'pos': [round(v, 3) for v in pos], 'look': look if isinstance(look, dict) else [round(v, 3) for v in look]}


def A(actor, y=4.5):
    return {'actor': actor, 'y': y}


def PR(prop, y=0):
    return {'prop': prop, 'y': y}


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


def walk(t, who, x, z, speed, h=None, yaw=None):
    kw = {'to': [round(x, 3), round(z, 3)], 'speed': speed}
    if h is not None:
        kw['h'] = h
    if yaw is not None:
        kw['yaw'] = yaw
    act(t, 'walk', actor=who, **kw)


def Pp(t, a, prop, **kw):
    e = {'t': round(t, 3), 'a': a, 'prop': prop}
    e.update(kw)
    actions.append(e)


def pplace(t, prop, pos, yaw=0, scale=None, show=True):
    kw = {'pos': [round(v, 3) for v in pos], 'yaw': yaw}
    if scale is not None:
        kw['scale'] = scale
    Pp(t - 0.02, 'place', prop, **kw)
    if show:
        Pp(t, 'show', prop)


def model(t, prop, m):
    Pp(t, 'model', prop, model=m)


def limb(t, prop, name, r, d=0.3, ease='inout'):
    Pp(t, 'limb', prop, limb=name, rot=list(r), d=d, ease=ease)


sfx = []


def fx(t, name):
    sfx.append({'t': round(t, 3), 'name': name})


def light(t, preset, d=0.01):
    act(t, 'light', preset=preset, d=d)


def sparkle(t, at, n=18, radius=0.6, color=None, d=0.9):
    kw = {'color': color} if color else {}
    act(t, 'fx', kind='sparkle', at=at, d=d, n=n, radius=radius, **kw)


def motes(t, at, d=1.4, n=36, radius=0.6, size=0.7, color=None):
    kw = {'color': color} if color else {}
    act(t, 'fx', kind='motes', at=at, d=d, n=n, radius=radius, size=size, **kw)


def stream(t, frm, to, d=1.6, n=60, color=None, arc=1.2, size=1.0):
    """a ribbon of memory light from frm (a head) into to (a jar)"""
    kw = {'color': color} if color else {}
    act(t, 'fx', kind='stream', at=frm, to=to, d=d, n=n, arc=arc, size=size, travel=0.8, **kw)


def clock(t, hh, mm, d=0.01):
    """the shop clock: the minute hand turns 6 deg/minute (clockwise = negative z), the hour hand 30 deg/hour"""
    limb(t, 'clock', 'min', [0, 0, mm * 6], d=d)          # positive = clockwise as seen from the front
    limb(t, 'clock', 'hour', [0, 0, (hh % 12) * 30 + mm * 0.5], d=d)


def bell(t):
    """the door knocks the bell: it swings and jingles"""
    for k, a in enumerate((28, -22, 14, -8, 0)):
        limb(t + k * 0.12, 'bell', 'bell', [a, 0, 0], d=0.12)
    fx(t, 'shopbell')


def door(t, which='door_in', hold=1.3, deg=-100):
    """open a shop door on its hinges (into the shop), hold it, let it swing shut; the inside one rings the bell"""
    fx(t, 'door')
    limb(t, which, 'door', [0, deg, 0], d=0.4, ease='out')
    limb(t + 0.4 + hold, which, 'door', [0, 0, 0], d=0.6, ease='inout')
    if which == 'door_in':
        bell(t + 0.12)
    else:
        fx(t + 0.12, 'shopbell')


OFF = [600, 600]
GOLD, BLUE, WHITE = [1.0, 0.82, 0.35], [0.4, 0.7, 1.0], [1.0, 0.95, 0.75]

# ---------------------------------------------------------------- places (see tools/gen_map_memory.py)
X0, X1, X2, X3 = 420.0, 560.0, 700.0, 840.0
WIN_JAR_OUT = [75.0, 3.04, -23.3]      # on its red cushion         # Ren's jar on the window pedestal, seen from the street
DOOR_OUT = (88.0, -21.0)
WIN_JAR_IN = [X0 + 8.0, 3.34, -11.4]               # the same jar seen from inside the shop
DOOR_IN = (X0 - 9.0, -13.0)
GUS = (X0, 6.9)                                   # Gus behind the counter (yaw 0 faces the customers)
CTR = 3.9                                         # counter top y
CLOCK = [X0 + 9.5, 12.2, 12.85]
RULE = [X0, 11.2, 12.7]
BELL = [X0 - 9.0, 9.0, -12.6]
TX, TZ = 250.0, -40.0                              # treehouse
PX, PZ = 236.0, -22.0                              # picnic table

# ---------------------------------------------------------------- actors
actors = {k: copy.deepcopy(v) for k, v in cast.items()}
gown = copy.deepcopy(cast['mia'])
gown.update({'name': 'Mia (hospital)', 'layers': [], 'face': 'sad',
             'shirt': {'style': 'long', 'color': [170, 206, 232], 'color2': [250, 250, 250], 'pattern': 'polka'},
             'pants': {'style': 'pants', 'color': [170, 206, 232], 'color2': [250, 250, 250], 'pattern': 'polka'}, 'shoes': [230, 230, 236]})
actors['mia_gown'] = gown
extras = {
    'kid1': {"name": "Kid", "skin": [228, 180, 140], "faceStyle": "anime", "face": "smile", "hair": "short", "hairColor": [200, 120, 50],
             "shirt": {"style": "hoodie", "color": [60, 170, 120], "patch": {"kind": "star", "color": [255, 255, 255], "x": 0.5, "y": 0.45}},
             "pants": {"style": "jeans", "color": [70, 80, 110]}, "shoes": [240, 240, 240]},
    'kid2': {"name": "Kid", "skin": [110, 70, 50], "faceStyle": "lashes", "face": "smile", "hair": "pigtails", "hairColor": [30, 22, 20],
             "shirt": {"style": "tee", "color": [250, 170, 200], "color2": [255, 255, 255], "pattern": "polka", "collar": [255, 255, 255]},
             "pants": {"style": "skirt", "color": [90, 80, 160], "socks": [255, 255, 255]}, "shoes": [250, 120, 160]},
    'kid3': {"name": "Kid", "skin": [196, 140, 100], "faceStyle": "smug", "face": "smile", "hair": "cap", "hairColor": [60, 40, 30], "hatColor": [220, 50, 50],
             "shirt": {"style": "tee", "color": [250, 210, 70], "vest": {"color": [60, 90, 170]}},
             "pants": {"style": "shorts", "color": [120, 100, 80], "socks": [250, 250, 250]}, "shoes": [40, 40, 44]},
    'kid4': {"name": "Kid", "skin": [240, 205, 180], "faceStyle": "sparkle", "face": "smile", "hair": "beanie", "hairColor": [230, 200, 120], "hatColor": [70, 90, 200],
             "shirt": {"style": "long", "color": [230, 90, 70], "pattern": "stripes", "color2": [250, 250, 250]},
             "pants": {"style": "jeans", "color": [60, 70, 100]}, "shoes": [250, 250, 250]},
    'npc1': {"name": "Customer", "skin": [196, 150, 110], "faceStyle": "confident", "face": "smile", "hair": "cap", "hairColor": [50, 40, 30], "hatColor": [60, 110, 70],
             "shirt": {"style": "long", "color": [200, 90, 60], "pattern": "plaid", "color2": [60, 40, 30]},
             "pants": {"style": "jeans", "color": [70, 90, 130]}, "shoes": [90, 60, 40]},
    'npc2': {"name": "Customer", "skin": [150, 100, 70], "faceStyle": "lashes", "face": "smile", "hair": "ponytail", "hairColor": [40, 28, 22],
             "shirt": {"style": "tee", "color": [120, 80, 170]}, "pants": {"style": "pants", "color": [40, 40, 50]}, "shoes": [240, 240, 240]},
}
sys_path = os.path.join(ROOT, 'tools')
import sys
sys.path.insert(0, sys_path)
from layers import coat, sleeves, buttons, skirt   # noqa: E402
extras['npc1']['layers'] = coat([70, 90, 60], length=1.9, open_w=0.6) + sleeves([70, 90, 60], 1.75, cuff=[50, 70, 46])
extras['npc2']['layers'] = coat({'color': [240, 200, 90], 'pattern': 'knitfine'}, length=1.7, open_w=0.7) + sleeves({'color': [240, 200, 90], 'pattern': 'knitfine'}, 1.6)
extras['kid2']['layers'] = skirt({'color': [90, 80, 160], 'pattern': 'none'}, length=0.85)
extras['kid2']['armSpread'] = 0.16
extras['kid4']['layers'] = coat([40, 60, 120], length=1.9, open_w=0.5) + sleeves([40, 60, 120], 1.7, cuff=[240, 240, 240])
actors.update(extras)
actors['gus']['scale'] = 1.12     # a grown-up: a little taller than the kids
for k in actors:
    actors[k]['start'] = [OFF[0], OFF[1], 0]
    actors[k]['face'] = actors[k].get('face', 'smile')
    actors[k]['num'] = None

# ---------------------------------------------------------------- props
JG = {'color': [255, 196, 60], 'i': 5, 'r': 7}
props = {
    'sign': {'model': 'shop_sign', 'pos': [84.0, 12.2, -21.6], 'yaw': 180},
    'jar_win': {'model': 'jar_ren', 'pos': WIN_JAR_OUT, 'yaw': 180, 'glow': {**JG, 'i': 8, 'halo': 2.2}},
    'jar_ren': {'model': 'jar_ren', 'pos': WIN_JAR_IN, 'yaw': 180, 'glow': {**JG, 'i': 8, 'halo': 2.2}},
    'rule': {'model': 'rule_sign', 'pos': RULE, 'yaw': 0},
    'door_in': {'model': 'shop_door', 'pos': [X0 - 11.0, 0.2, -13.3], 'yaw': 0},
    'door_out': {'model': 'shop_door', 'pos': [90.0, 0.2, -22.25], 'yaw': 180},
    'clock': {'model': 'wall_clock', 'pos': CLOCK, 'yaw': 0},
    'bell': {'model': 'door_bell', 'pos': BELL, 'yaw': 180},
    'jar_g': {'model': 'jar_gold', 'visible': False, 'glow': {'color': [255, 196, 60], 'i': 5, 'r': 6}},
    'jar_b': {'model': 'jar_blue', 'visible': False, 'glow': {'color': [70, 150, 255], 'i': 5, 'r': 6}},
    'jar_r': {'model': 'jar_red', 'visible': False, 'glow': {'color': [240, 50, 50], 'i': 5, 'r': 6}},
    'jar_x': {'model': 'jar_empty', 'visible': False, 'glow': {'color': [255, 236, 170], 'i': 0, 'halo': 0}},
    'jar_k1': {'model': 'jar_blue_5', 'visible': False, 'glow': {'color': [70, 150, 255], 'i': 0}},
    'jar_k2': {'model': 'jar_blue_5', 'visible': False, 'glow': {'color': [70, 150, 255], 'i': 0}},
    'jar_mia': {'model': 'jar_empty', 'visible': False, 'glow': {'color': [255, 236, 170], 'i': 6, 'r': 8, 'halo': 1.8}},
    'shards': {'model': 'jar_shards', 'visible': False},
    'truck': {'model': 'truck', 'pos': [-84.0, 0.2, -20.0], 'yaw': 180},
    'stand': {'model': 'lemonade_stand', 'pos': [-36.0, 0.2, -15.0], 'yaw': 180},
    'piggy': {'model': 'piggy_bank', 'pos': [X2 - 6.0, 3.2, 2.6], 'yaw': 180},
    'bills': {'model': 'bills_37', 'visible': False},
    'coin': {'model': 'coin', 'visible': False},
    'cane': {'model': 'cane', 'visible': False},
    'cash': {'model': 'cash_stack', 'visible': False},
    'cork': {'model': 'cork', 'visible': False},
    'bag_m': {'model': 'school_bag_m', 'visible': False},
    'bag_r': {'model': 'school_bag_m', 'visible': False, 'colors': {}},
    'bed': {'model': 'hospital_bed', 'pos': [X3, 0.2, 4.0], 'yaw': 0},
    'lunch_r': {'model': 'lunchbox_red', 'pos': [PX - 2.2, 3.22, PZ - 0.6], 'yaw': 180},
    'lunch_b': {'model': 'lunchbox_blue', 'pos': [PX + 2.6, 3.22, PZ - 0.6], 'yaw': 180},
    'hammer': {'model': 'hammer', 'visible': False},
    'plank': {'model': 'plank', 'visible': False},
    'broom': {'model': 'broom', 'visible': False},
    'fund': {'model': 'fund_jar', 'visible': False},
    'jar_nfs': {'model': 'jar_mia_nfs', 'visible': False, 'glow': {'color': [255, 236, 170], 'i': 7, 'r': 8, 'halo': 2.4}},
}

# ---------------------------------------------------------------- dialogue (lip sync): who says each quoted line, in order
SPEAKERS = [None, 'ren', 'gus', 'vale', 'ren', 'gus', 'mia', 'gus', 'vale', 'gus', 'ren', 'ren', 'mia']
talk_spans, q_start = [], None
for k, (si, w, tt) in enumerate(word_t):
    if q_start is None and w.startswith('"'):
        q_start = tt
    if q_start is not None and (w.endswith('"') or w.endswith('",')) and (not w.startswith('"') or w.count('"') >= 2):
        nxt = word_t[k + 1][2] if k + 1 < len(word_t) else tt + 0.6
        talk_spans.append((q_start, min(nxt, tt + 0.9)))
        q_start = None
assert len(talk_spans) == len(SPEAKERS), (len(talk_spans), talk_spans)

# ================================================================ THE PLAN
i = {k: find(v) for k, v in {
    'hook': 'In this world', 'jars': 'They come out', 'gold': 'Happy ones', 'blue': 'Sad ones', 'red': 'Scary ones',
    'every': 'You see', 'baker': 'The baker', 'intro': 'Now he introduces', 'kids': 'Kids buy', 'gran': 'And my neighbour',
    'limps': 'She still limps', 'why': "She just doesn't", 'rule': "There's only one rule", 'never': 'Never tell',
    'shatter': 'If you do', 'forget': 'Oh, and once', 'me': 'Me?', 'only': "I'm the only", 'neverhad': 'Never had one',
    'mia': "There's a girl", 'weird': 'Weird, right', 'friday': 'Then last Friday', 'middle': 'Right in the middle',
    'tag': '"REN.', 'tag2': 'Best memory.', 'tag3': 'Five hundred dollars', 'ran': 'I ran inside', 'what': '"Gus, what',
    'never2': "I've never sold", 'looked': 'Gus just looked', 'cant': '"Some things', 'bell': 'Then the bell on the door',
    'vale': 'Mr. Vale walked', 'rich': 'The richest', 'thirty': "He's been buying", 'tapped': 'He tapped',
    'thatone': '"That one.', 'back5': "I'll be back at five", 'three': "It was three", 'two': 'I had two hours',
    'smash': 'I smashed', '37': 'Thirty-seven', 'lemon': 'I sold lemonade', 'nine': 'Nine more', '430': 'Four thirty',
    'ranback': 'I ran back', 'sell': '"Then I\'ll sell', 'take': 'Take any', 'hand': 'Gus put his hand', 'sorry': '"Sorry, kid.',
    'worth': 'Your memories', 'notany': 'Not anymore."', '459': 'Four fifty-nine', 'rang': 'The bell rang', 'cash': 'Mr. Vale dropped',
    'again': 'Then the bell rang again', 'itmia': 'It was Mia', 'past': 'She walked right past', 'want': 'And I want',
    'froze': 'Gus froze', 'sure': '"Are you sure', 'nod': 'She nodded', 'pour': 'Golden light', 'jaw': "Mr. Vale's jaw",
    'double': '"I\'ll pay double', 'nfs': '"Not for sale,"', 'tome': 'To me.', 'opened': 'I opened it', 'tree': 'Mia and me building',
    'lunch': 'Sharing lunch', 'six': 'Six years', 'winter': 'Then last winter', 'hosp': 'Mia in a hospital', 'counter': 'And me, standing',
    'takeall': '"Take every', 'surgery': 'I need the money', 'sold': 'I sold my best', 'knew': 'And she knew', 'allowed': 'She just wasn\'t',
    'else': 'Gus told me', 'asked': 'Mia was the one', 'showed': "She couldn't tell me", 'turned': 'I turned around', 'miaq': '"Mia!"',
    'confused': 'She looked at me', 'know': '"Sorry...', 'now': "Now she's the one", 'seat': 'So every day', 'work': 'And every day after',
    'notto': 'Not to anyone', 'except': 'Except me', 'says': 'Gus says', 'someday': 'Someday'}.items()}

# ---------------------------------------------------------------- 1. HOOK: the pawn shop and its window of glowing jars
light(0, 'day')
props_hidden_inside = []
shot('S01 hook: Old Gus\'s pawn shop (low push in, tilt to the sign)', 0,
     cam([86.0, 2.2, 6.0], [82.0, 9.0, -22.0]), cam([82.0, 3.4, -2.0], [78.5, 6.6, -22.0]), fov=(62, 54), ease='out', orbit=-10)
twin = W('In this world', 'memories')
shot('S01b the window: jars of light, Ren\'s in the middle', twin - 0.1,
     cam([77.5, 4.2, -15.0], [75.0, 3.6, -23.0]), cam([76.0, 3.6, -18.6], [75.0, 3.3, -23.3]), fov=(50, 40), ease='out', hand=0.02)
fx(0.0, 'riser'); fx(twin, 'sparkle')
sparkle(twin + 0.2, WIN_JAR_OUT, n=20, radius=0.8, color=GOLD)

# ---------------------------------------------------------------- 2. little glass jars of light (a customer sells one)
t = S(i['jars'])
CUS = (X0 + 0.3, 1.9)
place(t, 'npc1', CUS[0], CUS[1], 180); place(t, 'gus', GUS[0], GUS[1] - 0.9, 0)
face(t, 'npc1', 'neutral'); face(t, 'gus', 'neutral')
pplace(t, 'jar_x', [X0 + 0.0, CTR, 3.7], yaw=180)
stream(t + 0.1, A('npc1', 4.7), PR('jar_x', 0.5), d=S(i['gold']) - t - 0.2, color=GOLD, arc=1.0)
model(t + 0.6, 'jar_x', 'jar_fill1'); model(t + 1.1, 'jar_x', 'jar_fill2'); model(t + 1.6, 'jar_x', 'jar_gold')
fx(t, 'whoosh'); fx(t + 1.6, 'sparkle')
shot('S02 they come out as little glass jars of light (side, the stream)', t,
     cam([X0 + 12.6, 5.8, 4.4], [X0 + 0.2, 4.7, 4.0]), cam([X0 + 11.6, 5.4, 4.2], [X0 + 0.2, 4.5, 4.0]), fov=(50, 46), orbit=8)
# happy / sad / scary: three inserts on the shelf
place(S(i['gold']), 'gus', *OFF, 0); place(S(i['gold']), 'npc1', *OFF, 0)
for key, prop, mdl, col, nm in (('gold', 'jar_g', 'jar_gold', GOLD, 'S03 happy ones glow gold'),
                                 ('blue', 'jar_b', 'jar_blue', BLUE, 'S04 sad ones glow blue'),
                                 ('red', 'jar_r', 'jar_red', [1.0, 0.35, 0.3], 'S05 scary ones glow red')):
    t = S(i[key])
    pos = [X0 - 7.6 + {'gold': 0, 'blue': 1.9, 'red': 3.8}[key], CTR, 3.9]
    pplace(t, prop, pos, yaw=0, scale=1.4)
    Pp(E(i[key]) + 0.05, 'hide', prop)
    sparkle(t + 0.1, add3(pos, [0, 0.7, 0]), n=16, radius=0.6, color=col)
    fx(t, 'sparkle' if key != 'red' else 'sting')
    shot(nm + ' (insert)', t, cam(add3(pos, [1.0, 1.4, -5.4]), add3(pos, [0, 0.7, 0])), cam(add3(pos, [0.6, 1.0, -4.0]), add3(pos, [0, 0.7, 0])),
         fov=(42, 36), ease='snap' if key != 'gold' else 'out', roll=[-6, -3] if key == 'red' else None, orbit=10 if key == 'blue' else 0)
for s_ in shots:
    if s_.get('roll') is None:
        s_.pop('roll', None)
Pp(S(i['every']), 'hide', 'jar_x')

# ---------------------------------------------------------------- 3. everybody in town sells something (street, high wide)
t = S(i['every'])
place(t, 'npc1', 60.0, -10.6, -90); walk(t + 0.05, 'npc1', 84.0, -10.6, 6.5)
place(t, 'npc2', 104.0, -11.4, 90); walk(t + 0.05, 'npc2', 92.0, -12.6, 5.5)
place(t, 'kid3', 70.0, -16.0, -60); walk(t + 0.05, 'kid3', 86.0, -18.5, 6.0)
place(t, 'gus', *OFF, 0)
shot('S06 everybody in town sells something (crane down across the street)', t,
     cam([80.0, 20.0, 22.0], [82.0, 5.0, -16.0]), cam([80.0, 9.0, 12.0], [82.0, 5.0, -16.0]), fov=(58, 54))

# ---------------------------------------------------------------- 4. the baker and his fixed truck; introduces himself to his wife
t = S(i['baker'])
place(t, 'npc1', *OFF, 0); place(t, 'npc2', *OFF, 0); place(t, 'kid3', *OFF, 0)
place(t, 'baker', -89.8, -14.2, 200)
face(t, 'baker', 'happy'); anim(t + 0.3, 'baker', 'cheer', 1.0)
fx(t + 0.4, 'sparkle')
sparkle(t + 0.4, [-84.0, 4.6, -14.6], n=22, radius=2.2, color=[1, 1, 1])
shot('S07 the baker sold his wedding memory to fix his truck', t,
     cam([-80.5, 3.4, 0.0], [-87.0, 3.6, -15.0]), cam([-82.5, 4.0, -3.0], [-87.5, 3.8, -15.0]), fov=(56, 50), orbit=-12)
t = S(i['intro'])
place(t, 'baker', -105.0, -19.0, 125); place(t, 'wife', -108.2, -21.8, -165)
face(t, 'baker', 'happy'); face(t, 'wife', 'neutral')
anim(t + 0.3, 'baker', 'hold', E(i['intro']) - t - 0.3, arms=True); anim(t + 0.3, 'wife', 'hold', 0.9, arms=True)
tmorn = W('Now he introduces', 'morning')
anim(tmorn, 'wife', 'facepalm', E(i['intro']) - tmorn + 0.3); face(tmorn, 'wife', 'smug')
fx(tmorn, 'womp')
shot('S08 now he introduces himself to his wife every morning', t,
     cam([-103.4, 5.0, -6.6], [-106.6, 4.3, -21.0]), cam([-103.8, 5.0, -8.4], [-106.6, 4.3, -21.0]), fov=(54, 50), hand=0.03)

# ---------------------------------------------------------------- 5. kids buy $5 jars to remember a beach trip they never took
t = S(i['kids'])
place(t, 'baker', *OFF, 0); place(t, 'wife', *OFF, 0)
place(t, 'kid1', 92.6, -15.8, 160); place(t, 'kid2', 96.2, -17.4, 205)
face(t, 'kid1', 'happy'); face(t, 'kid2', 'smile')
for kid, jp in (('kid1', 'jar_k1'), ('kid2', 'jar_k2')):
    anim(t, kid, 'hold', E(i['kids']) - t + 0.2)
    Pp(t - 0.02, 'attach', jp, actor=kid, bone='rhand', offset=[0, -0.1, -0.2], rot=[-90, 0, 0]); Pp(t, 'show', jp)
tbeach = W('Kids buy', 'beach')
stream(tbeach - 0.4, PR('jar_k1', 0.5), A('kid1', 4.8), d=1.4, color=BLUE, arc=0.6, size=0.8)
stream(tbeach - 0.2, PR('jar_k2', 0.5), A('kid2', 4.8), d=1.4, color=BLUE, arc=0.6, size=0.8)
face(tbeach, 'kid1', 'laugh'); face(tbeach + 0.2, 'kid2', 'happy')
fx(tbeach, 'splash')
shot('S09 kids buy cheap jars for five bucks (the $5 crate)', t,
     cam([94.4, 4.6, -4.0], [94.4, 3.8, -17.0]), cam([94.4, 5.0, -6.4], [94.4, 4.2, -16.8]), fov=(56, 52), orbit=8)
shot('S09b ... a beach trip they never took (close on the kids)', tbeach - 0.5,
     cam([94.4, 5.2, -6.6], [94.4, 4.4, -16.6]), cam([94.4, 5.1, -7.6], [94.4, 4.5, -16.6]), fov=(56, 54), hand=0.03)

# ---------------------------------------------------------------- 6. the neighbour's grandma and her knee
t = S(i['gran'])
for jp in ('jar_k1', 'jar_k2'):
    Pp(t, 'hide', jp)
place(t, 'kid1', *OFF, 0); place(t, 'kid2', *OFF, 0)
place(t, 'grandma', 42.0, -10.6, 90)
walk(t + 0.05, 'grandma', 30.0, -10.6, 2.6)
anim(t + 0.05, 'grandma', 'limp', E(i['limps']) - t)
face(t, 'grandma', 'smile')
shot("S10 my neighbour's grandma sold the memory of her bad knee (tracking)", t,
     cam([33.0, 3.6, -3.5], [40.0, 3.4, -10.6]), cam([28.0, 3.6, -3.5], [34.0, 3.4, -10.6]), fov=(48, 46), ease='linear')
t = S(i['limps'])
shot('S11 she still limps (low, on the knee)', t, cam([26.0, 2.4, -3.6], [32.0, 2.6, -10.6]), cam([24.8, 2.6, -3.8], [30.6, 2.8, -10.6]), fov=(44, 42), ease='linear')
fx(t, 'step'); fx(t + 0.45, 'step')
t = S(i['why'])
place(t, 'grandma', 30.0, -10.6, 160)
anim(t, 'grandma', 'shrug', E(i['why']) - t + 0.3)
face(t, 'grandma', 'shock')
fx(t + 0.1, 'womp')
shot("S12 she just doesn't know why (shrug)", t, cam(front_cam(30.0, -10.6, 160, 7.0, 4.4), A('grandma', 4.3)), cam(front_cam(30.0, -10.6, 160, 5.6, 4.6), A('grandma', 4.4)), fov=(44, 38), ease='snap')

# ---------------------------------------------------------------- 7. the rule (inside the shop)
t = S(i['rule'])
place(t, 'grandma', *OFF, 0)
place(t, 'gus', GUS[0], GUS[1], 0); face(t, 'gus', 'neutral')
shot("S13 there's only one rule, painted above Gus's counter (tilt up from Gus to the sign)", t,
     cam([X0 + 0.6, 5.0, -4.0], A('gus', 4.4)), cam([X0 + 0.4, 6.6, -6.0], [X0, 10.6, 12.6]), fov=(52, 50))
t = S(i['never'])
fx(t, 'sting')
shot('S14 NEVER TELL ANYONE ABOUT A MEMORY THEY SOLD (the sign)', t, cam([X0 - 1.2, 9.2, -4.0], [X0, 11.1, 12.6]), cam([X0 - 0.4, 9.8, -1.6], [X0, 11.1, 12.6]), fov=(50, 48), ease='snap')
t = S(i['shatter'])
pplace(t, 'jar_r', [X0 - 2.0, CTR, 3.6], yaw=180, scale=1.0)
tsh = W('If you do', 'shatters')
Pp(tsh, 'hide', 'jar_r'); pplace(tsh, 'shards', [X0 - 2.0, CTR, 3.6], yaw=0, scale=0.9)
act(tsh, 'fx', kind='shards', at=[X0 - 2.0, CTR + 0.5, 3.6], d=0.9, n=26, size=0.5)
sparkle(tsh, [X0 - 2.0, CTR + 0.5, 3.6], n=20, radius=0.8, color=[1.0, 0.4, 0.35])
fx(tsh, 'crash')
tfor = W('If you do', 'forever')
act(tfor, 'fx', kind='smoke', at=[X0 - 2.0, CTR + 0.3, 3.6], d=0.6, n=10)
shot("S15 if you do, the jar shatters, and it's gone forever", t, cam([X0 - 4.6, 5.6, -0.6], [X0 - 2.0, 4.3, 3.6]), cam([X0 - 4.0, 5.2, 0.2], [X0 - 2.0, 4.2, 3.6]), fov=(44, 40), orbit=14)
t = S(i['forget'])
Pp(t, 'hide', 'shards'); Pp(t, 'hide', 'jar_r')
pplace(t, 'jar_b', [X0 + 1.0, CTR, 3.7], yaw=180, scale=1.0)
place(t, 'npc2', X0 + 1.0, 1.2, 180); face(t, 'npc2', 'neutral')
walk(t + 0.6, 'npc2', X0 - 9.0, -11.0, 5.0)
tsold = W('Oh, and once', 'sold')
face(tsold - 0.2, 'npc2', 'shock')
anim(t + 0.6, 'npc2', 'lookup', 1.2, arms=True)
fx(tsold, 'womp')
shot('S16 once you sell a memory, you forget you ever sold it (she walks out, puzzled)', t,
     cam([X0 + 7.0, 5.8, 3.0], [X0 + 0.5, 4.4, 1.2]), cam([X0 + 5.0, 6.2, 1.0], [X0 - 6.0, 4.4, -9.0]), fov=(54, 52))

# ---------------------------------------------------------------- 8. Me? (classroom)
t = S(i['me'])
Pp(t, 'hide', 'jar_b'); place(t, 'npc2', *OFF, 0); place(t, 'gus', *OFF, 0)
SEAT_M, SEAT_S = (X1 - 2.3, -4.0), (X1 + 2.3, -4.0)
REN_IN = (X1 + 15.4, -9.4)
place(t, 'ren', REN_IN[0], REN_IN[1], 90); face(t, 'ren', 'neutral')
for kid, (x, z), yaw, f in (('kid1', (X1 - 13.3, 1.0), -20, 'laugh'), ('kid2', (X1 - 8.7, 1.0), 20, 'laugh'),
                            ('kid3', (X1 + 8.7, 6.0), -20, 'happy'), ('kid4', (X1 + 13.3, 6.0), 20, 'happy')):
    place(t, kid, x, z, yaw, 0.2); anim(t, kid, 'sit', E(i['weird']) - t + 1.0); face(t, kid, f)
place(t, 'mia', SEAT_M[0], SEAT_M[1], 0, 0.2); anim(t, 'mia', 'sit', E(i['weird']) - t + 1.0); face(t, 'mia', 'smile')
pplace(t, 'bag_m', [SEAT_S[0], 1.8, SEAT_S[1]], yaw=0)
fx(t, 'pop')
shot('S17 Me? (snap on Ren at the back of the class)', t, cam(front_cam(REN_IN[0], REN_IN[1], 90, 9.0, 4.8), A('ren', 4.5)), cam(front_cam(REN_IN[0], REN_IN[1], 90, 6.0, 4.8), A('ren', 4.6)), fov=(44, 38), ease='snap')
t = S(i['only'])
face(t, 'ren', 'sad')
shot("S18 I'm the only kid at school without a best friend (pairs laughing, Ren alone)", t,
     cam([X1 - 8.0, 9.0, -11.6], [X1 - 8.0, 3.0, 3.0]), cam([X1 + 3.0, 7.0, -11.6], [X1 + 15.0, 4.4, -9.4]), fov=(60, 58), ease='inout')
t = S(i['neverhad'])
anim(t, 'ren', 'shrug', E(i['neverhad']) - t + 0.3)
shot('S19 never had one', t, cam(front_cam(REN_IN[0], REN_IN[1], 90, 6.4, 4.8, 0.4), A('ren', 4.6)), cam(front_cam(REN_IN[0], REN_IN[1], 90, 5.6, 4.8, 0.3), A('ren', 4.6)), fov=(40, 36), hand=0.03)
t = S(i['mia'])
tmia = W("There's a girl", 'Mia')
shot("S20 there's a girl in my class, Mia (push in)", t, cam([X1 - 2.0, 4.8, -11.6], A('mia', 3.6)), cam([X1 - 1.8, 4.4, -8.8], A('mia', 3.7)), fov=(46, 40), orbit=-10)
tseat = W("There's a girl", 'seat')
# she lifts her bag off the empty chair, pats it, Ren walks over and sits
Pp(tseat - 0.6, 'attach', 'bag_m', actor='mia', bone='lhand', offset=[0, -0.6, 0], rot=[0, 0, 0])
anim(tseat - 0.6, 'mia', 'point', 0.9, arms=True)
Pp(tseat + 0.2, 'detach', 'bag_m', pos=[SEAT_M[0] - 1.8, 0.2, SEAT_M[1] + 0.3], yaw=90)
face(tseat, 'mia', 'happy')
walk(tseat - 2.1, 'ren', X1 + 5.5, -9.0, 10.0); walk(tseat - 1.05, 'ren', X1 + 5.5, -2.4, 10.0); walk(tseat - 0.35, 'ren', SEAT_S[0] + 0.2, -2.4, 10.0)
place(tseat + 0.05, 'ren', SEAT_S[0], SEAT_S[1], 0, 0.2); anim(tseat + 0.05, 'ren', 'sit', S(i['friday']) - tseat - 0.3)
face(tseat + 1.5, 'ren', 'neutral')
fx(tseat - 0.5, 'whoosh')
shot('S21 ... who saves me a seat every single day (front, both)', tseat - 0.7,
     cam([X1 - 1.6, 9.0, -12.2], [X1 - 0.4, 3.4, -3.8]), cam([X1 - 1.2, 8.0, -11.2], [X1 - 0.4, 3.6, -3.8]), fov=(62, 58), orbit=8)
ttalk = W("There's a girl", 'talked')
face(ttalk, 'mia', 'smile')
shot("S21b ... even though we've never really talked (Mia smiles at him)", ttalk - 0.6,
     cam([X1 - 0.8, 4.6, -9.6], A('mia', 3.7)), cam([X1 - 0.6, 4.5, -8.8], A('mia', 3.7)), fov=(44, 40), hand=0.02)
t = S(i['weird'])
face(t, 'ren', 'smug')
shot('S22 weird, right? (Ren to camera)', t, cam([X1 + 3.0, 5.0, -11.6], A('ren', 3.8)), cam([X1 + 2.8, 4.8, -10.8], A('ren', 3.8)), fov=(44, 40), ease='snap')

# ---------------------------------------------------------------- 9. last Friday: the jar in the window
t = S(i['friday'])
for k in ('kid1', 'kid2', 'kid3', 'kid4', 'mia'):
    place(t, k, *OFF, 0)
Pp(t, 'hide', 'bag_m')
place(t, 'ren', 58.0, -10.6, -90); walk(t + 0.05, 'ren', 75.0, -10.6, 7.5)
face(t, 'ren', 'neutral')
tfroze = W('Then last Friday', 'froze')
place(tfroze, 'ren', 75.0, -11.0, 0); face(tfroze, 'ren', 'shock')
fx(tfroze, 'sting')
shot("S23 last Friday I walked past Gus's window (tracking ahead, 3/4)", t,
     cam([66.0, 4.4, -2.0], {'actor': 'ren', 'y': 4.0}), cam([78.0, 4.4, -2.4], {'actor': 'ren', 'y': 4.2}), fov=(48, 46), ease='linear')
shot('S23b ... and I froze (from inside the window looking out)', tfroze - 0.05,
     cam([74.0, 4.4, -20.6], A('ren', 4.6)), cam([74.2, 4.5, -18.0], A('ren', 4.6)), fov=(44, 36), ease='snap')
t = S(i['middle'])
tglow = W('Right in the middle', 'brighter')
sparkle(tglow, WIN_JAR_OUT, n=24, radius=0.9, color=GOLD)
fx(tglow, 'sparkle')
shot('S24 right in the middle, glowing brighter than anything (push in over his shoulder)', t,
     cam([76.6, 5.6, -8.4], [75.0, 3.4, -23.0]), cam([75.4, 3.6, -19.6], [75.0, 3.3, -23.3]), fov=(50, 40), ease='inout')
t = S(i['tag'])
shot('S25 "REN. Best memory. Five hundred dollars." (the tag)', t,
     cam([74.6, 3.4, -20.2], add3(WIN_JAR_OUT, [0.1, 0.25, 0.4])), cam([74.8, 3.3, -20.9], add3(WIN_JAR_OUT, [0.1, 0.22, 0.4])), fov=(30, 22), ease='out')
fx(t, 'ding')

# ---------------------------------------------------------------- 10. "Gus, what is that?" (inside)
t = S(i['ran'])
RC = (X0 - 2.2, 0.9)                     # Ren at the counter
place(t, 'ren', DOOR_IN[0], DOOR_IN[1] - 1.5, 180); walk(t + 0.05, 'ren', RC[0], RC[1], 12.0)
place(t, 'gus', GUS[0], GUS[1], 0); face(t, 'gus', 'neutral')
door(t - 0.05, hold=0.9); face(t, 'ren', 'shock')
shot('S26 I ran inside (bell, low)', t, cam([X0 - 3.0, 2.6, -1.0], [X0 - 8.0, 5.4, -11.0]), cam([X0 - 1.5, 3.0, 2.0], {'actor': 'ren', 'y': 4.2}), fov=(56, 50), ease='whip')
t = S(i['what'])
anim(t, 'ren', 'point', E(i['never2']) - t, arms=True); face(t, 'ren', 'shock')
shot('S27 "Gus, what is that?" (over Gus\'s shoulder)', t, cam([X0 + 5.2, 7.2, 10.6], A('ren', 4.6)), cam([X0 + 4.8, 6.8, 9.8], A('ren', 4.6)), fov=(42, 38), hand=0.03)
t = S(i['never2'])
face(t, 'ren', 'angry'); anim(t, 'ren', 'yell', E(i['never2']) - t, arms=True)
shot('S28 "I\'ve never sold anything!" (snap in)', t, cam([X0 + 2.6, 5.6, 9.0], A('ren', 4.6)), cam([X0 + 1.4, 5.2, 6.0], A('ren', 4.6)), fov=(40, 34), ease='snap')
t = S(i['looked'])
anim(t, 'gus', 'lookup', E(i['looked']) - t + 0.4); face(t, 'gus', 'sad')
shot('S29 Gus just looked up at the sign above his head', t, cam([X0 + 2.8, 4.2, -2.6], [X0, 7.6, 8.0]), cam([X0 + 2.4, 4.8, -1.4], [X0, 9.6, 10.0]), fov=(52, 52))
t = S(i['cant'])
face(t, 'gus', 'sad')
shot('S30 "Some things you can\'t buy back, kid."', t, cam([X0 + 0.8, 5.4, 0.4], A('gus', 4.9)), cam([X0 + 0.6, 5.3, 1.2], A('gus', 4.9)), fov=(44, 40), hand=0.03, orbit=8)

# ---------------------------------------------------------------- 11. Mr. Vale
t = S(i['bell'])
door(t + 0.05, hold=2.2)
shot('S31 then the bell on the door rang (the bell)', t, cam([X0 - 7.4, 8.0, -9.4], add3(BELL, [0, -0.5, 0.6])), cam([X0 - 7.9, 8.4, -10.4], add3(BELL, [0, -0.5, 0.6])), fov=(40, 34), ease='out')
t = S(i['vale'])
VS = (X0 - 9.0, -14.5)
place(t, 'vale', VS[0], VS[1], 180); walk(t + 0.05, 'vale', X0 - 5.5, -7.0, 4.2)
face(t, 'vale', 'neutral')
Pp(t - 0.02, 'attach', 'cane', actor='vale', bone='rhand', offset=[0, 0, 0], rot=[0, 0, 0]); Pp(t, 'show', 'cane')
place(t, 'ren', RC[0], RC[1], 200); face(t, 'ren', 'scared')
fx(t, 'sting'); fx(t + 0.3, 'step'); fx(t + 0.8, 'step')
shot('S32 Mr. Vale walked in (low angle, the door)', t, cam([X0 - 6.0, 1.6, -3.5], [X0 - 8.2, 5.6, -12.0]), cam([X0 - 5.4, 1.8, -1.6], {'actor': 'vale', 'y': 5.0}), fov=(54, 50))
t = S(i['rich'])
shot('S33 the richest man in town (push in, monocle)', t, cam(front_cam(X0 - 5.5, -7.0, 160, 6.0, 4.7), A('vale', 4.7)), cam(front_cam(X0 - 5.5, -7.0, 160, 3.4, 4.7), A('vale', 4.7)), fov=(42, 34), ease='out')
t = S(i['thirty'])
place(t, 'vale', X0 - 11.6, -6.0, -90); walk(t + 0.05, 'vale', X0 - 11.6, 6.0, 3.6, yaw=-90)
tsmile = W("He's been buying", 'smile')
face(tsmile, 'vale', 'happy')         # his happy face is still a tight frown: he never smiles
shot("S34 buying gold jars for thirty years (he walks the shelves)", t, cam([X0 - 6.0, 5.6, -10.0], [X0 - 13.0, 5.2, -3.0]), cam([X0 - 6.4, 5.4, 9.0], [X0 - 12.5, 5.0, 4.0]), fov=(52, 48), ease='linear')
shot('S34b ... nobody has ever seen him smile (his face)', tsmile - 0.35, cam(front_cam(X0 - 11.6, 6.0, -60, 3.6, 4.7), A('vale', 4.7)), cam(front_cam(X0 - 11.6, 6.0, -60, 3.1, 4.7), A('vale', 4.7)), fov=(40, 36), hand=0.02)
t = S(i['tapped'])
VT = (WIN_JAR_IN[0] - 2.8, WIN_JAR_IN[2] + 2.4)
place(t, 'vale', VT[0], VT[1], -50)
anim(t, 'vale', 'tap', E(i['tapped']) - t + 0.4)
for k in range(3):
    fx(t + 0.25 + k * 0.32, 'tick')
place(t, 'ren', X0 - 1.0, -4.0, 120); face(t, 'ren', 'shock')
shot('S35 he tapped my jar with his cane (the window display)', t, cam([X0 + 13.6, 5.6, -4.6], [X0 + 6.2, 4.2, -9.8]), cam([X0 + 12.8, 5.2, -5.4], [X0 + 6.4, 4.0, -10.0]), fov=(46, 40), orbit=-10)
t = S(i['thatone'])
face(t, 'vale', 'smug'); place(t, 'vale', VT[0], VT[1], 120)
shot('S36 "That one. I\'ll be back at five with the money."', t, cam(front_cam(VT[0], VT[1], 120, 4.0, 4.8, 0.6), A('vale', 4.7)), cam(front_cam(VT[0], VT[1], 120, 3.4, 4.8, 0.4), A('vale', 4.7)), fov=(42, 36), hand=0.03)
tfive = W("I'll be back at five", 'five')
shot('S36b ... (Ren behind, shocked)', tfive - 0.1, cam(front_cam(X0 - 1.0, -4.0, 120, 4.4, 4.6, -0.6), A('ren', 4.5)), cam(front_cam(X0 - 1.0, -4.0, 120, 3.6, 4.6, -0.4), A('ren', 4.5)), fov=(40, 34), ease='snap')

# ---------------------------------------------------------------- 12. three o'clock: two hours to find $500
t = S(i['three'])
place(t, 'vale', *OFF, 0); Pp(t, 'hide', 'cane')
clock(t - 0.05, 2, 59); clock(t + 0.3, 3, 0, d=0.15)
fx(t + 0.3, 'tick')
shot("S37 it was three o'clock (the clock)", t, cam([CLOCK[0], CLOCK[1] - 0.6, CLOCK[2] - 9.0], CLOCK), cam([CLOCK[0], CLOCK[1] - 0.4, CLOCK[2] - 7.0], CLOCK), fov=(36, 32), ease='out', roll=[-6, 0])
t = S(i['two'])
place(t, 'ren', X0 - 1.0, -4.0, 180); face(t, 'ren', 'scared')
anim(t, 'ren', 'scared', E(i['two']) - t + 0.3)
fx(t, 'heartbeat')
shot('S38 two hours to find five hundred dollars (snap)', t, cam(front_cam(X0 - 1.0, -4.0, 180, 7.0, 4.6), A('ren', 4.6)), cam(front_cam(X0 - 1.0, -4.0, 180, 3.6, 4.6), A('ren', 4.6)), fov=(44, 36), ease='snap', hand=0.04)

# ---------------------------------------------------------------- 13. the piggy bank, the lemonade stand
t = S(i['smash'])
RR = (X2 - 6.0, -1.6)
place(t, 'ren', RR[0], RR[1], 0); face(t, 'ren', 'angry')
Pp(t - 0.02, 'attach', 'piggy', actor='ren', bone='rhand', offset=[-1.5, -0.3, -0.2], rot=[0, 180, 0])
anim(t, 'ren', 'smash', 0.6)
tsm = t + 0.42
Pp(tsm, 'detach', 'piggy', pos=[RR[0], 0.2, RR[1] - 3.0], yaw=200)
model(tsm, 'piggy', 'piggy_broken')
act(tsm, 'fx', kind='shards', at=[RR[0], 0.6, RR[1] - 3.0], d=0.8, n=24, size=0.6, color=[0.97, 0.6, 0.7])
fx(tsm, 'crash')
shot('S39 I smashed my piggy bank', t, cam([RR[0] + 2.0, 3.0, RR[1] - 8.6], A('ren', 4.2)), cam([RR[0] + 1.6, 2.6, RR[1] - 7.6], [RR[0], 2.2, RR[1] - 2.0]), fov=(54, 50), ease='inout')
t = S(i['37'])
place(t, 'ren', RR[0] + 1.2, RR[1] - 5.8, -152, 0); anim(t, 'ren', 'crouch', E(i['37']) - t + 0.3); face(t, 'ren', 'sad')
pplace(t, 'bills', [RR[0] + 2.7, 0.22, RR[1] - 3.0], yaw=180)
fx(t, 'pop')
shot('S40 thirty-seven dollars (top down)', t, cam([RR[0] + 1.4, 9.4, RR[1] - 1.4], [RR[0] + 1.4, 0.2, RR[1] - 3.0]), cam([RR[0] + 1.4, 7.4, RR[1] - 1.8], [RR[0] + 1.4, 0.2, RR[1] - 3.0]), fov=(46, 44), ease='out', orbit=20)
t = S(i['lemon'])
Pp(t, 'hide', 'bills'); Pp(t, 'hide', 'piggy')
place(t, 'ren', -36.0, -17.2, 180); face(t, 'ren', 'happy')
place(t, 'grandma', -48.0, -10.8, -90); walk(t + 0.05, 'grandma', -36.4, -11.4, 3.0); anim(t + 0.05, 'grandma', 'limp', 2.6)
shot('S41 I sold lemonade on the corner', t, cam([-33.6, 4.3, -4.0], [-36.2, 4.2, -16.5]), cam([-34.4, 4.3, -6.4], [-36.2, 4.3, -16.5]), fov=(52, 46), orbit=-10)
t = S(i['nine'])
place(t, 'grandma', -36.4, -11.4, 0); face(t, 'grandma', 'smile'); anim(t, 'grandma', 'hold', 0.8)
pplace(t, 'coin', [-37.5, 3.8, -15.2], yaw=0); Pp(t + 0.05, 'move', 'coin', to=[-37.5, 2.98, -15.2], d=0.25, ease='in')
fx(t + 0.3, 'ding'); face(t + 0.3, 'ren', 'neutral')
shot('S42 nine more (the money jar)', t, cam([-39.6, 4.4, -11.6], [-37.5, 3.1, -15.2]), cam([-39.2, 4.0, -12.4], [-37.5, 3.1, -15.2]), fov=(36, 32), ease='out')

# ---------------------------------------------------------------- 14. four thirty: back to Gus, "take any of them!"
t = S(i['430'])
Pp(t, 'hide', 'coin'); place(t, 'grandma', *OFF, 0)
clock(t - 0.05, 4, 29); clock(t + 0.25, 4, 30, d=0.15)
fx(t + 0.25, 'tick')
shot('S43 four thirty (the clock, closer)', t, cam([CLOCK[0] + 0.6, CLOCK[1] - 0.6, CLOCK[2] - 8.4], CLOCK), cam([CLOCK[0] + 0.4, CLOCK[1] - 0.4, CLOCK[2] - 6.8], CLOCK), fov=(34, 32), ease='snap', roll=[5, 0])
t = S(i['ranback'])
place(t, 'ren', DOOR_IN[0], DOOR_IN[1] - 1.5, 180); walk(t + 0.05, 'ren', RC[0], RC[1], 13.0)
place(t, 'gus', GUS[0], GUS[1], 0); face(t, 'gus', 'neutral'); face(t, 'ren', 'scared')
door(t - 0.05, hold=0.9)
shot('S44 I ran back to Gus (behind him, whip)', t, cam([X0 + 5.2, 7.2, 10.6], [X0 - 5.0, 4.0, -8.0]), cam([X0 + 4.8, 6.8, 10.0], A('ren', 4.4)), fov=(54, 46), ease='whip')
t = S(i['sell'])
anim(t, 'ren', 'yell', E(i['take']) - t, arms=True); face(t, 'ren', 'angry')
shot('S45 "Then I\'ll sell a memory! Take any of them!"', t, cam([X0 + 4.8, 6.6, 9.4], A('ren', 4.6)), cam([X0 + 3.6, 6.0, 6.2], A('ren', 4.6)), fov=(42, 36), ease='snap', hand=0.04)
t = S(i['hand'])
GH = (X0 + 0.0, 0.2)                     # Gus comes round to Ren's side of the counter
place(t, 'gus', GH[0], GH[1], 90); place(t, 'ren', GH[0] - 1.3, GH[1] - 1.68, -90)
anim(t + 0.2, 'gus', 'handhead', E(i['hand']) - t)
face(t, 'ren', 'sad'); face(t + 0.6, 'gus', 'neutral')
tfrown = W('Gus put his hand', 'frowned')
face(tfrown, 'gus', 'sad')
motes(t + 0.5, A('ren', 5.4), d=1.0, n=14, radius=0.4, size=0.4, color=[0.75, 0.75, 0.8])
fx(t + 0.5, 'chime')
shot('S46 Gus put his hand on my head, listened, and frowned', t, cam([GH[0] - 7.2, 6.0, GH[1] + 2.4], [GH[0] - 0.7, 5.0, GH[1] - 0.7]), cam([GH[0] - 6.0, 5.6, GH[1] + 1.6], [GH[0] - 0.7, 5.0, GH[1] - 0.7]), fov=(46, 40), orbit=10)
t = S(i['sorry'])
shot('S47 "Sorry, kid." (Gus)', t, cam(front_cam(GH[0], GH[1], 90, 3.4, 4.8, -0.6), A('gus', 4.6)), cam(front_cam(GH[0], GH[1], 90, 3.0, 4.8, -0.4), A('gus', 4.6)), fov=(40, 36), hand=0.03)
t = S(i['worth'])
face(t, 'ren', 'sad')
shot('S48 "Your memories aren\'t worth much." (Ren)', t, cam([GH[0] + 2.4, 5.6, GH[1] - 6.6], A('ren', 4.5)), cam([GH[0] + 2.0, 5.4, GH[1] - 5.6], A('ren', 4.5)), fov=(40, 36))
t = S(i['notany'])
shot('S49 "Not anymore." (Gus, slow push)', t, cam(front_cam(GH[0], GH[1], 90, 5.6, 5.2, -0.2), A('gus', 4.9)), cam(front_cam(GH[0], GH[1], 90, 4.6, 5.2, -0.1), A('gus', 4.9)), fov=(36, 32), ease='drift')

# ---------------------------------------------------------------- 15. four fifty-nine: Vale and the cash; Mia
t = S(i['459'])
clock(t - 0.05, 4, 58); clock(t + 0.25, 4, 59, d=0.15)
fx(t + 0.25, 'tick'); fx(t, 'heartbeat')
# Ren's jar now waits on the counter (Gus put it there for Mr. Vale)
pplace(t, 'jar_ren', [X0 - 4.4, CTR, 3.6], yaw=0)
shot('S50 four fifty-nine (the clock, tight, tilted)', t, cam([CLOCK[0] - 0.4, CLOCK[1] - 0.5, CLOCK[2] - 6.6], CLOCK), cam([CLOCK[0] - 0.2, CLOCK[1] - 0.4, CLOCK[2] - 5.4], CLOCK), fov=(34, 30), ease='snap', roll=[-8, -4])
t = S(i['rang'])
door(t - 0.05, hold=1.4)
VC = (X0 + 4.8, 1.0)      # Vale at the counter
RB = (X0 - 4.4, 0.6)      # Ren stays at the counter, in front of his jar
place(t, 'gus', GUS[0], GUS[1], 0); face(t, 'gus', 'neutral')
place(t, 'ren', RB[0], RB[1], 180); act(t + 0.15, 'turn', actor='ren', yaw=20, d=0.35); face(t, 'ren', 'scared')
place(t, 'vale', DOOR_IN[0], DOOR_IN[1] - 1.0, 180); walk(t + 0.05, 'vale', VC[0], VC[1], 7.0)
Pp(t - 0.02, 'attach', 'cane', actor='vale', bone='rhand', offset=[0, 0, 0], rot=[0, 0, 0]); Pp(t, 'show', 'cane')
face(t, 'vale', 'neutral')
shot('S51 the bell rang (Vale walks in, wide from the counter)', t, cam([X0 + 9.6, 7.2, 1.0], [X0 - 6.0, 4.4, -9.0]), cam([X0 + 9.0, 6.8, 0.4], {'actor': 'vale', 'y': 4.4}), fov=(56, 50))
t = S(i['cash'])
place(t, 'vale', VC[0], VC[1], 180); act(t, 'turn', actor='ren', yaw=150, d=0.4)
anim(t, 'vale', 'shove', 0.8); face(t, 'vale', 'smug')
tdrop = W('Mr. Vale dropped', 'cash')
pplace(tdrop - 0.3, 'cash', [VC[0] - 0.4, CTR + 1.2, 3.4], yaw=10)
Pp(tdrop - 0.25, 'move', 'cash', to=[VC[0] - 0.4, CTR, 3.4], d=0.2, ease='in')
fx(tdrop - 0.05, 'stone')
act(tdrop - 0.05, 'camkick', amp=0.18, d=0.35)
shot('S52 Mr. Vale dropped a fat stack of cash on the counter', t, cam([VC[0] - 3.0, 5.2, 8.6], [VC[0] - 0.4, 4.0, 3.2]), cam([VC[0] - 2.2, 4.8, 7.4], [VC[0] - 0.4, 4.0, 3.2]), fov=(48, 42), orbit=-12)
t = S(i['again'])
door(t - 0.05, hold=2.0)
face(t, 'vale', 'angry'); face(t, 'ren', 'shock'); act(t + 0.1, 'turn', actor='ren', yaw=20, d=0.35)
shot('S53 then the bell rang again', t, cam([X0 - 7.4, 8.0, -9.4], add3(BELL, [0, -0.5, 0.6])), cam([X0 - 7.8, 8.3, -10.2], add3(BELL, [0, -0.5, 0.6])), fov=(38, 32), ease='snap', roll=[6, 2])
t = S(i['itmia'])
MD = (DOOR_IN[0], DOOR_IN[1] + 0.4)
place(t, 'mia', MD[0], MD[1], 180); face(t, 'mia', 'neutral')
motes(t + 0.1, A('mia', 3.0), d=1.2, n=24, radius=1.4, size=0.6, color=GOLD)
fx(t, 'sparkle')
shot('S54 it was Mia (in the doorway, light behind her)', t, cam(front_cam(MD[0], MD[1], 180, 9.0, 3.6), A('mia', 3.8)), cam(front_cam(MD[0], MD[1], 180, 6.4, 3.8), A('mia', 4.0)), fov=(46, 40), ease='out')

# ---------------------------------------------------------------- 16. "I'd like to sell a memory."
t = S(i['past'])
MC = (X0 + 0.2, 0.4)      # Mia at the counter (a step back from it), between Ren (left) and Vale (right)
walk(t - 0.3, 'mia', MC[0], MC[1], 9.0)
act(t + 0.4, 'turn', actor='ren', yaw=100, d=0.8)
face(t, 'mia', 'neutral'); face(t, 'ren', 'shock')
shot('S55 she walked right past me (Ren in front, Mia passes)', t, cam([X0 - 10.0, 6.2, 3.0], [X0 - 3.0, 4.2, -0.6]), cam([X0 - 9.0, 5.8, 3.4], {'actor': 'mia', 'y': 4.2}), fov=(48, 44))
tlike = W('She walked right past', "I'd")
act(tlike - 0.2, 'turn', actor='mia', yaw=180, d=0.3); act(tlike, 'turn', actor='ren', yaw=150, d=0.4)
shot('S55b "I\'d like to sell a memory." (over Gus\'s shoulder)', tlike - 0.1, cam([X0 + 5.2, 7.2, 10.4], A('mia', 4.5)), cam([X0 + 4.8, 6.8, 9.6], A('mia', 4.5)), fov=(42, 38), hand=0.02)
t = S(i['want'])
act(t - 0.1, 'turn', actor='mia', yaw=125, d=0.3); anim(t + 0.15, 'mia', 'point', E(i['want']) - t + 0.1, arms=True)
face(t, 'mia', 'neutral'); face(t + 0.4, 'vale', 'shock')
shot('S56 "And I want that jar as payment." (she points at Ren\'s jar)', t, cam([X0 - 5.4, 7.2, 9.8], [X0 - 2.6, 4.2, 2.2]), cam([X0 - 5.0, 6.8, 9.0], [X0 - 2.6, 4.2, 2.2]), fov=(56, 52), orbit=10)
t = S(i['froze'])
face(t, 'gus', 'shock'); fx(t, 'sting')
shot('S57 Gus froze (snap)', t, cam([X0 - 1.4, 5.6, 0.2], A('gus', 4.9)), cam([X0 - 1.2, 5.5, 1.4], A('gus', 4.9)), fov=(42, 36), ease='snap')
t = S(i['sure'])
face(t, 'gus', 'sad')
shot('S58 "Are you sure?"', t, cam([X0 - 1.4, 5.5, 1.0], A('gus', 4.9)), cam([X0 - 1.2, 5.5, 1.6], A('gus', 4.9)), fov=(40, 38), hand=0.03)
t = S(i['nod'])
anim(t, 'mia', 'nod', E(i['nod']) - t + 0.3); face(t, 'mia', 'sad')
shot('S59 she nodded', t, cam([X0 + 5.2, 7.0, 9.8], A('mia', 4.5)), cam([X0 + 4.8, 6.8, 9.0], A('mia', 4.5)), fov=(40, 36), ease='drift')

# ---------------------------------------------------------------- 17. golden light pours out of her head
t = S(i['pour'])
MJ = [X0 - 3.1, CTR, 3.6]
pplace(t, 'jar_mia', MJ, yaw=0)
face(t, 'mia', 'sleep'); act(t, 'turn', actor='mia', yaw=130, d=0.3); act(t, 'turn', actor='ren', yaw=180, d=0.4)
dp = E(i['pour']) - t
stream(t, A('mia', 4.9), PR('jar_mia', 0.5), d=dp, n=90, color=[1.0, 0.92, 0.6], arc=1.6, size=1.3)
model(t + dp * 0.3, 'jar_mia', 'jar_fill1'); model(t + dp * 0.6, 'jar_mia', 'jar_fill2'); model(t + dp * 0.9, 'jar_mia', 'jar_mia')
motes(t, A('mia', 4.9), d=dp, n=30, radius=0.7, size=0.6, color=[1.0, 0.92, 0.6])
sparkle(E(i['pour']) - 0.3, add3(MJ, [0, 0.6, 0]), n=30, radius=1.0, color=[1.0, 0.95, 0.75])
fx(t, 'riser'); fx(E(i['pour']) - 0.3, 'sparkle')
shot('S60 golden light poured out of her head into a new jar (side)', t, cam([X0 - 6.4, 6.4, 3.4], [X0 - 1.0, 5.0, 2.4]), cam([X0 - 5.4, 5.8, 4.0], [X0 - 1.0, 4.8, 2.6]), fov=(52, 46), orbit=16)
tbright = W('Golden light', 'brighter')
shot('S60b ... even brighter than mine (the two jars)', tbright - 0.3, cam([X0 - 2.0, 5.4, 8.2], [X0 - 3.8, 4.3, 3.4]), cam([X0 - 2.8, 5.0, 7.0], [X0 - 3.8, 4.3, 3.4]), fov=(46, 42), ease='out')
t = S(i['jaw'])
face(t, 'vale', 'shock'); face(t, 'mia', 'neutral'); fx(t, 'womp')
shot("S61 Mr. Vale's jaw dropped (snap)", t, cam(front_cam(VC[0], VC[1], 180, 6.0, 4.7), A('vale', 4.7)), cam(front_cam(VC[0], VC[1], 180, 3.2, 4.7), A('vale', 4.7)), fov=(42, 34), ease='snap')
t = S(i['double'])
place(t, 'vale', VC[0], VC[1], 200); anim(t, 'vale', 'point', E(i['double']) - t, arms=True); face(t, 'vale', 'angry')
shot('S62 "I\'ll pay double for that one!"', t, cam([X0 + 4.2, 6.2, 8.4], A('vale', 4.8)), cam([X0 + 4.4, 6.0, 7.6], A('vale', 4.8)), fov=(44, 40), hand=0.04)
t = S(i['nfs'])
face(t, 'gus', 'smug')
anim(t, 'gus', 'headshake', 0.8)
tslide = W('"Not for sale,"', 'slid')
Pp(tslide - 0.2, 'hide', 'jar_mia')                  # Gus tucks Mia's jar away under the counter
anim(tslide, 'gus', 'slide', 0.9)
Pp(tslide + 0.05, 'move', 'jar_ren', to=[X0 - 4.4, CTR, 2.9], d=0.6, ease='out')
place(tslide, 'ren', X0 - 4.4, 0.6, 180); face(tslide, 'ren', 'shock')
fx(tslide + 0.05, 'whoosh')
shot('S63 "Not for sale," said Gus (Gus)', t, cam([X0 - 1.4, 5.6, 0.2], A('gus', 4.8)), cam([X0 - 1.2, 5.5, 1.2], A('gus', 4.8)), fov=(40, 36), hand=0.02)
shot('S63b ... and he slid my jar across the counter (follow the jar)', tslide - 0.1, cam([X0 - 7.6, 6.0, 7.2], [X0 - 4.2, 4.0, 3.2]), cam([X0 - 7.0, 5.6, 6.6], [X0 - 4.4, 4.0, 2.6]), fov=(46, 40), ease='out')
t = S(i['tome'])
fx(t, 'sparkle')
shot('S64 to me (Ren, the jar glowing up at his face)', t, cam([X0 - 3.8, 6.4, 7.0], A('ren', 4.6)), cam([X0 - 3.9, 6.2, 6.2], A('ren', 4.6)), fov=(42, 36), ease='drift')

# ---------------------------------------------------------------- 18. I opened it: everything floods back
t = S(i['opened'])
Pp(t - 0.02, 'attach', 'jar_ren', actor='ren', bone='chest', offset=[0, -0.95, -0.85], rot=[0, 0, 0], scale=1.3)
place(t, 'ren', X0 - 4.4, 0.6, 90)
anim(t, 'ren', 'uncork', 0.6)
tc = t + 0.35
model(tc, 'jar_ren', 'jar_ren_open')
pplace(tc, 'cork', [X0 - 4.4, 5.6, -0.4], yaw=0)
Pp(tc + 0.02, 'move', 'cork', to=[X0 - 2.6, 7.4, 0.4], d=0.3, ease='out'); Pp(tc + 0.34, 'move', 'cork', to=[X0 - 2.0, 0.3, 1.2], d=0.45, ease='in')
fx(tc, 'pop')
anim(t + 0.6, 'ren', 'cradle', E(i['opened']) - t)
tflood = W('I opened it', 'flooding')
stream(tc + 0.1, PR('jar_ren', 0.6), A('ren', 4.9), d=E(i['opened']) - tc + 0.3, n=80, color=GOLD, arc=0.4, size=1.1)
face(tc + 0.2, 'ren', 'shock')
fx(tflood, 'riser')
shot('S65 I opened it (the cork pops)', t, cam(front_cam(X0 - 4.4, 0.6, 90, 7.4, 5.2), A('ren', 3.9)), cam(front_cam(X0 - 4.4, 0.6, 90, 6.4, 5.0), A('ren', 4.0)), fov=(46, 40), ease='out')
shot('S65b ... and everything came flooding back (push in, light on his face)', tflood - 0.5, cam(front_cam(X0 - 4.4, 0.6, 90, 6.4, 5.4), A('ren', 4.6)), cam(front_cam(X0 - 4.4, 0.6, 90, 4.8, 5.2), A('ren', 4.7)), fov=(44, 36), ease='inout', hand=0.03)

# ---------------------------------------------------------------- 19. flashbacks (memory light)
t = S(i['tree'])
light(t, 'memory', 0.25); fx(t, 'whoosh')
for k in ('ren', 'mia', 'gus', 'vale'):
    place(t, k, *OFF, 0)
Pp(t, 'hide', 'jar_ren'); Pp(t, 'hide', 'cane'); Pp(t, 'hide', 'cash'); Pp(t, 'hide', 'cork')
place(t, 'ren', TX - 2.6, TZ + 3.0, 200, 10.2); place(t, 'mia', TX + 2.4, TZ + 1.6, 160, 10.2)
face(t, 'ren', 'happy'); face(t, 'mia', 'laugh')
Pp(t - 0.02, 'attach', 'hammer', actor='ren', bone='rhand', offset=[0, -0.1, -0.3], rot=[90, 0, 0]); Pp(t, 'show', 'hammer')
Pp(t - 0.02, 'attach', 'plank', actor='mia', bone='rhand', offset=[-1.5, -0.1, -0.3], rot=[0, 0, 0]); Pp(t, 'show', 'plank')
anim(t, 'mia', 'carry', E(i['tree']) - t + 0.2)
for k in range(3):
    anim(t + 0.1 + k * 0.55, 'ren', 'swing', 0.5); fx(t + 0.45 + k * 0.55, 'stone')
shot('S66 Mia and me building a treehouse (crane up to them)', t, cam([TX + 1.0, 13.4, TZ + 21.0], [TX, 13.6, TZ + 1.0]), cam([TX + 0.6, 13.8, TZ + 14.0], [TX, 13.8, TZ + 2.0]), fov=(54, 48), orbit=-10)
t = S(i['lunch'])
place(t, 'ren', PX - 2.2, PZ - 2.4, 180, 0.25); place(t, 'mia', PX + 2.4, PZ - 2.4, 180, 0.25)
Pp(t, 'hide', 'hammer'); Pp(t, 'hide', 'plank')
anim(t, 'ren', 'sit', E(i['lunch']) - t + 0.3); anim(t, 'mia', 'sit', E(i['lunch']) - t + 0.3)
anim(t + 0.2, 'ren', 'laugh', 1.0, arms=True); face(t, 'ren', 'laugh'); face(t, 'mia', 'laugh')
fx(t, 'laugh')
shot('S67 sharing lunch every day (across the picnic table)', t, cam([PX + 0.2, 6.6, PZ + 11.0], [PX, 3.8, PZ - 2.4]), cam([PX + 0.2, 6.0, PZ + 9.6], [PX, 3.8, PZ - 2.4]), fov=(52, 46), orbit=10)
t = S(i['six'])
place(t, 'ren', TX - 2.4, TZ + 3.4, 180, 10.2); place(t, 'mia', TX + 2.2, TZ + 3.0, 180, 10.2)
anim(t, 'ren', 'wave', E(i['six']) - t + 0.2); anim(t, 'mia', 'cheer', E(i['six']) - t + 0.2)
face(t, 'ren', 'happy'); face(t, 'mia', 'happy')
fx(t, 'cheer')
shot('S68 six years of being best friends (pull back: the treehouse, "R + M")', t, cam([TX - 1.0, 13.6, TZ + 15.0], [TX, 13.6, TZ + 3.0]), cam([TX - 3.0, 9.0, TZ + 30.0], [TX, 11.0, TZ]), fov=(46, 54), ease='inout')
t = S(i['winter'])
light(t, 'nightin', 0.2)
place(t, 'ren', *OFF, 0); place(t, 'mia', *OFF, 0)
fx(t, 'sting')
shot('S69 then last winter (the hospital window, dark)', t, cam([X3 + 9.0, 8.0, -8.0], [X3, 3.0, 4.0]), cam([X3 + 7.6, 7.4, -6.6], [X3, 3.0, 4.0]), fov=(46, 40), ease='drift')
t = S(i['hosp'])
place(t, 'mia_gown', X3, 5.4, 0, 0.7); anim(t, 'mia_gown', 'sit', E(i['hosp']) - t + 0.4); face(t, 'mia_gown', 'sad')
fx(t, 'heartbeat')
shot('S70 Mia in a hospital bed', t, cam([X3 + 4.6, 5.6, -2.8], A('mia_gown', 3.3)), cam([X3 + 3.8, 5.4, -1.6], A('mia_gown', 3.3)), fov=(48, 42), orbit=12)
t = S(i['counter'])
light(t, 'memory', 0.2)
place(t, 'mia_gown', *OFF, 0)
place(t, 'ren', RC[0], RC[1], 180); place(t, 'gus', GUS[0], GUS[1], 0)
face(t, 'ren', 'cry'); face(t, 'gus', 'sad')
anim(t, 'ren', 'sob', E(i['surgery']) - t + 0.3)
act(t, 'fx', kind='tears', at={'actor': 'ren'}, d=E(i['surgery']) - t + 0.3, n=14)
shot('S71 and me, standing at this counter, crying', t, cam([X0 + 4.6, 6.6, 9.6], A('ren', 4.4)), cam([X0 + 4.2, 6.2, 8.4], A('ren', 4.4)), fov=(46, 40), hand=0.03)
t = S(i['takeall'])
shot('S72 "Take every memory I have of her." (close)', t, cam([X0 - 2.6, 5.6, 6.6], A('ren', 4.4)), cam([X0 - 2.4, 5.4, 6.0], A('ren', 4.4)), fov=(40, 36), hand=0.04)
t = S(i['surgery'])
pplace(t, 'jar_x', [X0 - 1.2, CTR, 3.6], yaw=180)
model(t, 'jar_x', 'jar_empty')
stream(t, A('ren', 4.9), PR('jar_x', 0.5), d=E(i['surgery']) - t, n=70, color=GOLD, arc=1.1)
model(t + 0.5, 'jar_x', 'jar_fill1'); model(t + 1.0, 'jar_x', 'jar_fill2'); model(t + 1.5, 'jar_x', 'jar_gold')
shot('S73 "I need the money for her surgery." (the memory pours out of me)', t, cam([X0 + 5.2, 7.2, 9.8], [X0 - 1.6, 4.6, 2.4]), cam([X0 + 4.8, 6.8, 8.8], [X0 - 1.6, 4.4, 2.6]), fov=(50, 44), orbit=14)

# ---------------------------------------------------------------- 20. present: I sold my best friend to save her
t = S(i['sold'])
light(t, 'day', 0.25)
Pp(t, 'hide', 'jar_x')
place(t, 'ren', X0 - 4.4, 0.6, 90); place(t, 'gus', GUS[0], GUS[1], 0); face(t, 'gus', 'sad')
place(t, 'mia', MC[0] + 0.6, MC[1] - 0.2, 180); face(t, 'mia', 'neutral')
place(t, 'vale', VC[0], VC[1], 180); face(t, 'vale', 'angry'); Pp(t, 'show', 'cane'); Pp(t, 'show', 'cash')
Pp(t - 0.02, 'attach', 'jar_ren', actor='ren', bone='chest', offset=[0, -0.95, -0.85], rot=[0, 0, 0], scale=1.3); Pp(t, 'show', 'jar_ren')
anim(t, 'ren', 'cradle', E(i['showed']) - t + 0.3)
face(t, 'ren', 'cry')
act(t, 'fx', kind='tears', at={'actor': 'ren'}, d=E(i['sold']) - t + 0.5, n=10)
shot('S74 I sold my best friend to save her (Ren, tears)', t, cam(front_cam(X0 - 4.4, 0.6, 90, 4.6, 4.6), A('ren', 4.5)), cam(front_cam(X0 - 4.4, 0.6, 90, 3.4, 4.6), A('ren', 4.5)), fov=(42, 36), ease='drift')
t = S(i['knew'])
light(t, 'memory', 0.2)
for k in ('ren', 'gus', 'vale', 'mia'):
    place(t, k, *OFF, 0)
Pp(t, 'hide', 'jar_ren'); Pp(t, 'hide', 'cane'); Pp(t, 'hide', 'cash')
place(t, 'mia', SEAT_M[0], SEAT_M[1], 0, 0.2); anim(t, 'mia', 'sit', E(i['knew']) - t + 0.4); face(t, 'mia', 'sad')
pplace(t, 'bag_m', [SEAT_S[0], 1.8, SEAT_S[1]], yaw=0)
shot('S75 and she knew the whole time (memory: Mia beside the empty seat)', t, cam([X1 + 1.6, 5.0, -11.4], A('mia', 3.6)), cam([X1 + 1.2, 4.8, -10.4], A('mia', 3.6)), fov=(46, 42), ease='drift')
t = S(i['allowed'])
light(t, 'day', 0.2)
place(t, 'mia', *OFF, 0); Pp(t, 'hide', 'bag_m')
shot("S76 she just wasn't allowed to tell me (the rule sign, slow push)", t, cam([X0 + 1.0, 9.4, -4.0], [X0, 11.1, 12.6]), cam([X0 + 0.4, 9.8, -2.2], [X0, 11.1, 12.6]), fov=(50, 48), ease='drift')
t = S(i['else'])
place(t, 'gus', GUS[0], GUS[1], 0); face(t, 'gus', 'smile')
place(t, 'ren', X0 - 4.4, 0.6, 90)
Pp(t, 'show', 'jar_ren'); anim(t, 'ren', 'cradle', S(i['miaq']) - t)
shot('S77 Gus told me something else', t, cam([X0 - 1.6, 5.4, 0.2], A('gus', 4.9)), cam([X0 - 1.2, 5.4, 1.0], A('gus', 4.9)), fov=(40, 36), hand=0.03, orbit=-8)
t = S(i['asked'])
light(t, 'memory', 0.2)
place(t, 'ren', *OFF, 0); Pp(t, 'hide', 'jar_ren')
place(t, 'mia', X0 + 4.0, -8.0, -90); place(t, 'gus', X0 + 8.4, -8.4, 90)
face(t, 'mia', 'smile'); anim(t, 'mia', 'point', E(i['asked']) - t, arms=True)
pplace(t, 'jar_win', WIN_JAR_IN, yaw=180)
anim(t + 0.4, 'gus', 'hold', 1.2, arms=True)
shot('S78 Mia asked him to put my jar in the window (memory)', t, cam([X0 + 6.2, 6.0, 2.4], [X0 + 6.2, 4.3, -8.4]), cam([X0 + 6.2, 5.6, 1.0], [X0 + 6.2, 4.2, -8.4]), fov=(54, 50), orbit=10)
t = S(i['showed'])
light(t, 'day', 0.2)
place(t, 'mia', *OFF, 0); place(t, 'gus', *OFF, 0)
pplace(t, 'jar_win', WIN_JAR_OUT, yaw=180)
sparkle(t + 0.2, WIN_JAR_OUT, n=24, radius=0.9, color=GOLD)
shot("S79 she couldn't tell me, so she showed me (the window from the street)", t, cam([75.4, 3.8, -12.0], [75.0, 3.3, -23.3]), cam([75.2, 3.4, -19.4], [75.0, 3.3, -23.3]), fov=(46, 36), ease='drift')

# ---------------------------------------------------------------- 21. "Mia!" - "Sorry... do I know you?"
t = S(i['turned'])
place(t, 'ren', X0 - 4.4, 0.6, 90); face(t, 'ren', 'shock'); anim(t, 'ren', 'cradle', S(i['miaq']) - t)
Pp(t - 0.02, 'attach', 'jar_ren', actor='ren', bone='chest', offset=[0, -0.95, -0.85], rot=[0, 0, 0], scale=1.3); Pp(t, 'show', 'jar_ren')
act(t + 0.05, 'turn', actor='ren', yaw=26, d=0.3)
MX = (X0 - 8.2, -8.8)     # Mia on her way out
place(t, 'mia', MX[0], MX[1], 0); face(t, 'mia', 'neutral')
fx(t, 'whoosh')
shot('S80 I turned around (whip)', t, cam([X0 - 0.2, 5.4, -5.4], A('ren', 4.5)), cam([X0 - 0.8, 5.2, -4.0], A('ren', 4.6)), fov=(48, 46), ease='whip')
t = S(i['miaq'])
face(t, 'ren', 'happy'); anim(t, 'ren', 'yell', E(i['miaq']) - t + 0.2, arms=True)
Pp(t - 0.02, 'hide', 'jar_ren')
shot('S81 "Mia!"', t, cam(front_cam(X0 - 4.4, 0.6, 26, 5.6, 4.8, 0.4), A('ren', 4.6)), cam(front_cam(X0 - 4.4, 0.6, 26, 4.6, 4.8, 0.3), A('ren', 4.6)), fov=(40, 34), ease='snap')
t = S(i['confused'])
place(t, 'mia', MX[0], MX[1], -150); face(t, 'mia', 'shock')
anim(t, 'mia', 'shrug', E(i['know']) - t + 0.3)
shot('S82 she looked at me, totally confused', t, cam(front_cam(MX[0], MX[1], -150, 6.0, 4.6), A('mia', 4.2)), cam(front_cam(MX[0], MX[1], -150, 4.8, 4.6), A('mia', 4.3)), fov=(42, 36), ease='out')
t = S(i['know'])
face(t, 'mia', 'neutral')
fx(E(i['know']) - 0.1, 'womp')
shot('S83 "Sorry... do I know you?" (close)', t, cam(front_cam(MX[0], MX[1], -150, 2.9, 4.7, 0.3), A('mia', 4.6)), cam(front_cam(MX[0], MX[1], -150, 2.6, 4.7, 0.2), A('mia', 4.6)), fov=(36, 32), ease='drift')
tdk = E(i['know']) - 0.05
face(tdk, 'ren', 'sad')
shot('S83b (Ren, crushed)', tdk, cam(front_cam(X0 - 4.4, 0.6, 26, 4.6, 4.8, -0.3), A('ren', 4.5)), cam(front_cam(X0 - 4.4, 0.6, 26, 5.6, 5.0, -0.3), A('ren', 4.5)), fov=(40, 40), ease='drift')

# ---------------------------------------------------------------- 22. now: the seat, the shop, the jar not for sale
t = S(i['now'])
place(t, 'ren', *OFF, 0)
place(t, 'mia', 87.6, -24.2, 180); door(t - 0.15, 'door_out', hold=1.6, deg=100); walk(t + 0.3, 'mia', 86.6, -17.0, 4.0); walk(t + 2.0, 'mia', 64.0, -10.8, 4.0)
anim(t + 0.05, 'mia', 'sad', E(i['now']) - t); face(t, 'mia', 'sad')
shot("S84 now she's the one without a best friend (she walks off alone)", t, cam([80.0, 5.6, -2.0], {'actor': 'mia', 'y': 4.0}), cam([70.0, 6.6, 0.0], {'actor': 'mia', 'y': 4.0}), fov=(52, 52), ease='inout')
t = S(i['seat'])
light(t, 'day')
place(t, 'mia', X1 - 6.0, -2.4, -90); walk(t + 0.05, 'mia', SEAT_M[0] - 0.2, -2.4, 5.0); place(t + 1.0, 'mia', SEAT_M[0], SEAT_M[1], 0, 0.2); anim(t + 1.0, 'mia', 'sit', 2.0); face(t + 1.0, 'mia', 'smile')
place(t, 'ren', SEAT_S[0], SEAT_S[1], 0, 0.2); anim(t, 'ren', 'sit', E(i['seat']) - t + 0.4); face(t, 'ren', 'smile')
pplace(t, 'bag_r', [SEAT_M[0], 1.8, SEAT_M[1]], yaw=0)
tsave = W('So every day', 'seat')
Pp(tsave - 0.5, 'attach', 'bag_r', actor='ren', bone='rhand', offset=[0, -0.6, 0], rot=[0, 0, 0])
anim(tsave - 0.5, 'ren', 'point', 0.9, arms=True)
Pp(tsave + 0.2, 'detach', 'bag_r', pos=[SEAT_S[0] + 1.8, 0.2, SEAT_S[1] + 0.3], yaw=90)
face(tsave, 'ren', 'happy')
for k in ('kid1', 'kid2'):
    pass
shot('S85 so every day, I save her a seat (the mirror of the start)', t, cam([X1 - 1.6, 9.0, -12.2], [X1 - 0.4, 3.4, -3.8]), cam([X1 - 1.2, 8.0, -11.2], [X1 - 0.4, 3.6, -3.8]), fov=(62, 58), orbit=-8)
t = S(i['work'])
place(t, 'mia', *OFF, 0); Pp(t, 'hide', 'bag_r')
place(t, 'gus', GUS[0] - 0.6, GUS[1], 0); face(t, 'gus', 'smile')
place(t, 'ren', X0 - 4.0, -4.0, -150); face(t, 'ren', 'smile')
Pp(t - 0.02, 'attach', 'broom', actor='ren', bone='rhand', offset=[0, 0.2, -0.2], rot=[0, 0, 0]); Pp(t, 'show', 'broom')
anim(t, 'ren', 'dust', E(i['work']) - t)
pplace(t, 'jar_nfs', [X0 + 4.4, 9.74, 12.3], yaw=0, scale=1.15)
tnfs = W('And every day after', 'sale')
shot("S86 every day after school I work at Gus's shop (sweeping)", t, cam([X0 + 2.0, 6.4, 1.6], A('ren', 4.0)), cam([X0 + 1.2, 6.2, 1.0], A('ren', 4.2)), fov=(54, 50), orbit=10)
shot("S86b ... because her jar isn't for sale (NOT FOR SALE, on the shelf behind Gus)", tnfs - 0.7, cam([X0 + 3.4, 8.6, 5.4], [X0 + 4.0, 9.9, 12.3]), cam([X0 + 3.7, 9.2, 7.2], [X0 + 4.0, 9.9, 12.3]), fov=(40, 36), ease='out')
sparkle(tnfs - 0.4, [X0 + 4.0, 10.0, 12.3], n=22, radius=0.8, color=[1.0, 0.95, 0.75])
t = S(i['notto'])
Pp(t, 'hide', 'broom')
place(t, 'vale', 76.0, -15.6, 0); face(t, 'vale', 'angry')
anim(t + 0.6, 'vale', 'headshake', 0.6); walk(t + 0.9, 'vale', 64.0, -12.0, 4.0)
Pp(t - 0.02, 'attach', 'cane', actor='vale', bone='rhand', offset=[0, 0, 0], rot=[0, 0, 0]); Pp(t, 'show', 'cane')
pplace(t, 'jar_nfs', WIN_JAR_OUT, yaw=180, scale=1.15)
shot('S87 not to anyone (Vale outside the window, frowning)', t, cam([75.2, 4.8, -21.0], A('vale', 4.7)), cam([75.6, 4.8, -20.4], A('vale', 4.7)), fov=(46, 42), hand=0.03)
t = S(i['except'])
Pp(t, 'hide', 'cane'); place(t, 'vale', *OFF, 0)
pplace(t, 'jar_nfs', [X0 + 4.4, 9.74, 12.3], yaw=0, scale=1.15)
pplace(t, 'fund', [X0 - 3.0, CTR, 3.4], yaw=0)
place(t, 'ren', X0 - 3.0, 1.0, 180); face(t, 'ren', 'smug')
anim(t, 'ren', 'hold', 0.7, arms=True)
pplace(t + 0.05, 'coin', [X0 - 3.0, CTR + 1.8, 3.4], yaw=0); Pp(t + 0.1, 'move', 'coin', to=[X0 - 3.0, CTR + 0.25, 3.4], d=0.3, ease='in')
fx(t + 0.4, 'ding')
shot("S88 except me (a coin into MIA'S JAR FUND)", t, cam([X0 - 1.6, 5.4, 0.2], [X0 - 3.0, CTR + 0.6, 3.4]), cam([X0 - 2.0, 5.0, 1.0], [X0 - 3.0, CTR + 0.6, 3.4]), fov=(40, 34), ease='out')
t = S(i['says'])
Pp(t, 'hide', 'coin')
place(t, 'gus', GUS[0], GUS[1], 0); face(t, 'gus', 'smile')
anim(t, 'gus', 'nod', 1.0)
shot("S89 Gus says some things you can't buy back (both, warm)", t, cam([X0 + 5.2, 7.2, 10.6], A('ren', 4.6)), cam([X0 + 4.8, 6.8, 9.8], A('ren', 4.6)), fov=(48, 44), orbit=12)
t = S(i['someday'])
place(t, 'ren', X0 - 3.0, 1.0, 160); face(t, 'ren', 'happy')
pplace(t, 'jar_nfs', [X0 + 4.4, 9.74, 12.3], yaw=0, scale=1.15)
anim(t, 'ren', 'lookup', E(i['someday']) - t + 0.8)
fx(t, 'sparkle')
shot("S90 someday, I'm going to prove him wrong (Ren looks up at Mia's jar; crane up and back to the whole shop)", t,
     cam(front_cam(X0 - 3.0, 1.0, 160, 6.0, 5.0), A('ren', 4.9)), cam([X0 - 6.4, 11.4, -9.6], [X0 + 1.6, 7.2, 9.0]), fov=(44, 56), ease='inout', orbit=14)
sparkle(t + 0.6, [X0 + 4.4, 10.5, 12.3], n=30, radius=1.0, color=[1.0, 0.95, 0.75], d=1.4)

# ---------------------------------------------------------------- lip sync spans
for who, (a, b) in zip(SPEAKERS, talk_spans):
    if who is None:
        continue
    act(a - 0.25, 'talk', actor=who, d=round(b - a + 0.25, 3))

# ---------------------------------------------------------------- camera polish: nothing sits still
# shots that got no camera move of their own: a gentle orbit on people (alternating direction), handheld on objects,
# and a slight push so even a 'static' framing drifts in
for s_ in shots:
    if isinstance(s_['to']['look'], dict) and 'actor' in s_['to']['look']:
        s_['fov'] = [max(s_['fov'][0], 42), max(s_['fov'][1], 40)]
for k, s_ in enumerate(sorted(shots, key=lambda q: q['t'])):
    if not any(x in s_ for x in ('orbit', 'hand', 'roll')):
        if isinstance(s_['to']['look'], dict):
            s_['orbit'] = 7 if k % 2 else -7
        else:
            s_['hand'] = 0.025
    if s_.get('ease') == 'inout' and s_['from']['pos'] == s_['to']['pos']:
        s_['fov'] = [s_['fov'][0], s_['fov'][1] - 3]

# ---------------------------------------------------------------- impact kicks on every hit the sound makes
KICK = {'crash': (0.4, 0.6), 'stone': (0.1, 0.3), 'sting': (0.1, 0.35), 'ding': (0.03, 0.2), 'heartbeat': (0.05, 0.3)}
for e in sfx:
    if e['name'] in KICK:
        amp, d = KICK[e['name']]
        actions.append({'t': e['t'], 'a': 'camkick', 'amp': amp, 'd': d})

# ---------------------------------------------------------------- poses end when the actor moves to a new place
places = {}
for a_ in actions:
    if a_['a'] == 'place' and 'actor' in a_:
        places.setdefault(a_['actor'], []).append(a_['t'])
for a_ in actions:
    if a_['a'] == 'anim':
        for pt in places.get(a_['actor'], []):
            if a_['t'] + 0.05 < pt < a_['t'] + a_['d'] + 0.2:
                a_['d'] = round(max(0.1, pt - a_['t'] - 0.22), 3)

# ---------------------------------------------------------------- assemble
for s_ in shots:
    for k in ('orbit',):
        if s_.get(k) == 0:
            s_.pop(k)
shots.sort(key=lambda s: s['t'])
for k, s in enumerate(shots):
    nxt = shots[k + 1]['t'] if k + 1 < len(shots) else END
    s['d'] = round(max(0.3, nxt - s['t']), 3)

base = json.load(open(os.path.join(ROOT, 'stories', '03_last_words', 'story.json')))
look = dict(base['look'])
look.update(sunDir=[-0.35, 0.85, 0.3], grade='saturate(1.15) contrast(1.08) sepia(0.06)')
story = {
    'id': '06_memory_pawn',
    'title': 'In This World, You Can Sell Your Memories at the Pawn Shop 🧠',
    'duration': round(END, 2),
    'fps': 30,
    'map': 'memory_town',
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
