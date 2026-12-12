"""Build stories/05_midnight_drawings/story.json from the approved narration + a shot/action plan.

Timing here is estimated (Adam at 1.4x is about 3.9 words/s). Once the real voiceover arrives, tools/retime_to_vo.py
warps every shot/action/sfx to the voice and sets exact word captions.
Map: shared/maps/midnight_town.json (tools/gen_map_midnight.py; its docstring lists the key spots).
usage: python3 stories/05_midnight_drawings/build_story.py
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
sentences = re.findall(r'(?:\.\.\.|[^.?!])+[.?!]+"?\s*', NARR + ' ')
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
        if re.search(r'[.?!]"?$', w):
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
KEY = {'draw', 'drawn', 'midnight', 'twelve', 'Paper', 'Box', 'eleven', 'locked', 'puppy', 'bird', 'sandwich', 'pencil', 'Leo',
       'seven', 'everything', 'friend', 'tiny', 'Scribbles', 'wiggled', 'waved', 'School', 'park', 'shoulder', 'weird', 'blank',
       'Nothing', '1158', 'open', 'asleep', 'giant', 'house', 'teeth', 'arms', 'REN', 'ripped', 'eraser', 'grey', 'dust', 'fingers',
       'yellow', 'pajamas', 'bodyguard', 'backpack', 'creek', 'too', 'lonely', 'brother', 'three', 'crayons', 'blue', 'green',
       'Drawings', 'new', 'school', 'pushes', 'Ren', 'drawing', 'protect', 'Yellow'}
RED = {'teeth', 'giant', 'ran', 'roared', 'disappeared', 'crashed', 'Stop', 'scared'}
chunks, cur = [], []
for (si, w, tt) in word_t:
    clean = re.sub(r"[^\w']", '', w)
    cur.append(('{r}' if clean in RED else '{y}' if clean in KEY else '') + w)
    if len(cur) == 1:
        c_t = tt
    if len(cur) >= 4 or re.search(r'[.?!,":]$', w):
        chunks.append({'t': c_t, 'text': ' '.join(cur)})
        cur = []
if cur:
    chunks.append({'t': c_t, 'text': ' '.join(cur)})

# ---------------------------------------------------------------- helpers
def fwd(yaw):
    r = math.radians(yaw)
    return (-math.sin(r), -math.cos(r))


def rot(local, yaw):
    """model-space offset -> world offset for a prop/actor turned by yaw (Ry)"""
    r = math.radians(yaw)
    x, y, z = local
    return [x * math.cos(r) + z * math.sin(r), y, -x * math.sin(r) + z * math.cos(r)]


def add3(a, b):
    return [round(a[i] + b[i], 3) for i in range(3)]


def front_cam(x, z, yaw, dist, ch, side=0.0):
    f = fwd(yaw)
    r = (math.cos(math.radians(yaw)), -math.sin(math.radians(yaw)))
    return [round(x + f[0] * dist + r[0] * side, 3), ch, round(z + f[1] * dist + r[1] * side, 3)]


shots = []


def shot(name, t0, frm, to, fov=(48, 44), ease='inout', shake=None):
    s = {'id': name, 't': round(t0, 3), 'ease': ease, 'fov': list(fov), 'from': frm, 'to': to}
    if shake:
        s['shake'] = shake
    shots.append(s)


def cam(pos, look):
    return {'pos': [round(v, 3) for v in pos], 'look': look if isinstance(look, dict) else [round(v, 3) for v in look]}


def A(actor, y):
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


def walk(t, who, x, z, speed, h=None, yaw=None, arc=None):
    kw = {'to': [round(x, 3), round(z, 3)], 'speed': speed}
    if h is not None:
        kw['h'] = h
    if yaw is not None:
        kw['yaw'] = yaw
    if arc:
        kw['arc'] = arc
    act(t, 'walk', actor=who, **kw)


def Pp(t, a, prop, **kw):
    e = {'t': round(t, 3), 'a': a, 'prop': prop}
    e.update(kw)
    actions.append(e)


def model(t, prop, m):
    Pp(t, 'model', prop, model=m)


def limb(t, prop, name, r, d=0.3, ease='inout'):
    Pp(t, 'limb', prop, limb=name, rot=list(r), d=d, ease=ease)


sfx = []


def fx(t, name):
    sfx.append({'t': round(t, 3), 'name': name})


def side_hand(name, t0, yaw, d0=4.6, d1=3.9, x=None, z=None):
    """the held-out right arm in profile, hand centred, Ren's face at the frame edge"""
    x = RF[0] if x is None else x
    z = RF[1] if z is None else z
    f, r = basis(yaw)
    h = handpt(x, z, yaw)
    c0 = [h[0] + r[0] * d0 - f[0] * 0.4, h[1] + 0.7, h[2] + r[1] * d0 - f[1] * 0.4]
    c1 = [h[0] + r[0] * d1 - f[0] * 0.3, h[1] + 0.6, h[2] + r[1] * d1 - f[1] * 0.3]
    look = [h[0] - f[0] * 0.9, h[1] + 0.5, h[2] - f[1] * 0.9]
    shot(name, t0, cam(c0, look), cam(c1, look), fov=(46, 42))


def hshot(name, t0, yaw, d0, s0, up, d1, s1, x=None, z=None):
    """push in on Ren's held-out right hand (Ren stands at RF unless x/z given)"""
    x = RF[0] if x is None else x
    z = RF[1] if z is None else z
    c0, h = hand_cam(x, z, yaw, d0, abs(s0), up, s0 < 0)
    c1, _ = hand_cam(x, z, yaw, d1, abs(s1), up * 0.8, s1 < 0)
    look = [h[0], h[1] + 0.2, h[2]]
    shot(name, t0, cam(c0, look), cam(c1, look), fov=(44, 40))


def alive(t, at, radius=0.8, size=1.0, n=46, d=1.5, color=None):
    """a drawing coming alive: glowing light motes swirling up + a burst of sparkles"""
    kw = {'color': color} if color else {}
    act(t, 'fx', kind='motes', at=at, d=d, n=n, radius=radius, size=size, **kw)
    act(t, 'fx', kind='sparkle', at=at, d=0.9, n=18, radius=radius * 1.4, **kw)


def light(t, preset, d=0.01):
    act(t, 'light', preset=preset, d=d)


OFF = [600, 600]


def basis(yaw):
    f = fwd(yaw)
    return f, (math.cos(math.radians(yaw)), -math.sin(math.radians(yaw)))


def handpt(x, z, yaw, y=3.9):
    """where Ren's right hand is with the hand_out pose (arm straight forward)"""
    f, r = basis(yaw)
    return [x + r[0] * 1.5 + f[0] * 1.9, y, z + r[1] * 1.5 + f[1] * 1.9]


def hand_cam(x, z, yaw, d=2.4, side=1.3, up=0.6, inner=False):
    """camera on the hand, from in front and to the outside (or inside, to get the face in too)"""
    f, r = basis(yaw)
    h = handpt(x, z, yaw)
    sd = -side if inner else side
    return [h[0] + f[0] * d + r[0] * sd, h[1] + up, h[2] + f[1] * d + r[1] * sd], h


def shoulder_pt(x, z, yaw):
    f, r = basis(yaw)
    # Scribbles stands on the torso's local +X shoulder = the character's right
    return [x + r[0] * 1.5, 4.6, z + r[1] * 1.5]


def pov_shot(name, t0, x, z, yaw, push=0.4):
    """over Ren's shoulder, looking down at his held-out right hand"""
    f, r = basis(yaw)
    h = handpt(x, z, yaw)
    e0 = [x - f[0] * 1.4 + r[0] * 1.9, 7.4, z - f[1] * 1.4 + r[1] * 1.9]
    e1 = [e0[0] + f[0] * push, 7.2, e0[2] + f[1] * push]
    shot(name, t0, cam(e0, h), cam(e1, h), fov=(46, 40))

# ---------------------------------------------------------------- places (see tools/gen_map_midnight.py)
X0 = 420.0
H1 = 13.2          # upstairs: stand with h=13.2 (floor top 13.4); sit with h=13.4
SIT = 13.4
DESK_Y = 16.2      # Leo's desk top
PAPER = [X0 - 14.0, DESK_Y, -1.0]      # the drawing paper on Leo's desk (yaw -90: picture top toward the wall)
PAPER_YAW = -90
LEO_SEAT = (X0 - 11.6, -1.0)           # Leo sits facing the desk (-X): yaw 90
CLOCK = [X0 - 9.0, 22.4, -12.85]
BOX = [X0 - 5.0, H1 + 0.2, -10.6]
DOOR2 = (X0 + 8.5, 3.5)                # doorway Leo's room <-> landing
MOMDESK = [X0 - 13.3, 3.4, 3.0]
DINE = (X0 - 1.0, 6.0)                 # dining table centre (top y 3.0)
REN_DOOR = (-15.4, -27.0)              # Ren's front door (outside)
HEDGE = [-2.5, 0.0, -16.5]
SCHOOL = (-212.0, -26.5)

# ---------------------------------------------------------------- actors
actors = {k: copy.deepcopy(v) for k, v in cast.items()}
kids = {
    'kid1': {"name": "Kid", "skin": [228, 180, 140], "faceStyle": "anime", "face": "smile", "hair": "short", "hairColor": [200, 120, 50],
             "shirt": {"style": "hoodie", "color": [60, 170, 120], "patch": {"kind": "star", "color": [255, 255, 255], "x": 0.5, "y": 0.45}},
             "pants": {"style": "jeans", "color": [70, 80, 110]}, "shoes": [240, 240, 240]},
    'kid2': {"name": "Kid", "skin": [110, 70, 50], "faceStyle": "lashes", "face": "smile", "hair": "pigtails", "hairColor": [30, 22, 20],
             "shirt": {"style": "tee", "color": [250, 170, 200], "color2": [255, 255, 255], "pattern": "polka", "collar": [255, 255, 255]},
             "pants": {"style": "skirt", "color": [90, 80, 160], "socks": [255, 255, 255]}, "shoes": [250, 120, 160]},
    'kid3': {"name": "Kid", "skin": [196, 140, 100], "faceStyle": "smug", "face": "smug", "hair": "cap", "hairColor": [60, 40, 30], "hatColor": [220, 50, 50],
             "shirt": {"style": "tee", "color": [250, 210, 70], "vest": {"color": [60, 90, 170]}},
             "pants": {"style": "shorts", "color": [120, 100, 80], "socks": [250, 250, 250]}, "shoes": [40, 40, 44]},
}
actors.update(kids)
for k in actors:
    actors[k]['start'] = [OFF[0], OFF[1], 0]
    actors[k]['face'] = actors[k].get('face', 'smile')
    actors[k]['num'] = None

# ---------------------------------------------------------------- props
props = {
    'giant': {'model': 'giant_grin', 'visible': False},
    'scrib': {'model': 'scribbles_smile', 'visible': False, 'scale': 0.1},
    'paper': {'model': 'paper_blank', 'pos': PAPER, 'yaw': PAPER_YAW, 'visible': False},
    'clock': {'model': 'wall_clock', 'pos': CLOCK, 'yaw': 180},
    'box': {'model': 'paper_box', 'pos': BOX, 'yaw': 180},
    'nbox': {'model': 'paper_box', 'pos': [34 - 3.36 - 5.0, 0.2, -25.6], 'yaw': 180},
    'sheets': {'model': 'paper_blank', 'visible': False, 'scale': 0.8},
    'puppy': {'model': 'crayon_puppy', 'visible': False},
    'bird': {'model': 'crayon_bird', 'visible': False, 'flap': {'amp': 0.6, 'freq': 12}, 'hover': {'amp': 0.25, 'freq': 3}},
    'sandwich': {'model': 'crayon_sandwich', 'visible': False, 'scale': 0.7},
    'pencil': {'model': 'pencil', 'visible': False},
    'note': {'model': 'paper_blank', 'visible': False},
    'eraser': {'model': 'eraser', 'pos': [MOMDESK[0] + 0.1, MOMDESK[1] + 0.38, MOMDESK[2] + 0.6], 'yaw': 90},
    'crayon': {'model': 'crayon_yellow', 'visible': False},
    'cbox': {'model': 'crayon_box', 'visible': False},
    'hand': {'model': 'hand_grey', 'visible': False},
    'bag': {'model': 'school_bag', 'visible': False},
    'hedge': {'model': 'hedge', 'pos': HEDGE, 'yaw': 0},
    'lamp': {'model': 'streetlight', 'pos': [-5.0, 0.0, -13.6], 'yaw': 0},
    'fren': {'model': 'paper_ren', 'visible': False},
}

# ---------------------------------------------------------------- dialogue (lip sync): who says each quoted line, in order
SPEAKERS = ['ren', 'ren', 'leo', None, 'scrib', 'scrib', 'leo_pj', 'ren', 'leo_pj', 'ren', 'leo_pj', 'leo_pj', 'leo_pj']
talk_spans, q_start = [], None
for k, (si, w, tt) in enumerate(word_t):
    if q_start is None and w.startswith('"'):
        q_start = tt
    if q_start is not None and w.endswith('"') and (not w.startswith('"') or w.count('"') >= 2):
        nxt = word_t[k + 1][2] if k + 1 < len(word_t) else tt + 0.6
        talk_spans.append((q_start, min(nxt, tt + 0.9)))
        q_start = None
assert len(talk_spans) == len(SPEAKERS), (len(talk_spans), talk_spans)

# ================================================================ THE PLAN
i = {k: find(v) for k, v in {
    'hook': 'In this world', 'why': "That's why every", 'eleven': 'At eleven', 'noexc': 'No exceptions', 'most': 'Most kids',
    'puppy': 'A puppy', 'bird': 'A bird', 'sandw': 'A sandwich', 'never': "I'd never", 'pencil': 'Every time I picked',
    'mom': 'Mom said', 'leo': 'My little brother', 'seven': "He's seven", 'favour': 'So one night', 'ask': '"Leo, can you',
    'tiny': 'Something tiny', 'grin': 'He grinned', 'named': 'We named', 'wiggle': 'At midnight, the paper', 'peel': 'Then Scribbles peeled',
    'best': 'Best night', 'every': 'Scribbles came', 'school': 'School.', 'park': 'The park', 'dinner': 'He even sat',
    'weird': 'But then I noticed', 'stopped': 'Leo had stopped', 'sat': 'He just sat', 'wrong': '"Leo, what', 'nothing': '"Nothing,"',
    '1158': 'That night, at 11:58', 'open': 'The Paper Box was still', 'ranin': 'I ran in', 'asleep': 'Leo was asleep',
    'agiant': 'A giant.', 'taller': 'Taller than', 'teeth': 'Too many', 'arms': 'Long, scratchy', 'bottom': 'And at the bottom',
    'twelve': 'The clock hit', 'rip': 'The paper ripped', 'looked': 'It looked', 'grab': 'I grabbed', 'down': 'Down the stairs',
    'hedge': 'The giant crashed', 'eraser1': '"Ren!', 'eraser2': '"It\'s the only', 'back': 'I ran back',
    'reach': 'The giant reached', 'swing1': 'I swung, and', 'roar': 'It roared', 'swing2': 'I swung again', 'armgone': 'Its whole arm',
    'brush': 'Then the eraser', 'fade': 'And my fingers', 'dust': 'Grey dust', 'leorun': 'Leo came running', 'stop': '"Stop!',
    'coming': '"Leo, it was', 'no': '"No!', 'bigkids': 'The big kids', 'guard': 'I wanted you', 'knelt': 'The giant knelt',
    'palm': 'In its palm', 'looked2': 'Then I looked', 'why2': '"Leo...', 'wiped': 'He wiped', 'too': '"Because I drew',
    'twoyears': 'Two years ago', 'three': 'He only had', 'ybg': 'Yellow, blue', 'cant': "That's why I can't", 'cantmake': "Drawings can't",
    'scared': 'I should have', 'colour': 'But Leo just', 'there': '"There,"', 'good': '"Good as new', 'nowbox': 'Now our Paper',
    'walks': 'The giant walks', 'nobody': 'And nobody'}.items()}

# ---------------------------------------------------------------- 1. HOOK (night, a desk): the puppy drawing walks off the paper at twelve
def clock_shot(name, t0, d0=9.0, d1=7.0, ease='out', shake=None):
    shot(name, t0, cam([CLOCK[0] + 0.4, CLOCK[1] - 0.6, CLOCK[2] + d0], add3(CLOCK, [0, -0.1, 0])),
         cam([CLOCK[0] + 0.2, CLOCK[1] - 0.4, CLOCK[2] + d1], add3(CLOCK, [0, -0.1, 0])), fov=(34, 30), ease=ease, shake=shake)


light(0, 'nightin')
limb(0, 'clock', 'min', [0, 0, -6], d=0.01); limb(0, 'clock', 'hour', [0, 0, -0.5], d=0.01)
model(0, 'paper', 'paper_puppy'); Pp(0, 'show', 'paper')
shot('S1 hook: a puppy drawing on the desk (top, push in)', 0,
     cam([X0 - 11.6, 20.6, 1.6], [X0 - 14.0, 16.2, -1.0]), cam([X0 - 12.7, 18.9, -0.2], [X0 - 14.0, 16.2, -1.0]), fov=(50, 42), ease='out')
fx(0, 'tick')
t12 = W('In this world', 'midnight')
clock_shot('S1b the clock: 11:59 -> 12', t12 - 0.3)
tw = W('In this world', 'walks')
limb(tw, 'clock', 'min', [0, 0, 0], d=0.12, ease='out'); limb(tw, 'clock', 'hour', [0, 0, 0], d=0.12)
fx(tw, 'chime')
tw += 0.35
# the puppy peels up off the page, trots along the desk and hops down to the floor
model(tw, 'paper', 'paper_puppy_gone')
Pp(tw - 0.02, 'place', 'puppy', pos=add3(PAPER, [0.0, 0.04, -0.2]), yaw=-90, scale=0.42); Pp(tw, 'show', 'puppy')
alive(tw - 0.1, add3(PAPER, [0, 0.1, 0]), radius=0.7, size=0.6)
fx(tw, 'sparkle')
Pp(tw + 0.1, 'move', 'puppy', to=add3(PAPER, [0.0, 0.04, 2.6]), yaw=-90, scale=0.55, d=1.1, ease='linear', stomp=30, freq=10)
Pp(tw + 1.2, 'move', 'puppy', to=add3(PAPER, [0.0, 0.04, 2.7]), yaw=0, scale=0.55, d=0.12)
Pp(tw + 1.33, 'move', 'puppy', to=[PAPER[0] + 0.2, 13.45, 3.3], yaw=0, scale=0.6, d=0.4, ease='in')
Pp(tw + 1.75, 'move', 'puppy', to=[PAPER[0] + 5.5, 13.45, 3.6], yaw=0, scale=0.6, d=1.2, ease='linear', stomp=30, freq=10)
fx(tw + 0.2, 'bark'); fx(tw + 1.7, 'pop')
shot('S1c the puppy walks off the paper', tw - 0.1, cam([X0 - 8.5, 17.4, 1.6], add3(PAPER, [0, 0.3, 0.3])), cam([X0 - 7.5, 16.2, 6.8], [PAPER[0] + 2.5, 14.0, 3.4]), fov=(50, 54))

# ---------------------------------------------------------------- 2. every house has a Paper Box (street, night) ; locked at eleven
t = S(i['why'])
light(t, 'moon')
Pp(t, 'hide', 'puppy'); Pp(t, 'hide', 'paper')
shot('S2 every house has a Paper Box (track along the porches)', t, cam([-60, 5.0, -6], [-66, 5.0, -25]), cam([-46, 5.0, -6], [-52, 4.6, -25.6]), fov=(56, 52), ease='linear')
t = S(i['eleven'])
NB = [34 - 3.36 - 5.0, 0.2, -25.6]
KX, KZ = NB[0] - 1.9, NB[2] + 3.2
place(t, 'kid1', KX, KZ, -30)
Pp(t - 0.02, 'attach', 'sheets', actor='kid1', bone='rhand', offset=[0.3, -0.3, -0.7], rot=[0, 0, 0]); Pp(t, 'show', 'sheets')
model(t, 'sheets', 'paper_scribbles')
limb(t - 0.02, 'nbox', 'lid', [105, 0, 0], d=0.01)
anim(t, 'kid1', 'hold', 1.0); face(t, 'kid1', 'neutral')
Pp(t + 0.55, 'detach', 'sheets', pos=add3(NB, [0, 2.3, 0.4]), yaw=0)
Pp(t + 0.57, 'move', 'sheets', to=add3(NB, [0, 0.9, 0]), d=0.3, ease='in')
Pp(t + 0.9, 'hide', 'sheets')
limb(t + 0.95, 'nbox', 'lid', [0, 0, 0], d=0.3, ease='in')
fx(t + 1.25, 'door')
shot('S3 at eleven, every sheet gets locked inside', t, cam([NB[0] + 4.4, 5.6, NB[2] + 13.0], add3(NB, [-1.0, 2.2, 1.4])), cam([NB[0] + 3.6, 5.0, NB[2] + 11.0], add3(NB, [-1.0, 2.0, 1.4])), fov=(52, 48))
t = S(i['noexc'])
fx(t, 'lock')
shot('S4 NO EXCEPTIONS (snap to the padlock)', t, cam([NB[0] + 0.6, 2.6, NB[2] + 9.5], add3(NB, [0, 1.4, 1.0])), cam([NB[0] + 0.4, 2.2, NB[2] + 8.0], add3(NB, [0, 1.4, 1.0])), fov=(38, 30), ease='out', shake=0.04)

# ---------------------------------------------------------------- 3. what kids draw (street, day)
t = S(i['most'])
light(t, 'day')
K1, K2, K3 = (-57.0, -10.4), (-53.0, -11.4), (-49.0, -10.4)
place(t, 'kid1', K1[0], K1[1], 180); place(t, 'kid2', K2[0], K2[1], 180); place(t, 'kid3', K3[0], K3[1], 180)
face(t, 'kid1', 'happy'); face(t, 'kid2', 'smile'); face(t, 'kid3', 'smug')
Pp(t - 0.02, 'place', 'puppy', pos=[K1[0] - 2.2, 0.2, K1[1] + 3.2], yaw=0, scale=1.0); Pp(t, 'show', 'puppy')
Pp(t - 0.02, 'place', 'bird', pos=[K2[0] + 1.2, 6.6, K2[1] + 0.8], yaw=0, scale=1.0); Pp(t, 'show', 'bird')
Pp(t - 0.02, 'place', 'sandwich', pos=[K3[0] + 1.2, 0.2, K3[1] + 3.0], yaw=0, scale=1.0); Pp(t, 'show', 'sandwich')
shot('S5 most kids draw something small (wide)', t, cam([-53, 5.6, 9.0], [-53.0, 3.2, -10]), cam([-53, 5.2, 6.5], [-53.0, 3.2, -10]), fov=(60, 56))
t = S(i['puppy'])
Pp(t, 'move', 'puppy', to=[K1[0] + 1.6, 0.2, K1[1] + 3.2], d=1.0, ease='linear', stomp=25, freq=10)
fx(t, 'bark')
face(t, 'kid1', 'laugh'); anim(t, 'kid1', 'laugh', 1.0)
shot('S6 a puppy', t, cam([K1[0] - 1.2, 1.7, K1[1] + 12.5], [K1[0] - 0.8, 1.9, K1[1] + 3.0]), cam([K1[0] + 0.2, 1.6, K1[1] + 11.5], [K1[0] + 0.4, 1.9, K1[1] + 3.0]), fov=(44, 42))
t = S(i['bird'])
fx(t, 'flutter')
face(t, 'kid2', 'happy'); anim(t, 'kid2', 'lookup', 1.2)
shot('S7 a bird', t, cam([K2[0] + 1.4, 4.6, K2[1] + 6.0], [K2[0] + 0.8, 5.6, K2[1] + 0.4]), cam([K2[0] + 1.0, 4.8, K2[1] + 5.2], [K2[0] + 0.8, 5.8, K2[1] + 0.4]), fov=(46, 42))
t = S(i['sandw'])
limb(t, 'sandwich', 'armL', [0, 0, -40], d=0.2); limb(t + 0.25, 'sandwich', 'armL', [0, 0, 20], d=0.2); limb(t + 0.5, 'sandwich', 'armL', [0, 0, -40], d=0.2)
face(W('A sandwich', 'hungry'), 'kid3', 'laugh')
fx(W('A sandwich', 'hungry'), 'laugh')
anim(t, 'kid3', 'point', 1.2)
shot("S8 a sandwich, if they're hungry", t, cam([K3[0] + 1.0, 2.6, K3[1] + 10.5], [K3[0] + 0.8, 2.4, K3[1] + 2.0]), cam([K3[0] + 0.9, 2.5, K3[1] + 9.0], [K3[0] + 0.8, 2.4, K3[1] + 2.0]), fov=(48, 44))

# ---------------------------------------------------------------- 4. Ren can't draw (dining table, day)
t = S(i['never'])
for k in ('kid1', 'kid2', 'kid3'):
    place(t, k, *OFF, 0)
for k in ('puppy', 'bird', 'sandwich'):
    Pp(t, 'hide', k)
RS = (DINE[0] - 2.0, DINE[1] - 3.2)
place(t, 'ren', RS[0], RS[1], 180, 0.25)
anim(t, 'ren', 'sit', E(i['mom']) - t + 0.3)
face(t, 'ren', 'sad')
Pp(t - 0.02, 'place', 'note', pos=[RS[0], 3.02, DINE[1] - 1.1], yaw=180, scale=0.7); Pp(t, 'show', 'note')
shot("S9 I'd never drawn anything", t, cam(front_cam(RS[0], RS[1], 180, 7.0, 5.6), A('ren', 3.9)), cam(front_cam(RS[0], RS[1], 180, 5.6, 5.4), A('ren', 3.9)), fov=(46, 42))
t = S(i['pencil'])
anim(t, 'ren', 'hold', E(i['pencil']) - t, arms=True)
Pp(t - 0.02, 'attach', 'pencil', actor='ren', bone='rhand', offset=[0, -0.1, -0.4], rot=[0, 0, 0]); Pp(t, 'show', 'pencil')
ts = W('Every time I picked', 'slipped')
Pp(ts, 'detach', 'pencil', pos=[RS[0] + 0.5, 4.1, DINE[1] - 1.4], yaw=40)
Pp(ts + 0.02, 'move', 'pencil', to=[RS[0] + 0.9, 3.1, DINE[1] - 1.0], yaw=80, roll=10, d=0.3, ease='in')
face(ts, 'ren', 'shock')
fx(ts + 0.32, 'tick')
shot('S10 the pencil slips out of my hand', t, cam([RS[0] - 3.4, 4.7, RS[1] + 5.0], [RS[0] - 0.6, 3.7, RS[1] + 0.9]), cam([RS[0] - 3.0, 4.5, RS[1] + 4.5], [RS[0] - 0.5, 3.5, RS[1] + 1.0]), fov=(48, 44))
t = S(i['mom'])
face(t, 'ren', 'smile')
shot("S11 Mom said I'd get it one day", t, cam(front_cam(RS[0], RS[1], 180, 6.4, 4.8, 1.2), A('ren', 4.0)), cam(front_cam(RS[0], RS[1], 180, 5.6, 4.8, 1.0), A('ren', 4.0)), fov=(42, 38))

# ---------------------------------------------------------------- 5. Leo draws everything (his room, day)
t = S(i['leo'])
place(t, 'ren', *OFF, 0); Pp(t, 'hide', 'pencil'); Pp(t, 'hide', 'note')
place(t, 'leo', LEO_SEAT[0], LEO_SEAT[1], 90, SIT)
anim(t, 'leo', 'draw', E(i['seven']) - t + 0.2)
face(t, 'leo', 'happy')
model(t, 'paper', 'paper_ren'); Pp(t, 'show', 'paper')
Pp(t - 0.02, 'attach', 'crayon', actor='leo', bone='rhand', offset=[0, -0.15, -0.1], rot=[90, 0, 0]); Pp(t, 'show', 'crayon')
shot('S12 Leo is the opposite (over the desk, at his face)', t, cam([X0 - 15.6, 18.3, -1.6], A('leo', 3.7)), cam([X0 - 15.4, 18.1, -0.6], A('leo', 3.6)), fov=(48, 42))
fx(t, 'scratch')
t = S(i['seven'])
shot('S13 he draws everything (pan across the walls)', t, cam([X0 + 4.0, 20.5, 4.0], [X0 - 2.0, 21.5, -13]), cam([X0 + 4.0, 20.5, 2.0], [X0 - 16.0, 21.0, -6]), fov=(56, 56), ease='linear')

# ---------------------------------------------------------------- 6. a friend for Ren: Scribbles (night, Leo's room)
t = S(i['favour'])
light(t, 'nightin')
model(t, 'paper', 'paper_blank')
place(t, 'ren', DOOR2[0] + 1.5, DOOR2[1], 90, H1)
walk(t + 0.1, 'ren', X0 - 6.0, -3.4, 7)
face(t, 'ren', 'smile'); face(t, 'leo', 'smile')
anim(t, 'leo', 'sit', E(i['tiny']) - t)
shot('S14 one night I asked him for a favour (Ren walks in)', t, cam([X0 - 10.4, 19.2, 5.2], [X0 + 4.0, 17.6, 1.0]), cam([X0 - 10.6, 19.0, 5.0], [X0 - 6.0, 17.6, -3.4]), fov=(54, 50))
t = S(i['ask'])
place(t, 'ren', X0 - 6.0, -3.4, 115, H1)
shot('S15 "Leo, can you draw me a friend?" (on Ren)', t, cam(front_cam(X0 - 6.0, -3.4, 115, 5.0, 18.6, -1.4), A('ren', 4.4)), cam(front_cam(X0 - 6.0, -3.4, 115, 4.3, 18.6, -1.2), A('ren', 4.4)), fov=(44, 40))
t = S(i['tiny'])
face(t, 'leo', 'happy')
shot('S15b "Something tiny?" (Leo listens)', t, cam([X0 - 15.6, 18.2, -1.8], A('leo', 3.7)), cam([X0 - 15.5, 18.1, -1.2], A('leo', 3.7)), fov=(42, 38))
t = S(i['grin'])
face(t, 'leo', 'laugh'); anim(t, 'leo', 'draw', E(i['grin']) - t)
shot('S16 he grinned (Leo)', t, cam([X0 - 15.6, 18.2, -1.2], A('leo', 3.7)), cam([X0 - 15.5, 18.0, -0.8], A('leo', 3.6)), fov=(40, 36))
fx(t, 'scratch')
td = W('He grinned', 'stick')
model(td, 'paper', 'paper_scribbles')
act(td, 'fx', kind='sparkle', at=add3(PAPER, [0, 0.2, 0]), d=0.6, n=8, radius=0.5)
shot('S16b a little stick guy with a huge smile (top)', td - 0.2, cam([X0 - 12.6, 19.4, -1.0], add3(PAPER, [-0.1, 0, 0])), cam([X0 - 13.0, 18.7, -1.0], add3(PAPER, [-0.2, 0, 0])), fov=(40, 36))
t = S(i['named'])
shot('S17 we named him Scribbles (drawing, close)', t, cam([X0 - 13.2, 18.0, -1.0], add3(PAPER, [-0.4, 0, 0])), cam([X0 - 13.4, 17.6, -1.0], add3(PAPER, [-0.4, 0, 0])), fov=(36, 32))
t = S(i['wiggle'])
Pp(t, 'hide', 'crayon')
anim(t, 'leo', 'sleepdesk', E(i['best']) - t)
face(t, 'leo', 'sleep')
limb(t - 0.02, 'clock', 'min', [0, 0, -6], d=0.01); limb(t - 0.02, 'clock', 'hour', [0, 0, -0.5], d=0.01)
limb(t + 0.15, 'clock', 'min', [0, 0, 0], d=0.12, ease='out'); limb(t + 0.15, 'clock', 'hour', [0, 0, 0], d=0.12)
fx(t + 0.15, 'chime')
clock_shot('S18 at midnight (clock)', t)
tw = W('At midnight, the paper', 'wiggled')
Pp(tw, 'wobble', 'paper', d=0.7, amp=9); fx(tw, 'rustle')
shot('S18b the paper wiggled', tw - 0.1, cam([X0 - 12.4, 18.6, -3.2], add3(PAPER, [0, 0, 0])), cam([X0 - 12.6, 18.3, -2.8], add3(PAPER, [0, 0, 0])), fov=(40, 36), shake=0.03)
# Scribbles peels off the page, stretches, waves (scale 0.1 = 0.7 studs)
t = S(i['peel'])
SP = add3(PAPER, [0.3, 0.06, 0.0])
model(t, 'paper', 'paper_outline')
Pp(t - 0.02, 'place', 'scrib', pos=SP, yaw=-90, scale=0.1); Pp(t, 'show', 'scrib')
Pp(t - 0.01, 'move', 'scrib', to=SP, pitch=90, d=0.01)
Pp(t + 0.05, 'move', 'scrib', to=add3(SP, [0.15, 0, 0]), pitch=0, d=0.7, ease='out')
alive(t - 0.05, add3(SP, [0, 0.05, 0]), radius=0.45, size=0.45)
fx(t + 0.05, 'rustle')
tst = W('Then Scribbles peeled', 'stretched')
limb(tst, 'scrib', 'armL', [0, 0, -50], d=0.3); limb(tst, 'scrib', 'armR', [0, 0, 50], d=0.3)
limb(tst + 0.5, 'scrib', 'armL', [0, 0, 0], d=0.25); limb(tst + 0.5, 'scrib', 'armR', [0, 0, 0], d=0.25)
twv = W('Then Scribbles peeled', 'waved')
model(twv, 'scrib', 'scribbles_happy')
for k in range(4):
    limb(twv + k * 0.22, 'scrib', 'armR', [0, 0, 95 if k % 2 == 0 else 60], d=0.2)
fx(twv, 'squeak')
shot('S19 Scribbles peels off the page (desk level)', t, cam([X0 - 12.6, 16.9, -2.4], add3(SP, [0, 0.25, 0])), cam([X0 - 12.9, 16.85, -2.0], add3(SP, [0.1, 0.35, 0])), fov=(40, 36))
shot('S19b ... and waved at me', twv - 0.15, cam([X0 - 12.4, 17.0, -1.3], add3(SP, [0.15, 0.4, 0])), cam([X0 - 12.6, 16.95, -1.2], add3(SP, [0.15, 0.4, 0])), fov=(36, 32))
t = S(i['best'])
place(t, 'ren', X0 - 9.8, -4.4, 110, H1)
face(t, 'ren', 'laugh'); anim(t, 'ren', 'laugh', E(i['best']) - t)
fx(t, 'laugh')
shot('S20 best night of my life', t, cam([X0 - 13.0, 18.8, -1.6], A('ren', 4.0)), cam([X0 - 12.8, 18.6, -2.0], A('ren', 4.1)), fov=(48, 44))

# ---------------------------------------------------------------- 7. Scribbles everywhere (day)
SHOULDER = dict(actor='ren', bone='torso', offset=[1.5, 1.0, 0.05], rot=[0, 90, 0])
t = S(i['every'])
Pp(t - 0.03, 'place', 'scrib', pos=[600, 0, 600], scale=0.13)
light(t, 'day')
place(t, 'leo', *OFF, 0); Pp(t, 'hide', 'paper')
model(t, 'scrib', 'scribbles_smile')
Pp(t, 'attach', 'scrib', **SHOULDER)
place(t, 'ren', -84, -10.5, 90)
walk(t + 0.05, 'ren', -100, -10.5, 5.5)
face(t, 'ren', 'happy')
shot('S21 Scribbles came everywhere with me (track)', t, cam([-87.5, 5.0, -5.2], A('ren', 4.4)), cam([-98.5, 5.0, -5.2], A('ren', 4.4)), fov=(46, 44), ease='linear')
t = S(i['school'])
place(t, 'ren', SCHOOL[0] + 3, SCHOOL[1] + 6, 160)
place(t, 'kid1', SCHOOL[0] - 6, SCHOOL[1] + 4, 200); place(t, 'kid2', SCHOOL[0] + 8.5, SCHOOL[1] + 2.5, 150)
shot('S22 School.', t, cam([SCHOOL[0] + 1.0, 5.2, SCHOOL[1] + 17.0], [SCHOOL[0] + 1.5, 6.0, SCHOOL[1]]), cam([SCHOOL[0] + 1.5, 4.8, SCHOOL[1] + 14.0], [SCHOOL[0] + 2.0, 5.4, SCHOOL[1]]), fov=(54, 50))
t = S(i['park'])
place(t, 'kid1', *OFF, 0); place(t, 'kid2', 226 - 2.5 + 0.0, -28 + 0.6, 180, 0.6)
anim(t, 'kid2', 'sit', 2.0)
place(t, 'ren', 216.5, -21.0, 200)
face(t, 'ren', 'laugh'); face(t, 'kid2', 'happy')
shot('S23 the park', t, cam([212.5, 4.6, -14.5], A('ren', 4.4)), cam([213.0, 4.4, -15.5], A('ren', 4.4)), fov=(48, 44))
t = S(i['dinner'])
place(t, 'kid2', *OFF, 0)
light(t, 'nightin')
place(t, 'ren', RS[0], RS[1], 180, 0.25)
anim(t, 'ren', 'sit', E(i['dinner']) - t + 0.2)
face(t, 'ren', 'happy')
model(t, 'scrib', 'scribbles_laugh')
shot('S24 he even sat on my shoulder at dinner', t, cam([RS[0] - 4.4, 6.0, DINE[1] + 2.4], [RS[0] - 0.8, 4.4, RS[1]]), cam([RS[0] - 3.8, 5.8, DINE[1] + 1.8], [RS[0] - 0.8, 4.5, RS[1]]), fov=(48, 44))

# ---------------------------------------------------------------- 8. something's wrong with Leo (night)
t = S(i['weird'])
model(t, 'scrib', 'scribbles_smile')
place(t, 'ren', DOOR2[0] + 1.6, DOOR2[1], 90, H1)
face(t, 'ren', 'neutral')
place(t, 'leo', LEO_SEAT[0], LEO_SEAT[1], 90, SIT)
anim(t, 'leo', 'sit', S(i['nothing']) - t - 0.05)
face(t, 'leo', 'sad')
model(t, 'paper', 'paper_blank'); Pp(t, 'show', 'paper')
fx(t, 'womp')
shot('S25 but then I noticed something weird (Ren at the door)', t, cam(front_cam(DOOR2[0] + 1.6, DOOR2[1], 90, 6.4, 18.2), A('ren', 4.2)), cam(front_cam(DOOR2[0] + 1.6, DOOR2[1], 90, 5.4, 18.2), A('ren', 4.2)), fov=(46, 42))
t = S(i['stopped'])
shot('S26 Leo had stopped drawing (wide)', t, cam([X0 - 14.2, 19.6, 5.0], A('leo', 3.0)), cam([X0 - 14.4, 19.2, 4.0], A('leo', 3.0)), fov=(50, 46))
t = S(i['sat'])
shot('S27 staring at a blank page', t, cam([X0 - 15.6, 18.1, -2.0], A('leo', 3.6)), cam([X0 - 15.5, 18.0, -1.2], A('leo', 3.6)), fov=(42, 36))
t = S(i['wrong'])
place(t, 'ren', X0 - 6.0, -3.4, 115, H1)
face(t, 'ren', 'sad')
shot('S28 "Leo, what\'s wrong?"', t, cam(front_cam(X0 - 6.0, -3.4, 115, 5.0, 18.6, -1.4), A('ren', 4.4)), cam(front_cam(X0 - 6.0, -3.4, 115, 4.4, 18.6, -1.2), A('ren', 4.4)), fov=(44, 40))
t = S(i['nothing'])
LST = (X0 - 8.6, 0.6)
place(t, 'leo', LST[0], LST[1], -33, H1)
face(t, 'leo', 'neutral')
Pp(t, 'attach', 'paper', actor='leo', bone='rhand', offset=[0, -0.3, -0.5], rot=[0, 0, 90])
anim(t, 'leo', 'hold', W('"Nothing,"', 'hid') - t)
Pp(W('"Nothing,"', 'hid'), 'attach', 'paper', actor='leo', bone='back', offset=[0, -0.4, 0.2], rot=[90, 0, 0])
f29, r29 = basis(-33)
shot('S29 "Nothing," ... hid the page behind his back', t, cam([LST[0] - f29[0] * 5.0 + r29[0] * 4.2, 18.2, LST[1] - f29[1] * 5.0 + r29[1] * 4.2], A('leo', 2.6)), cam([LST[0] - f29[0] * 4.4 + r29[0] * 3.7, 18.0, LST[1] - f29[1] * 4.4 + r29[1] * 3.7], A('leo', 2.5)), fov=(50, 46))
fx(W('"Nothing,"', 'hid'), 'rustle')

# ---------------------------------------------------------------- 9. 11:58: the giant drawing
t = S(i['1158'])
place(t, 'leo', *OFF, 0); Pp(t, 'hide', 'paper'); Pp(t, 'place', 'paper', pos=PAPER, yaw=PAPER_YAW)
limb(t - 0.02, 'clock', 'min', [0, 0, -12], d=0.01); limb(t - 0.02, 'clock', 'hour', [0, 0, -1], d=0.01)
clock_shot('S30 11:58 (clock)', t, 8.0, 6.5)
fx(t, 'tick')
th = W('That night, at 11:58', 'heard')
place(th, 'ren', X0 + 12.8, 7.0, 180, H1)
face(th, 'ren', 'scared')
shot('S30b I heard a pencil scratching (Ren on the landing)', th, cam([X0 + 12.8, 18.6, 12.6], A('ren', 4.2)), cam([X0 + 12.6, 18.5, 11.8], A('ren', 4.3)), fov=(48, 42))
fx(th + 0.3, 'scratch')
t = S(i['open'])
limb(t - 0.02, 'box', 'lid', [105, 0, 0], d=0.01)
place(t, 'leo_pj', LEO_SEAT[0], LEO_SEAT[1], 90, SIT)
anim(t, 'leo_pj', 'sleepdesk', E(i['twelve']) + 1.0 - t)
face(t, 'leo_pj', 'sleep')
model(t, 'paper', 'paper_giant'); Pp(t, 'show', 'paper')
shot('S31 the Paper Box was still open', t, cam([BOX[0] + 1.4, BOX[1] + 5.4, BOX[2] + 5.6], add3(BOX, [0, 1.2, -0.2])), cam([BOX[0] + 1.0, BOX[1] + 5.0, BOX[2] + 4.8], add3(BOX, [0, 1.0, -0.2])), fov=(46, 42))
fx(t, 'heartbeat')
t = S(i['ranin'])
place(t, 'ren', DOOR2[0] + 1.2, DOOR2[1], 90, H1)
walk(t + 0.05, 'ren', X0 - 6.5, -4.2, 13)
face(t, 'ren', 'shock')
shot('S32 I ran in', t, cam([X0 - 8.0, 19.0, 6.0], A('ren', 4.2)), cam([X0 - 9.0, 18.8, 4.0], A('ren', 4.2)), fov=(54, 50), shake=0.03)
t = S(i['asleep'])
place(t, 'ren', X0 - 6.5, -4.2, 120, H1)
fx(t, 'snore')
shot('S33 Leo asleep on his desk, a drawing under his arm', t, cam([X0 - 15.6, 18.6, 0.6], A('leo_pj', 2.6)), cam([X0 - 15.5, 18.2, 0.0], A('leo_pj', 2.4)), fov=(48, 44))
t = S(i['agiant'])
fx(t, 'heartbeat')
shot('S34 A giant. (the drawing, top)', t, cam([X0 - 12.4, 19.6, -1.0], add3(PAPER, [0, 0, 0])), cam([X0 - 12.9, 18.9, -1.0], add3(PAPER, [0, 0, 0])), fov=(42, 38), ease='out')
t = S(i['taller'])
shot('S35 taller than our house', t, cam([X0 - 13.2, 18.2, -0.1], add3(PAPER, [0.1, 0, 0.5])), cam([X0 - 13.3, 18.0, -0.2], add3(PAPER, [0.0, 0, 0.45])), fov=(36, 32))
t = S(i['teeth'])
shot('S36 too many teeth', t, cam([X0 - 13.7, 17.4, -1.0], add3(PAPER, [-0.55, 0, 0])), cam([X0 - 13.9, 17.2, -1.0], add3(PAPER, [-0.55, 0, 0])), fov=(32, 26), ease='out', shake=0.02)
t = S(i['arms'])
shot('S37 long, scratchy arms', t, cam([X0 - 13.4, 17.6, -1.6], add3(PAPER, [0.05, 0, -0.45])), cam([X0 - 13.4, 17.6, -0.4], add3(PAPER, [0.05, 0, 0.45])), fov=(34, 34), ease='linear')
t = S(i['bottom'])
tfr = W('And at the bottom', 'REN')
shot('S38 at the bottom, in crayon: FOR REN', t, cam([X0 - 12.2, 20.2, -1.0], add3(PAPER, [0.85, 0, 0])), cam([X0 - 12.4, 19.6, -1.0], add3(PAPER, [0.85, 0, 0])), fov=(40, 34), ease='out')
fx(tfr, 'sting')
face(tfr, 'ren', 'shock')

# ---------------------------------------------------------------- 10. twelve: it climbs out
t = S(i['twelve'])
limb(t - 0.02, 'clock', 'min', [0, 0, -6], d=0.01)
limb(t + 0.2, 'clock', 'min', [0, 0, 0], d=0.12, ease='out'); limb(t + 0.2, 'clock', 'hour', [0, 0, 0], d=0.12)
fx(t + 0.2, 'chime')
clock_shot('S39 the clock hit twelve', t, 9.0, 6.0, shake=0.03)
t = S(i['rip'])
model(t, 'paper', 'paper_ripped')
fx(t, 'rip')
alive(t, add3(PAPER, [0, 0.1, 0]), radius=1.0, size=1.0, n=60, d=1.8)
alive(t + 0.4, add3(PAPER, [0, 0.1, 0]), radius=1.4, size=1.3, n=40, d=1.6, color=[0.8, 0.6, 1.0])
act(t, 'fx', kind='smoke', at=add3(PAPER, [0, 0.8, 0]), d=0.9, n=20, color=[0.55, 0.4, 0.75])
GIN = [X0 - 7.4, H1 + 0.2, -2.6]         # where it stands in the room (scale 0.56, bowed under the ceiling)
tc = W('The paper ripped', 'climbed')
Pp(tc - 0.02, 'place', 'giant', pos=add3(PAPER, [0, 0.05, 0]), yaw=-90, scale=0.04); Pp(tc, 'show', 'giant'); model(tc, 'giant', 'giant_grin')
Pp(tc, 'move', 'giant', to=GIN, yaw=-70, scale=0.585, pitch=0, d=1.1, ease='out')
tb = tc + 1.1                              # head bumps the ceiling...
act(tb, 'fx', kind='smoke', at=[GIN[0] + 0.4, 26.0, GIN[2]], d=0.6, n=14, color=[0.85, 0.85, 0.8])
act(tb, 'fx', kind='shards', at=[GIN[0] + 0.4, 26.1, GIN[2]], d=0.6, n=14, color=[0.95, 0.95, 0.9])
fx(tb, 'stomp'); act(tb, 'camkick', amp=0.22, d=0.45)
Pp(tb + 0.02, 'move', 'giant', to=GIN, yaw=-70, scale=0.585, pitch=5, d=0.15)
Pp(tb + 0.2, 'move', 'giant', to=GIN, yaw=-70, scale=0.585, pitch=-20, d=0.5)   # ...and it ducks under it
fx(tc + 0.4, 'stomp')
shot('S40 the paper ripped open', t, cam([X0 - 12.2, 18.8, -2.6], add3(PAPER, [0, 0.4, 0])), cam([X0 - 11.8, 19.0, -2.9], add3(PAPER, [0, 0.8, 0])), fov=(42, 46), shake=0.05)
shot('S40b ... climbed out, ducking under our ceiling (low)', tc + 0.35, cam([X0 + 1.5, 14.6, 4.0], [X0 - 7.4, 22.0, -2.6]), cam([X0 + 2.2, 14.3, 5.0], [X0 - 4.2, 22.6, -3.8]), fov=(62, 70), shake=0.06)
face(tc, 'ren', 'scared'); anim(tc, 'ren', 'scared', E(i['looked']) - tc)
place(tc, 'ren', X0 + 3.0, 2.6, 110, H1)
t = S(i['looked'])
Pp(t, 'move', 'giant', to=GIN, yaw=-112, scale=0.585, pitch=-20, d=0.5)
shot('S41 it looked straight at me (from Ren)', t, cam([X0 + 2.6, 18.2, 2.4], [X0 - 4.2, 22.6, -1.3]), cam([X0 + 1.8, 18.4, 2.0], [X0 - 4.2, 22.8, -1.3]), fov=(56, 48), ease='out')
fx(t, 'heartbeat')

# ---------------------------------------------------------------- 11. run! stairs, door, street; the hedge
t = S(i['grab'])
place(t, 'ren', X0 + 3.0, 2.6, 110, H1)
Pp(t, 'attach', 'scrib', actor='ren', bone='rhand', offset=[0, -0.25, -0.2], rot=[0, 0, 0])
model(t, 'scrib', 'scribbles_scared')
walk(t + 0.35, 'ren', DOOR2[0] + 2.0, DOOR2[1], 15)
face(t, 'ren', 'scared')
shot('S42 I grabbed Scribbles and ran', t, cam([X0 - 2.0, 18.8, 5.6], A('ren', 4.0)), cam([X0 - 1.0, 18.6, 5.2], [DOOR2[0], 17.4, DOOR2[1]]), fov=(54, 50))
fx(t + 0.35, 'whoosh')
t = S(i['down'])
place(t, 'ren', X0 + 12.5, 9.5, 180, H1)
walk(t + 0.02, 'ren', X0 + 12.5, -8.6, 18, h=0.0)
shot('S43 down the stairs', t, cam([X0 + 6.0, 9.0, -10.5], A('ren', 4.0)), cam([X0 + 6.5, 4.5, -11.0], A('ren', 3.5)), fov=(56, 54))
tdoor = W('Down the stairs', 'door')
place(tdoor, 'ren', X0 - 4.0, -6.0, -130)
walk(tdoor + 0.02, 'ren', X0 - 8.0, -18.0, 16)
shot('S43b out the door', tdoor, cam([X0 - 8.0, 5.0, -23.0], [X0 - 8.0, 4.0, -12.0]), cam([X0 - 8.0, 4.6, -24.5], [X0 - 8.0, 3.8, -16.0]), fov=(54, 50))
fx(tdoor + 0.4, 'door')
tst = W('Down the stairs', 'street')
light(tst, 'moon')
place(tst, 'ren', REN_DOOR[0], -22.0, 0)
walk(tst + 0.02, 'ren', REN_DOOR[0], -12.0, 15)
walk(tst + 0.7, 'ren', 9.0, -10.5, 15)
shot('S43c into the street', tst, cam([-6.0, 5.0, 2.0], A('ren', 4.0)), cam([-2.0, 4.6, 0.0], A('ren', 4.0)), fov=(58, 52))
t = S(i['hedge'])
Pp(t - 0.02, 'place', 'giant', pos=[-2.5, 0.0, -25.0], yaw=180, scale=1.0, pitch=0, roll=0); model(t - 0.02, 'giant', 'giant_grin')
Pp(t, 'move', 'giant', to=[-2.5, 0.0, -12.5], yaw=180, d=1.6, ease='linear', stomp=22, freq=4.0)
thb = t + 0.55
model(thb, 'hedge', 'hedge_broken')
act(thb, 'fx', kind='shards', at=[-2.5, 2.0, -16.0], d=0.9, n=30, color=[0.25, 0.5, 0.2])
act(thb, 'fx', kind='smoke', at=[-2.5, 1.5, -16.0], d=0.8, n=18, color=[0.45, 0.5, 0.35])
LAMP = [-5.0, 0.0, -13.6]
tl = t + 1.05                              # its shoulder clips the lamp: sparks, it topples onto the lawn, the head smashes
act(tl, 'fx', kind='shards', at=[-5.0, 11.5, -11.6], d=0.8, n=30, color=[1.0, 0.85, 0.3])
act(tl, 'fx', kind='sparkle', at=[-5.0, 11.5, -11.6], d=0.6, n=16, radius=1.5, color=[1.0, 0.9, 0.5])
fx(tl, 'crack'); act(tl, 'camkick', amp=0.15, d=0.4)
Pp(tl, 'move', 'lamp', to=LAMP, yaw=0, roll=86, pitch=6, d=0.6, ease='in')
model(tl + 0.6, 'lamp', 'streetlight_broken')
act(tl + 0.6, 'fx', kind='shards', at=[-16.5, 0.8, -11.6], d=0.8, n=26, color=[0.85, 0.92, 1.0])
act(tl + 0.6, 'fx', kind='smoke', at=[-14.0, 0.8, -12.6], d=0.8, n=14, color=[0.6, 0.6, 0.6])
fx(tl + 0.6, 'crash'); act(tl + 0.6, 'camkick', amp=0.2, d=0.5)
fx(thb, 'crash'); fx(thb, 'rustle'); fx(t + 0.1, 'stomp'); fx(t + 0.6, 'stomp'); fx(t + 1.1, 'stomp')
fx(t + 0.2, 'roar')
place(t, 'ren', 3.0, -9.0, 160)
walk(t + 0.05, 'ren', 9.0, -4.0, 9)
face(t, 'ren', 'scared')
shot('S44 the giant crashed through the hedge (low, street)', t, cam([4.5, 2.2, 6.0], [-2.5, 11.0, -16.0]), cam([5.5, 2.0, 7.5], [-2.5, 12.5, -13.0]), fov=(66, 66), shake=0.09)

# ---------------------------------------------------------------- 12. the eraser
t = S(i['eraser1'])
place(t, 'ren', 9.0, -4.0, 150)
Pp(t, 'attach', 'scrib', **SHOULDER)
model(t, 'scrib', 'scribbles_shock')
face(t, 'ren', 'shock')
sp45 = shoulder_pt(9.0, -4.0, 150); f45, r45 = basis(150)
shot('S45 "Ren! An eraser!" (Scribbles on my shoulder)', t, cam([sp45[0] + f45[0] * 2.8 + r45[0] * 0.5, sp45[1] + 0.4, sp45[2] + f45[1] * 2.8 + r45[1] * 0.5], add3(sp45, [0, 0.3, 0])), cam([sp45[0] + f45[0] * 2.3 + r45[0] * 0.4, sp45[1] + 0.3, sp45[2] + f45[1] * 2.3 + r45[1] * 0.4], add3(sp45, [0, 0.3, 0])), fov=(44, 40))
fx(t, 'squeak')
t = S(i['eraser2'])
model(t, 'scrib', 'scribbles_scared')
shot('S46 "the only thing that can stop a drawing!"', t, cam(front_cam(9.0, -4.0, 150, 5.6, 5.0, 0.9), add3(sp45, [0.4, -0.3, 0])), cam(front_cam(9.0, -4.0, 150, 4.8, 5.0, 0.8), add3(sp45, [0.4, -0.3, 0])), fov=(46, 42))
t = S(i['back'])
light(t, 'nightin')
Pp(t, 'hide', 'giant')
place(t, 'ren', X0 - 8.0, -10.5, 0)
walk(t + 0.02, 'ren', MOMDESK[0] + 3.0, MOMDESK[2] - 1.0, 16)
tg = W('I ran back', 'grabbed')
Pp(tg + 0.1, 'attach', 'eraser', actor='ren', bone='rhand', offset=[0, -0.3, -0.3], rot=[0, 90, 0])
anim(tg + 0.1, 'ren', 'hold', 0.8)
face(t, 'ren', 'angry')
shot("S47 ran back inside, grabbed the eraser from Mom's desk", t, cam([X0 - 6.5, 6.0, 9.0], [X0 - 11.0, 3.8, 1.0]), cam([X0 - 7.6, 5.6, 7.0], [X0 - 12.0, 4.2, 2.0]), fov=(52, 48))
fx(tg + 0.1, 'pop')
# the fight: giant at (0, -12.5) facing the street (yaw 180); Ren in the road below its right hand
GP = [-2.5, 0.0, -12.5]
RF = (-8.0, -1.4)
t = S(i['reach'])
light(t, 'moon')
Pp(t - 0.02, 'place', 'giant', pos=GP, yaw=180, scale=1.0, pitch=0); Pp(t, 'show', 'giant'); model(t, 'giant', 'giant_grin')
model(t, 'hedge', 'hedge_broken')
Pp(t, 'move', 'giant', to=GP, yaw=180, pitch=-14, d=0.8)
limb(t, 'giant', 'armR', [62, 0, 8], d=0.8)
place(t, 'ren', RF[0], RF[1], 10)
anim(t, 'ren', 'hold', E(i['reach']) - t)
face(t, 'ren', 'angry')
shot('S48 the giant reached for me (low, behind Ren)', t, cam([RF[0] + 3.0, 2.0, RF[1] + 6.0], [RF[0] - 0.4, 7.0, RF[1] - 4.0]), cam([RF[0] + 2.6, 1.9, RF[1] + 5.2], [RF[0] - 0.4, 7.4, RF[1] - 3.0]), fov=(64, 62), shake=0.03)
fx(t + 0.2, 'stomp')
t = S(i['swing1'])
anim(t, 'ren', 'swing', 0.6)
fx(t + 0.2, 'erase')
tf = t + 0.3
HAND_W = [-8.4, 10.4, 0.4]                 # the reaching hand (world), forearm and upper arm above it
Pp(tf, 'partfade', 'giant', part='armR_hand', d=1.0)
act(tf + 0.35, 'fx', kind='smoke', at=HAND_W, d=1.3, n=30, color=[0.62, 0.62, 0.62])
act(tf + 0.35, 'fx', kind='shards', at=HAND_W, d=0.9, n=22, color=[0.7, 0.7, 0.72])
act(tf + 0.1, 'fx', kind='sparkle', at=HAND_W, d=0.9, n=10, radius=1.2, color=[0.85, 0.85, 0.85])
fx(tf, 'dust')
shot('S49 I swung: its fingers faded into grey dust (side)', t, cam([RF[0] - 9.0, 5.6, RF[1] + 1.5], [RF[0] - 0.2, 6.2, RF[1] - 1.6]), cam([RF[0] - 8.2, 5.8, RF[1] + 1.2], [RF[0] - 0.2, 6.6, RF[1] - 1.6]), fov=(56, 52), shake=0.04)
t = S(i['roar'])
fx(t, 'roar')
limb(t, 'giant', 'armR', [30, 0, 30], d=0.3)
Pp(t, 'move', 'giant', to=GP, yaw=180, pitch=6, d=0.3)
shot('S50 it roared (low on the face)', t, cam([-2.5, 6.0, 3.0], [-2.5, 16.0, -12.0]), cam([-2.5, 5.0, 1.5], [-2.5, 16.4, -12.0]), fov=(54, 48), ease='out', shake=0.12)
t = S(i['swing2'])
limb(t, 'giant', 'armR', [62, 0, 8], d=0.3)
Pp(t, 'move', 'giant', to=GP, yaw=180, pitch=-14, d=0.3)
anim(t + 0.1, 'ren', 'swing', 0.6); fx(t + 0.3, 'erase')
shot('S51 I swung again (side)', t, cam([RF[0] - 8.6, 4.8, RF[1] + 3.0], [RF[0] - 0.2, 6.0, RF[1] - 1.6]), cam([RF[0] - 8.0, 5.0, RF[1] + 2.6], [RF[0] - 0.2, 6.4, RF[1] - 1.6]), fov=(56, 52), shake=0.04)
t = S(i['armgone'])
Pp(t - 0.15, 'partfade', 'giant', part='armR_fore', d=0.75)
Pp(t + 0.25, 'partfade', 'giant', part='armR_up', d=0.75)
for k, (pt, dt) in enumerate((([-8.4, 11.4, -2.6], 0.15), ([-8.4, 12.2, -5.0], 0.45), ([-8.4, 12.8, -7.6], 0.65), ([-8.4, 13.0, -9.0], 0.8))):
    act(t + dt, 'fx', kind='smoke', at=pt, d=1.2, n=22, color=[0.62, 0.62, 0.62])
    act(t + dt, 'fx', kind='shards', at=pt, d=0.8, n=12, color=[0.7, 0.7, 0.72])
model(t + 1.05, 'giant', 'giant_roar_gone')   # what's left: a crumbling grey stump
fx(t, 'dust'); fx(t + 0.05, 'roar')
Pp(t, 'move', 'giant', to=GP, yaw=180, pitch=0, d=0.5)
shot('S52 its whole arm disappeared (wide)', t, cam([12.0, 9.0, 18.0], [-3.0, 10.0, -12.0]), cam([10.0, 8.5, 15.0], [-3.0, 10.0, -12.0]), fov=(50, 50), shake=0.06)
t = S(i['brush'])
place(t, 'ren', RF[0], RF[1], 10)
anim(t, 'ren', 'hand_out', E(i['dust']) - t + 0.3)
face(t, 'ren', 'shock')
hp53 = handpt(RF[0], RF[1], 10)
Pp(t + 0.25, 'detach', 'eraser', pos=add3(hp53, [0, -0.2, 0]), yaw=30)
Pp(t + 0.27, 'move', 'eraser', to=[hp53[0] + 0.6, 0.45, hp53[2] - 1.6], yaw=60, roll=20, d=0.45, ease='in')
fx(t + 0.2, 'erase'); fx(t + 0.7, 'step')
side_hand('S53 then the eraser brushed my hand (side)', t, 10)
t = S(i['fade'])
Pp(t - 0.02, 'attach', 'hand', actor='ren', bone='rhand', offset=[0, 0, 0], rot=[0, 0, 0]); model(t - 0.02, 'hand', 'hand_grey')
Pp(t - 0.01, 'fade', 'hand', to=0.0, d=0.01); Pp(t, 'show', 'hand'); Pp(t + 0.02, 'fade', 'hand', to=1.0, d=0.6)
fx(t, 'dust')
side_hand('S54 and my fingers faded too', t, 10, 4.0, 3.4)
t = S(i['dust'])
for k in range(4):
    act(t + k * 0.3, 'fx', kind='smoke', at={'prop': 'hand', 'local': [0, 0, 0]}, d=1.0, n=8, color=[0.66, 0.66, 0.66])
side_hand('S55 grey dust floated off my yellow skin', t, 10, 4.8, 4.2)

# ---------------------------------------------------------------- 13. Leo: "he's not bad"
LP = (-12.5, 0.6)          # where Leo stops, facing Ren
t = S(i['leorun'])
place(t, 'leo_pj', REN_DOOR[0], -24.0, 0)
walk(t + 0.02, 'leo_pj', REN_DOOR[0], -12.0, 12)
walk(t + 1.05, 'leo_pj', LP[0], LP[1], 12)
face(t, 'leo_pj', 'sad')
anim(t, 'leo_pj', 'sobrun', E(i['leorun']) - t)
act(t, 'fx', kind='tears', at={'actor': 'leo_pj'}, d=E(i['no']) + 2.5 - t, n=int((E(i['no']) + 2.5 - t) * 9))
shot('S56 Leo came running out in his pajamas, crying', t, cam([-9.0, 4.8, -3.0], A('leo_pj', 3.4)), cam([-10.5, 4.4, 2.0], A('leo_pj', 3.4)), fov=(54, 50))
t = S(i['stop'])
place(t, 'leo_pj', LP[0], LP[1], -95)
place(t, 'ren', RF[0], RF[1], 80)
anim(t, 'leo_pj', 'yell', E(i['stop']) - t)
shot('S57 "Stop! Ren, stop! He\'s not bad!"', t, cam(front_cam(LP[0], LP[1], -95, 4.4, 4.0, -0.6), A('leo_pj', 3.7)), cam(front_cam(LP[0], LP[1], -95, 3.7, 4.0, -0.4), A('leo_pj', 3.7)), fov=(42, 38))
t = S(i['coming'])
anim(t, 'leo_pj', 'sob', S(i['no']) - t)
face(t, 'ren', 'angry'); anim(t, 'ren', 'point', 1.0)
shot('S58 "Leo, it was coming for me!"', t, cam(front_cam(RF[0], RF[1], 80, 4.4, 4.6, 0.8), A('ren', 4.4)), cam(front_cam(RF[0], RF[1], 80, 3.8, 4.6, 0.6), A('ren', 4.4)), fov=(42, 38))
t = S(i['no'])
anim(t, 'leo_pj', 'yell', 0.8)
shot('S59 "No! I drew him to protect you!"', t, cam(front_cam(LP[0], LP[1], -95, 3.9, 3.9, 0.5), A('leo_pj', 3.7)), cam(front_cam(LP[0], LP[1], -95, 3.4, 3.9, 0.3), A('leo_pj', 3.7)), fov=(40, 36))
t = S(i['bigkids'])
anim(t, 'leo_pj', 'sob', S(i['knelt']) - t)
face(t, 'ren', 'sad')
shot('S60 "The big kids at school keep pushing you." (on Ren)', t, cam(front_cam(RF[0], RF[1], 80, 3.6, 4.6, -0.8), A('ren', 4.5)), cam(front_cam(RF[0], RF[1], 80, 3.1, 4.6, -0.6), A('ren', 4.5)), fov=(40, 36))
t = S(i['guard'])
model(t, 'giant', 'giant_sad_gone')
shot('S61 "I wanted you to have a bodyguard." (the giant, sad)', t, cam([-2.5, 9.0, 4.0], [-2.5, 17.2, -12.5]), cam([-2.5, 9.6, 2.5], [-2.5, 17.2, -12.5]), fov=(46, 40))

# ---------------------------------------------------------------- 14. the bag; "I drew you too"
t = S(i['knelt'])
model(t, 'giant', 'giant_sad_kneel')
Pp(t, 'move', 'giant', to=GP, yaw=180, pitch=0, d=0.01)
limb(t + 0.2, 'giant', 'armL', [60, 0, 0], d=0.9)
BAGP = add3(GP, rot([-5.9, 7.7, -8.4], 180))
Pp(t - 0.02, 'place', 'bag', pos=add3(BAGP, [0, 0, 0]), yaw=0, scale=1.0)
Pp(t + 1.05, 'show', 'bag')
fx(t, 'stomp')
model(t + 1.0, 'giant', 'giant_soft_kneel')
shot('S62 the giant knelt down and held out its last hand', t, cam([10.0, 3.0, 8.0], [-1.0, 9.0, -9.0]), cam([9.0, 3.2, 6.5], [0.0, 8.5, -7.0]), fov=(56, 52), shake=0.04)
t = S(i['palm'])
shot('S63 in its palm was my backpack (creek mud)', t, cam(add3(BAGP, [-2.4, 1.2, 7.6]), add3(BAGP, [0, -0.3, 0])), cam(add3(BAGP, [-1.8, 0.9, 6.4]), add3(BAGP, [0, -0.3, 0])), fov=(44, 40))
fx(t, 'sparkle')
t = S(i['looked2'])
place(t, 'ren', RF[0], RF[1], 80)
anim(t, 'ren', 'hand_out', E(i['why2']) + 0.6 - t)
face(t, 'ren', 'sad')
side_hand('S64 I looked at my fading fingers again', t, 80, 4.4, 3.8)
t = S(i['why2'])
shot('S65 "Leo... why does the eraser work on me?"', t, cam(front_cam(RF[0], RF[1], 80, 4.0, 4.6, 0.7), A('ren', 4.5)), cam(front_cam(RF[0], RF[1], 80, 3.4, 4.6, 0.5), A('ren', 4.5)), fov=(40, 36))
t = S(i['wiped'])
anim(t, 'leo_pj', 'wipe', E(i['wiped']) - t + 0.2)
act(t - 0.6, 'fx', kind='tears', at={'actor': 'leo_pj'}, d=1.2, n=10)
shot('S66 he wiped his eyes', t, cam(front_cam(LP[0], LP[1], -95, 5.2, 3.8, 0.4), A('leo_pj', 3.2)), cam(front_cam(LP[0], LP[1], -95, 4.6, 3.8, 0.3), A('leo_pj', 3.2)), fov=(44, 40))
t = S(i['too'])
face(t, 'leo_pj', 'sad')
anim(t, 'leo_pj', 'sob', E(i['too']) + 0.3 - t)
act(t, 'fx', kind='tears', at={'actor': 'leo_pj'}, d=E(i['too']) + 0.3 - t, n=12)
shot('S67 "Because I drew you too." (Leo)', t, cam(front_cam(LP[0], LP[1], -95, 3.2, 3.9, 0.2), A('leo_pj', 3.7)), cam(front_cam(LP[0], LP[1], -95, 3.0, 3.9, 0.2), A('leo_pj', 3.7)), fov=(38, 34))
tt_ = W('"Because I drew', 'too')
face(tt_, 'ren', 'shock')
fx(tt_ + 0.2, 'sting')
shot('S67b (snap zoom on Ren)', tt_ + 0.15, cam(front_cam(RF[0], RF[1], 80, 6.5, 4.6), A('ren', 4.4)), cam(front_cam(RF[0], RF[1], 80, 3.8, 4.6), A('ren', 4.5)), fov=(42, 34), ease='out', shake=0.05)

# ---------------------------------------------------------------- 15. flashback: two years ago (memory look, Leo's room, day)
t = S(i['twoyears'])
light(t, 'memory', 0.3)
fx(t, 'riser')
Pp(t - 0.03, 'place', 'paper', pos=PAPER, yaw=PAPER_YAW)
Pp(t, 'hide', 'giant'); Pp(t, 'hide', 'bag'); Pp(t, 'hide', 'hand'); Pp(t, 'hide', 'scrib')
place(t, 'ren', *OFF, 0); place(t, 'leo_pj', *OFF, 0)
place(t, 'leo', LEO_SEAT[0], LEO_SEAT[1], 90, SIT)
anim(t, 'leo', 'draw', E(i['three']) - t)
face(t, 'leo', 'sad')
model(t, 'paper', 'paper_ren'); Pp(t, 'show', 'paper')
Pp(t - 0.02, 'attach', 'crayon', actor='leo', bone='rhand', offset=[0, -0.15, -0.1], rot=[90, 0, 0]); Pp(t, 'show', 'crayon')
Pp(t - 0.02, 'place', 'cbox', pos=add3(PAPER, [-0.3, 0, -2.2]), yaw=-90); Pp(t, 'show', 'cbox')
shot('S68 two years ago, Leo was lonely (alone at his desk)', t, cam([X0 - 15.6, 18.9, -2.0], A('leo', 3.2)), cam([X0 - 15.5, 18.3, -1.0], A('leo', 3.2)), fov=(54, 46))
tbb = W('Two years ago', 'brother')
face(tbb, 'leo', 'happy')
shot('S68b so he drew himself a big brother (the drawing)', tbb - 0.3, cam([X0 - 12.4, 19.6, -1.0], add3(PAPER, [0, 0, 0])), cam([X0 - 12.9, 18.9, -1.0], add3(PAPER, [0, 0, 0])), fov=(42, 38))
t = S(i['three'])
shot('S69 he only had three crayons left', t, cam(add3(PAPER, [2.2, 1.9, -2.0]), add3(PAPER, [-0.3, 0.6, -2.2])), cam(add3(PAPER, [1.9, 1.6, -2.1]), add3(PAPER, [-0.3, 0.6, -2.2])), fov=(46, 40))
fx(t, 'pop')
t = S(i['ybg'])
place(t, 'ren', X0 - 6.0, -6.0, 120, H1)
face(t, 'ren', 'smile'); place(t, 'leo', *OFF, 0); Pp(t, 'hide', 'crayon')
tb_ = W('Yellow, blue', 'blue'); tg_ = W('Yellow, blue', 'green')
shot("S70 Yellow, blue and green (tilt down Ren)", t, cam(front_cam(X0 - 6.0, -6.0, 120, 7.0, 18.8), A('ren', 4.6)), cam(front_cam(X0 - 6.0, -6.0, 120, 6.6, 15.8), A('ren', 1.4)), fov=(44, 44), ease='inout')


fx(t, 'pop'); fx(tb_, 'pop'); fx(tg_, 'pop')

# ---------------------------------------------------------------- 16. back to the street (night): good as new
t = S(i['cant'])
light(t, 'moon', 0.3)
Pp(t, 'hide', 'paper'); Pp(t, 'hide', 'cbox')
Pp(t, 'show', 'giant'); Pp(t, 'show', 'bag'); Pp(t, 'show', 'hand')
place(t, 'ren', RF[0], RF[1], 80)
place(t, 'leo_pj', LP[0], LP[1], -95)
anim(t, 'ren', 'hand_out', E(i['cantmake']) - t + 0.3)
face(t, 'ren', 'sad')
shot("S71 that's why I can't draw", t, cam(front_cam(RF[0], RF[1], 80, 3.6, 4.7, -0.5), A('ren', 4.4)), cam(front_cam(RF[0], RF[1], 80, 3.2, 4.7, -0.4), A('ren', 4.4)), fov=(42, 38))
t = S(i['cantmake'])
side_hand("S72 drawings can't make drawings (the grey hand)", t, 80)
t = S(i['scared'])
face(t, 'ren', 'neutral')
shot('S73 I should have been scared (Ren, the giant behind)', t, cam([RF[0] - 4.0, 3.2, RF[1] + 9.5], [RF[0] + 2.0, 6.6, RF[1] - 6.0]), cam([RF[0] - 3.4, 3.4, RF[1] + 8.0], [RF[0] + 2.0, 7.2, RF[1] - 6.0]), fov=(58, 54))
t = S(i['colour'])
LC = (RF[0] - 3.2, RF[1] + 0.6)      # Leo comes close to colour the hand in
place(t, 'leo_pj', LP[0], LP[1], -95)
walk(t + 0.02, 'leo_pj', LC[0], LC[1], 7)
Pp(t - 0.02, 'attach', 'crayon', actor='leo_pj', bone='rhand', offset=[0, -0.15, -0.1], rot=[90, 0, 0]); Pp(t, 'show', 'crayon')
tcol = W('But Leo just', 'coloured')
anim(tcol - 0.3, 'leo_pj', 'colour_in', E(i['colour']) - tcol + 0.5)
face(t, 'leo_pj', 'smile')
model(tcol + 0.4, 'hand', 'hand_crayon')
alive(tcol + 0.4, {'prop': 'hand', 'local': [0, 0, 0]}, radius=0.5, size=0.5, n=30)
fx(tcol + 0.4, 'sparkle')
shot('S74 Leo picked up his crayons (two-shot)', t, cam([RF[0] - 2.2, 4.6, RF[1] + 14.0], [RF[0] - 2.2, 3.2, RF[1]]), cam([RF[0] - 2.2, 4.4, RF[1] + 12.5], [RF[0] - 2.2, 3.2, RF[1]]), fov=(46, 42))
side_hand('S74b ... coloured my fingers back in (close)', tcol, 80, 5.2, 4.4)
t = S(i['there'])
face(t, 'leo_pj', 'happy'); place(t, 'leo_pj', LC[0], LC[1], -95)
shot('S75 "There," he said.', t, cam(front_cam(LC[0], LC[1], -95, 3.4, 3.9, -0.4), A('leo_pj', 3.7)), cam(front_cam(LC[0], LC[1], -95, 3.0, 3.9, -0.3), A('leo_pj', 3.7)), fov=(40, 36))
t = S(i['good'])
face(t, 'ren', 'happy'); anim(t, 'ren', 'cheer', 1.0)
model(t, 'giant', 'giant_happy_kneel')
shot('S76 "Good as new." (wide: Ren, Leo, the giant)', t, cam([RF[0] + 0.5, 5.0, RF[1] + 17.0], [RF[0] + 2.5, 7.4, RF[1] - 6.0]), cam([RF[0] + 0.5, 6.0, RF[1] + 20.0], [RF[0] + 2.5, 8.4, RF[1] - 6.0]), fov=(58, 58))
fx(t, 'sparkle')

# ---------------------------------------------------------------- 17. now (day): the box stays open, the giant walks us to school
t = S(i['nowbox'])
light(t, 'day')
for k in ('giant', 'bag', 'hand', 'crayon', 'eraser'):
    Pp(t, 'hide', k)
model(t, 'hedge', 'hedge')
place(t, 'ren', *OFF, 0); place(t, 'leo_pj', *OFF, 0)
limb(t - 0.02, 'box', 'lid', [105, 0, 0], d=0.01)
Pp(t - 0.02, 'place', 'scrib', pos=add3(BOX, [0.9, 2.36, 0.85]), yaw=180, scale=0.13); Pp(t, 'show', 'scrib'); model(t, 'scrib', 'scribbles_happy')
for k in range(4):
    limb(t + 0.2 + k * 0.22, 'scrib', 'armR', [0, 0, 95 if k % 2 == 0 else 60], d=0.2)
shot('S77 now our Paper Box stays open', t, cam([BOX[0] + 2.0, BOX[1] + 5.6, BOX[2] + 6.4], add3(BOX, [0, 1.6, 0])), cam([BOX[0] + 1.5, BOX[1] + 5.0, BOX[2] + 5.4], add3(BOX, [0, 1.6, 0])), fov=(46, 42))
t = S(i['walks'])
Pp(t, 'hide', 'scrib')
place(t, 'ren', -64, -10.8, 90); walk(t + 0.05, 'ren', -80, -10.8, 5.0)
place(t, 'leo', -60, -10.4, 90); walk(t + 0.05, 'leo', -76, -10.4, 5.0)
Pp(t - 0.02, 'attach', 'scrib', **SHOULDER); Pp(t, 'show', 'scrib'); model(t, 'scrib', 'scribbles_smile')
Pp(t - 0.02, 'attach', 'bag', actor='ren', bone='back', offset=[0, 0, 0.45], rot=[0, 180, 0]); Pp(t, 'show', 'bag')
model(t - 0.02, 'giant', 'giant_happy'); limb(t - 0.02, 'giant', 'armL', [0, 0, 0], d=0.01); limb(t - 0.02, 'giant', 'armR', [0, 0, 0], d=0.01)
Pp(t - 0.02, 'place', 'giant', pos=[-50, 0.0, 2.5], yaw=90, scale=1.0, pitch=0); Pp(t, 'show', 'giant')
Pp(t + 0.05, 'move', 'giant', to=[-66, 0.0, 2.5], yaw=90, d=E(i['walks']) - t, ease='linear', stomp=20, freq=3.2)
face(t, 'ren', 'happy'); face(t, 'leo', 'happy')
for k in range(4):
    fx(t + 0.3 + k * 0.62, 'stomp')
shot('S78 the giant walks us to school every morning (low, ahead of us)', t, cam([-110, 4.0, -4.5], [-70, 8.0, -4.5]), cam([-106, 4.4, -4.5], [-74, 8.4, -4.5]), fov=(46, 44), ease='linear')
t = S(i['nobody'])
place(t, 'ren', SCHOOL[0] + 2.0, SCHOOL[1] + 8.0, 150)
place(t, 'leo', SCHOOL[0] - 3.0, SCHOOL[1] + 9.0, 200)
place(t, 'kid1', SCHOOL[0] - 9.0, SCHOOL[1] + 4.0, 160); place(t, 'kid2', SCHOOL[0] + 9.5, SCHOOL[1] + 3.0, 200)
place(t, 'kid3', SCHOOL[0] + 7.5, SCHOOL[1] + 7.5, 240)
walk(t + 0.3, 'kid3', SCHOOL[0] + 11.5, SCHOOL[1] + 6.5, 6, yaw=240)
face(t, 'kid3', 'scared'); face(t, 'kid1', 'shock'); face(t, 'kid2', 'happy')
face(t, 'ren', 'smug')
Pp(t - 0.02, 'place', 'giant', pos=[SCHOOL[0] - 13.0, 0.0, SCHOOL[1] + 18.0], yaw=165, scale=1.0, pitch=0)
for k in range(5):
    limb(t + 0.3 + k * 0.3, 'giant', 'armL', [0, 0, -150 if k % 2 == 0 else -120], d=0.28)
fx(t, 'cheer')
shot('S79 and nobody pushes me anymore (pull back: the giant waves)', t, cam([SCHOOL[0] + 2.4, 5.0, SCHOOL[1] + 14.0], A('ren', 4.4)), cam([SCHOOL[0] + 6.0, 10.0, SCHOOL[1] + 52.0], [SCHOOL[0] - 6.0, 9.0, SCHOOL[1] + 6.0]), fov=(44, 64), ease='inout')

# ---------------------------------------------------------------- lip sync spans
for who, (a, b) in zip(SPEAKERS, talk_spans):
    if who is None:
        continue
    if who == 'scrib':
        Pp(a - 0.1, 'talk', 'scrib', d=round(b - a + 0.1, 3), open='scribbles_laugh')
    else:
        act(a - 0.25, 'talk', actor=who, d=round(b - a + 0.25, 3))

# ---------------------------------------------------------------- camera polish: orbits, dutch angles, handheld, snap zooms, impact kicks
# per shot (matched by id prefix): orbit = degrees arced around the subject, roll = dutch [from, to], hand = handheld sway,
# ease = override ('snap' snap zoom, 'whip' fast middle, 'drift' gentle)
CAMFX = {
    'S1 hook': dict(orbit=28, ease='out'), 'S1b': dict(ease='snap', roll=[-5, 0]), 'S1c': dict(hand=0.04),
    'S2 ': dict(hand=0.04), 'S3 ': dict(orbit=18), 'S4 ': dict(ease='snap'), 'S5 ': dict(orbit=10, ease='drift'),
    'S6 ': dict(orbit=14, ease='whip'), 'S7 ': dict(ease='whip'), 'S8 ': dict(orbit=-14),
    'S9 ': dict(hand=0.04), 'S10 ': dict(orbit=18), 'S11 ': dict(hand=0.04), 'S12 ': dict(orbit=-18),
    'S14 ': dict(hand=0.05), 'S15 ': dict(orbit=10, hand=0.03), 'S15b': dict(orbit=-8), 'S16 ': dict(ease='snap'),
    'S16b': dict(orbit=22), 'S17 ': dict(orbit=-14), 'S18 ': dict(ease='snap', roll=[6, 0]), 'S18b': dict(roll=[-6, 6]),
    'S19 ': dict(orbit=10, ease='drift'), 'S19b': dict(ease='snap'), 'S20 ': dict(orbit=24, hand=0.04),
    'S22 ': dict(orbit=10, ease='whip'), 'S23 ': dict(orbit=-14), 'S24 ': dict(orbit=14),
    'S25 ': dict(roll=[0, -5], hand=0.04), 'S26 ': dict(hand=0.04), 'S27 ': dict(hand=0.03, roll=[-2, -4]), 'S28 ': dict(hand=0.04),
    'S29 ': dict(orbit=18), 'S30 ': dict(roll=[-8, -8], hand=0.03), 'S30b': dict(roll=[-6, -6], hand=0.06),
    'S31 ': dict(orbit=14, roll=[-5, -5]), 'S32 ': dict(ease='whip', hand=0.06), 'S33 ': dict(orbit=18, hand=0.03),
    'S34 ': dict(ease='snap'), 'S36 ': dict(ease='snap', roll=[-5, 5]), 'S38 ': dict(hand=0.03),
    'S39 ': dict(ease='snap', roll=[8, 0]), 'S40 ': dict(orbit=14), 'S40b': dict(orbit=-18, roll=[-8, -3]),
    'S41 ': dict(ease='snap', roll=[-6, -6]), 'S42 ': dict(hand=0.08), 'S43 ': dict(hand=0.08), 'S43b': dict(hand=0.08, ease='whip'),
    'S43c': dict(hand=0.08, ease='whip'), 'S44 ': dict(roll=[-6, -3]), 'S45 ': dict(hand=0.05), 'S46 ': dict(hand=0.05),
    'S47 ': dict(hand=0.06), 'S48 ': dict(roll=[-8, -8]), 'S49 ': dict(orbit=10), 'S50 ': dict(ease='snap', roll=[0, 5]),
    'S52 ': dict(orbit=12), 'S53 ': dict(orbit=14, hand=0.03), 'S54 ': dict(orbit=-10, hand=0.03), 'S55 ': dict(orbit=14, hand=0.03),
    'S56 ': dict(hand=0.06), 'S57 ': dict(hand=0.04, orbit=8), 'S58 ': dict(hand=0.04, orbit=-8), 'S59 ': dict(hand=0.04, orbit=8),
    'S60 ': dict(hand=0.04, orbit=-8), 'S61 ': dict(hand=0.03), 'S62 ': dict(orbit=-14), 'S63 ': dict(orbit=20, ease='drift'),
    'S64 ': dict(orbit=12, hand=0.03), 'S65 ': dict(hand=0.04), 'S66 ': dict(hand=0.04), 'S67 ': dict(hand=0.03), 'S67b': dict(ease='snap'),
    'S68 ': dict(orbit=14, ease='drift'), 'S68b': dict(orbit=18), 'S69 ': dict(orbit=-18), 'S71 ': dict(hand=0.04),
    'S72 ': dict(orbit=14), 'S73 ': dict(hand=0.03), 'S74 ': dict(orbit=14), 'S74b': dict(orbit=-10), 'S75 ': dict(hand=0.04),
    'S76 ': dict(orbit=6, ease='drift'), 'S77 ': dict(orbit=22, ease='drift'),
}
for sh in shots:
    for k, v in CAMFX.items():
        if sh['id'].startswith(k):
            sh.update(v)
            break
# Scribbles came everywhere with me: the camera rides along with Ren
for sh in shots:
    if sh['id'].startswith('S21 '):
        sh['from']['pos'] = {'actor': 'ren', 'off': [-3.6, 4.9, 5.4]}
        sh['to']['pos'] = {'actor': 'ren', 'off': [-2.2, 4.7, 4.4]}
        sh['ease'] = 'linear'
        sh['hand'] = 0.04
# impact kicks on every hit the sound makes
KICK = {'stomp': (0.16, 0.45), 'crash': (0.5, 0.8), 'roar': (0.32, 0.9), 'rip': (0.22, 0.5), 'erase': (0.14, 0.35),
        'sting': (0.12, 0.4), 'lock': (0.07, 0.25), 'door': (0.05, 0.25), 'dust': (0.06, 0.4)}
for e in sfx:
    if e['name'] in KICK:
        amp, d = KICK[e['name']]
        actions.append({'t': e['t'], 'a': 'camkick', 'amp': amp, 'd': d})

# ---------------------------------------------------------------- assemble
actions = [a for a in actions if a]
shots.sort(key=lambda s: s['t'])
for k, s in enumerate(shots):
    nxt = shots[k + 1]['t'] if k + 1 < len(shots) else END
    s['d'] = round(max(0.3, nxt - s['t']), 3)

base = json.load(open(os.path.join(ROOT, 'stories', '03_last_words', 'story.json')))
look = dict(base['look'])
look.update(sunDir=[-0.35, 0.85, 0.3], grade='saturate(1.15) contrast(1.08) sepia(0.08)')
story = {
    'id': '05_midnight_drawings',
    'title': 'In This World, Drawings Come to Life at Midnight ✏️',
    'duration': round(END, 2),
    'fps': 30,
    'map': 'midnight_town',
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
