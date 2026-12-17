"""Build stories/08_series117_part1/story.json (Series 117, Part 1) from the approved narration + a shot/action plan.

Timing is estimated (Adam sped up ~1.35x is about 3.9 words/s) until the real voiceover arrives; then tools/retime_to_vo.py
warps every shot/action/sfx to the voice and sets exact word captions (make.sh).
Map: shared/maps/academy.json (tools/gen_map_academy.py; its docstring lists the key spots). Cast: stories/series117/cast_actors.json.
Rules (user): realistic physics, strong camera shake on every impact, the camera always moves, nothing floats except the
Erudition book of light, no z-fighting / overlapping, the face moves with the words whenever someone speaks, Part ends on a cliffhanger.
usage: python3 stories/08_series117_part1/build_story.py
"""
import copy
import json
import math
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from physics_fx import arrow_bounce, shatter_shards, tumble   # noqa: E402
from path_marks import COL as PATH_COL                          # noqa: E402

cast = json.load(open(os.path.join(ROOT, 'stories', 'series117', 'cast_actors.json')))
MODELS = json.load(open(os.path.join(ROOT, 'shared', 'models.json')))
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
        if re.search(r'[.?!]"?$', w):
            t += 0.28
        elif w.endswith(',') or w.endswith(':'):
            t += 0.12
    sent_t.append((st, t))
END = t + 1.6


def S(i, frac=0.0):
    a, b = sent_t[i]
    return round(a + (b - a) * frac, 3)


def E(i):
    return round(sent_t[i][1], 3)


def W(si, word, nth=0):
    """time of a word in sentence si"""
    k = 0
    for (wi_s, w, tt) in word_t:
        if wi_s == si and re.sub(r"[^\w']", '', w).lower() == word.lower():
            if k == nth:
                return tt
            k += 1
    raise KeyError((si, word))


# ---------------------------------------------------------------- captions (chunks <= 3 words; key words yellow, danger red)
KEY = {'world', 'mark', 'Path', 'Destruction', 'break', 'anything', 'Hunt', 'speed', 'aim', 'Erudition', 'knowledge', 'Preservation',
       'protect', 'Abundance', 'heal', 'Harmony', 'buff', 'Sovereign', 'god', 'stars', 'become', 'first', 'day', 'sorted', 'arena',
       'range', 'tower', 'Ren', 'nothing', 'glow', 'twice', 'Pathless', 'swept', 'watched', 'side', 'Trials', 'worthy', 'alone',
       'Draven', 'strongest', 'shield', 'arrows', 'Milo', 'tripped', 'think', 'broom', 'between', 'claw', 'eyes', 'hit', 'never',
       'gone', 'body', 'dust', 'hand', 'finally', 'books', 'Sable', 'headmaster', 'pale', 'okay', 'same', 'Nobody', 'except'}
RED = {'nothing', 'Pathless', 'exploded', 'monster', 'froze', 'cracked', 'bounced', 'ran', 'burning', 'pale', 'gone', 'Nobody',
       'supposed', 'know'}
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


def yaw_to(x0, z0, x1, z1):
    """yaw that faces from (x0, z0) toward (x1, z1)"""
    return round(math.degrees(math.atan2(-(x1 - x0), -(z1 - z0))), 1)


def add3(a, b):
    return [round(a[i] + b[i], 3) for i in range(3)]


def front_cam(x, z, yaw, dist, ch, side=0.0):
    f, r = fwd(yaw), rgt(yaw)
    return [round(x + f[0] * dist + r[0] * side, 3), ch, round(z + f[1] * dist + r[1] * side, 3)]


shots = []


def shot(name, t0, frm, to, fov=(50, 44), ease='inout', **kw):
    s = {'id': name, 't': round(t0, 3), 'ease': ease, 'fov': list(fov), 'from': frm, 'to': to}
    s.update({k: v for k, v in kw.items() if v is not None})
    shots.append(s)


def cam(pos, look):
    return {'pos': [round(v, 3) for v in pos], 'look': look if isinstance(look, dict) else [round(v, 3) for v in look]}


def A(actor, y=4.6):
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
    act(t - 0.02, 'place', actor=who, pos=[round(x, 3), round(z, 3)], yaw=yaw, h=round(h, 3))


def walk(t, who, x, z, speed, h=None, yaw=None, arc=None):
    kw = {'to': [round(x, 3), round(z, 3)], 'speed': speed}
    if h is not None:
        kw['h'] = round(h, 3)
    if yaw is not None:
        kw['yaw'] = yaw
    if arc:
        kw['arc'] = arc
    act(t, 'walk', actor=who, **kw)


def turn(t, who, yaw, d=0.35):
    act(t, 'turn', actor=who, yaw=yaw, d=d)


def Pp(t, a, prop, **kw):
    e = {'t': round(t, 3), 'a': a, 'prop': prop}
    e.update(kw)
    actions.append(e)


def pplace(t, prop, pos, yaw=0, scale=None, show=True, pitch=None, roll=None):
    kw = {'pos': [round(v, 3) for v in pos], 'yaw': yaw}
    if scale is not None:
        kw['scale'] = scale
    if pitch is not None:
        kw['pitch'] = pitch
    if roll is not None:
        kw['roll'] = roll
    Pp(t - 0.02, 'place', prop, **kw)
    if show:
        Pp(t, 'show', prop)


def pmove(t, prop, to, d, yaw=None, ease='linear', stomp=None, freq=None, sway=None, pitch=None):
    kw = {'to': [round(v, 3) for v in to], 'd': round(d, 3), 'ease': ease}
    if yaw is not None:
        kw['yaw'] = yaw
    if stomp:
        kw['stomp'] = stomp
        kw['freq'] = freq or 3.2
    if sway:
        kw['sway'] = sway
    if pitch is not None:
        kw['pitch'] = pitch
    Pp(t, 'move', prop, **kw)


def hide(t, prop):
    Pp(t, 'hide', prop)


def show(t, prop):
    Pp(t, 'show', prop)


def limb(t, prop, name, r, d=0.3, ease='inout'):
    Pp(t, 'limb', prop, limb=name, rot=list(r), d=round(d, 3), ease=ease)


def attach(t, prop, who, bone='rhand', offset=(0, 0, 0), rot=(0, 0, 0)):
    Pp(t, 'attach', prop, actor=who, bone=bone, offset=list(offset), rot=list(rot))


sfx = []


def fx(t, name):
    sfx.append({'t': round(t, 3), 'name': name})


def light(t, preset, d=0.01):
    act(t, 'light', preset=preset, d=d)


def kick(t, amp, d=0.4):
    act(t, 'camkick', amp=amp, d=d)


def flash(t, color, amp=0.9, d=0.7):
    act(t, 'flash', color=list(color), amp=amp, d=d)


def smoke(t, at, d=1.2, n=12, size=None, radius=None, color=None):
    kw = {}
    if size:
        kw['size'] = size
    if radius:
        kw['radius'] = radius
    if color:
        kw['color'] = color
    act(t, 'fx', kind='smoke', at=at, d=d, n=n, **kw)


def sparkle(t, at, n=16, radius=0.6, color=None, d=0.9):
    kw = {'color': color} if color else {}
    act(t, 'fx', kind='sparkle', at=at, d=d, n=n, radius=radius, **kw)


def motes(t, at, n=30, radius=1.4, color=None, d=1.6, size=None):
    kw = {'color': color} if color else {}
    if size:
        kw['size'] = size
    act(t, 'fx', kind='motes', at=at, d=d, n=n, radius=radius, **kw)


def shards(t, at, n=20, color=None, d=0.9):
    kw = {'color': color} if color else {}
    act(t, 'fx', kind='shards', at=at, d=d, n=n, **kw)


def c01(rgb):
    return [round(v / 255, 3) for v in rgb]


OFF = [2000, 2000]
PC = {k: list(v) for k, v in PATH_COL.items()}
DUST = [0.74, 0.67, 0.58]
VIO = c01(PC['enigmata'])

# ---------------------------------------------------------------- places (see tools/gen_map_academy.py)
AX, AZ = 0.0, -130.0               # arena centre
RX, RZ = -150.0, 30.0              # Hunt range firing line
X0, X1, X2, X3 = 420.0, 560.0, 700.0, -700.0   # great hall, training hall, study, the sky
PX, PZ = 170.0, 20.0               # Preservation bastion ward circle
GX, GZ = 170.0, -80.0              # Abundance greenhouse
HX, HZ = -150.0, -80.0             # Harmony pavilion
CRADLE = 7.8                       # the sorting crystal stands in its cradle at (X0, 7.8, 30)
DAIS_H = 3.92                      # standing on the dais' top tier (gold rim top 4.12)
STAGE_H = 2.4                      # standing on the stage (top 2.6)


def bench_top(tier, a):
    """top of the wooden bench on stand tier (0..4) at angle a (deg) - neighbouring benches differ by 0.025 (no shared planes)"""
    k = int(round((a - 4.5) / 9.0)) % 40
    return 7.4 + 1.6 * tier + 0.3 + (k % 2) * 0.025


def seat(tier, a, scale=1.0):
    """(x, z, yaw, h) of someone sitting on stand tier at angle a, facing the arena centre"""
    a_ = 4.5 + 9.0 * round((a - 4.5) / 9.0)
    r = 33.3 + 2.6 * tier - 0.5
    x, z = AX + math.sin(math.radians(a_)) * r, AZ + math.cos(math.radians(a_)) * r
    return x, z, yaw_to(x, z, AX, AZ), bench_top(tier, a_) - 0.2 - 1.5 * scale


def stand_on(tier, a):
    """(x, z, h) standing on stand tier at angle a (in front of the bench)"""
    r = 33.3 + 2.6 * tier + 0.55
    return AX + math.sin(math.radians(a)) * r, AZ + math.cos(math.radians(a)) * r, 7.4 + 1.6 * tier - 0.2


# ---------------------------------------------------------------- actors
actors = {k: copy.deepcopy(v) for k, v in cast.items()}
# a crowd for the Path Trials: the students' outfits on other faces and hair
STU = ['archer', 'reader', 'healer', 'smash1', 'smash2', 's_hunt2', 's_ero2', 's_pres2', 's_abun2', 's_harm2', 's_dest3', 's_hunt3']
HAIRS = [('r_short', [40, 30, 24]), ('r_long', [120, 70, 36]), ('r_messy', [30, 26, 24]), ('r_ponytail', [230, 190, 110]), ('r_curly', [24, 20, 18]),
         ('r_buns', [70, 40, 26]), ('r_spiky', [200, 90, 40]), ('r_bob', [36, 30, 30]), ('r_pigtails', [150, 90, 50]), ('r_swept', [90, 60, 40])]
SKINS = [[236, 204, 170], [176, 120, 84], [214, 168, 128], [120, 82, 60], [240, 210, 186], [160, 110, 80]]
FACES = ['sparkle', 'anime', 'confident', 'lashes', 'smug', 'mia']
NCROWD = 22
for k in range(NCROWD):
    sp = copy.deepcopy(cast[STU[k % len(STU)]])
    hs, hc = HAIRS[(k * 3 + 1) % len(HAIRS)]
    sp.update(name=f'Student {k + 1}', hair=hs, hairColor=hc, skin=SKINS[(k * 5 + 2) % len(SKINS)], faceStyle=FACES[(k * 7 + 3) % len(FACES)])
    sp.pop('hatColor', None)
    actors[f'c{k}'] = sp
for k in actors:
    actors[k]['start'] = [OFF[0] + (hash(k) % 50) * 3, OFF[1], 0]
    actors[k]['face'] = actors[k].get('face', 'smile')
    actors[k]['num'] = None


def offstage(t, *who):
    for w in who:
        place(t, w, OFF[0], OFF[1], 0)


# ---------------------------------------------------------------- props
CRYSTAL_W = [236, 242, 255]
props = {
    'crys_w': {'model': 'sort_crystal', 'pos': [X0, CRADLE, 30], 'yaw': 0, 'colors': {'main': CRYSTAL_W},
               'glow': {'color': [220, 230, 255], 'i': 10, 'r': 16, 'y': 1.6, 'halo': 3.2, 'haloOpacity': 0.5}},
    'crys_d': {'model': 'sort_crystal', 'pos': [X0, CRADLE, 30], 'yaw': 0, 'colors': {'main': PC['destruction']}, 'visible': False,
               'glow': {'color': PC['destruction'], 'i': 22, 'r': 22, 'y': 1.6, 'halo': 5.0, 'haloOpacity': 0.8}},
    'crys_dim': {'model': 'sort_crystal', 'pos': [X0, CRADLE, 30], 'yaw': 0, 'colors': {'main': [120, 124, 136]}, 'visible': False},
    'boulder': {'model': 'boulder', 'pos': [OFF[0], 0, OFF[1]], 'yaw': 0, 'scale': 1.3},
    'bow': {'model': 'bow', 'pos': [OFF[0], 0, OFF[1]], 'scale': 1.0, 'visible': False},
    'bow2': {'model': 'bow', 'pos': [OFF[0], 0, OFF[1]], 'scale': 1.0, 'visible': False},
    'arrowA': {'model': 'arrow', 'pos': [OFF[0], 0, OFF[1]], 'scale': 1.3, 'visible': False},
    'gbook': {'model': 'glow_book', 'pos': [OFF[0], 0, OFF[1]], 'scale': 1.0, 'visible': False,
              'glow': {'color': [150, 200, 255], 'i': 8, 'r': 10, 'y': 0.5, 'halo': 2.4, 'haloOpacity': 0.6}},
    'flower': {'model': 'flower_wilt', 'pos': [OFF[0], 0, OFF[1]], 'scale': 1.4},
    'hshield': {'model': 'barrier', 'pos': [OFF[0], 0, OFF[1]], 'scale': 0.8, 'visible': False},
    'lens': {'model': 'lens', 'pos': [OFF[0], 0, OFF[1]], 'scale': 1.0, 'visible': False},
    'bookp': {'model': 'book_paths', 'pos': [X0 + 6.0, 5.45, 35.4], 'yaw': 0, 'scale': 1.0},
    'broom': {'model': 'broom', 'pos': [OFF[0], 0, OFF[1]], 'scale': 1.0, 'visible': False},
    # the arena fight (same staging as the approved preview: stories/series117/sheets/entrance_preview.py)
    'mon': {'model': 'crawler', 'pos': [0, 0.2, -181], 'yaw': 180, 'scale': 1, 'visible': False},
    'wall': {'model': 'arena_wall', 'pos': [0, 0.2, -130.0], 'yaw': 0, 'scale': 1},
    'wallc': {'model': 'arena_wall_c1', 'pos': [0, 0.2, -130.0], 'yaw': 0, 'scale': 1, 'visible': False},
    'rubble': {'model': 'rubble', 'pos': [0, 0.2, -158.5], 'yaw': 0, 'scale': 1.3, 'visible': False},
    'shield': {'model': 'barrier', 'pos': [-6.3, 0.2, -141.2], 'yaw': 0, 'scale': 1.2, 'visible': False},
    'shieldc': {'model': 'barrier_cracked', 'pos': [-6.3, 0.2, -141.2], 'yaw': 0, 'scale': 1.2, 'visible': False},
}
for k in range(3):
    props[f'arrow{k}'] = {'model': 'arrow', 'pos': [0, -80, 0], 'yaw': 0, 'scale': 1.3, 'visible': False}
SC, SX, SZ = 1.2, -6.3, -141.2
centres = [[SX + q['pos'][0] * SC, 0.2 + q['pos'][1] * SC, SZ] for q in MODELS['_barrier_cells']]
for k in range(len(centres)):
    props[f'hex{k}'] = {'model': 'barrier_shard', 'pos': [0, -80, 0], 'yaw': 0, 'scale': SC, 'visible': False}
RD = random.Random(5)
debris = []
SKIP_DEB = {0, 1, 17, 22}                 # these chunks would land where the fighters stand
for k in range(30):
    a = math.radians(RD.uniform(165, 195))
    p0 = [math.sin(a) * 30.6, RD.uniform(1.0, 17.0), -130 + math.cos(a) * 30.6]
    v = [-math.sin(a) * RD.uniform(4, 9) + RD.uniform(-5, 5), RD.uniform(4, 11), -math.cos(a) * RD.uniform(10, 22)]
    spin = (RD.uniform(-500, 500), RD.uniform(-300, 300), RD.uniform(-500, 500))   # drawn for every chunk: the others keep their throws
    if k in SKIP_DEB:
        continue
    props[f'deb{k}'] = {'model': ('debris_l', 'debris_m', 'debris_s')[k % 3], 'pos': [0, -80, 0], 'yaw': 0, 'scale': 1, 'visible': False}
    debris.append((f'deb{k}', p0, v, spin, (0.5, 0.35, 0.3)[k % 3]))
for k in range(3):   # chips of Draven's boulder
    props[f'chip{k}'] = {'model': 'debris_s', 'pos': [0, -80, 0], 'yaw': 0, 'scale': 0.8, 'visible': False}

# broom grips: sweeping (along the arm, bristles on the floor ahead) / held upright at the side / pointed like a spear
BROOM_SWEEP = dict(offset=(0, 0, 0), rot=(-12, 0, 0))
BROOM_UP = dict(offset=(0, 3.5, -0.25), rot=(0, 0, 0))
BROOM_SPEAR = dict(offset=(0, 1.2, 0), rot=(0, 0, 0))
BROOM_ARMOUT = dict(offset=(2.58, 0.35, 0), rot=(0, 0, -82))      # arm out to the side: the broom hangs straight down from the hand
BOW_GRIP = dict(bone='lhand', offset=(0, 0, 0), rot=(-90, 0, 0))
LENS_GRIP = dict(offset=(0, 0, 0), rot=(-90, 0, 0))

# ---------------------------------------------------------------- dialogue (lip sync): who says each quoted line, in order
SPEAKERS = ['draven', 'milo']
talk_spans, q_start = [], None
for k, (si, w, tt) in enumerate(word_t):
    if q_start is None and w.startswith('"'):
        q_start = tt
    if q_start is not None and (w.endswith('"') or w.endswith('",') or w.endswith('."') or w.endswith('?"')):
        nxt = word_t[k + 1][2] if k + 1 < len(word_t) else tt + 0.6
        talk_spans.append((q_start, min(nxt, tt + 0.9)))
        q_start = None
assert len(talk_spans) == len(SPEAKERS), (len(talk_spans), talk_spans)


def find(phrase):
    for i, s in enumerate(sentences):
        if s.startswith(phrase):
            return i
    raise KeyError(phrase)


i = {k: find(v) for k, v in {
    'hook': 'In this world', 'dest': 'Destruction gives', 'hunt': 'The Hunt gives', 'four': 'Erudition gives', 'sov': 'Every Path is watched',
    'first': 'On the first day', 'arena': 'The Destruction kids', 'range': 'The Hunt kids', 'tower': 'The Erudition kids',
    'ren': 'But Ren was born', 'nomark': 'No mark', 'checked': 'The teachers checked', 'laughed': 'The kids laughed',
    'swept': 'While everyone trained', 'watched': 'While they got', 'trials': 'Then came', 'stands': "Ren wasn't",
    'burst': 'But halfway', 'froze': 'Draven, the strongest', 'shield': "Preservation's shield", 'arrows': "The Hunt's arrows",
    'ran': 'Everyone ran', 'think': "Ren didn't think", 'jump': 'He jumped down', 'claw': 'The monster raised', 'never': 'But the hit',
    'opened': 'When he opened', 'nobody': 'No body', 'burning': 'And something was', 'finally': 'A mark, finally', 'books': "But it didn't look",
    'stared': 'The teachers stared', 'okay': 'Then Ren asked', 'same': 'Everyone in the arena', 'remember': 'Nobody remembered',
    'end': 'And the mark on his'}.items()}

light(0, 'day')

# ================================================================ 0. HOOK: everyone is born with a mark (the courtyard)
t = S(i['hook'])
ROW = [('smash1', 'destruction'), ('archer', 'hunt'), ('reader', 'erudition'), ('pres', 'preservation'), ('healer', 'abundance'), ('s_harm2', 'harmony')]
for k, (who, pth) in enumerate(ROW):
    x = -11.0 + k * 4.4
    place(t, who, x, 4.0, 0); face(t, who, 'happy')
    tm = W(i['hook'], 'mark') + 0.12 * k
    anim(tm, who, 'raise_mark', E(i['hook']) - tm + 0.3, arms=True)
    sparkle(tm + 0.25, [x + 1.5 + 0.72, 4.6, 3.4], n=18, radius=0.7, color=c01(PC[pth]), d=0.8)
    motes(tm + 0.25, [x + 1.5 + 0.72, 4.6, 3.4], n=14, radius=0.6, color=c01(PC[pth]), d=1.4, size=0.3)
    fx(tm + 0.25, 'sparkle')
shot('S01 in this world (low dolly along the row, the castle behind)', t, cam([-17.0, 2.8, -14.5], [-4.0, 6.0, 6.0]), cam([-7.0, 2.4, -15.0], [1.0, 6.6, 6.0]),
     fov=(56, 50), ease='out', roll=[-3, 0])
tm = W(i['hook'], 'mark')
shot('S01b ...everyone is born with a mark (they raise their hands; the marks light up)', tm - 0.1, cam([0.0, 5.0, -15.0], [0.0, 5.6, 4.0]), cam([0.0, 5.2, -13.0], [0.0, 6.0, 4.0]),
     fov=(66, 60), ease='out')
tp = W(i['hook'], 'shows')
shot('S01c ...and that mark shows your Path (insert: the Destruction mark burning on a forearm)', tp - 0.05,
     cam([-8.6, 4.8, 0.2], [-8.8, 4.6, 3.6]), cam([-8.7, 4.7, 1.2], [-8.8, 4.6, 3.6]), fov=(40, 30), ease='drift')

# ================================================================ 1. Destruction: the power to break anything (Draven, the boulder, the arena)
t = S(i['dest'])
offstage(t, *[w for w, _ in ROW])
DR = (4.0, -112.0)
place(t, 'draven', *DR, 0); face(t, 'draven', 'smug')
BOULDER = [DR[0] + 1.5, 0.2, DR[1] - 3.8]                                    # its face is where his fist lands
pplace(t, 'boulder', BOULDER, yaw=20, scale=1.25)
tb = W(i['dest'], 'break')
anim(tb - 0.32, 'draven', 'punch', 0.95); face(tb - 0.32, 'draven', 'angry')
fx(tb - 0.18, 'whoosh')
tH = tb - 0.18
fx(tH, 'punch'); fx(tH + 0.02, 'crack'); fx(tH + 0.1, 'debris'); kick(tH, 1.1, 0.55)
Pp(tH, 'model', 'boulder', model='boulder_split')
shards(tH, [BOULDER[0], 3.2, BOULDER[2] + 1.6], n=40, color=[0.55, 0.52, 0.48])
smoke(tH, [BOULDER[0], 1.4, BOULDER[2]], d=1.6, n=40, size=3.0, radius=2.6, color=DUST)
sparkle(tH, [BOULDER[0], 3.6, BOULDER[2] + 1.8], n=22, radius=1.2, color=c01(PC['destruction']), d=0.5)
for k, (vx, vy, vz) in enumerate(((-5, 7, 6), (6, 9, 3), (1, 11, 8))):
    actions.extend(tumble(f'chip{k}', tH, [BOULDER[0] + vx * 0.1, 3.0, BOULDER[2] + 1.5], [vx, vy, vz], spin=(400, 200, -300), half=0.25,
                          rest=0.3, friction=0.6, life=3.0))
    hide(0, f'chip{k}')
shot('S02 Destruction gives you the power (Draven squares up to a boulder, low angle)', t,
     cam([DR[0] - 11.0, 2.8, DR[1] - 0.6], [DR[0] + 0.8, 3.8, DR[1] - 2.0]), cam([DR[0] - 9.4, 2.4, DR[1] - 1.2], [DR[0] + 0.8, 4.0, DR[1] - 2.0]),
     fov=(52, 46), ease='inout', roll=[4, 1])
shot('S02b ...to break anything (the punch splits the boulder, debris flies at the lens)', tb - 0.4,
     cam([DR[0] + 6.4, 5.0, DR[1] + 4.0], [DR[0] + 1.5, 3.4, DR[1] - 4.8]), cam([DR[0] + 5.6, 4.6, DR[1] + 3.0], [DR[0] + 1.5, 3.2, DR[1] - 4.8]),
     fov=(60, 66), ease='out')

# ================================================================ 2. The Hunt: speed and aim (the range)
t = S(i['hunt'])
offstage(t, 'draven'); hide(t, 'boulder')
AR = (RX + 0.0, RZ + 1.0)
place(t, 'archer', AR[0] - 10.0, AR[1], -90, 0.4); face(t, 'archer', 'angry')
walk(t + 0.02, 'archer', AR[0], AR[1], 30.0, h=0.4, yaw=-90)                       # SPEED: a blur of a dash to the line
smoke(t + 0.05, [AR[0] - 8.0, 0.8, AR[1]], d=0.6, n=14, size=1.4, color=DUST)
fx(t + 0.05, 'whoosh')
tsp = W(i['hunt'], 'speed')
turn(tsp - 0.25, 'archer', 180, d=0.15)
anim(tsp - 0.1, 'archer', 'bow_aim', E(i['hunt']) - tsp + 0.4)
attach(tsp - 0.12, 'bow', 'archer', **BOW_GRIP); show(tsp - 0.12, 'bow')
taim = W(i['hunt'], 'aim')
TARGET = [RX, 4.4, RZ + 44 - 0.45]
SHOOT = [AR[0] + 0.6, 5.1, AR[1] + 2.4]
pplace(taim - 0.05, 'arrowA', SHOOT, yaw=180)
pmove(taim, 'arrowA', TARGET, 0.42, yaw=180, ease='linear')
fx(taim, 'twang'); fx(taim + 0.42, 'thunk'); kick(taim + 0.42, 0.35, 0.3)
sparkle(taim + 0.42, TARGET, n=24, radius=0.8, color=c01(PC['hunt']), d=0.6)
shot('S03 the Hunt gives you speed (the archer dashes to the line, whip pan)', t, cam([AR[0] + 6.0, 3.6, AR[1] - 7.0], [AR[0] - 8.0, 4.4, AR[1]]),
     cam([AR[0] + 4.0, 3.8, AR[1] - 6.0], [AR[0], 4.6, AR[1]]), fov=(58, 50), ease='out')
shot('S03b ...and aim (behind the archer down the lane: the arrow streaks into the bullseye)', taim - 0.25,
     cam([AR[0] + 1.8, 5.8, AR[1] - 4.6], [RX, 4.6, RZ + 30]), cam([AR[0] + 1.2, 5.4, AR[1] + 6.0], TARGET), fov=(46, 30), ease='in')

# ================================================================ 3. Erudition / Preservation / Abundance / Harmony
t = S(i['four'])
offstage(t, 'archer'); hide(t, 'bow'); hide(t, 'arrowA')
# Erudition: the reader at the study table, a book of light opening over his palm
place(t, 'reader', X2, -4.6, 0, 0); face(t, 'reader', 'happy')
anim(t, 'reader', 'hand_out', W(i['four'], 'Preservation') - t + 0.2, arms=True)
pplace(t + 0.1, 'gbook', [X2 + 1.5, 4.9, -6.5], yaw=0, scale=1.0)
sparkle(t + 0.1, [X2 + 1.3, 6.4, -7.0], n=24, radius=1.0, color=[0.6, 0.8, 1.0]); fx(t + 0.1, 'magic')
motes(t + 0.2, [X2 + 1.3, 6.6, -7.0], n=40, radius=1.2, color=[0.6, 0.8, 1.0], d=2.0, size=0.3)
shot('S04 Erudition gives you knowledge (a book of light opens over his hand)', t, cam([X2 + 6.4, 7.0, -14.0], [X2 + 0.8, 5.2, -5.6]),
     cam([X2 + 5.2, 6.6, -12.6], [X2 + 1.0, 5.2, -5.8]), fov=(52, 46), ease='out')
tp = W(i['four'], 'Preservation')
offstage(tp, 'reader'); hide(tp, 'gbook')
place(tp, 's_pres2', PX, PZ - 4.0, 0, 0); face(tp, 's_pres2', 'angry')
anim(tp + 0.1, 's_pres2', 'shield_up', W(i['four'], 'Abundance') - tp)
pplace(tp + 0.25, 'hshield', [PX, 0.2, PZ - 6.3], yaw=0, scale=0.85)
sparkle(tp + 0.25, [PX, 3.4, PZ - 6.4], n=26, radius=2.0, color=[1.0, 0.86, 0.5], d=0.5); fx(tp + 0.25, 'shieldup'); kick(tp + 0.25, 0.25, 0.3)
shot('S04b Preservation lets you protect others (a golden hex barrier snaps up)', tp, cam([PX - 10.0, 4.4, PZ - 15.0], [PX, 3.6, PZ - 5.0]),
     cam([PX - 8.5, 4.0, PZ - 13.0], [PX, 3.6, PZ - 5.0]), fov=(54, 48), ease='out')
ta = W(i['four'], 'Abundance')
offstage(ta, 's_pres2'); hide(ta, 'hshield')
FL = (GX - 12.0, GZ - 6.0)
place(ta, 'healer', FL[0], FL[1] + 2.6, 0, 0); face(ta, 'healer', 'happy')
anim(ta + 0.05, 'healer', 'hand_out', W(i['four'], 'Harmony') - ta, arms=True)
pplace(ta, 'flower', [FL[0], 0.2, FL[1] - 0.8], yaw=0, scale=1.4)
th = W(i['four'], 'heal')
Pp(th - 0.05, 'model', 'flower', model='flower_bloom')
sparkle(th - 0.1, [FL[0], 3.4, FL[1] - 0.8], n=30, radius=1.0, color=c01(PC['abundance'])); fx(th - 0.1, 'sparkle')
motes(th - 0.05, [FL[0], 2.6, FL[1] - 0.8], n=26, radius=0.9, color=c01(PC['abundance']), d=1.6, size=0.28)
shot('S04c Abundance lets you heal (a wilted flower blooms in her hands)', ta, cam([FL[0] + 2.4, 3.8, FL[1] - 5.2], [FL[0], 2.8, FL[1] - 0.6]),
     cam([FL[0] + 1.6, 3.4, FL[1] - 4.4], [FL[0], 3.0, FL[1] - 0.6]), fov=(46, 38), ease='drift')
thm = W(i['four'], 'Harmony')
offstage(thm, 'healer'); hide(thm, 'flower')
MP = (HX, HZ - 4.4)
place(thm, 'milo', *MP, 0, 0.8); face(thm, 'milo', 'happy')
anim(thm + 0.05, 'milo', 'cheer', E(i['four']) - thm + 0.3, arms=True)
for k, (who, dx, dz) in enumerate((('s_abun2', -3.2, -3.6), ('smash2', 3.2, -3.6), ('s_ero2', -4.4, 0.8), ('s_hunt3', 4.4, 0.8))):
    place(thm, who, MP[0] + dx, MP[1] + dz, 0, 0.8)                             # round him, clear of the drums and the harp
    tb_ = W(i['four'], 'buff') + 0.1 * k
    sparkle(tb_, A(who, 3.8), n=20, radius=1.3, color=c01(PC['harmony']), d=0.9)
    motes(tb_, A(who, 2.8), n=18, radius=1.0, color=c01(PC['harmony']), d=1.4, size=0.3)
    face(tb_ + 0.1, who, 'happy'); anim(tb_ + 0.15, who, 'cheer', E(i['four']) - tb_ + 0.2, arms=True)
fx(W(i['four'], 'buff'), 'magic')
motes(thm, A('milo', 3.4), n=40, radius=1.2, color=c01(PC['harmony']), d=2.4, size=0.34)
shot('S04d ...and Harmony lets you buff everyone around you (Milo, pink light washes over the kids)', thm,
     cam([HX + 3.6, 4.8, HZ - 17.0], [MP[0], 4.0, MP[1]]), cam([HX + 2.2, 4.6, HZ - 15.0], [MP[0], 4.2, MP[1]]), fov=(60, 56), ease='inout')

# ================================================================ 4. the Sovereigns among the stars
t = S(i['sov'])
offstage(t, 'milo', 's_abun2', 'smash2', 's_ero2', 's_hunt3')
light(t, 'night')
shot('S05 every Path is watched over by a Sovereign (tilt up through the stars)', t, cam([X3, 4.0, -30.0], [X3, 18.0, 60.0]),
     cam([X3, 5.0, -26.0], [X3, 70.0, 60.0]), fov=(90, 84), ease='inout')
tg = W(i['sov'], 'god')
fx(tg - 0.2, 'riser')
shot('S05b ...a god among the stars (Destruction and Harmony, side by side, push in)', tg - 0.2, cam([X3, 9.0, 0.0], [X3, 60.0, 92.0]),
     cam([X3, 12.0, 14.0], [X3, 62.0, 92.0]), fov=(72, 62), ease='drift')
td = W(i['sov'], 'decides')
shot('S05c ...and your Path decides who you become (the Destruction Sovereign, slow orbit)', td - 0.2, cam([X3 + 10.0, 30.0, 40.0], [X3 + 30.0, 64.0, 92.0]),
     cam([X3 + 20.0, 34.0, 46.0], [X3 + 30.0, 66.0, 92.0]), fov=(60, 52), ease='drift')

# ================================================================ 5. first day: every kid shows their mark and gets sorted (great hall)
t = S(i['first'])
light(t, 'day')
LINE = ['s_hunt2', 'healer', 'reader', 's_abun2', 'archer', 's_harm2', 'milo', 'ren', 's_dest3', 'smash1']
for k, who in enumerate(LINE):
    place(t, who, X0 + (0.9 if k % 2 else -0.9), 18.0 - k * 4.0, 180, 0); face(t, who, 'smile')
place(t, 't_ero', X0 - 5.6, 31.0, 90, STAGE_H); face(t, 't_ero', 'neutral')
place(t, 't_pres', X0 + 5.6, 31.0, -90, STAGE_H); face(t, 't_pres', 'neutral')
place(t, 'sable', X0, 38.2, 180, 4.65 - 0.2 - 1.5 * 1.06); anim(t, 'sable', 'sit', 60); face(t, 'sable', 'neutral')
shot('S06 on the first day of school (the great hall: the line of new kids up the aisle)', t, cam([X0 - 3.0, 9.0, -36.0], [X0, 7.0, 24.0]),
     cam([X0 - 1.0, 8.0, -26.0], [X0, 7.0, 26.0]), fov=(60, 54), ease='inout')
ts = W(i['first'], 'shows')
# the first kid up on the dais (s_hunt2 stands in for 'every kid'): touches the crystal - it flashes her Path colour
place(ts - 0.3, 's_hunt2', X0, 27.6, 180, DAIS_H); face(ts - 0.3, 's_hunt2', 'smile')
anim(ts, 's_hunt2', 'point', 1.3)
tsorted = W(i['first'], 'sorted')
for nm in ('crys_w',):
    hide(tsorted - 0.15, nm)
props['crys_h'] = {'model': 'sort_crystal', 'pos': [X0, CRADLE, 30], 'yaw': 0, 'colors': {'main': PC['hunt']}, 'visible': False,
                   'glow': {'color': PC['hunt'], 'i': 22, 'r': 22, 'y': 1.6, 'halo': 5.0, 'haloOpacity': 0.8}}
show(tsorted - 0.15, 'crys_h')
sparkle(tsorted - 0.15, [X0, CRADLE + 1.6, 30], n=40, radius=2.0, color=c01(PC['hunt']), d=0.8); fx(tsorted - 0.15, 'ding'); kick(tsorted - 0.15, 0.3, 0.35)
face(tsorted, 's_hunt2', 'happy')
shot('S06b ...shows their mark and gets sorted (the crystal flares teal)', ts - 0.3, cam([X0 + 8.0, 8.8, 27.4], [X0, 8.6, 28.8]),
     cam([X0 + 7.0, 8.8, 28.0], [X0, 8.8, 29.0]), fov=(52, 46), ease='out')

# ================================================================ 6-8. where each Path trains
t = S(i['arena'])
hide(t, 'crys_h'); show(t, 'crys_w')
for who in LINE + ['t_ero', 't_pres', 'sable']:
    place(t, who, OFF[0], OFF[1], 0)
# the stone training blocks (map: AX-14/AZ-8, AX-17/AZ-4, AX-12/AZ-2): each kid stands just north of one and smashes it in turn
BLOCKS = [(-14.0, -138.0), (-17.0, -134.0), (-12.0, -132.0)]
for k, who in enumerate(('smash1', 'smash2', 's_dest3')):
    bx, bz = BLOCKS[k]
    place(t, who, bx, bz + 2.3, 0); face(t, who, 'angry')                     # right at the stone: the fists come down on it
    tk = t + 0.15 + k * 0.42
    anim(tk, who, 'smash', 0.6)
    fx(tk + 0.3, 'punch'); kick(tk + 0.3, 0.45, 0.3)
    shards(tk + 0.3, [bx, 2.9, bz + 1.0], n=18, color=[0.6, 0.55, 0.5], d=0.7)
    smoke(tk + 0.3, [bx, 1.0, bz + 1.4], d=1.0, n=14, size=1.8, color=DUST)
shot('S07 the Destruction kids train in the arena (crane down over the sand)', t, cam([-2.0, 20.0, -112.0], [-14.0, 2.0, -134.0]),
     cam([-4.0, 7.0, -118.0], [-14.0, 3.0, -134.0]), fov=(58, 52), ease='inout')
t = S(i['range'])
offstage(t, 'smash1', 'smash2', 's_dest3')
for k, who in enumerate(('s_hunt2', 's_hunt3')):
    x = RX - 8.0 + k * 8.0                                                     # each in her own lane, straight at its target
    place(t, who, x, RZ + 1.0, 180, 0.4); face(t, who, 'angry'); anim(t, who, 'bow_aim', E(i['range']) - t + 0.5)
    attach(t, ('bow', 'bow2')[k], who, **BOW_GRIP); show(t, ('bow', 'bow2')[k])
    ta_ = t + 0.35 + k * 0.45
    tgt = [x, 4.4, RZ + 44 - 0.45]
    arrow = ('arrowA', 'arrow0')[k]
    pplace(ta_ - 0.03, arrow, [x + 0.5, 5.1, RZ + 3.4], yaw=180)
    pmove(ta_, arrow, tgt, 0.4, yaw=180)
    fx(ta_, 'twang'); fx(ta_ + 0.4, 'thunk')
    sparkle(ta_ + 0.4, tgt, n=18, radius=0.7, color=c01(PC['hunt']), d=0.5)
shot('S08 the Hunt kids train at the range (behind the two archers, push in)', t, cam([RX - 4.0, 6.4, RZ - 13.0], [RX - 4.0, 4.4, RZ + 30.0]),
     cam([RX - 4.0, 6.0, RZ - 10.0], [RX - 4.0, 4.4, RZ + 30.0]), fov=(60, 54), ease='inout')
t = S(i['tower'])
offstage(t, 's_hunt2', 's_hunt3'); hide(t, 'bow'); hide(t, 'bow2'); hide(t, 'arrowA'); hide(t, 'arrow0')
for k, who in enumerate(('reader', 's_ero2', 't_ero')):                        # on the study's stools (top 2.2) round the table
    a = math.radians([180, 90, 270][k])
    x, z = X2 + math.sin(a) * 6.4, math.cos(a) * 6.4
    sc = actors[who].get('scale') or 1.0
    place(t, who, x, z, yaw_to(x, z, X2, 0.0), 2.2 - 0.2 - 1.5 * sc); face(t, who, 'smile')
    anim(t, who, 'sit', E(i['tower']) - t + 0.4)
    anim(t, who, 'lookup', E(i['tower']) - t + 0.4, arms=True)
motes(t, [X2, 9.0, 0.0], n=50, radius=4.0, color=[0.6, 0.8, 1.0], d=2.4, size=0.32)
shot('S09 the Erudition kids study in the tower (rising past the book of light)', t, cam([X2 - 9.0, 3.0, -9.0], [X2, 8.0, 0.0]),
     cam([X2 - 7.0, 11.0, -8.0], [X2, 9.0, 0.0]), fov=(66, 60), ease='inout')

# ================================================================ 9-12. Ren: born with nothing (the great hall)
t = S(i['ren'])
offstage(t, 'reader', 's_ero2', 't_ero')
light(t, 'day')
REN_D = (X0, 27.6)
place(t, 'ren', *REN_D, 180, DAIS_H); face(t, 'ren', 'smile')
place(t, 't_ero', X0 - 5.6, 31.0, 90, STAGE_H); face(t, 't_ero', 'neutral')
place(t, 't_pres', X0 + 5.6, 31.0, -90, STAGE_H); face(t, 't_pres', 'neutral')
place(t, 'sable', X0, 38.2, 180, 4.65 - 0.2 - 1.5 * 1.06); anim(t, 'sable', 'sit', 30); face(t, 'sable', 'neutral')
anim(t + 0.2, 'ren', 'point', E(i['ren']) - t + 0.4)
tn = W(i['ren'], 'nothing')
hide(tn - 0.1, 'crys_w'); show(tn - 0.1, 'crys_dim'); fx(tn - 0.1, 'womp'); face(tn, 'ren', 'sad')
CROWD_HALL = [('draven', -6.9, 16.5), ('smash1', -2.3, 16.5), ('s_harm2', 2.3, 16.5), ('s_abun2', 6.9, 16.5), ('s_hunt2', -9.2, 11.5),
              ('archer', -4.6, 11.5), ('milo', 0.0, 11.5), ('healer', 4.6, 11.5), ('s_pres2', 9.2, 11.5)]
for who, dx, z in CROWD_HALL:
    place(t, who, X0 + dx, z, yaw_to(X0 + dx, z, X0, 30.0)); face(t, who, 'smile')
shot('S10 but Ren was born with nothing (Ren touches the crystal: it stays dark)', t, cam([X0 - 8.0, 8.8, 27.0], [X0, 8.6, 28.6]),
     cam([X0 - 6.8, 8.8, 27.8], [X0, 8.8, 28.8]), fov=(50, 42), ease='in')
t = S(i['nomark'])
turn(t - 0.1, 'ren', 0, d=0.3)
anim(t, 'ren', 'show_mark', E(i['nomark']) - t + 0.3)
face(t, 'ren', 'sad')
shot('S11 no mark, no glow, no Path (Ren stares at his bare hand)', t, cam(front_cam(*REN_D, 0, 7.0, 9.2, 1.6), A('ren', 4.3)),
     cam(front_cam(*REN_D, 0, 6.2, 9.1, 1.2), A('ren', 4.2)), fov=(46, 38), ease='drift')
tg = W(i['nomark'], 'glow')
shot('S11b ...no glow (the crystal, dull and grey)', tg - 0.05, cam([X0 + 2.2, 9.6, 25.4], [X0, CRADLE + 1.6, 30.0]),
     cam([X0 + 1.7, 9.4, 26.4], [X0, CRADLE + 1.6, 30.0]), fov=(40, 32), ease='drift')
tP = W(i['nomark'], 'Path', 0)
shot('S11c ...no Path (wide: Ren small and alone on the dais)', tP - 0.05, cam([X0 + 1.0, 20.0, 10.0], [X0, 6.0, 28.0]),
     cam([X0 + 0.6, 23.0, 7.0], [X0, 6.0, 28.0]), fov=(56, 60), ease='out')
t = S(i['checked'])
place(t, 't_ero', X0 + 1.8, 24.9, 180, STAGE_H)   # she has come round the dais to the front of it
anim(t + 0.5, 't_ero', 'hold', E(i['checked']) - t, arms=True); face(t, 't_ero', 'neutral')
attach(t + 0.5, 'lens', 't_ero', **LENS_GRIP); show(t + 0.5, 'lens')
anim(t + 0.3, 'ren', 'show_mark', E(i['checked']) - t + 0.3, arms=True)
shot('S12 the teachers checked (the Erudition teacher holds her lens over his hand)', t, cam([X0 + 8.4, 8.6, 25.0], [X0 + 1.2, 7.6, 26.4]),
     cam([X0 + 7.2, 8.4, 25.6], [X0 + 1.2, 7.6, 26.4]), fov=(50, 44), ease='inout')
tt = W(i['checked'], 'twice')
shot('S12b ...twice (the Book of Paths: six marks, and nothing like him)', tt - 0.15, cam([X0 + 6.0, 10.4, 32.0], [X0 + 6.0, 5.6, 35.4]),
     cam([X0 + 6.0, 9.8, 32.6], [X0 + 6.0, 5.6, 35.4]), fov=(50, 44), ease='drift')
fx(tt - 0.15, 'flutter')
t = S(i['laughed'])
hide(t, 'lens')
face(t, 'ren', 'sad'); face(t, 't_ero', 'sad')
for k, (who, dx, z) in enumerate(CROWD_HALL):
    if who in ('milo',):
        face(t, who, 'sad')
        continue
    face(t, who, 'laugh'); anim(t + 0.05 * k, who, 'pointlaugh' if k % 2 == 0 else 'laugh', E(i['laughed']) - t + 0.3)
fx(t, 'laugh')
shot('S13 the kids laughed (behind Ren on the dais: the hall laughing up at him)', t, cam([X0 - 3.0, 10.8, 31.0], [X0 - 1.0, 5.0, 15.0]),
     cam([X0 - 3.4, 10.6, 31.6], [X0 - 1.0, 5.0, 15.0]), fov=(58, 52), ease='inout')
tq = talk_spans[0][0]
face(tq - 0.3, 'draven', 'smug'); anim(tq - 0.3, 'draven', 'point', 1.4)
shot('S13b ...and called him "Pathless." (Draven, smirking, points)', tq - 0.3, cam(front_cam(X0 - 6.9, 16.5, yaw_to(X0 - 6.9, 16.5, X0, 30.0), 4.4, 5.0, 0.6), A('draven', 4.7)),
     cam(front_cam(X0 - 6.9, 16.5, yaw_to(X0 - 6.9, 16.5, X0, 30.0), 3.8, 5.0, 0.4), A('draven', 4.7)), fov=(46, 38), ease='snap')

# ================================================================ 13-14. Ren sweeps the training hall while they train
t = S(i['swept'])
for who, _, _ in CROWD_HALL:
    place(t, who, OFF[0], OFF[1], 0)
offstage(t, 't_ero', 't_pres', 'sable')
hide(t, 'crys_dim'); show(t, 'crys_w')
REN_SW = (X1 - 6.0, -5.0)
place(t, 'ren', *REN_SW, -90); face(t, 'ren', 'sad')
walk(t + 0.05, 'ren', X1 - 1.0, -5.0, 1.6, yaw=-90)
anim(t, 'ren', 'sweep', E(i['watched']) - t)
attach(t, 'broom', 'ren', **BROOM_SWEEP); show(t, 'broom')
act(t + 0.3, 'fx', kind='smoke', at={'actor': 'ren', 'y': 0.3}, d=2.0, n=16, size=0.9, color=[0.78, 0.72, 0.62])
# in the background, the others train: a punch on a dummy, a barrier, a spar
place(t, 'smash1', X1 - 12.0, 8.6, 180); anim(t + 0.3, 'smash1', 'punch', 0.9); anim(t + 1.3, 'smash1', 'punch', 0.9)
place(t, 'pres', X1 + 6.0, 3.0, -90); anim(t, 'pres', 'shield_up', 4.0); face(t, 'pres', 'angry')
pplace(t, 'hshield', [X1 + 3.6, 0.2, 3.0], yaw=-90, scale=0.8)
place(t, 'draven', X1 - 2.0, 4.0, 90); anim(t + 0.6, 'draven', 'punch', 0.9); face(t, 'draven', 'angry')
fx(t + 0.45, 'punch'); fx(t + 1.45, 'punch'); fx(t + 0.75, 'shieldup')
sparkle(t + 0.75, [X1 + 3.4, 3.2, 3.0], n=20, radius=1.6, color=[1.0, 0.86, 0.5], d=0.5)
shot("S14 while everyone trained their powers (the training hall, the kids spar)", t, cam([X1 + 12.0, 7.0, -12.0], [X1, 4.0, 4.0]),
     cam([X1 + 10.0, 6.0, -10.0], [X1, 4.0, 4.0]), fov=(62, 56), ease='inout')
tsw = W(i['swept'], 'swept')
shot('S14b ...Ren swept the training hall (low tracking shot, the broom pushing dust along)', tsw - 0.15, cam([X1 - 9.0, 3.0, -14.6], A('ren', 2.8)),
     cam([X1 - 4.0, 3.0, -14.6], A('ren', 2.8)), fov=(56, 50), ease='linear')
t = S(i['watched'])
REN_W = (X1 + 12.0, -10.0)
place(t, 'ren', *REN_W, yaw_to(*REN_W, X1, 3.0)); face(t, 'ren', 'sad')
attach(t, 'broom', 'ren', **BROOM_UP); anim(t, 'ren', 'hold_low', E(i['watched']) - t + 0.3, arms=True)
anim(t + 0.2, 'smash1', 'punch', 0.9); anim(t + 0.5, 'draven', 'punch', 0.9); fx(t + 0.35, 'punch'); fx(t + 0.65, 'punch')
shot('S15 while they got stronger, he just watched from the side (over his shoulder, then his face)', t,
     cam([X1 + 3.0, 5.6, -3.0], A('ren', 4.2)), cam([X1 + 4.6, 5.4, -4.4], A('ren', 4.4)), fov=(54, 46), ease='inout')
tsd = W(i['watched'], 'side')
YW = yaw_to(*REN_W, X1, 3.0)
shot('S15b ...from the side (Ren, close)', tsd - 0.4, cam(front_cam(*REN_W, YW, 4.6, 4.9, 0.8), A('ren', 4.6)), cam(front_cam(*REN_W, YW, 4.0, 4.9, 0.5), A('ren', 4.6)),
     fov=(44, 36), ease='drift')

# ================================================================ 15-16. the Path Trials (the arena, full stands); Ren alone
t = S(i['trials'])
offstage(t, 'smash1', 'pres', 'draven', 'ren'); hide(t, 'hshield'); hide(t, 'broom')
# the crowd on the west and north-east stands (the east side, where Ren sits, stays empty)
CROWD_SEATS = []
angs = [204.5, 213.5, 222.5, 231.5, 240.5, 249.5, 258.5, 267.5, 276.5, 285.5, 294.5, 303.5, 312.5, 321.5, 330.5, 339.5, 22.5, 31.5, 40.5, 49.5, 58.5, 67.5]
for k in range(NCROWD):
    tier = (k * 2) % 4
    x, z, yw, h = seat(tier, angs[k])
    CROWD_SEATS.append((f'c{k}', tier, angs[k], x, z, yw, h))
    place(t, f'c{k}', x, z, yw, h); anim(t, f'c{k}', 'sit', 120.0); face(t, f'c{k}', 'happy')
    anim(t + (k % 5) * 0.15, f'c{k}', 'cheer', S(i['burst'], 0.5) - t - (k % 5) * 0.15, arms=True)
fx(t, 'cheer'); fx(W(i['trials'], 'fights'), 'cheer')
# the teachers in their box above the gate, Mr Sable in the middle
place(t, 't_ero', AX - 4.4, AZ + 36.2, 0, 12.45 - 0.2 - 1.5 * 1.08); anim(t, 't_ero', 'sit', 120)
place(t, 't_hunt', AX + 4.4, AZ + 36.2, 0, 12.45 - 0.2 - 1.5 * 1.08); anim(t, 't_hunt', 'sit', 120)
place(t, 't_pres', AX + 6.0, AZ + 33.6, 0, 11.0)
place(t, 'sable', AX, AZ + 36.0, 0, 12.8 - 0.2 - 1.5 * 1.06); anim(t, 'sable', 'sit', 120)
for w in ('t_ero', 't_hunt', 't_pres', 'sable'):
    face(t, w, 'neutral')
# on the sand: the contestants. Draven fights a Destruction kid in the middle; the others wait their turn
FIGHT = [('draven', -1.5, -126.0, 180), ('smash2', -1.5, -123.6, 0)]      # close enough for the punch to land
for who, x, z, yw in FIGHT:
    place(t, who, x, z, yw); face(t, who, 'angry')
tf = W(i['trials'], 'fights')
anim(tf - 0.3, 'draven', 'punch', 0.9); fx(tf - 0.12, 'punch'); kick(tf - 0.12, 0.6, 0.35)
walk(tf - 0.1, 'smash2', -1.5, -120.0, 9.0, yaw=0); anim(tf - 0.1, 'smash2', 'knocked', 0.4)
smoke(tf - 0.1, [-1.5, 0.6, -121.0], d=1.0, n=18, size=1.8, color=DUST)
sparkle(tf - 0.12, [-1.5, 4.2, -123.8], n=20, radius=1.0, color=c01(PC['destruction']), d=0.5)
WAIT = [('pres', -9.0, -120.0), ('archer', 9.5, -119.0), ('s_hunt2', 12.0, -122.0), ('milo', 6.0, -117.0), ('smash1', -12.0, -123.0), ('healer', 0.0, -112.0)]
for who, x, z in WAIT:
    place(t, who, x, z, yaw_to(x, z, -1.5, -124.0)); face(t, who, 'happy')
anim(t, 'milo', 'cheer', 3.0, arms=True)
shot('S16 then came the Path Trials (high wide over the gate: the packed arena, the fight in the middle)', t, cam([-4.0, 30.0, -101.0], [0.0, 2.0, -136.0]),
     cam([3.0, 25.0, -105.0], [0.0, 2.0, -134.0]), fov=(66, 60), ease='inout')
shot('S16b ...every student fights to prove their Path is worthy (Draven\'s punch, low and close)', tf - 0.45,
     cam([7.0, 3.4, -124.6], [-1.5, 4.0, -124.0]), cam([6.0, 3.2, -125.2], [-1.5, 4.1, -124.0]), fov=(54, 48), ease='out', roll=[-5, -2])
t = S(i['stands'])
RS = seat(2, 103.5)
place(t, 'ren', RS[0], RS[1], RS[2], RS[3]); anim(t, 'ren', 'sit', 9.0); face(t, 'ren', 'sad')
BROOM_REST = [RS[0] + math.cos(math.radians(103.5)) * 1.6, bench_top(2, 103.5) + 5.75, RS[1] - math.sin(math.radians(103.5)) * 1.6]
pplace(t, 'broom', BROOM_REST, yaw=RS[2], roll=6)
shot("S17 Ren wasn't even allowed to enter (the empty east stands... one small figure)", t, cam([16.0, 4.0, -128.0], [RS[0], RS[3] + 4.0, RS[1]]),
     cam([20.0, 6.0, -132.0], [RS[0], RS[3] + 4.0, RS[1]]), fov=(52, 46), ease='inout')
tal = W(i['stands'], 'alone')
shot('S17b ...so he sat in the stands alone (Ren, close: the noise is for everyone else)', tal - 0.6,
     cam(front_cam(RS[0], RS[1], RS[2], 4.6, RS[3] + 5.0, -1.0), A('ren', 4.4)), cam(front_cam(RS[0], RS[1], RS[2], 4.0, RS[3] + 5.0, -0.6), A('ren', 4.4)),
     fov=(46, 40), ease='drift')

# ================================================================ 17. the wall explodes; a monster crawls out of the dust
t = S(i['burst'])
# the trial goes on: Draven and the others drift to their places for the fight that follows
for who, x, z, yw in (('draven', -1.5, -134.0, 0), ('pres', -9.5, -131.0, 0), ('archer', 11.0, -118.0, 180), ('s_hunt2', 3.0, -120.0, 180),
                      ('milo', 13.0, -126.0, 0), ('smash2', -1.5, -119.0, 0), ('smash1', -12.0, -123.0, 0), ('healer', 4.0, -114.0, 0)):
    place(t, who, x, z, yw); face(t, who, 'smile')
tr_ = t + 0.15
fx(tr_, 'rumble'); kick(tr_, 0.35, 0.5); kick(tr_ + 0.55, 0.6, 0.5)
smoke(tr_ + 0.05, [0, 6.8, -160.6], d=0.6, n=10, size=1.4, color=DUST)
hide(tr_ + 0.55, 'wall'); show(tr_ + 0.55, 'wallc'); fx(tr_ + 0.55, 'crack')
shards(tr_ + 0.6, [0, 5.0, -160.4], n=10, color=[0.55, 0.5, 0.46], d=0.6)
for who in ('draven', 'pres', 'archer', 's_hunt2', 'milo', 'smash2', 'smash1', 'healer'):
    face(tr_ + 0.3, who, 'shock')
    turn(tr_ + 0.3, who, 0 if who != 'milo' else 0, d=0.3)
for k in range(NCROWD):
    face(tr_ + 0.3, f'c{k}', 'shock')
TB = W(i['burst'], 'exploded') - 0.05          # BURST
hide(TB, 'wallc'); show(TB, 'rubble'); show(TB, 'mon')
fx(TB, 'wallbreak'); fx(TB + 0.25, 'debris'); fx(TB + 0.1, 'scream')
kick(TB, 1.6, 1.0)
shards(TB, [0, 4.0, -160.0], n=60, color=[0.58, 0.52, 0.48], d=1.2)
smoke(TB, [0, 6.0, -158], d=2.8, n=130, size=7.0, radius=8.0, color=DUST)
smoke(TB + 0.1, [0, 1.0, -153], d=2.6, n=90, size=4.5, radius=9.0, color=[0.76, 0.69, 0.58])
for pid, p0, v, sp, half in debris:
    actions.extend(tumble(pid, TB, p0, v, spin=sp, half=half, rest=0.3, friction=0.6, life=11.0, fade_at_rest=99))
pmove(TB, 'mon', [0, 0.2, -168], 1.0, ease='in', stomp=22, freq=5, sway=3)
shot('S18 but halfway through, the arena walls (the trial, then the south wall shudders)', t, cam([-4.0, 6.0, -116.0], [0.0, 5.0, -159.0]),
     cam([-3.0, 5.4, -122.0], [0.0, 5.4, -159.0]), fov=(56, 50), ease='inout')
shot('S18b ...exploded (the breach blows in at the lens)', TB - 0.12, cam([6.0, 4.4, -133.0], [0.0, 5.5, -159.0]), cam([7.4, 3.8, -130.0], [0.0, 5.0, -159.0]),
     fov=(60, 70), ease='out', roll=[3, -4])
tc = W(i['burst'], 'crawled')
pmove(tc - 0.1, 'mon', [0, 0.2, -156], 1.6, ease='linear', stomp=24, freq=4.6, sway=3.2)
limb(tc - 0.3, 'mon', 'armR', [70, 0, 0], d=0.25); limb(tc + 0.0, 'mon', 'armR', [-8, 0, 0], d=0.18, ease='in')
fx(tc + 0.18, 'stomp'); kick(tc + 0.18, 0.9, 0.5); smoke(tc + 0.18, [-6, 0.8, -157], d=1.0, n=24, size=2.4, radius=2.5, color=DUST)
limb(tc + 0.25, 'mon', 'armR', [0, 0, 0], d=0.3)
for k in range(3):
    fx(tc + 0.55 + k * 0.45, 'stomp'); kick(tc + 0.55 + k * 0.45, 0.35, 0.3)
shot('S18c ...and a monster crawled out of the dust (low: the claw slams down out of the cloud)', tc - 0.4, cam([11.0, 1.8, -131.0], [0.0, 6.0, -156.0]),
     cam([8.0, 1.5, -134.0], [0.0, 7.0, -153.0]), fov=(60, 50), ease='out', roll=[-6, 3])

# ================================================================ 18. Draven froze (the roar)
t = S(i['froze'])
TR = t + 0.05
limb(TR, 'mon', 'jaw', [-36, 0, 0], d=0.25, ease='out'); fx(TR, 'roar'); kick(TR + 0.05, 1.6, 1.5)
smoke(TR + 0.15, [0, 5.2, -143], d=1.2, n=24, color=[0.75, 0.66, 0.9])
limb(TR + 1.5, 'mon', 'jaw', [0, 0, 0], d=0.4)
shot('S19 Draven (the roar: snap zoom at the jaws, the frame shakes)', t, cam([6.0, 9.0, -125.0], [0.0, 8.0, -146.0]), cam([4.5, 8.6, -128.0], [0.0, 8.2, -146.0]),
     fov=(62, 38), ease='snap', roll=[4, -3])
tfz = W(i['froze'], 'froze')
face(tfz - 0.5, 'draven', 'scared'); anim(tfz - 0.5, 'draven', 'shiver', 2.0)
shot('S19b ...the strongest Destruction student, froze (Draven, close, shaking)', tfz - 0.6, cam(front_cam(-1.5, -134.0, 0, 4.6, 5.0, 0.8), A('draven', 4.7)),
     cam(front_cam(-1.5, -134.0, 0, 4.0, 5.0, 0.5), A('draven', 4.7)), fov=(46, 38), ease='drift')

# ================================================================ 19. Preservation's shield cracked on the first hit (and she is sent flying)
t = S(i['shield'])
T7 = t + 0.05
walk(T7 - 0.02, 'pres', -6.3, -138.7, 18.0, yaw=0)
anim(T7 + 0.25, 'pres', 'shield_up', 1.12); face(T7 + 0.25, 'pres', 'angry')
show(T7 + 0.4, 'shield'); fx(T7 + 0.4, 'shieldup')
sparkle(T7 + 0.4, [-6.3, 4.3, -141.0], n=18, radius=2.4, color=[1.0, 0.86, 0.5], d=0.4)
TH = W(i['shield'], 'first') - 0.1
limb(TH - 0.63, 'mon', 'armR', [118, 0, 0], d=0.4, ease='out')
limb(TH - 0.13, 'mon', 'armR', [30, 0, 0], d=0.13, ease='in')
hide(TH, 'shield'); show(TH, 'shieldc'); fx(TH, 'crack'); fx(TH, 'thud'); kick(TH, 0.9, 0.45)
sparkle(TH, [-6.3, 5.0, -142.3], n=28, radius=2.6, color=[1.0, 0.9, 0.6], d=0.5)
Pp(TH + 0.07, 'wobble', 'shieldc', amp=4, d=0.3)
face(TH, 'pres', 'shock')
TS = TH + 0.34                                  # it shatters
hide(TS, 'shieldc'); fx(TS, 'shatter'); kick(TS, 0.7, 0.4)
sh, ids = shatter_shards('hex', TS, centres, impact=[-6.3, 5.0], away=[0.25, 0, 1.0], seed=11)
actions.extend(sh)
shards(TS, [-6.3, 4.4, -141.4], n=40, color=[1.0, 0.86, 0.45], d=0.9)
sparkle(TS, [-6.3, 4.3, -141.4], n=45, radius=4.0, color=[1.0, 0.9, 0.55], d=0.8)
motes(TS + 0.04, [-6.3, 3.4, -141.0], n=50, radius=3.6, color=[1.0, 0.86, 0.5], d=1.6, size=0.5)
walk(TS + 0.02, 'pres', -4.8, -127.8, 17.0, arc=3.4, yaw=0)                        # SENT FLYING
anim(TS + 0.02, 'pres', 'knocked', 0.66); anim(TS + 0.68, 'pres', 'downed', 12.0)
walk(TS + 0.68, 'pres', -4.6, -126.0, 5.0, yaw=0)
fx(TS + 0.68, 'thud'); kick(TS + 0.68, 0.45, 0.35); face(TS + 0.68, 'pres', 'scared')
smoke(TS + 0.68, [-4.8, 0.6, -127.6], d=1.0, n=26, size=2.6, radius=2.0, color=DUST)
limb(TS + 0.3, 'mon', 'armR', [0, 0, 0], d=0.5)
shot("S20 Preservation's shield (she throws up her barrier in front of Draven)", t, cam([-20.0, 8.6, -121.0], [-4.0, 4.2, -140.0]),
     cam([-18.6, 8.0, -122.0], [-4.0, 4.0, -139.0]), fov=(58, 52), ease='inout', orbit=10)
shot('S20b ...cracked on the first hit (the claw comes down: crack, shatter, she flies)', TH - 0.7, cam([-20.0, 8.0, -124.0], [-5.6, 3.8, -138.0]),
     cam([-19.0, 7.2, -122.6], [-5.0, 2.2, -131.0]), fov=(62, 56), ease='inout', orbit=8)

# ================================================================ 20. the Hunt's arrows bounced right off
t = S(i['arrows'])
for k, who in enumerate(('archer', 's_hunt2')):
    face(t, who, 'angry'); anim(t, who, 'bow_aim', E(i['arrows']) - t + 0.3)
    attach(t, ('bow', 'bow2')[k], who, **BOW_GRIP); show(t, ('bow', 'bow2')[k])
for k, (st, hit, n) in enumerate((([11.6, 6.0, -119.4], [0.2, 9.1, -143.1], [0, 0.3, 0.95]),
                                  ([3.6, 5.0, -121.4], [4.6, 10.0, -151.6], [0.45, 0.6, 0.66]),
                                  ([11.6, 6.5, -119.4], [0.6, 7.0, -140.1], [0, 0.1, 0.99]))):
    t0 = t + 0.15 + k * 0.32
    actions.extend(arrow_bounce(f'arrow{k}', t0, st, hit, n, seed=k + 3))
    fx(t0, 'twang')
    dist = math.dist(st, hit)
    fx(t0 + dist / 70.0, 'clink'); kick(t0 + dist / 70.0, 0.25, 0.25)
    sparkle(t0 + dist / 70.0, hit, n=14, radius=0.5, color=[0.6, 1.0, 0.95], d=0.4)
shot("S21 the Hunt's arrows (behind the archers, shooting at the monster)", t, cam([14.0, 6.4, -112.0], [3.0, 7.0, -140.0]),
     cam([13.0, 6.0, -115.0], [2.0, 8.0, -142.0]), fov=(56, 50), ease='inout', orbit=8)
tbo = W(i['arrows'], 'bounced')
shot('S21b ...bounced right off (close on the skull: sparks, the arrows tumble away)', tbo - 0.15, cam([9.0, 9.0, -133.0], [0.6, 8.6, -143.0]),
     cam([8.0, 8.4, -133.0], [0.6, 7.0, -141.0]), fov=(50, 46), ease='out')

# ================================================================ 21. everyone ran - except Milo, who tripped
t = S(i['ran'])
fx(t, 'scream'); fx(t + 0.6, 'scream')
for k, (who, x, z) in enumerate((('archer', 11.0, -118.0), ('s_hunt2', 3.0, -120.0), ('draven', -1.5, -134.0), ('smash2', -1.5, -119.0),
                                 ('smash1', -12.0, -123.0), ('healer', 4.0, -114.0))):
    face(t, who, 'scared')
    walk(t + 0.05 * k, who, -6.5 + k * 2.6, -100.0, 13.0)                          # out through the gate, spread across it
    walk(t + 0.05 * k + math.dist((x, z), (-6.5 + k * 2.6, -100.0)) / 13.0, who, -6.5 + k * 2.6, -84.0, 13.0)
    place(t + 4.5, who, OFF[0], OFF[1], 0)                                          # gone from the arena
for k in range(2):
    hide(t, ('bow', 'bow2')[k])
place(t, 'pres', -4.6, -126.0, 0); anim(t, 'pres', 'downed', 0.2); walk(t + 0.25, 'pres', 8.2, -100.0, 11.0)
walk(t + 0.25 + math.dist((-4.6, -126.0), (8.2, -100.0)) / 11.0, 'pres', 8.2, -84.0, 11.0); place(t + 5.0, 'pres', OFF[0], OFF[1], 0)
# the crowd jumps up and runs for the exits along their rows
for nm, tier, a, x, z, yw, h in CROWD_SEATS:
    tt_ = t + 0.08 * (int(nm[1:]) % 6)
    place(tt_, nm, *stand_on(tier, a)[:2], yw + 180, stand_on(tier, a)[2]); face(tt_, nm, 'scared')
    a2 = a + (25 if 180 < a < 270 else -25 if a >= 270 else 10)        # the north-east crowd runs east, away from the gate
    x2, z2, h2 = stand_on(tier, a2)
    walk(tt_ + 0.02, nm, x2, z2, 11.0, h=h2)
    a3 = a2 + (25 if 180 < a < 270 else -25 if a >= 270 else 10)
    x3, z3, h3 = stand_on(tier, a3)
    walk(tt_ + 0.02 + math.dist((x2, z2), stand_on(tier, a)[:2]) / 11.0, nm, x3, z3, 11.0, h=h3)
shot('S22 everyone ran (the stands empty in a panic, wide)', t, cam([-20.0, 15.0, -118.0], [10.0, 9.0, -150.0]),
     cam([-14.0, 13.0, -116.0], [10.0, 8.0, -150.0]), fov=(66, 60), ease='inout')
tm_ = W(i['ran'], 'Milo')
place(tm_ - 0.6, 'milo', 5.0, -140.6, 0); face(tm_ - 0.6, 'milo', 'scared')
walk(tm_ - 0.55, 'milo', 4.0, -136.5, 7.0, yaw=0)
ttr = W(i['ran'], 'tripped')
anim(ttr - 0.1, 'milo', 'trip', 30.0)
walk(ttr - 0.1, 'milo', 3.8, -135.6, 4.0, yaw=0)
fx(ttr + 0.15, 'thud'); kick(ttr + 0.15, 0.3, 0.3)
smoke(ttr + 0.2, [3.8, 0.4, -135.0], d=0.8, n=14, size=1.4, color=DUST)
face(ttr + 0.3, 'milo', 'cry')
shot('S22b ...except one little kid, Milo (running, small, the monster behind him)', tm_ - 0.6, cam([9.0, 3.0, -128.0], [4.0, 3.0, -140.0]),
     cam([8.6, 2.6, -126.6], [3.8, 2.6, -137.0]), fov=(54, 46), ease='linear')
shot("S22c ...who tripped and couldn't get up (low: Milo face down, the claw looming)", ttr + 0.3, cam([7.0, 1.0, -130.0], [3.0, 3.0, -145.0]),
     cam([6.6, 1.2, -131.0], [2.0, 5.0, -150.0]), fov=(58, 52), ease='drift', roll=[-4, -6])

# ================================================================ 22-23. Ren didn't think. He jumped down with his broom.
t = S(i['think'])
place(t, 'ren', RS[0], RS[1], RS[2], RS[3]); anim(t, 'ren', 'sit', 0.25)
place(t + 0.3, 'ren', *stand_on(2, 103.5)[:2], RS[2], stand_on(2, 103.5)[2])
face(t + 0.3, 'ren', 'angry'); fx(t + 0.3, 'heartbeat')
attach(t + 0.3, 'broom', 'ren', **BROOM_UP); anim(t + 0.3, 'ren', 'hold_low', 1.2, arms=True)
x2, z2, h2 = stand_on(2, 103.5)
shot("S23 Ren didn't think (he stands up, snap zoom on his face)", t, cam(front_cam(x2, z2, RS[2], 6.0, h2 + 5.0, 0.6), A('ren', 4.6)),
     cam(front_cam(x2, z2, RS[2], 4.2, h2 + 5.0, 0.3), A('ren', 4.6)), fov=(46, 32), ease='snap')
t = S(i['jump'])
x0_, z0_, h0_ = stand_on(0, 103.5)
walk(t, 'ren', x0_, z0_, 12.0, h=h0_)
tj = t + math.dist((x2, z2), (x0_, z0_)) / 12.0
LAND = (AX + math.sin(math.radians(103.5)) * 25.0, AZ + math.cos(math.radians(103.5)) * 25.0)
walk(tj, 'ren', *LAND, 9.0, h=0.0, arc=5.0)
tl = tj + math.dist((x0_, z0_), LAND) / 9.0
fx(tj, 'whoosh'); fx(tl, 'thud'); kick(tl, 0.6, 0.4); smoke(tl, [LAND[0], 0.5, LAND[1]], d=1.0, n=22, size=2.0, color=DUST)
REN_STAND = (2.6, -139.2)
walk(tl + 0.12, 'ren', *REN_STAND, 15.0)
tst = tl + 0.12 + math.dist(LAND, REN_STAND) / 15.0
turn(tst, 'ren', 0, d=0.2)
attach(tst, 'broom', 'ren', **BROOM_ARMOUT); anim(tst, 'ren', 'arms_out', S(i['opened'], 0.6) - tst, arms=True); face(tst, 'ren', 'angry')
shot('S24 he jumped down (over the wall, tracking with him)', t, cam([24.0, 10.0, -120.0], A('ren', 4.0)), cam([18.0, 6.0, -124.0], A('ren', 3.0)),
     fov=(58, 54), ease='linear')
tb2 = W(i['jump'], 'stood')
shot('S24b ...and stood between the monster and Milo (low, from behind Milo: Ren, the broom, the monster)', tb2 - 0.3, cam([9.0, 3.4, -144.6], [2.6, 4.4, -138.2]),
     cam([8.2, 3.2, -144.0], [2.6, 4.4, -138.2]), fov=(60, 54), ease='out')

# ================================================================ 24-27. the claw, eyes shut... the hit never came; the monster is gone
t = S(i['claw'])
limb(t + 0.05, 'mon', 'armR', [110, 0, 0], d=0.6, ease='out')
fx(t + 0.05, 'roar'); kick(t + 0.1, 0.8, 0.8)
shot('S25 the monster raised its claw (low behind Milo: Ren, arms spread, the claw rising over him)', t, cam([3.6, 1.1, -131.6], [1.6, 9.0, -152.0]),
     cam([3.4, 1.0, -132.4], [1.0, 12.0, -152.0]), fov=(66, 62), ease='out', roll=[2, 4])
tce = W(i['claw'], 'closed')
face(tce - 0.1, 'ren', 'brace'); fx(tce, 'heartbeat')                       # arms still spread wide, eyes screwed shut
shot('S25b ...and Ren closed his eyes, ready to be hit (Ren, close, braced)', tce - 0.2, cam(front_cam(*REN_STAND, 0, 3.6, 4.8, -0.5), A('ren', 4.6)),
     cam(front_cam(*REN_STAND, 0, 3.0, 4.8, -0.3), A('ren', 4.6)), fov=(44, 36), ease='drift')
t = S(i['never'])
TSW = t + 0.1                                     # the claw swings down...
limb(TSW, 'mon', 'armR', [40, 0, 0], d=0.16, ease='in')
TF = TSW + 0.12                                   # ...and a violet blast swallows everything
act(TF, 'fx', kind='burst', at=[REN_STAND[0] + 2.2, 4.2, REN_STAND[1] - 0.6], color=VIO, d=1.5, size=1.0, ground=0.25)   # a real light flares from his hand
act(TF, 'edgeglow', d=E(i['opened']) - TF + 0.6, amp=1.0, color=[118, 24, 196], dark=[8, 0, 22])   # violet smoke creeps in from the screen edges (user's reference)
fx(TF, 'magic'); fx(TF, 'whoosh'); kick(TF, 1.3, 0.9)
sparkle(TF, A('ren', 3.4), n=50, radius=3.0, color=VIO, d=0.9)
motes(TF + 0.1, A('ren', 3.0), n=50, radius=2.6, color=VIO, d=2.0, size=0.4)
TD = TF + 0.1                                                                   # the monster turns to ash from the front, and blows away
act(TD, 'disintegrate', prop='mon', d=4.0, dir=[0.12, 0.3, -1.0], wind=[-0.55, 0.45, -0.75], n=600, color=[0.07, 0.06, 0.075], amp=9.0, size=1.0)   # dark ash (linear colour: shows as charcoal grey)   # patchy, all over, like the snap
fx(TD + 0.05, 'dust')
GONE = TD + 4.2
hide(GONE, 'mon')
hide(TF + 0.12, 'rubble'); show(TF + 0.12, 'wall')
for pid, *_ in debris:
    hide(TF + 0.12, pid)
for k in range(len(centres)):
    hide(TF + 0.12, f'hex{k}')
for k in range(3):
    hide(TF + 0.12, f'arrow{k}')
fx(TD + 2.2, 'silence')
shot('S26 but the hit never came (side on: the claw comes down - a burst of violet light - the monster crumbles to ash)', t, cam([24.0, 7.0, -138.0], [1.0, 6.0, -148.0]),
     cam([21.6, 6.8, -139.2], [0.4, 6.4, -150.0]), fov=(60, 58), ease='inout')
t = S(i['opened'])
face(W(i['opened'], 'opened') - 0.05, 'ren', 'shock')
shot('S27 when he opened his eyes (Ren, close: the eyes snap open)', t, cam(front_cam(*REN_STAND, 0, 3.2, 4.8, 0.4), A('ren', 4.6)),
     cam(front_cam(*REN_STAND, 0, 3.0, 4.8, 0.3), A('ren', 4.6)), fov=(44, 40), ease='drift')
tgo = W(i['opened'], 'gone')
shot('S27b ...the monster was gone (over his shoulder: empty sand, the wall whole again)', tgo - 0.35, cam([6.0, 8.6, -130.0], [0.0, 2.6, -160.0]),
     cam([6.6, 9.4, -128.4], [0.0, 2.6, -160.0]), fov=(60, 56), ease='out')
fx(tgo, 'wind')
t = S(i['nobody'])
shot('S28 no body (the sand where it stood: smooth, no tracks)', t, cam([6.0, 3.0, -146.0], [0.0, 0.4, -156.0]), cam([5.0, 2.6, -147.0], [0.0, 0.4, -156.0]),
     fov=(52, 48), ease='drift')
tdu = W(i['nobody'], 'dust')
shot('S28b ...no dust (the wall: not a crack in it)', tdu - 0.05, cam([3.0, 5.0, -150.0], [0.0, 5.0, -161.0]), cam([1.8, 5.0, -151.0], [0.0, 5.0, -161.0]),
     fov=(52, 46), ease='drift')
tno = W(i['nobody'], 'nothing')
shot('S28c ...nothing (high above: Ren tiny in the empty arena)', tno - 0.05, cam([0.0, 40.0, -112.0], [2.6, 0.0, -140.0]), cam([0.0, 46.0, -108.0], [2.6, 0.0, -140.0]),
     fov=(56, 60), ease='out')

# ================================================================ 28-30. something burning on his hand: a mark, finally - unlike any Path
t = S(i['burning'])
place(t, 'ren', OFF[0], OFF[1], 0)
place(t, 'ren_marked', *REN_STAND, 0); face(t, 'ren_marked', 'brace')
pplace(t, 'broom', [REN_STAND[0] + 2.6, 0.34, REN_STAND[1] - 1.6], yaw=70, pitch=90)   # the broom drops from his hand
anim(t + 0.25, 'ren_marked', 'raise_mark', E(i['books']) - t)
fx(t + 0.1, 'burn')
motes(t + 0.1, {'actor': 'ren_marked', 'y': 4.6}, n=30, radius=0.5, color=VIO, d=2.4, size=0.32)
smoke(t + 0.2, {'actor': 'ren_marked', 'y': 4.6}, d=1.6, n=14, size=0.8, color=[0.55, 0.4, 0.75])
shot('S29 and something was burning on his hand (Ren raises it: violet smoke)', t, cam(front_cam(*REN_STAND, 0, 7.0, 5.2, 3.0), [4.2, 4.4, -140.4]),
     cam(front_cam(*REN_STAND, 0, 6.0, 5.0, 2.6), [4.2, 4.4, -140.4]), fov=(50, 44), ease='inout')
t = S(i['finally'])
face(t, 'ren_marked', 'shock')
sparkle(t + 0.1, {'actor': 'ren_marked', 'y': 4.6}, n=26, radius=0.6, color=VIO, d=0.8); fx(t + 0.1, 'sting')
act(S(i['burning']), 'edgeglow', d=E(i['finally']) - S(i['burning']), amp=0.8, color=[118, 24, 196], dark=[8, 0, 22])   # the burn: faint violet at the edges
# the mark faces the camera in front of him: the arm is raised up and out to his right (+X); forearm around (4.6, 6.9, -140.3)
shot('S30 a mark, finally (extreme close-up: the hooded eye, glowing violet)', t, cam([4.8, 4.3, -143.4], [4.8, 4.2, -140.75]), cam([4.8, 4.25, -142.5], [4.8, 4.2, -140.75]),
     fov=(36, 28), ease='drift')
t = S(i['books'])
shot("S31 but it didn't look like any Path in the books (the Book of Paths: six marks... and a question mark)", t,
     cam([X0 + 5.0, 9.8, 32.6], [X0 + 5.2, 5.6, 35.4]), cam([X0 + 6.8, 9.6, 32.8], [X0 + 6.8, 5.6, 35.4]), fov=(46, 42), ease='inout')
fx(t, 'flutter')

# ================================================================ 31. the teachers stared; Mr Sable went pale
t = S(i['stared'])
place(t, 'ren_marked', OFF[0], OFF[1], 0)
for w in ('t_ero', 't_hunt', 't_pres', 'sable'):
    face(t, w, 'shock')
shot('S32 the teachers stared (up at the teachers\' box, past the gate plaque)', t, cam([8.0, 18.6, -106.0], [0.0, 15.4, -94.0]), cam([6.6, 18.8, -105.0], [0.0, 15.4, -94.0]),
     fov=(52, 46), ease='inout')
tpl = W(i['stared'], 'pale')
SBL = (AX, AZ + 36.0, 12.8 - 0.2 - 1.5 * 1.06)
place(tpl - 0.1, 'sable', OFF[0], OFF[1], 0)
place(tpl - 0.1, 'sable_pale', SBL[0], SBL[1], 0, SBL[2]); anim(tpl - 0.1, 'sable_pale', 'sit', 30); face(tpl - 0.1, 'sable_pale', 'shock')
fx(tpl - 0.1, 'heartbeat')
tmr = W(i['stared'], 'Sable')
SB_HEAD = [AX, SBL[2] + 0.2 + 4.62 * 1.06, AZ + 36.0]
shot('S32b ...and Mr Sable, the headmaster, went pale (in the box: push in on him)', tmr - 0.15, cam([1.4, 16.6, -97.8], SB_HEAD),
     cam([0.9, 16.4, -96.9], SB_HEAD), fov=(46, 36), ease='in')

# ================================================================ 32-34. "What monster?" ... nobody remembered except Ren
t = S(i['okay'])
REN_K = (4.6, -134.6)
place(t, 'ren_marked', *REN_K, yaw_to(*REN_K, 3.8, -136.4)); anim(t, 'ren_marked', 'kneel', E(i['remember']) - t); face(t, 'ren_marked', 'sad')
place(t, 'milo', 3.6, -136.4, yaw_to(3.6, -136.4, *REN_K), -1.17); anim(t, 'milo', 'sit', E(i['same']) - t + 0.4); face(t, 'milo', 'smile')
tq2 = talk_spans[1][0]
face(tq2 - 0.6, 'milo', 'confused')
shot('S33 then Ren asked Milo if he was okay (Ren kneels by him)', t, cam([0.6, 4.8, -141.0], [4.1, 2.8, -135.5]), cam([1.2, 4.4, -140.2], [4.1, 2.8, -135.5]),
     fov=(50, 44), ease='inout')
shot('S33b ...and Milo just looked confused and said, "What monster?" (Milo, close)', W(i['okay'], 'Milo', 1) - 0.1,
     cam([-0.6, 3.2, -137.8], [3.6, 2.7, -136.4]), cam([-0.1, 3.1, -137.6], [3.6, 2.7, -136.4]), fov=(44, 38), ease='drift')
t = S(i['same'])
BACK = [('draven', -3.0, -128.0), ('archer', 8.0, -126.0), ('s_hunt2', 10.0, -131.0), ('pres', -6.0, -132.0), ('smash2', 0.0, -124.0), ('healer', 6.0, -122.0),
        ('smash1', -9.0, -126.0)]
for k, (who, x, z) in enumerate(BACK):
    place(t, who, x, z, yaw_to(x, z, *REN_K)); face(t, who, 'confused')
    anim(t + 0.1 * k, who, 'shrug' if k % 2 else 'headshake', E(i['same']) - t + 0.4, arms=True)
for who in ('draven', 'archer', 'pres'):
    act(t + 0.2, 'talk', actor=who, d=round(E(i['same']) - t - 0.2, 3))   # everyone says the same thing: their mouths move with the words
for nm, tier, a, x, z, yw, h in CROWD_SEATS:
    place(t, nm, x, z, yw, h); anim(t, nm, 'sit', 30); face(t, nm, 'confused')
shot('S34 everyone in the arena said the same thing (they gather round, shrugging)', t, cam([15.0, 8.4, -116.0], [1.0, 4.0, -131.0]),
     cam([13.0, 7.8, -115.0], [1.0, 4.0, -131.0]), fov=(60, 56), ease='inout', orbit=14)
t = S(i['remember'])
place(t, 'ren_marked', *REN_K, yaw_to(*REN_K, 3.8, -136.4), 0); face(t, 'ren_marked', 'scared')
anim(t, 'ren_marked', 'hold_low', E(i['remember']) - t + 0.3, arms=True)
shot('S35 nobody remembered the monster except Ren (slow push in, dolly zoom on his face)', t, cam(front_cam(*REN_K, yaw_to(*REN_K, 3.8, -136.4), 8.0, 5.0, 0.6), A('ren_marked', 4.6)),
     cam(front_cam(*REN_K, yaw_to(*REN_K, 3.8, -136.4), 3.6, 4.8, 0.3), A('ren_marked', 4.6)), fov=(26, 52), ease='inout')

# ================================================================ 35. the mark belonged to a Path that nobody was supposed to know... (cliffhanger)
t = S(i['end'])
YK = yaw_to(*REN_K, 3.8, -136.4)
anim(t, 'ren_marked', 'raise_mark', END - t)
face(t, 'ren_marked', 'scared')
motes(t, {'actor': 'ren_marked', 'y': 4.6}, n=40, radius=0.7, color=VIO, d=END - t, size=0.3)
fx(t, 'riser')
mx, mz = REN_K[0] + rgt(YK)[0] * 2.2 + fwd(YK)[0] * 0.55, REN_K[1] + rgt(YK)[1] * 2.2 + fwd(YK)[1] * 0.55   # the raised forearm's mark
MID = [(REN_K[0] + mx) / 2, 4.5, (REN_K[1] + mz) / 2]                         # between his face and his raised, glowing hand
shot('S36 and the mark on his hand belonged to a Path (low 3/4: Ren and his raised hand, slow push and orbit)', t,
     cam(front_cam(*REN_K, YK, 7.2, 3.0, 2.4), MID), cam(front_cam(*REN_K, YK, 5.6, 3.4, 1.4), MID), fov=(46, 40), ease='inout', orbit=10)
tnb = W(i['end'], 'nobody')
shot('S36b ...that nobody was supposed to know (Mr Sable in the box, pale, watching him)', tnb - 0.25, cam([-1.2, 16.6, -97.6], SB_HEAD),
     cam([-0.8, 16.5, -97.0], SB_HEAD), fov=(40, 32), ease='drift')
TEND = E(i['end']) + 0.1
act(TEND, 'fx', kind='burst', at=[mx + fwd(YK)[0] * 0.7, 4.2, mz + fwd(YK)[1] * 0.7], color=VIO, d=1.6, size=0.12, ground=0.25)   # small, just off his skin   # the mark flares with real light
act(TEND - 0.4, 'edgeglow', d=END - TEND + 0.4, amp=1.15, color=[118, 24, 196], dark=[8, 0, 22]); fx(TEND, 'sting'); kick(TEND, 0.6, 0.8)
shot('S36c (sting: on the mark as it flares, from above Milo)', TEND - 0.3, cam(front_cam(mx, mz, YK, 3.6, 6.2, 0.4), [mx, 4.2, mz]), cam(front_cam(mx, mz, YK, 2.8, 5.8, 0.2), [mx, 4.2, mz]),
     fov=(36, 30), ease='out')
sparkle(TEND, [mx, 4.2, mz], n=40, radius=1.0, color=VIO, d=1.2)

# ---------------------------------------------------------------- lip sync spans (the face moves with the words)
for who, (a, b) in zip(SPEAKERS, talk_spans):
    act(a - 0.05, 'talk', actor=who, d=round(b - a + 0.15, 3))

# ---------------------------------------------------------------- camera polish: nothing sits still
for s_ in shots:
    if isinstance(s_['to']['look'], dict) and 'actor' in s_['to']['look']:
        s_['fov'] = [max(s_['fov'][0], 26), max(s_['fov'][1], 24)]
for k, s_ in enumerate(sorted(shots, key=lambda q: q['t'])):
    if 'orbit' not in s_:
        s_['orbit'] = 6 if k % 2 else -6
    if 'hand' not in s_:
        s_['hand'] = 0.06                    # a constant handheld drift on every shot

# ---------------------------------------------------------------- small impact kicks the sound already makes
KICK = {'sting': (0.12, 0.35), 'twang': (0.06, 0.2), 'heartbeat': (0.08, 0.25), 'ding': (0.08, 0.3), 'magic': (0.15, 0.4)}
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
                a_['d'] = round(max(0.1, pt - a_['t'] - 0.02), 3)

# ---------------------------------------------------------------- assemble
shots.sort(key=lambda s: s['t'])
for k, s in enumerate(shots):
    nxt = shots[k + 1]['t'] if k + 1 < len(shots) else END
    s['d'] = round(max(0.3, nxt - s['t']), 3)

base = json.load(open(os.path.join(ROOT, 'stories', '03_last_words', 'story.json')))
look = dict(base['look'])
look.update(sunDir=[-0.35, 0.85, 0.45], grade='saturate(1.12) contrast(1.1)')
story = {
    'id': '08_series117_part1',
    'title': 'In This World, Everyone Is Born With a Mark... Except Him (Series 117, Part 1)',
    'duration': round(END, 2),
    'fps': 30,
    'map': 'academy',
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
