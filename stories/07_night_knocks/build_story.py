"""Build stories/07_night_knocks/story.json from the approved narration + a shot/action plan.

Timing is estimated (Adam sped up ~1.4x is about 3.9 words/s) until the real voiceover arrives; then tools/retime_to_vo.py
warps every shot/action/sfx to the voice and sets exact word captions (make.sh).
Map: shared/maps/knock_town.json (tools/gen_map_knock.py; its docstring lists the key spots).
usage: python3 stories/07_night_knocks/build_story.py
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
from layers import coat, sleeves, skirt, ring   # noqa: E402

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
KEY = {'midnight', 'knocks', 'knock', 'Once', 'every', 'person', 'inside', 'last', 'Visitor', 'gone', 'cold', 'air', 'wet', 'handprint',
       'six', 'kids', 'mailman', 'alone', 'One', 'four', 'seconds', 'Mrs', 'Pell', 'forty', 'years', 'two', 'Harold', 'plate', '1985',
       'Me', 'door', 'kid', 'Mom', 'Dad', 'me', 'rocks', 'job', 'Three', 'Open', 'close', 'bed', 'Six', 'late', 'safe', 'Tuesday',
       'Twice', 'times', 'yanked', 'Nobody', 'morning', 'laughed', 'miscounted', 'buddy', 'never', 'miscounts', 'weird', 'leftovers',
       'warm', 'closet', 'shut', 'noticed', 'stopped', 'why', 'nicer', 'family', 'little', 'boy', 'decision', 'Midnight', 'Two', 'Four',
       'first', 'running', 'stairs', 'Ren', 'doorknob', 'itself', 'creaked', 'saw', 'duck', 'Eight', 'feet', 'tall', 'grey', 'coat',
       'dripping', 'Fingers', 'twice', 'hourglass', 'sand', 'finger', 'pointed', 'room', 'opened', 'clothes', 'old', 'man', 'cardigan',
       'Grey', 'skin', 'Eyes', 'marbles', 'smiled', 'Hello', 'stay', 'grabbed', 'collar', 'dark', 'scream', 'waved', 'next', 'night',
       'right', 'counting', 'cried', 'week', 'heard', 'tiny', 'Welcome', 'home', 'Tonight', 'again', 'scare'}
RED = {'midnight', 'gone', 'wet', 'handprint', 'died', 'four', 'Four', 'never', 'miscounts', 'weird', 'disappearing', 'Visitor',
       'dripping', 'hourglass', 'Grey', 'marbles', 'grabbed', 'dragged', 'dark', 'scream', 'Midnight', 'Nobody', 'tiny'}
chunks, cur = [], []
for (si, w, tt) in word_t:
    clean = re.sub(r"[^\w'!-]", '', w).rstrip('!')
    cur.append(('{r}' if clean in RED else '{y}' if clean in KEY else '') + w)
    if len(cur) == 1:
        c_t = tt
    if len(cur) >= 3 or (re.search(r'[.?!,":]$', w) and w not in ('Mrs.',)):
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
    return {'pos': [round(v, 3) for v in pos], 'look': look if isinstance(look, dict) else [round(v, 3) for v in look]}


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


def smoke(t, at, d=1.2, n=12, size=None):
    kw = {'size': size} if size else {}
    act(t, 'fx', kind='smoke', at=at, d=d, n=n, **kw)


def sparkle(t, at, n=16, radius=0.6, color=None, d=0.9):
    kw = {'color': color} if color else {}
    act(t, 'fx', kind='sparkle', at=at, d=d, n=n, radius=radius, **kw)


def knock(t, door='house_door', amp=1.2, soft=False):
    """one knock: the sound, the door jolts on its hinges, a little camera kick"""
    fx(t, 'knock_soft' if soft else 'knock')
    limb(t, door, 'door', [0, -amp, 0], d=0.05, ease='out')
    limb(t + 0.06, door, 'door', [0, 0, 0], d=0.12, ease='inout')


def door_open(t, door, deg=-85, d=0.5, ease='out'):
    limb(t, door, 'door', [0, deg, 0], d=d, ease=ease)


def door_close(t, door, d=0.4):
    limb(t, door, 'door', [0, 0, 0], d=d, ease='in')


def clock(t, hh, mm, d=0.01):
    limb(t, 'clock', 'min', [0, 0, mm * 6], d=d)
    limb(t, 'clock', 'hour', [0, 0, (hh % 12) * 30 + mm * 0.5], d=d)


OFF = [2000, 2000]

# ---------------------------------------------------------------- places (see tools/gen_map_knock.py)
X0, X1, X2, X3, X4 = 420.0, 560.0, 700.0, 840.0, 980.0
DOOR_X = X0 - 12.0                 # Ren's front door (inside set): centre x, wall z -14
REN_AT_DOOR = (X0 - 12.0, -11.6)   # Ren standing at the door, facing it (yaw 0)
STAIR_X = X0 + 15.5


def step_h(z):
    """standing height ON the step under depth z: on top of the tread + runner (feet never sunk into them: Z-fighting)"""
    k = max(0, min(11, int((z + 6.0) // 1.2)))
    return round((k + 1) * 0.75 + 0.17, 3)


def stair_h(z):
    """standing height on Ren's stairs at depth z (bottom step z -5.4 h 0.75 .. top step z 7.8 h 9.0), landing h 9.14"""
    if z >= 8.4:
        return 9.14
    if z <= -6.0:
        return 0.0
    return round(max(0.0, 0.75 + (z + 5.4) * 0.625), 3)


# ---------------------------------------------------------------- actors
actors = {k: copy.deepcopy(v) for k, v in cast.items()}
PJ = [(250, 120, 120), (120, 180, 250), (250, 220, 120), (150, 220, 150), (210, 150, 240), (250, 170, 110)]
HAIR6 = ['pigtails', 'spiky', 'buns', 'messy', 'ponytail', 'curly']
FACES6 = ['sparkle', 'anime', 'lashes', 'sparkle', 'anime', 'smug']
SKIN_F = [214, 160, 120]
for k in range(6):
    actors[f'kid{k + 1}'] = {
        'name': f'Kid {k + 1}', 'skin': SKIN_F, 'faceStyle': FACES6[k], 'face': 'smile', 'hair': HAIR6[k], 'hairColor': [60, 36, 24],
        'shirt': {'style': 'long', 'color': list(PJ[k]), 'color2': [255, 255, 255], 'pattern': 'stars' if k % 2 else 'stripes'},
        'pants': {'style': 'pants', 'color': list(PJ[k]), 'color2': [255, 255, 255], 'pattern': 'stars' if k % 2 else 'stripes'},
        'shoes': [240, 240, 240], 'scale': round(0.62 + k * 0.055, 3)}
actors['kmom'] = {'name': 'Kids\' mom', 'skin': SKIN_F, 'faceStyle': 'lady', 'face': 'smile', 'hair': 'curly', 'hairColor': [40, 26, 20],
                  'shirt': {'style': 'long', 'color': [240, 170, 190]}, 'pants': {'style': 'pants', 'color': [240, 170, 190], 'color2': [255, 255, 255], 'pattern': 'polka'},
                  'shoes': [240, 200, 210], 'armSpread': 0.12,
                  'layers': coat({'color': [230, 120, 150], 'pattern': 'knitfine'}, length=2.0, open_w=0.6) + sleeves({'color': [230, 120, 150], 'pattern': 'knitfine'}, 1.8)}
actors['kdad'] = {'name': 'Kids\' dad', 'skin': SKIN_F, 'faceStyle': 'mustache', 'face': 'smile', 'hair': 'beanie', 'hairColor': [40, 26, 20], 'hatColor': [60, 140, 90],
                  'shirt': {'style': 'long', 'color': [90, 110, 180], 'color2': [40, 50, 90], 'pattern': 'plaid', 'color3': [40, 50, 90]},
                  'pants': {'style': 'pants', 'color': [90, 110, 180], 'color2': [40, 50, 90], 'pattern': 'plaid', 'color3': [40, 50, 90]}, 'shoes': [90, 60, 40]}
for k in ('mom', 'dad', 'pell', 'harold', 'mailman', 'kmom', 'kdad'):
    actors[k]['scale'] = 1.1         # grown-ups a little taller than Ren and the kids
for k in actors:
    actors[k]['start'] = [OFF[0], OFF[1], 0]
    actors[k]['face'] = actors[k].get('face', 'smile')
    actors[k]['num'] = None

# ---------------------------------------------------------------- props
SAND = {'color': [255, 170, 60], 'i': 4, 'r': 9, 'y': 7.45, 'halo': 1.4, 'haloOpacity': 0.55}
props = {
    'clock': {'model': 'wall_clock', 'pos': [X0 - 6.0, 10.5, -13.6], 'yaw': 180},
    'house_door': {'model': 'front_door', 'pos': [X0 - 13.9, 0.2, -14.3], 'yaw': 0},
    'house_print': {'model': 'handprint', 'pos': [X0 - 12.3, 3.9, -14.62], 'yaw': 0, 'visible': False},
    'house_mat': {'model': 'doormat', 'pos': [X0 - 12.0, 0.2, -16.4], 'yaw': 0},
    'ren_door': {'model': 'front_door', 'pos': [-13.46, 0.8, -26.75], 'yaw': 180},
    'ren_print': {'model': 'handprint', 'pos': [-15.6, 4.5, -26.39], 'yaw': 180, 'visible': False},
    'ren_mat': {'model': 'doormat', 'pos': [-15.36, 0.8, -24.9], 'yaw': 180},
    'pell_door': {'model': 'pell_door', 'pos': [124.54, 0.8, -26.75], 'yaw': 180},
    'kids_door': {'model': 'kids_door', 'pos': [X4 - 1.9, 0.2, -7.3], 'yaw': 0},
    'fridge': {'model': 'fridge', 'pos': [X0 - 3.0, 0.2, 12.0], 'yaw': 0, 'glow': {'color': [220, 236, 255], 'i': 0, 'r': 8, 'y': 4.0, 'halo': 0}},
    'closet': {'model': 'closet', 'pos': [X1 - 10.3, 0.2, 2.5], 'yaw': -90},
    'alarm': {'model': 'alarm_1200', 'pos': [X1 + 4.4, 2.7, 8.0], 'yaw': 0},
    'ptable': {'model': 'pell_table_one', 'pos': [X2, 0.2, 0.0], 'yaw': 0},
    'photo': {'model': 'photo_harold', 'pos': [X2, 6.3, 8.5], 'yaw': 0},
    'plate': {'model': 'plate_food', 'visible': False},
    'knob': {'model': 'knob_insert', 'pos': [1500.0, 5.0, 1500.0], 'yaw': 0},
    'takeout': {'model': 'takeout', 'pos': [X1 - 10.9, 0.5, 3.9], 'yaw': -90},
    'drum': {'model': 'drumstick', 'visible': False},
    'visitor': {'model': 'visitor', 'pos': [OFF[0], 0, OFF[1]], 'yaw': 180, 'glow': SAND},
    'puddle': {'model': 'puddle', 'pos': [OFF[0], 0, OFF[1]], 'yaw': 0, 'visible': False},
}
TABLE_TOP = 2.69

# ---------------------------------------------------------------- dialogue (lip sync): who says each quoted line, in order
SPEAKERS = ['mom', 'dad', 'pell', 'dad', 'harold', 'pell']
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
    'hook': 'In this world', 'once': 'Once for every', 'open': 'And you have to open', 'dont': "If you don't", 'seen': 'You see, nobody',
    'gone': 'By the time', 'leaves': 'All it leaves', 'six': 'The family next door', 'mail': 'The mailman', 'bed4': 'One knock, and',
    'pell': 'And old Mrs.', 'forty': "She's lived alone", 'two': 'But every night', 'plate': 'She says', 'died': 'Harold died',
    'me': 'Me?', 'doorkid': "I'm the door kid", 'rocks': 'Mom and Dad sleep', 'three': 'Three knocks.', 'mdm': 'Mom, Dad, me.',
    'occ': 'Open, close', 'sixyrs': 'Six years, and', 'notonce': 'Not once', 'says': 'Mom always says', 'safe': "It's counting to keep",
    'tues': 'Then last Tuesday', 'k1': 'Once.', 'k2': 'Twice.', 'k3': 'Three times.', 'k4': 'And then...', 'yank': 'I yanked',
    'nobody': 'Nobody.', 'cold': 'Just cold air', 'morning': 'In the morning', 'laughed': 'He laughed', 'misc': '"It miscounted',
    'never': 'But it never', 'weird': 'And then things', 'left': 'Our leftovers', 'warm': 'My bed was', 'closet': 'My closet door',
    'every4': 'And every single', 'noticed': 'Then I noticed', 'stopped': 'Mrs. Pell had', 'asked': 'So I knocked',
    'moved': 'She smiled at me', 'nicer': 'He found a nicer', 'boy': 'With a little boy', 'decision': 'That night',
    'midnight': 'Midnight.', 'n1': 'One.', 'n2': 'Two.', 'n3': 'Three.', 'n4': 'Four.', 'first': 'And for the first time',
    'dad': 'Dad came running', 'renq': '"Ren!', 'what': 'What did you do', 'knob': 'The doorknob', 'creak': 'The door creaked',
    'saw': "And that's when", 'duck': 'The Visitor had to duck', 'eight': 'Eight feet tall', 'fingers': 'Fingers twice',
    'face': 'And where its face', 'raised': 'It raised', 'atdad': 'It pointed at Dad', 'c1': 'One.', 'atmom': 'At Mom.',
    'atme': 'At me.', 'upstairs': 'Then it turned', 'room': 'Into my room', 'opened': 'It opened my closet', 'there': 'And there',
    'grey': 'Grey skin', 'eyes': 'Eyes like', 'smiled': 'He smiled', 'hello': '"Hello, Ren', 'harold': "I'm Harold",
    'stay': 'Can I stay', 'grabbed': 'The Visitor grabbed', 'scream': "Harold didn't", 'waved': 'He just waved',
    'next': 'The next night', 'mdm2': 'Mom, Dad, me.', 'right': 'Mom was right', 'scare': 'It was never', 'keep': 'It was counting',
    'andpell': 'And Mrs. Pell?', 'cried': 'She cried', 'lastnight': 'Then last night', 'tiny': 'Three tiny', 'notv': 'Not the Visitor',
    'welcome': 'She opened the door', 'tonight': 'Tonight'}.items()}
# repeated sentence starts: take the later occurrence where needed
i['c1'] = [k for k, s in enumerate(sentences) if s == 'One.'][1]
i['c2'] = [k for k, s in enumerate(sentences) if s == 'Two.'][1]
i['c3'] = [k for k, s in enumerate(sentences) if s == 'Three.'][1]
i['n1'] = [k for k, s in enumerate(sentences) if s == 'One.'][0]
i['n2'] = [k for k, s in enumerate(sentences) if s == 'Two.'][0]
i['n3'] = [k for k, s in enumerate(sentences) if s == 'Three.'][0]
i['mdm2'] = [k for k, s in enumerate(sentences) if s == 'Mom, Dad, me.'][1]

light(0, 'nightin')
clock(0, 11, 59)

# ---------------------------------------------------------------- staging in Ren's hall (door x DOOR_X, wall z -14)
REN_OPEN = (DOOR_X + 2.8, -11.0)                          # Ren at the knob side, clear of the door's swing
Y_OPEN = yaw_to(*REN_OPEN, DOOR_X + 1.45, -14.0)
REN_WAIT = (DOOR_X + 3.0, -8.6)                           # where he waits for the knocks: a step back, to the side
Y_WAIT = yaw_to(*REN_WAIT, DOOR_X, -14.0)
REN_BACK = (DOOR_X + 4.6, -5.0)                           # where he backs away to when the door creaks open
VIS_IN = (DOOR_X, -8.4)                                   # the Visitor stops here inside the hall
DAD_SPOT = (X0 + 8.0, -5.0)
MOM_STAIR = (STAIR_X + 0.6, 1.8)


def ren_close(t, name, ease='snap', fov=(44, 38), spot=REN_WAIT, yaw=None, h=4.8, d0=5.9, d1=5.7, side=0.3):
    """Ren's face at the door, from the door side (the only side his face can be seen from while he faces the door)"""
    yaw = Y_WAIT if yaw is None else yaw
    shot(name, t, cam(front_cam(spot[0], spot[1], yaw, d0, h, side), A('ren', 4.7)), cam(front_cam(spot[0], spot[1], yaw, d1, h, side * 0.7), A('ren', 4.7)),
         fov=fov, ease=ease)


def door_insert(t, name, k=0):
    off = [(-2.4, 5.0, -6.4), (-1.6, 3.2, -7.0), (0.6, 6.4, -6.6), (-2.8, 4.2, -6.8)][k % 4]
    p = [DOOR_X + off[0], off[1], off[2]]
    shot(name, t, cam(p, [DOOR_X, 4.4, -14.0]), cam(add3(p, [0, 0, -0.9]), [DOOR_X, 4.4, -14.0]), fov=(58, 52), ease='snap')


# ---------------------------------------------------------------- 0. HOOK: midnight, something knocks on your front door
t = S(i['hook'])
place(t, 'ren', *OFF, 0)
tmid = W(i['hook'], 'midnight')
clock(tmid - 0.15, 12, 0, d=0.15); fx(tmid - 0.1, 'chime')
shot('S01 midnight: the hall clock ticks to twelve', t, cam([X0 - 6.0, 9.2, -5.4], [X0 - 6.0, 10.3, -13.6]), cam([X0 - 6.0, 9.8, -7.6], [X0 - 6.0, 10.4, -13.6]),
     fov=(48, 42), ease='out')
tkn = W(i['hook'], 'knocks')
knock(tkn); act(tkn, 'camkick', amp=0.25, d=0.3)
shot('S01b ...something knocks on your front door (low, inside, the door jolts)', tkn - 0.25,
     cam([DOOR_X + 3.2, 1.4, -6.5], [DOOR_X, 4.2, -14.0]), cam([DOOR_X + 2.0, 1.8, -8.6], [DOOR_X, 4.4, -14.0]), fov=(58, 50), ease='out', roll=[-4, -2])

# ---------------------------------------------------------------- 1. once for every person who lives inside (the house at midnight)
t = S(i['once'])
light(t, 'moon')
shot('S02 once for every person who lives inside (Ren\'s house at midnight, crane down)', t,
     cam([-14.0, 22.0, 12.0], [-12.0, 12.0, -30.0]), cam([-14.0, 9.0, 2.0], [-12.0, 8.0, -30.0]), fov=(60, 56))
tper = W(i['once'], 'person')

# ---------------------------------------------------------------- 2. you have to open the door before the last knock
t = S(i['open'])
light(t, 'nightin')
place(t, 'ren', DOOR_X + 5.0, -1.0, 200); walk(t + 0.05, 'ren', *REN_OPEN, 6.0)
face(t, 'ren', 'neutral')
tlast = W(i['open'], 'last')
turn(tlast - 0.5, 'ren', Y_OPEN, d=0.2)
door_open(tlast - 0.2, 'house_door', -75, d=0.45); fx(tlast - 0.2, 'door')
anim(tlast - 0.45, 'ren', 'hold', 0.8, arms=True)
shot('S03 open the door before the last knock (Ren hurries to the door)', t,
     cam([DOOR_X + 8.6, 7.0, -12.8], A('ren', 4.4)), cam([DOOR_X + 8.8, 6.6, -11.8], [DOOR_X + 2.0, 4.6, -12.0]), fov=(60, 56))

# ---------------------------------------------------------------- 3. if you don't, it comes in to count you itself
t = S(i['dont'])
door_close(t - 0.05, 'house_door', d=0.2)
place(t, 'ren', *OFF, 0)
tcome = W(i['dont'], 'comes')
door_open(tcome - 0.3, 'house_door', -70, d=1.6, ease='inout'); fx(tcome - 0.3, 'creak')
smoke(tcome + 0.3, [DOOR_X, 1.2, -13.2], d=2.0, n=18, size=2.2)
fx(E(i['dont']) - 0.4, 'sting')
shot('S04 if you don\'t, it comes in to count you itself (floor level, the door creaks open on its own)', t,
     cam([DOOR_X + 1.6, 0.9, -5.0], [DOOR_X, 3.4, -14.0]), cam([DOOR_X + 1.2, 1.2, -7.6], [DOOR_X - 0.2, 3.6, -16.0]), fov=(56, 48), ease='inout', roll=[3, 6])

# ---------------------------------------------------------------- 4. nobody has ever seen the Visitor (the street at midnight)
t = S(i['seen'])
door_close(t, 'house_door', d=0.01)
light(t, 'moon')
shot('S05 nobody has ever seen the Visitor (high wide over the street at midnight)', t,
     cam([60.0, 30.0, 22.0], [20.0, 4.0, -24.0]), cam([40.0, 24.0, 16.0], [0.0, 4.0, -24.0]), fov=(60, 58), ease='linear')
fx(t, 'wind')

# ---------------------------------------------------------------- 5. by the time you open the door, it's gone (the kids' door: empty night)
t = S(i['gone'])
light(t, 'nightin')
place(t, 'kdad', X4 + 2.3, -3.9, 0); face(t, 'kdad', 'neutral')
tdo = W(i['gone'], 'open')
door_open(tdo - 0.1, 'kids_door', -80, d=0.4); fx(tdo - 0.1, 'door')
tgone = W(i['gone'], 'gone')
face(tgone, 'kdad', 'shock'); fx(tgone, 'whoosh')
smoke(tgone - 0.2, [X4, 2.0, -7.6], d=1.4, n=10, size=1.6)
shot('S06 by the time you open the door, it\'s gone (over his shoulder: empty night)', t,
     cam([X4 + 0.8, 8.2, 3.2], [X4 + 0.2, 4.2, -10.0]), cam([X4 + 0.8, 7.8, 1.8], [X4 + 0.2, 4.2, -10.0]), fov=(56, 50))

# ---------------------------------------------------------------- 6. cold air and a wet handprint on the wood
t = S(i['leaves'])
place(t, 'kdad', *OFF, 0); door_close(t, 'kids_door', d=0.01)
light(t, 'moon')
Pp(t, 'show', 'ren_print')
twet = W(i['leaves'], 'wet')
fx(twet, 'drip'); fx(twet + 0.5, 'drip')
smoke(t, [-15.36, 3.0, -25.6], d=1.6, n=10, size=1.6)
shot('S07 cold air and a wet handprint on the wood (push in on the door)', t,
     cam([-15.0, 5.0, -16.0], [-15.36, 4.6, -27.0]), cam([-15.3, 4.9, -20.4], [-15.5, 4.8, -27.0]), fov=(48, 36), ease='out')

# ---------------------------------------------------------------- 7. the family next door: six kids in a line, six knocks
t = S(i['six'])
light(t, 'nightin')
QZ = [-4.6 + k * 1.95 for k in range(6)]
line = ['kid1', 'kid2', 'kid3', 'kid4', 'kid5', 'kid6', 'kmom', 'kdad']
for k, who in enumerate(line[:6]):
    place(t, who, X4 + (0.2 if k % 2 else -0.2), QZ[k], 0); face(t, who, 'neutral')
place(t, 'kmom', X4 - 4.8, 3.0, 0); place(t, 'kdad', X4 - 4.8, 5.6, 0)     # the parents wait beside the queue, not in it
face(t, 'kmom', 'smile'); face(t, 'kdad', 'neutral')
shot('S08 the family next door has six kids (side, the queue up to the door)', t,
     cam([X4 + 12.0, 6.4, 3.0], [X4 - 0.6, 3.6, -2.4]), cam([X4 + 11.0, 6.0, 0.6], [X4 - 0.6, 3.4, -3.0]), fov=(64, 60), ease='linear')
tline = W(i['six'], 'line')
for k in range(6):
    tk = tline + 0.35 + k * 0.33
    knock(tk, 'kids_door', amp=1.0)
    face(tk, line[k], 'happy')
shot('S08b ...and wait for six knocks (front-left, kids counting)', tline,
     cam([X4 + 2.2, 8.4, -6.4], [X4 - 0.4, 2.6, 2.4]), cam([X4 + 2.0, 8.2, -6.0], [X4 - 0.4, 2.6, 2.4]), fov=(58, 54), ease='out')

# ---------------------------------------------------------------- 8-9. the mailman lives alone; one knock, back in bed in four seconds
t = S(i['mail'])
for who in line:
    place(t, who, *OFF, 0)
place(t, 'mailman', X3 - 1.0, 0.6, 30, 0.0); face(t, 'mailman', 'sad')
anim(t, 'mailman', 'sad', E(i['mail']) - t + 0.2)
shot('S09 the mailman lives alone (his small room)', t, cam([X3 - 5.8, 7.2, -6.2], A('mailman', 4.6)), cam([X3 - 5.0, 6.6, -5.0], A('mailman', 4.6)), fov=(56, 50))
t = S(i['bed4'])
fx(t, 'knock')
place(t, 'mailman', X3 - 5.5, -9.6, 180); face(t, 'mailman', 'happy')
walk(t + 0.25, 'mailman', X3 - 0.8, 2.6, 14.0)        # stops clear of the bed frame, then dives
tb = t + 0.25 + math.hypot(4.7, 12.2) / 14.0
walk(tb, 'mailman', X3 + 3.0, 3.8, 6.0, h=1.0, arc=2.6)   # dives OVER the mattress edge, not through it
tland = tb + math.hypot(3.8, 1.2) / 6.0
place(tland + 0.05, 'mailman', X3 + 3.0, 3.8, 0, 1.0); anim(tland + 0.05, 'mailman', 'sit', E(i['bed4']) - tland + 0.6)
face(tland + 0.05, 'mailman', 'sleep'); fx(tland + 0.2, 'pop'); fx(tland + 0.5, 'snore')
fx(t + 0.25, 'whoosh')
shot('S10 one knock, back in bed in four seconds (whip-pan with him)', t, cam([X3 + 2.0, 7.4, -6.6], [X3 - 5.5, 4.0, -9.4]), cam([X3 - 2.0, 7.0, -4.6], [X3 + 3.0, 3.4, 3.8]), fov=(62, 58), ease='whip')

# ---------------------------------------------------------------- 10-11. old Mrs. Pell, at the end of our street
t = S(i['pell'])
place(t, 'mailman', *OFF, 0)
light(t, 'moon')
place(t, 'pell', 127.84, -23.8, 180, 0.8); anim(t, 'pell', 'sit', E(i['pell'] + 1) - t + 0.3); face(t, 'pell', 'smile')
shot('S11 and old Mrs. Pell, at the end of our street (wide on the turret, down to her rocking chair)', t,
     cam([126.0, 18.0, 8.0], [132.0, 14.0, -28.0]), cam([129.8, 6.4, -14.6], A('pell', 3.6)), fov=(62, 50))
fx(t, 'wind')

# ---------------------------------------------------------------- 12. she's lived alone for forty years (one plate at her table)
t = S(i['forty'])
light(t, 'nightin')
place(t, 'pell', X2, -2.9, 180, 0.2); anim(t, 'pell', 'sit', E(i['forty']) - t + 0.4); face(t, 'pell', 'sad')
shot('S12 she\'s lived alone for forty years (across the table, past the empty chair)', t,
     cam([X2 + 3.8, 6.8, 7.0], A('pell', 4.0)), cam([X2 + 3.0, 6.4, 6.2], A('pell', 4.0)), fov=(54, 50))

# ---------------------------------------------------------------- 13. but every night, she gets two knocks
t = S(i['two'])
light(t, 'moon')
place(t, 'pell', *OFF, 0)
tk2 = W(i['two'], 'two')
knock(tk2 - 0.1, 'pell_door'); knock(tk2 + 0.3, 'pell_door')
shot('S13 every night, she gets two knocks (her purple door)', t,
     cam([122.64, 5.2, -15.4], [122.64, 4.6, -27.0]), cam([122.64, 5.0, -18.6], [122.64, 4.8, -27.0]), fov=(50, 42), ease='out', hand=0.02)

# ---------------------------------------------------------------- 14. she says it's Harold; she sets a plate for him
t = S(i['plate'])
light(t, 'nightin')
PS = (X2 + 3.2, 2.4)
YPS = yaw_to(*PS, X2, 1.15)
place(t, 'pell', *PS, YPS); face(t, 'pell', 'happy')
Pp(t - 0.02, 'attach', 'plate', actor='pell', bone='rhand', offset=[0.013, 0.117, -0.52], rot=[0, 0, 0]); Pp(t, 'show', 'plate')
anim(t, 'pell', 'hold', E(i['plate']) - t, arms=True)
tpl = W(i['plate'], 'plate')
Pp(tpl, 'hide', 'plate'); model(tpl, 'ptable', 'pell_table'); fx(tpl, 'ding')
shot("S14 she says it's her husband, Harold (she brings his plate)", t,
     cam(front_cam(*PS, YPS, 6.4, 6.2, 0.5), A('pell', 4.4)), cam(front_cam(*PS, YPS, 5.8, 5.8, 0.3), A('pell', 4.4)), fov=(52, 48))
tharold = W(i['plate'], 'Harold')
shot('S14b ...Harold (his photo on the mantel)', tharold - 0.2, cam([X2 - 0.8, 7.2, 2.0], [X2, 7.3, 8.6]), cam([X2 - 0.4, 7.2, 3.0], [X2, 7.3, 8.6]), fov=(46, 42), ease='out')
tdin = W(i['plate'], 'dinner')
shot('S14c ...a plate for him at dinner (two places set)', tdin - 0.6, cam([X2 - 3.0, 7.0, -4.8], [X2, TABLE_TOP, 0.4]), cam([X2 - 2.2, 6.6, -3.8], [X2, TABLE_TOP, 0.6]), fov=(52, 48))

# ---------------------------------------------------------------- 15. Harold died in 1985
t = S(i['died'])
place(t, 'pell', *OFF, 0)
fx(W(i['died'], '1985'), 'sting')
shot('S15 Harold died in 1985 (snap onto the plaque)', t, cam([X2 + 0.4, 7.2, 3.2], [X2, 7.0, 8.6]), cam([X2 + 0.1, 6.9, 5.0], [X2, 6.7, 8.6]), fov=(44, 36), ease='snap')

# ---------------------------------------------------------------- 16-18. Me? I'm the door kid. Mom and Dad sleep like rocks.
t = S(i['me'])
model(t, 'ptable', 'pell_table_one')
clock(t, 11, 59)
YR = 200
place(t, 'ren', REN_WAIT[0], REN_WAIT[1] + 2.0, YR); face(t, 'ren', 'smug')
fx(t, 'pop')
shot('S16 Me? (snap on Ren in the hall)', t, cam(front_cam(REN_WAIT[0], REN_WAIT[1] + 2.0, YR, 8.0, 4.8), A('ren', 4.6)),
     cam(front_cam(REN_WAIT[0], REN_WAIT[1] + 2.0, YR, 6.2, 4.8), A('ren', 4.6)), fov=(46, 40), ease='snap')
t = S(i['doorkid'])
anim(t, 'ren', 'cheer', E(i['doorkid']) - t); face(t, 'ren', 'happy')
shot("S17 I'm the door kid (wide: Ren, the door and the clock behind him)", t, cam(front_cam(REN_WAIT[0], REN_WAIT[1] + 2.0, YR, 12.0, 6.6, -1.0), [DOOR_X + 1.6, 6.4, -12.0]),
     cam(front_cam(REN_WAIT[0], REN_WAIT[1] + 2.0, YR, 10.6, 6.2, -0.8), [DOOR_X + 1.6, 6.0, -12.0]), fov=(60, 56))
t = S(i['rocks'])
place(t, 'ren', *OFF, 0)
place(t, 'dad', X0 - 4.0, 6.9, 0, 0.4); place(t, 'mom', X0 + 0.8, 6.9, 0, 0.4)      # sleeves not touching
tsix = W(i['rocks'], 'six')
for who in ('dad', 'mom'):
    anim(t, who, 'sit', tsix - t + 0.2); face(t, who, 'sleep')
fx(t + 0.2, 'snore'); fx(t + 1.4, 'snore')
shot('S18 Mom and Dad sleep like rocks (on the couch, snoring)', t, cam([X0 - 1.75, 6.4, -4.6], [X0 - 1.75, 3.8, 6.9]), cam([X0 - 1.75, 6.0, -3.4], [X0 - 1.75, 3.8, 6.9]), fov=(62, 58))
tjob = W(i['rocks'], 'midnight')
place(tsix, 'ren', *REN_WAIT, Y_WAIT); face(tsix, 'ren', 'smile')
place(tsix, 'dad', *OFF, 0); place(tsix, 'mom', *OFF, 0)
shot('S18b ...since I was six, midnight has been my job (Ren waiting at the door, the clock)', tsix - 0.1,
     cam([DOOR_X + 6.4, 7.6, 0.0], [DOOR_X + 4.0, 7.0, -13.4]), cam([DOOR_X + 6.0, 7.2, -1.2], [DOOR_X + 3.6, 6.0, -12.0]), fov=(62, 58))
clock(tjob - 0.1, 12, 0, d=0.1); fx(tjob, 'chime')

# ---------------------------------------------------------------- 19-21. three knocks. Mom, Dad, me. Open, close, back to bed.
t = S(i['three'])
for k in range(3):
    knock(t + 0.05 + k * 0.32)
door_insert(t, 'S19 three knocks (on the door)', 0)
t = S(i['mdm'])
shot('S20 Mom, Dad, me (the family photo, pan across)', t, cam([X0 - 3.0, 9.4, -6.4], [X0 - 2.6, 9.4, -13.9]), cam([X0 - 1.0, 9.4, -6.4], [X0 - 1.2, 9.4, -13.9]), fov=(40, 38), ease='linear')
t = S(i['occ'])
topen = W(i['occ'], 'Open'); tclose = W(i['occ'], 'close'); tback = W(i['occ'], 'back')
place(t, 'ren', *REN_OPEN, Y_OPEN)
anim(topen - 0.1, 'ren', 'hold', 0.4, arms=True)
door_open(topen - 0.05, 'house_door', -80, d=0.25); fx(topen, 'door')
door_close(tclose - 0.05, 'house_door', d=0.2); fx(tclose + 0.1, 'door')
shot('S21 open, close (quick)', t, cam([DOOR_X + 8.0, 5.4, -8.0], A('ren', 4.0)), cam([DOOR_X + 7.6, 5.4, -8.6], A('ren', 4.0)), fov=(56, 54), ease='snap')
place(tback - 0.1, 'ren', X1 + 8.56, 3.2, 0, 0.93); anim(tback - 0.1, 'ren', 'sit', E(i['occ']) - tback + 0.4); face(tback - 0.1, 'ren', 'sleep')
light(tback - 0.1, 'nightin')
fx(tback, 'pop')
shot('S21b ...back to bed', tback - 0.1, cam([X1 + 4.0, 5.6, -3.0], A('ren', 3.6)), cam([X1 + 4.4, 5.4, -2.4], A('ren', 3.6)), fov=(54, 50), ease='snap')

# ---------------------------------------------------------------- 22-23. six years, never late. Not once.
t = S(i['sixyrs'])
place(t, 'ren', REN_WAIT[0], REN_WAIT[1] + 2.0, YR); face(t, 'ren', 'happy')
anim(t + 0.3, 'ren', 'cheer', E(i['sixyrs']) - t)
clock(t, 12, 0)
shot("S22 six years, and I've never been late (low, proud)", t, cam(front_cam(REN_WAIT[0], REN_WAIT[1] + 2.0, YR, 7.6, 2.4), A('ren', 4.4)),
     cam(front_cam(REN_WAIT[0], REN_WAIT[1] + 2.0, YR, 7.0, 2.4), A('ren', 4.4)), fov=(56, 52), orbit=10)
t = S(i['notonce'])
face(t, 'ren', 'smug'); fx(t, 'ding')
shot('S23 not once (snap close)', t, cam(front_cam(REN_WAIT[0], REN_WAIT[1] + 2.0, YR, 5.8, 4.8, 0.4), A('ren', 4.8)),
     cam(front_cam(REN_WAIT[0], REN_WAIT[1] + 2.0, YR, 5.6, 4.8, 0.3), A('ren', 4.8)), fov=(40, 34), ease='snap')

# ---------------------------------------------------------------- 24-25. Mom always says... (breakfast, day)
t = S(i['says'])
light(t, 'day')
place(t, 'ren', X0 - 13.5, 8.1, 0, 0.2); anim(t, 'ren', 'sit', E(i['safe']) - t + 0.4); face(t, 'ren', 'smile')
place(t, 'mom', X0 - 17.8, 5.0, -90, 0.2); anim(t, 'mom', 'sit', E(i['safe']) - t + 0.4); face(t, 'mom', 'smile')
shot('S24 Mom always says (breakfast)', t, cam([X0 - 10.4, 8.6, -1.6], [X0 - 15.8, 3.6, 6.6]), cam([X0 - 11.0, 8.2, -0.8], [X0 - 15.8, 3.6, 6.4]), fov=(60, 56))
tq = W(i['says'], 'counting')
shot('S24b "It\'s not counting to scare us, Ren." (Mom)', tq - 0.4,
     cam(front_cam(X0 - 17.8, 5.0, -90, 6.0, 5.6, -1.4), A('mom', 4.4)), cam(front_cam(X0 - 17.8, 5.0, -90, 5.7, 5.4, -1.2), A('mom', 4.4)), fov=(46, 42), hand=0.02)
t = S(i['safe'])
face(t, 'mom', 'happy'); face(t + 0.3, 'ren', 'happy')
shot('S25 "It\'s counting to keep us safe." (Ren listening, warm)', t, cam(front_cam(X0 - 13.5, 8.1, 0, 6.6, 5.4, -0.4), A('ren', 3.8)),
     cam(front_cam(X0 - 13.5, 8.1, 0, 6.0, 5.2, -0.2), A('ren', 3.8)), fov=(48, 44), orbit=8)

# ---------------------------------------------------------------- 26-30. last Tuesday at midnight: once, twice, three times... four
t = S(i['tues'])
place(t, 'mom', *OFF, 0)
light(t, 'nightin')
place(t, 'ren', *REN_WAIT, Y_WAIT); face(t, 'ren', 'neutral')
clock(t, 11, 59)
shot('S26 then last Tuesday (the calendar)', t, cam([X1 + 4.4, 7.0, -3.0], [X1 + 11.9, 7.0, -3.0]), cam([X1 + 5.4, 7.0, -3.0], [X1 + 11.9, 7.0, -3.0]), fov=(42, 38), ease='out')
tmid2 = W(i['tues'], 'midnight')
clock(tmid2 - 0.12, 12, 0, d=0.12); fx(tmid2, 'chime')
shot('S26b ...at midnight (the clock)', tmid2 - 0.3, cam([X0 - 6.0, 9.8, -7.0], [X0 - 6.0, 10.4, -13.6]), cam([X0 - 6.0, 10.0, -7.8], [X0 - 6.0, 10.4, -13.6]), fov=(44, 40), ease='snap')
tkn2 = W(i['tues'], 'knocked')
knock(tkn2)
ren_close(tkn2 - 0.2, 'S26c ...it knocked (Ren at the door, from the door side)', ease='inout', fov=(50, 46))
for key, nm, k in (('k1', 'S27 once (the door jolts)', 0), ('k2', 'S28 twice (the door jolts)', 1), ('k3', 'S29 three times (the door jolts)', 2)):
    t = S(i[key])
    knock(t + 0.03)
    door_insert(t, nm, k)
t = S(i['k4'])
face(t, 'ren', 'neutral')
tfour = W(i['k4'], 'four')
knock(tfour, amp=2.0); face(tfour + 0.05, 'ren', 'shock'); fx(tfour + 0.1, 'sting'); act(tfour, 'camkick', amp=0.5, d=0.5)
anim(tfour + 0.05, 'ren', 'shock', E(i['k4']) - tfour + 0.4)
ren_close(t, 'S30 and then... (Ren waits, slow push)', ease='linear', fov=(50, 44))
ren_close(tfour - 0.05, 'S30b ...four (snap zoom on Ren)', ease='snap', fov=(42, 30))

# ---------------------------------------------------------------- 31-33. I yanked the door open. Nobody. Cold air and a wet handprint.
t = S(i['yank'])
face(t, 'ren', 'angry')
walk(t, 'ren', *REN_OPEN, 9.0); turn(t + 0.3, 'ren', Y_OPEN, d=0.1)
anim(t + 0.25, 'ren', 'hold', 0.5, arms=True)
door_open(t + 0.3, 'house_door', -88, d=0.2, ease='out'); fx(t + 0.3, 'whoosh'); fx(t + 0.35, 'door')
shot('S31 I yanked the door open (whip)', t, cam([DOOR_X + 8.4, 5.6, -6.6], A('ren', 4.0)), cam([DOOR_X + 7.6, 5.4, -7.6], [DOOR_X + 0.4, 4.2, -13.0]), fov=(58, 54), ease='whip')
t = S(i['nobody'])
face(t, 'ren', 'shock')
smoke(t, [DOOR_X, 2.0, -15.0], d=1.6, n=14, size=2.0); fx(t, 'wind')
shot('S32 nobody (over his shoulder: the empty porch, mist)', t, cam([DOOR_X + 2.2, 6.4, -5.2], [DOOR_X - 0.2, 3.2, -24.0]), cam([DOOR_X + 2.0, 6.3, -5.8], [DOOR_X - 0.2, 3.2, -24.0]), fov=(54, 48), ease='drift')
t = S(i['cold'])
Pp(t, 'show', 'house_print')
door_close(t - 0.02, 'house_door', d=0.01)
twet2 = W(i['cold'], 'wet')
fx(twet2, 'drip'); fx(twet2 + 0.4, 'drip')
place(t, 'ren', *OFF, 0)
shot('S33 just cold air, and a wet handprint (on the outside of the door, from the porch)', t, cam([DOOR_X + 0.6, 5.2, -21.0], [DOOR_X - 0.3, 4.4, -14.5]),
     cam([DOOR_X + 0.3, 4.6, -18.6], [DOOR_X - 0.3, 4.2, -14.5]), fov=(46, 38), ease='out')
smoke(t, [DOOR_X, 2.5, -16.0], d=1.6, n=10, size=1.6)

# ---------------------------------------------------------------- 34-37. in the morning I told Dad. He laughed. "It miscounted, buddy."
t = S(i['morning'])
Pp(t, 'hide', 'house_print')
light(t, 'day')
place(t, 'dad', X0 - 9.2, 5.0, 90, 0.2); anim(t, 'dad', 'sit', E(i['never']) - t + 0.3); face(t, 'dad', 'neutral')
place(t, 'ren', X0 - 13.5, 8.1, 0, 0.2); anim(t, 'ren', 'sit', E(i['never']) - t + 0.3); face(t, 'ren', 'scared')
anim(t + 0.2, 'ren', 'yell', E(i['morning']) - t, arms=True)
shot('S34 in the morning I told Dad (breakfast)', t, cam([X0 - 16.6, 7.6, -1.4], [X0 - 11.6, 3.8, 6.2]), cam([X0 - 16.0, 7.2, -0.6], [X0 - 11.6, 3.8, 6.2]), fov=(58, 54))
t = S(i['laughed'])
face(t, 'dad', 'laugh'); anim(t, 'dad', 'laugh', E(i['misc']) - t, arms=True); fx(t, 'laugh')
shot('S35 he laughed (Dad)', t, cam(front_cam(X0 - 9.2, 5.0, 90, 6.0, 5.4, 0.6), A('dad', 4.6)), cam(front_cam(X0 - 9.2, 5.0, 90, 5.7, 5.4, 0.4), A('dad', 4.6)), fov=(46, 42), ease='snap')
t = S(i['misc'])
face(t, 'dad', 'happy')
shot('S36 "It miscounted, buddy." (Dad, close)', t, cam(front_cam(X0 - 9.2, 5.0, 90, 5.8, 5.6, 1.6), A('dad', 4.8)), cam(front_cam(X0 - 9.2, 5.0, 90, 5.6, 5.6, 1.4), A('dad', 4.8)), fov=(42, 40), hand=0.02)
t = S(i['never'])
face(t, 'ren', 'angry')
shot('S37 but it never miscounts (Ren, push in)', t, cam(front_cam(X0 - 13.5, 8.1, 0, 7.4, 5.2), A('ren', 3.9)), cam(front_cam(X0 - 13.5, 8.1, 0, 6.0, 5.0), A('ren', 3.9)), fov=(46, 38), ease='out')
fx(W(i['never'], 'miscounts'), 'sting')

# ---------------------------------------------------------------- 38-42. things got weird: leftovers, warm bed, closet, four knocks every night
t = S(i['weird'])
place(t, 'dad', *OFF, 0); place(t, 'ren', *OFF, 0)
light(t, 'nightin')
fx(t, 'womp')
shot('S38 and then things got weird (dutch, the dark stairs)', t, cam([X0 + 4.0, 6.0, -10.0], [X0 + 15.0, 11.0, 10.0]), cam([X0 + 5.0, 6.4, -8.0], [X0 + 15.0, 11.0, 10.0]), fov=(58, 54), roll=[8, 12])
t = S(i['left'])
light(t, 'day')
model(t, 'fridge', 'fridge_empty')
place(t, 'mom', X0 - 3.0, 6.4, 180); face(t, 'mom', 'shock')
limb(t, 'fridge', 'door', [0, 110, 0], d=0.4)
anim(t + 0.4, 'mom', 'shrug', E(i['left']) - t)
fx(t, 'door'); fx(W(i['left'], 'disappearing'), 'womp')
shot('S39 our leftovers kept disappearing (from inside the empty fridge, Mom looking in)', t, cam([X0 - 3.0, 5.4, 12.6], A('mom', 4.4)), cam([X0 - 3.0, 5.3, 12.4], A('mom', 4.4)), fov=(58, 52))
t = S(i['warm'])
limb(t, 'fridge', 'door', [0, 0, 0], d=0.01); model(t, 'fridge', 'fridge')
place(t, 'mom', *OFF, 0)
light(t, 'nightin')
place(t, 'ren', X1 + 8.56, 3.0, 0, 0.93); anim(t, 'ren', 'sit', E(i['warm']) - t + 0.3); face(t, 'ren', 'neutral')
twarm = W(i['warm'], 'warm')
face(twarm, 'ren', 'shock'); smoke(twarm - 0.2, [X1 + 8.5, 3.0, 4.6], d=1.6, n=10, size=1.2)
shot('S40 my bed was already warm (steam off the quilt)', t, cam([X1 + 3.6, 6.0, -3.6], A('ren', 3.8)), cam([X1 + 4.2, 5.6, -2.6], A('ren', 3.8)), fov=(54, 50))
t = S(i['closet'])
light(t, 'day')
limb(t - 0.02, 'closet', 'doorL', [0, 45, 0], d=0.01); limb(t - 0.02, 'closet', 'doorR', [0, -60, 0], d=0.01)
place(t, 'ren', X1 - 2.0, -3.0, 125); face(t, 'ren', 'scared')
tshut = W(i['closet'], 'shut')
walk(tshut - 0.9, 'ren', X1 - 5.4, 0.6, 6.0)
anim(tshut - 0.3, 'ren', 'shove', 0.6)
limb(tshut - 0.25, 'closet', 'doorL', [0, 0, 0], d=0.3); limb(tshut - 0.2, 'closet', 'doorR', [0, 0, 0], d=0.3); fx(tshut, 'door')
shot('S41 my closet door was open every morning (and I always shut it)', t, cam([X1 + 4.0, 6.4, -6.0], [X1 - 8.6, 3.8, 2.5]), cam([X1 + 3.0, 6.0, -5.0], [X1 - 8.6, 3.8, 2.5]), fov=(60, 56))
t = S(i['every4'])
light(t, 'nightin')
place(t, 'ren', *REN_WAIT, Y_WAIT); face(t, 'ren', 'scared')
anim(t, 'ren', 'scared', E(i['every4']) - t + 0.3)
tfk = W(i['every4'], 'four')
for k in range(4):
    knock(tfk - 0.1 + k * 0.28)
clock(t, 12, 0)
ren_close(t, 'S42 and every single night, four knocks (Ren trembling at the door)', ease='inout', fov=(52, 46))

# ---------------------------------------------------------------- 43-46. then I noticed: Mrs. Pell stopped setting a plate; I knock on her door
t = S(i['noticed'])
light(t, 'day')
place(t, 'ren', 104.0, -10.6, -90); walk(t + 0.05, 'ren', 116.0, -10.6, 6.0)
tstop = t + 0.05 + 12.0 / 6.0
turn(tstop, 'ren', 0, d=0.3); face(tstop, 'ren', 'neutral')
shot("S43 then I noticed something (walking past Mrs. Pell's house)", t, cam([100.0, 5.4, 0.6], {'actor': 'ren', 'y': 4.2}), cam([110.0, 5.4, 0.6], {'actor': 'ren', 'y': 4.2}), fov=(54, 52), ease='linear')
t = S(i['stopped'])
light(t, 'nightin')
place(t, 'ren', *OFF, 0)
model(t, 'ptable', 'pell_table_one')
place(t, 'pell', X2, -2.9, 180, 0.2); anim(t, 'pell', 'sit', E(i['stopped']) - t + 0.4); face(t, 'pell', 'happy')
shot('S44 Mrs. Pell had stopped setting a plate for Harold (one plate, empty chair)', t, cam([X2 + 0.2, 7.6, 7.2], [X2, TABLE_TOP, -1.0]), cam([X2 + 0.2, 6.8, 6.2], [X2, 3.4, -1.6]), fov=(56, 50))
REN_PORCH = (121.0, -21.8)
t = S(i['asked'])
light(t, 'day')
place(t, 'pell', *OFF, 0)
place(t, 'ren', *REN_PORCH, yaw_to(*REN_PORCH, 122.64, -26.9), 0.6); face(t, 'ren', 'neutral')
tkn3 = W(i['asked'], 'knocked')
anim(tkn3 - 0.2, 'ren', 'tap', 0.7, arms=True); knock(tkn3 - 0.1, 'pell_door')
tok = W(i['asked'], 'asked')
door_open(tok - 0.1, 'pell_door', -80, d=0.5); fx(tok - 0.1, 'creak')
place(tok, 'pell', 122.64, -28.4, 180, 0.7); face(tok, 'pell', 'smile')
shot('S45 so I knocked on her door and asked her why (porch, behind Ren)', t, cam([127.6, 7.0, -12.4], A('ren', 4.4)), cam([126.6, 6.6, -14.6], [122.64, 5.0, -27.0]), fov=(56, 50))

# ---------------------------------------------------------------- 47-49. "Oh, Harold moved out, dear. He found a nicer family. With a little boy."
t = S(i['moved'])
face(t, 'pell', 'happy')
shot('S46 she smiled at me and said (Mrs. Pell in her doorway)', t, cam(front_cam(122.64, -28.4, 180, 6.6, 6.0, -2.2), A('pell', 4.9)),
     cam(front_cam(122.64, -28.4, 180, 6.0, 6.0, -2.0), A('pell', 4.9)), fov=(46, 42), hand=0.02)
t = S(i['nicer'])
face(t, 'ren', 'neutral')
shot('S47 "He found a nicer family." (Ren, over her shoulder)', t, cam([120.9, 7.0, -31.1], A('ren', 4.8)), cam([121.0, 6.9, -30.6], A('ren', 4.8)), fov=(46, 42))
t = S(i['boy'])
face(t, 'pell', 'smug'); face(t + 0.2, 'ren', 'scared')
fx(W(i['boy'], 'boy'), 'sting')
shot('S48 "With a little boy." (snap in on her smile)', t, cam(front_cam(122.64, -28.4, 180, 5.8, 6.0, -2.0), A('pell', 5.0)),
     cam(front_cam(122.64, -28.4, 180, 5.6, 6.0, -1.8), A('pell', 5.0)), fov=(42, 30), ease='snap', roll=[0, 5])

# ---------------------------------------------------------------- 50-56. that night I made a decision; midnight; one two three four; I didn't open
t = S(i['decision'])
place(t - 0.08, 'pell', *OFF, 0); door_close(t - 0.05, 'pell_door', d=0.01)
light(t, 'nightin')
clock(t, 11, 59)
place(t, 'ren', *REN_WAIT, Y_WAIT); face(t, 'ren', 'angry')
ren_close(t, 'S49 that night, I made a decision (Ren in the dark hall, push in)', ease='inout', fov=(54, 42))
fx(t, 'heartbeat')
t = S(i['midnight'])
clock(t - 0.1, 12, 0, d=0.12); fx(t, 'chime')
shot('S50 midnight (the clock)', t, cam([X0 - 6.0, 10.0, -7.4], [X0 - 6.0, 10.4, -13.6]), cam([X0 - 6.0, 10.2, -8.2], [X0 - 6.0, 10.4, -13.6]), fov=(44, 40), ease='snap')
for key, nm, kind in (('n1', 'S51 one (the door)', 0), ('n2', 'S52 two (Ren)', 'ren'), ('n3', 'S53 three (the door, low)', 1), ('n4', 'S54 four (Ren, snap)', 'ren')):
    t = S(i[key])
    knock(t + 0.03, amp=1.6 if key == 'n4' else 1.2); fx(t + 0.03, 'heartbeat')
    if kind == 'ren':
        ren_close(t, nm, ease='snap', fov=(44, 36) if key == 'n2' else (40, 30))
    else:
        door_insert(t, nm, kind)
face(S(i['n4']), 'ren', 'scared')
t = S(i['first'])
walk(t + 0.2, 'ren', *REN_BACK, 2.2, yaw=Y_WAIT)
shot("S55 and for the first time in six years, I didn't open the door (Ren backs away, wide)", t,
     cam([DOOR_X + 11.0, 7.4, 4.0], [DOOR_X + 2.0, 4.4, -10.0]), cam([DOOR_X + 10.0, 6.6, 2.0], [DOOR_X + 2.0, 4.4, -10.0]), fov=(60, 56), ease='linear')

# ---------------------------------------------------------------- 57-59. Dad came running down the stairs. "Ren! What did you do?!"
t = S(i['dad'])
place(t, 'dad', STAIR_X - 0.5, 9.8, 0, stair_h(9.8)); face(t, 'dad', 'shock')
walk(t + 0.05, 'dad', STAIR_X - 0.5, 7.8, 9.0, h=stair_h(7.8))
walk(t + 0.05 + 2.0 / 9.0, 'dad', STAIR_X - 0.5, -5.4, 9.0, h=stair_h(-5.4))
tdb = t + 0.05 + 2.0 / 9.0 + 13.2 / 9.0
walk(tdb, 'dad', *DAD_SPOT, 9.0, h=0.0)
place(t, 'mom', STAIR_X + 0.6, 11.4, 0, stair_h(11.4)); face(t, 'mom', 'scared')
walk(t + 0.6, 'mom', STAIR_X + 0.6, 7.8, 4.0, h=stair_h(7.8))
walk(t + 0.6 + 3.6 / 4.0, 'mom', *MOM_STAIR, 4.0, h=step_h(MOM_STAIR[1]))
fx(t + 0.2, 'step'); fx(t + 0.5, 'step'); fx(t + 0.8, 'step'); fx(t + 1.1, 'step')
shot('S56 Dad came running down the stairs (low, from the hall)', t, cam([X0 + 4.0, 2.6, -11.0], A('dad', 4.6)), cam([X0 + 3.0, 3.2, -11.6], A('dad', 4.4)), fov=(60, 56), ease='linear')
t = S(i['renq'])
YD = yaw_to(*DAD_SPOT, *REN_BACK)
turn(t, 'dad', YD, d=0.3)
anim(t, 'dad', 'yell', E(i['what']) - t + 0.2, arms=True); face(t, 'dad', 'angry')
shot('S57 "Ren! What did you do?!" (Dad, close)', t, cam(front_cam(*DAD_SPOT, YD, 6.0, 5.6, 0.5), A('dad', 4.8)),
     cam(front_cam(*DAD_SPOT, YD, 5.7, 5.6, 0.3), A('dad', 4.8)), fov=(46, 40), ease='snap', hand=0.03)

# ---------------------------------------------------------------- 60-62. the doorknob turned by itself; the door creaked open; that's when I saw it
t = S(i['knob'])
limb(t + 0.2, 'knob', 'knob', [0, 0, 70], d=1.0, ease='inout'); fx(t + 0.2, 'lock')
shot('S58 the doorknob turned all by itself (insert)', t, cam([1500.0, 5.0, 1497.4], [1500.0, 5.0, 1500.0]), cam([1500.0, 5.0, 1497.9], [1500.0, 5.0, 1500.0]), fov=(36, 32), ease='out')
t = S(i['creak'])
door_open(t, 'house_door', -85, d=2.0, ease='inout'); fx(t, 'creak')
smoke(t + 0.4, [DOOR_X, 1.0, -13.4], d=2.4, n=22, size=2.4)
shot('S59 the door creaked open (floor level, mist pouring in)', t, cam([DOOR_X - 1.6, 0.9, -6.4], [DOOR_X - 0.2, 3.6, -14.0]), cam([DOOR_X - 1.2, 1.2, -8.0], [DOOR_X - 0.4, 3.8, -16.0]), fov=(56, 48))
for k in range(4):
    fx(t + 0.6 + k * 0.45, 'drip')
t = S(i['saw'])
YB = yaw_to(*REN_BACK, *VIS_IN)
turn(t, 'ren', YB, d=0.2)
face(t, 'ren', 'scared'); anim(t, 'ren', 'scared', E(i['saw']) - t + 0.6)
fx(t, 'sting')
shot("S60 and that's when I saw it (Ren's face, snap zoom)", t, cam(front_cam(*REN_BACK, YB, 6.4, 4.8, 0.3), A('ren', 4.7)),
     cam(front_cam(*REN_BACK, YB, 5.8, 4.8, 0.2), A('ren', 4.7)), fov=(46, 32), ease='snap')

# ---------------------------------------------------------------- 63-66. the Visitor ducks in; 8 feet tall, dripping; long fingers; hourglass face
t = S(i['duck'])
pplace(t, 'visitor', [DOOR_X, 0.2, -19.0], yaw=180)
# soaking wet from here on: drops keep falling off the hem and the hat brim whenever it is on screen
DRIP_PTS = [[x, 1.12, z] for x, z in ((-0.9, -0.85), (-0.3, -0.9), (0.4, -0.88), (1.0, -0.65), (-1.2, 0.3), (0.2, 0.9), (1.25, -0.1), (-0.6, 0.95), (0.7, 0.85))] + \
          [[1.4 * math.sin(math.radians(a)), 8.42, -1.4 * math.cos(math.radians(a))] for a in (10, 80, 150, 220, 290)]
act(t, 'fx', kind='drips', at={'prop': 'visitor'}, points=DRIP_PTS, n=28, d=300)
pmove(t + 0.05, 'visitor', [DOOR_X, 0.2, -15.4], 1.0, stomp=8, freq=2.6)
pmove(t + 1.05, 'visitor', [DOOR_X, 0.2, -13.0], 0.9, stomp=8, freq=2.6, pitch=-26)
pmove(t + 1.95, 'visitor', [VIS_IN[0], 0.2, VIS_IN[1]], 1.0, stomp=8, freq=2.6, pitch=0)
fx(t + 0.4, 'step'); fx(t + 1.0, 'step'); fx(t + 1.6, 'creak'); fx(t + 2.2, 'step')
shot('S61 the Visitor had to duck to fit through the doorway (low, wide)', t, cam([DOOR_X - 4.4, 1.6, -2.0], [DOOR_X, 6.0, -14.0]), cam([DOOR_X - 3.8, 1.8, -1.0], [DOOR_X, 6.4, -11.0]), fov=(66, 62), ease='linear')
t = S(i['eight'])
pplace(t, 'visitor', [VIS_IN[0], 0.2, VIS_IN[1]], yaw=yaw_to(*VIS_IN, *REN_BACK))
for k in range(5):
    fx(t + 0.2 + k * 0.5, 'drip')
pplace(t, 'puddle', [VIS_IN[0], 0.2, VIS_IN[1]], yaw=30, scale=0.35); Pp(t, 'show', 'puddle'); act(t, 'scale', prop='puddle', to=1.0, d=6.0, ease='linear')
shot('S62 eight feet tall, in a long grey coat, dripping wet (tilt up from the dripping hem)', t,
     cam([VIS_IN[0] - 2.8, 1.4, VIS_IN[1] + 6.0], [VIS_IN[0], 1.2, VIS_IN[1]]), cam([VIS_IN[0] - 3.6, 4.4, VIS_IN[1] + 7.8], [VIS_IN[0], 7.2, VIS_IN[1]]), fov=(58, 58), ease='inout')
t = S(i['fingers'])
anim(t, 'ren', 'hold', E(i['fingers']) - t + 0.2, arms=True)
shot("S63 fingers twice as long as mine (its claw beside Ren's hand)", t, cam([DOOR_X + 2.4, 4.8, 4.6], [DOOR_X + 2.2, 3.8, -6.8]),
     cam([DOOR_X + 2.4, 4.7, 3.8], [DOOR_X + 2.2, 3.8, -6.8]), fov=(62, 58), hand=0.02)
t = S(i['face'])
fx(W(i['face'], 'hourglass'), 'sand'); fx(W(i['face'], 'hourglass'), 'sting')
YV = yaw_to(*VIS_IN, *REN_BACK)
shot('S64 where its face should be, an hourglass, the sand running down (slow push)', t,
     cam([VIS_IN[0] + fwd(YV + 60)[0] * 6.4, 7.6, VIS_IN[1] + fwd(YV + 60)[1] * 6.4], [VIS_IN[0], 7.5, VIS_IN[1]]),
     cam([VIS_IN[0] + fwd(YV + 60)[0] * 4.6, 7.5, VIS_IN[1] + fwd(YV + 60)[1] * 4.6], [VIS_IN[0], 7.5, VIS_IN[1]]), fov=(42, 36), ease='inout')

# ---------------------------------------------------------------- 67-73. it raised one long finger; pointed at Dad (one), Mom (two), me (three)
t = S(i['raised'])
place(t, 'dad', *DAD_SPOT, yaw_to(*DAD_SPOT, *VIS_IN)); face(t, 'dad', 'scared')
place(t, 'mom', *MOM_STAIR, yaw_to(*MOM_STAIR, *VIS_IN), step_h(MOM_STAIR[1])); face(t, 'mom', 'scared')
model(t, 'visitor', 'visitor_point')
limb(t + 0.1, 'visitor', 'armR', [-95, 0, 0], d=0.8, ease='inout'); fx(t + 0.1, 'whoosh')
shot('S65 it raised one long finger (low, the arm rises)', t, cam([VIS_IN[0] - 6.0, 2.8, VIS_IN[1] + 3.6], [VIS_IN[0], 6.4, VIS_IN[1]]), cam([VIS_IN[0] - 5.4, 3.0, VIS_IN[1] + 3.0], [VIS_IN[0], 6.6, VIS_IN[1]]), fov=(60, 56))
for key, cnt, who, spot, h_ in (('atdad', 'c1', 'dad', DAD_SPOT, 0.0), ('atmom', 'c2', 'mom', MOM_STAIR, step_h(MOM_STAIR[1])), ('atme', 'c3', 'ren', REN_BACK, 0.0)):
    t = S(i[key])
    yv = yaw_to(*VIS_IN, *spot)
    pmove(t, 'visitor', [VIS_IN[0], 0.2, VIS_IN[1]], 0.5, yaw=yv, ease='inout')
    fx(t + 0.1, 'whoosh')
    # profile of the Visitor, its arm stretched across the frame toward the target
    cy = 8.2 if who == 'ren' else 10.6
    cp = [VIS_IN[0] - fwd(yv)[0] * 3.2 + rgt(yv)[0] * 1.8, cy, VIS_IN[1] - fwd(yv)[1] * 3.2 + rgt(yv)[1] * 1.8]
    lk = A(who, 4.4)
    shot(f'S66 it pointed at {who} (over its shoulder, along the arm)', t, cam(cp, lk), cam(add3(cp, [fwd(yv)[0] * 0.6, -0.2, fwd(yv)[1] * 0.6]), lk), fov=(60, 54))
    tc = S(i[cnt])
    face(tc, who, 'shock'); fx(tc, 'tick'); fx(tc, 'stone')
    fy = yaw_to(*spot, *VIS_IN)
    if who != 'ren':
        place(tc - 0.05, who, *spot, fy, h_)
    if who == 'ren':     # over the Visitor's shoulder (a camera in front of Ren would sit inside the Visitor)
        ots = [VIS_IN[0] - fwd(yv)[0] * 3.4 + rgt(yv)[0] * 3.0, 9.0, VIS_IN[1] - fwd(yv)[1] * 3.4 + rgt(yv)[1] * 3.0]
        shot(f'S67 {cnt}: {who} (over its shoulder, snap)', tc, cam(ots, A(who, 4.6)), cam(add3(ots, [fwd(yv)[0] * 0.4, -0.2, fwd(yv)[1] * 0.4]), A(who, 4.6)), fov=(44, 34), ease='snap')
    else:
        shot(f'S67 {cnt}: {who} (snap close)', tc, cam(front_cam(spot[0], spot[1], fy, 6.0, 5.0 + h_, 0.4), A(who, 4.8)),
             cam(front_cam(spot[0], spot[1], fy, 5.7, 5.0 + h_, 0.2), A(who, 4.8)), fov=(44, 34), ease='snap')

# ---------------------------------------------------------------- 74. then it turned, slowly, and walked up the stairs
t = S(i['upstairs'])
twalk = W(i['upstairs'], 'walked')
limb(t, 'visitor', 'armR', [0, 0, 0], d=0.6); model(t + 0.6, 'visitor', 'visitor')
YSTAIR = yaw_to(*VIS_IN, STAIR_X, -8.0)
pmove(t, 'visitor', [VIS_IN[0], 0.2, VIS_IN[1]], twalk - t, yaw=YSTAIR, ease='inout')          # turns, slowly
fx(t + 0.3, 'creak')
MOM_OFF = (X0 + 11.0, -7.8)    # Mom scrambles down off the stairs (the stairs are too narrow to share with it)
walk(t + 0.05, 'mom', STAIR_X + 0.6, -6.6, 11.0, h=0.0); walk(t + 0.05 + 8.4 / 11.0, 'mom', *MOM_OFF, 10.0, h=0.0, yaw=yaw_to(*MOM_OFF, STAIR_X, -6.0))
shot('S68 then it turned, slowly (the family frozen behind it)', t, cam([X0 + 11.5, 7.6, -11.6], [VIS_IN[0], 5.4, VIS_IN[1]]),
     cam([X0 + 10.5, 7.2, -11.2], [VIS_IN[0], 5.4, VIS_IN[1]]), fov=(54, 50), ease='linear')
# cut: already at the foot of the stairs, climbing (slow, heavy steps)
pplace(twalk - 0.05, 'visitor', [STAIR_X, 0.6, -6.4], yaw=180)
pmove(twalk, 'visitor', [STAIR_X, 0.95, -5.4], 0.4, yaw=180, stomp=6, freq=1.6, ease='linear')
pmove(twalk + 0.4, 'visitor', [STAIR_X, 6.0, 3.6], max(0.6, E(i['upstairs']) - twalk), yaw=180, stomp=6, freq=1.6, ease='linear')
for k in range(4):
    fx(twalk + 0.1 + k * 0.55, 'step')
shot('S68b ...and walked up the stairs (from the hall, low, Mom and Dad pressed to the side)', twalk, cam([STAIR_X - 0.8, 2.6, -13.6], [STAIR_X, 6.4, -2.0]),
     cam([STAIR_X - 0.8, 3.0, -13.2], [STAIR_X, 8.4, 1.0]), fov=(62, 58), ease='linear')

# ---------------------------------------------------------------- 75-77. into my room; it opened my closet; Harold behind the clothes
VIS_ROOM = (X1 - 4.4, 2.5)
VIS_SIDE = (X1 - 4.6, -4.6)
REN_ROOM = (X1 + 1.2, -1.0)
t = S(i['room'])
for who in ('dad', 'mom'):
    place(t, who, *OFF, 0)
pplace(t, 'visitor', [X1 - 7.2, 0.2, -11.4], yaw=180, pitch=-14)
pmove(t + 0.02, 'visitor', [X1 - 7.0, 0.2, -9.2], 0.5, stomp=8, freq=2.6, pitch=-14)
pmove(t + 0.52, 'visitor', [X1 - 5.8, 0.2, -3.0], 1.0, stomp=8, freq=2.6, pitch=0)
pmove(t + 1.52, 'visitor', [VIS_ROOM[0], 0.2, VIS_ROOM[1]], 0.9, yaw=90, stomp=8, freq=2.6)
place(t, 'ren', *OFF, 0)      # Ren is placed in the room at 'opened' (a walk here would drag him back mid-shot)
shot('S69 into my room (it ducks in)', t, cam([X1 + 6.0, 7.0, 5.4], [X1 - 7.0, 5.2, -9.6]), cam([X1 + 5.0, 6.8, 4.6], [X1 - 5.6, 5.2, -3.0]), fov=(62, 58))
t = S(i['opened'])
pplace(t, 'visitor', [VIS_ROOM[0], 0.2, VIS_ROOM[1]], yaw=90)
place(t, 'ren', *REN_ROOM, yaw_to(*REN_ROOM, X1 - 9.0, 2.5)); face(t, 'ren', 'scared')
model(t, 'visitor', 'visitor_grab')
limb(t + 0.1, 'visitor', 'armR', [-55, 0, 0], d=0.5); limb(t + 0.1, 'visitor', 'armL', [-55, 0, 0], d=0.5)
limb(t + 0.4, 'closet', 'doorL', [0, 100, 0], d=1.2, ease='inout'); limb(t + 0.5, 'closet', 'doorR', [0, -100, 0], d=1.2, ease='inout'); fx(t + 0.4, 'creak')
shot('S70 it opened my closet (side view)', t, cam([X1 - 3.0, 6.6, 9.0], [X1 - 8.0, 4.6, 2.5]), cam([X1 - 3.2, 6.4, 8.4], [X1 - 8.0, 4.6, 2.5]), fov=(60, 56))
HAR = (X1 - 10.4, 2.5)
t = S(i['there'])
limb(t, 'visitor', 'armR', [0, 0, 0], d=0.5); limb(t, 'visitor', 'armL', [0, 0, 0], d=0.5)
model(t, 'closet', 'closet_parted'); fx(t, 'rustle')
pmove(t + 0.1, 'visitor', [VIS_SIDE[0], 0.2, VIS_SIDE[1]], 0.9, yaw=yaw_to(*VIS_SIDE, *HAR), stomp=6, freq=2.4)
place(t, 'harold', HAR[0], HAR[1], -90, -1.1); anim(t, 'harold', 'sit', E(i['stay']) - t + 0.4); face(t, 'harold', 'neutral')
Pp(t - 0.02, 'attach', 'drum', actor='harold', bone='rhand', offset=[0, -0.1, -0.3], rot=[-60, 0, 0]); Pp(t, 'show', 'drum')
anim(t, 'harold', 'hold', E(i['there']) - t, arms=True)
fx(W(i['there'], 'leftovers'), 'rustle')
shot('S71 behind my clothes, sitting on the floor, eating our leftovers (push in)', t,
     cam([X1 - 1.0, 5.0, 6.4], [X1 - 10.0, 2.4, 2.5]), cam([X1 - 3.4, 4.0, 4.6], [X1 - 10.2, 2.4, 2.5]), fov=(58, 50), ease='inout')
tman = W(i['there'], 'man')
shot('S71b ...an old man in a brown cardigan (Harold, full)', tman - 0.3, cam([X1 - 3.0, 5.0, 3.6], A('harold', 3.8)), cam([X1 - 3.4, 4.8, 3.4], A('harold', 3.8)), fov=(56, 52), hand=0.02)

# ---------------------------------------------------------------- 78-83. grey skin; eyes like wet marbles; he smiled; "Hello, Ren. I'm Harold. Can I stay?"
HC = lambda d, side=0.0, y=4.4: [HAR[0] + d, y, HAR[1] + side]
t = S(i['grey'])
face(t, 'harold', 'neutral')
shot('S72 grey skin (close)', t, cam(HC(5.8, 0.4), A('harold', 5.0)), cam(HC(5.6, 0.3), A('harold', 5.0)), fov=(42, 38), ease='snap')
t = S(i['eyes'])
fx(t, 'drip')
shot('S73 eyes like wet marbles (closer)', t, cam(HC(5.6, 0.1, 4.5), A('harold', 5.0)), cam(HC(5.6, 0.0, 4.5), A('harold', 5.0)), fov=(32, 24), ease='snap')
t = S(i['smiled'])
face(t, 'harold', 'smile'); fx(t, 'sting')
shot('S74 he smiled at me (his too-wide smile, slow push)', t, cam(HC(6.4, -0.6, 4.6), A('harold', 5.0)), cam(HC(5.7, -0.4, 4.5), A('harold', 5.0)), fov=(40, 34), ease='drift')
t = S(i['hello'])
Pp(t, 'hide', 'drum')
anim(t, 'harold', 'wave', 0.9, arms=True)
shot('S75 "Hello, Ren." (Harold waves from the closet floor)', t, cam(HC(6.0, 1.0, 4.8), A('harold', 4.8)), cam(HC(5.8, 0.8, 4.7), A('harold', 4.8)), fov=(46, 42), hand=0.02)
t = S(i['harold'])
YRR = yaw_to(*REN_ROOM, *HAR)
shot("S76 \"I'm Harold.\" (Ren, terrified)", t, cam(front_cam(*REN_ROOM, YRR, 6.0, 4.8, 0.4), A('ren', 4.6)),
     cam(front_cam(*REN_ROOM, YRR, 5.7, 4.8, 0.2), A('ren', 4.6)), fov=(44, 38), ease='snap')
t = S(i['stay'])
face(t, 'harold', 'happy')
shot('S77 "Can I stay?" (Harold, close, the grin)', t, cam(HC(5.8, 0.2, 4.5), A('harold', 5.0)), cam(HC(5.6, 0.1, 4.5), A('harold', 5.0)), fov=(38, 32), ease='drift')

# ---------------------------------------------------------------- 84-86. the Visitor grabbed him by the collar and dragged him out into the dark. He just waved.
t = S(i['grabbed'])
model(t, 'visitor', 'visitor_grab')
pmove(t, 'visitor', [X1 - 4.4, 0.2, 2.5], 0.3, yaw=90, ease='out')
limb(t + 0.05, 'visitor', 'armR', [-70, 0, 0], d=0.3); fx(t + 0.1, 'whoosh'); fx(t + 0.4, 'drag')
place(t + 0.35, 'harold', X1 - 8.0, 2.5, -90, 0.0); face(t + 0.35, 'harold', 'smile')
shot('S78 the Visitor grabbed him by the collar (snap)', t, cam([X1 - 3.0, 7.6, 9.0], [X1 - 7.0, 5.0, 2.5]), cam([X1 - 3.2, 7.2, 8.4], [X1 - 7.0, 5.0, 2.5]), fov=(60, 56), ease='snap')
tst = W(i['grabbed'], 'stairs')
place(tst - 0.6, 'ren', *OFF, 0)
pplace(tst - 0.6, 'visitor', [STAIR_X, 9.2, 7.8], yaw=0)
pmove(tst - 0.55, 'visitor', [STAIR_X, 0.95, -5.4], 2.0, yaw=0, stomp=8, freq=2.6)
place(tst - 0.6, 'harold', STAIR_X - 0.3, 10.2, 180, stair_h(10.2)); face(tst - 0.6, 'harold', 'smile')
walk(tst - 0.55, 'harold', STAIR_X - 0.3, 7.8, 5.0, h=stair_h(7.8), yaw=180)
walk(tst - 0.07, 'harold', STAIR_X - 0.3, -3.6, 6.6, h=stair_h(-3.6), yaw=180)
shot('S78b ...and dragged him down the stairs (from the hall)', tst - 0.6, cam([X0 + 4.0, 5.0, -12.0], [STAIR_X, 8.0, 4.0]), cam([X0 + 4.6, 4.0, -12.4], [STAIR_X, 4.0, -4.0]), fov=(62, 58), ease='linear')
tout = W(i['grabbed'], 'door')
REN_WATCH = (DOOR_X + 5.0, -4.6)
door_open(tout - 0.8, 'house_door', -88, d=0.4); fx(tout - 0.8, 'door')
pplace(tout - 0.6, 'visitor', [DOOR_X + 1.0, 0.2, -6.4], yaw=yaw_to(DOOR_X + 1.0, -6.4, DOOR_X, -14.0))
pmove(tout - 0.55, 'visitor', [DOOR_X, 0.2, -11.6], 0.9, stomp=8, freq=2.6)
pmove(tout + 0.35, 'visitor', [DOOR_X, 0.2, -14.4], 0.6, stomp=8, freq=2.6, pitch=-26)
pmove(tout + 0.95, 'visitor', [DOOR_X, 0.2, -23.6], 1.6, stomp=8, freq=2.6, pitch=0)
place(tout - 0.6, 'harold', DOOR_X + 0.6, -4.2, 180); face(tout - 0.6, 'harold', 'smile')
walk(tout - 0.55, 'harold', DOOR_X, -9.4, 5.6, yaw=180); walk(tout - 0.55 + 5.2 / 5.6, 'harold', DOOR_X, -19.6, 5.0, yaw=180)
place(tout - 0.6, 'ren', *REN_WATCH, yaw_to(*REN_WATCH, DOOR_X, -14.0)); face(tout - 0.6, 'ren', 'scared')
shot('S78c ...out the door, and into the dark (Ren in the foreground)', tout - 0.6, cam([DOOR_X + 9.0, 6.0, 0.4], [DOOR_X, 4.6, -13.0]), cam([DOOR_X + 8.4, 6.0, -1.0], [DOOR_X, 4.2, -16.0]), fov=(60, 56), ease='linear')
smoke(tout + 0.4, [DOOR_X, 1.6, -17.0], d=2.4, n=20, size=2.6)
t = S(i['scream'])
face(t, 'harold', 'smile')
shot("S79 Harold didn't scream (on the porch, his calm face)", t, cam([DOOR_X + 0.6, 4.8, -10.4], A('harold', 4.6)),
     cam([DOOR_X + 0.4, 4.8, -11.2], A('harold', 4.6)), fov=(46, 42), ease='linear')
t = S(i['waved'])
anim(t, 'harold', 'wave', E(i['waved']) - t + 0.6, arms=True); face(t, 'harold', 'happy')
fx(E(i['waved']) - 0.1, 'door')
door_close(E(i['waved']) - 0.15, 'house_door', d=0.3)
shot('S80 he just waved (through the doorway, swallowed by the mist)', t, cam([DOOR_X + 0.8, 5.4, -7.0], A('harold', 4.4)), cam([DOOR_X + 0.6, 5.2, -8.2], A('harold', 4.4)), fov=(48, 42), ease='drift')

# ---------------------------------------------------------------- 87-91. the next night, three knocks. Mom, Dad, me. Mom was right.
t = S(i['next'])
Pp(t, 'hide', 'visitor'); place(t, 'harold', *OFF, 0); Pp(t, 'hide', 'puddle')
MOM_N, DAD_N = (DOOR_X - 2.4, -4.2), (DOOR_X + 8.4, -4.4)
place(t, 'ren', *REN_WAIT, Y_WAIT); face(t, 'ren', 'neutral')
place(t, 'dad', *DAD_N, yaw_to(*DAD_N, DOOR_X, -14.0)); face(t, 'dad', 'neutral')
place(t, 'mom', *MOM_N, yaw_to(*MOM_N, DOOR_X, -14.0)); face(t, 'mom', 'neutral')
clock(t, 12, 0)
tthr = W(i['next'], 'three')
for k in range(3):
    knock(tthr + k * 0.3)
face(tthr + 1.0, 'ren', 'happy')
shot('S81 the next night, three knocks (the whole family at the door)', t, cam([DOOR_X + 3.0, 8.0, 5.6], [DOOR_X + 2.0, 4.4, -12.0]), cam([DOOR_X + 2.6, 7.4, 4.4], [DOOR_X + 2.0, 4.4, -12.0]), fov=(62, 58))
t = S(i['mdm2'])
for who, sp in (('mom', MOM_N), ('dad', DAD_N)):
    turn(t - 0.1, who, 180, d=0.3); face(t, who, 'happy')
turn(t - 0.1, 'ren', 180, d=0.3); face(t, 'ren', 'happy')
fx(W(i['mdm2'], 'Mom'), 'pop'); fx(W(i['mdm2'], 'Dad'), 'pop'); fx(W(i['mdm2'], 'me'), 'pop')
shot('S82 Mom, Dad, me (they turn round, pan across the three of them)', t, cam([MOM_N[0], 5.4, MOM_N[1] + 7.4], A('mom', 4.4)), cam([DAD_N[0], 5.4, DAD_N[1] + 7.4], A('dad', 4.4)), fov=(52, 52), ease='linear')
t = S(i['right'])
walk(t, 'mom', REN_WAIT[0] - 2.6, REN_WAIT[1] + 0.6, 4.0); anim(t + 0.6, 'mom', 'hug', E(i['right']) - t + 0.4, arms=True)
face(t, 'mom', 'happy'); face(t, 'ren', 'happy')
shot('S83 Mom was right (Mom hugs Ren)', t, cam([REN_WAIT[0] - 1.2, 5.6, REN_WAIT[1] + 8.4], A('ren', 4.4)), cam([REN_WAIT[0] - 1.2, 5.4, REN_WAIT[1] + 7.4], A('ren', 4.4)), fov=(54, 48), orbit=10)
t = S(i['scare'])
light(t, 'moon')
for who in ('mom', 'dad', 'ren'):
    place(t, who, *OFF, 0)
Pp(t, 'show', 'ren_print')
pplace(t, 'visitor', [-30.0, 0.2, -10.8], yaw=90)
pmove(t + 0.05, 'visitor', [-56.0, 0.2, -10.8], (E(i['keep']) - t) + 0.5, yaw=90, stomp=8, freq=2.2)
shot('S84 it was never counting to scare us (the handprint, pull back to the street)', t, cam([-15.36, 5.0, -21.0], [-15.5, 4.6, -27.0]), cam([-10.0, 9.0, -4.0], [-24.0, 6.0, -16.0]), fov=(44, 60), ease='inout')
t = S(i['keep'])
shot('S85 it was counting to keep us safe (the Visitor walks away down the street in the mist)', t, cam([-26.0, 4.0, 4.0], [-40.0, 6.0, -10.8]), cam([-28.0, 3.6, 3.0], [-48.0, 6.0, -10.8]), fov=(52, 48), ease='linear')
fx(t, 'wind')

# ---------------------------------------------------------------- 92-94. and Mrs. Pell? She cried for a week.
t = S(i['andpell'])
Pp(t, 'hide', 'visitor'); Pp(t, 'hide', 'ren_print')
light(t, 'day')
shot("S86 and Mrs. Pell? (her house, quiet, day)", t, cam([118.0, 9.0, 6.0], [128.0, 12.0, -30.0]), cam([119.0, 8.0, 3.0], [127.0, 10.0, -30.0]), fov=(62, 58))
t = S(i['cried'])
light(t, 'nightin')
model(t, 'ptable', 'pell_table_one')
place(t, 'pell', X2, -2.9, 180, 0.2); anim(t, 'pell', 'sit', E(i['cried']) - t + 0.3); face(t, 'pell', 'cry')
anim(t, 'pell', 'sob', E(i['cried']) - t + 0.3, arms=True); fx(t, 'heartbeat')
act(t, 'fx', kind='tears', at={'actor': 'pell', 'y': 4.6}, d=E(i['cried']) - t + 0.3)
shot('S87 she cried for a week (at her table, alone)', t, cam([X2 + 2.6, 6.4, 5.6], A('pell', 4.2)), cam([X2 + 2.0, 6.0, 4.8], A('pell', 4.3)), fov=(50, 44), ease='drift')

# ---------------------------------------------------------------- 95-99. last night: three tiny knocks at Mrs. Pell's; "Welcome home, Harold."
t = S(i['lastnight'])
place(t, 'pell', *OFF, 0)
light(t, 'moon')
place(t, 'ren', 104.0, -10.6, -90); walk(t + 0.05, 'ren', 116.0, -10.6, 5.0)
theard = W(i['lastnight'], 'heard')
turn(theard - 0.2, 'ren', 0, d=0.3); face(theard, 'ren', 'shock')
shot("S88 last night I walked past her house at midnight (tracking)", t, cam([100.0, 6.0, 2.0], {'actor': 'ren', 'y': 4.4}), cam([110.0, 6.0, 2.0], {'actor': 'ren', 'y': 4.4}), fov=(56, 54), ease='linear')
t = S(i['tiny'])
place(t, 'ren', *OFF, 0)
place(t, 'harold', 122.64, -23.6, 0, 0.6); face(t, 'harold', 'smile')
for k in range(3):
    anim(t + k * 0.3, 'harold', 'tap', 0.25, arms=True)
    knock(t + 0.05 + k * 0.3, 'pell_door', amp=0.6, soft=True)
shot('S89 three tiny knocks (a small grey figure at her door)', t, cam([117.6, 6.8, -11.6], [122.64, 4.6, -25.6]), cam([118.4, 6.4, -13.6], [122.64, 4.6, -25.6]), fov=(58, 52), ease='out')
t = S(i['notv'])
RB = (113.8, -14.6)
place(t, 'ren', *RB, yaw_to(*RB, 122.64, -23.6)); face(t, 'ren', 'scared')
shot("S90 not the Visitor's (Ren, hidden by her bushes)", t, cam(front_cam(*RB, yaw_to(*RB, 122.64, -23.6), 6.0, 4.4, 0.6), A('ren', 4.4)),
     cam(front_cam(*RB, yaw_to(*RB, 122.64, -23.6), 5.7, 4.4, 0.3), A('ren', 4.4)), fov=(48, 42), ease='snap')
t = S(i['welcome'])
place(t, 'ren', *OFF, 0)
door_open(t + 0.1, 'pell_door', -82, d=0.6); fx(t + 0.1, 'creak')
place(t + 0.65, 'pell', 122.64, -28.4, 180, 0.7); face(t + 0.65, 'pell', 'happy')
twel = W(i['welcome'], 'Welcome')
shot('S91 she opened the door, smiled (past Harold)', t, cam([125.2, 6.6, -15.6], [122.64, 5.4, -28.4]), cam([124.9, 6.4, -16.8], [122.64, 5.4, -28.4]), fov=(52, 46))
shot('S91b "Welcome home, Harold." (Mrs. Pell, close)', twel - 0.2, cam(front_cam(122.64, -28.4, 180, 6.4, 6.6, -4.6), A('pell', 4.9)),
     cam(front_cam(122.64, -28.4, 180, 6.2, 6.6, -4.4), A('pell', 4.9)), fov=(40, 34), ease='drift')
t = S(i['tonight'])
walk(t + 0.05, 'pell', 122.64, -30.8, 2.4, h=0.7, yaw=180); walk(t + 0.05, 'harold', 122.64, -27.6, 2.4, h=0.7)
door_close(t + 1.4, 'pell_door', d=0.5); fx(t + 1.6, 'door')
place(t + 1.5, 'harold', *OFF, 0); place(t + 1.5, 'pell', *OFF, 0)
fx(E(i['tonight']) - 0.6, 'knock'); fx(E(i['tonight']) - 0.25, 'knock'); fx(E(i['tonight']) + 0.2, 'sting')
shot('S92 tonight, her house gets two knocks again (crane up to the lit turret window)', t, cam([121.6, 5.8, -14.4], [122.64, 4.6, -27.0]), cam([128.0, 22.0, -2.0], [138.0, 15.0, -29.0]), fov=(54, 60), ease='inout')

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
KICK = {'knock': (0.12, 0.22), 'sting': (0.1, 0.35), 'stone': (0.1, 0.3), 'heartbeat': (0.04, 0.25)}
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
    'id': '07_night_knocks',
    'title': 'In This World, Something Knocks Once for Everyone in Your House 🚪',
    'duration': round(END, 2),
    'fps': 30,
    'map': 'knock_town',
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
