"""Build stories/11_call_tomorrow/story.json ("In This World, Your Phone Gets One Call From Tomorrow").

Timing comes straight from the real voice (vo_adam_1.4x_words.json, Adam at 1.4x); make.sh re-times it anyway (captions, lip-sync envelope).
Map: shared/maps/call_town.json (tools/gen_map_call.py: its docstring lists the key spots). Props: call_models.py.
usage: python3 stories/11_call_tomorrow/build_story.py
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
from layers import coat, ring, sleeves, vest, zip_edges   # noqa: E402

cast = json.load(open(os.path.join(HERE, 'cast_actors.json')))
NARR = open(os.path.join(HERE, 'narration.txt')).read().strip()
WORDS = json.load(open(os.path.join(HERE, 'vo_adam_1.4x_words.json')))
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

KEY = {'world', 'twelfth', 'birthday', 'phone', 'one', 'call', 'tomorrow', 'Tomorrow', 'midnight', 'you', 'older', 'boring', 'tuna', 'bus', 'chain', 'umbrella', 'dry',
       'never', 'twelve', 'Friday', 'cake', 'hat', 'Bea', 'buzzed', 'Unknown', 'Caller', 'speaker', 'voice', 'scared', 'dramatic', 'Dad', 'lock', 'twice', 'school', "Milo's",
       'Milo', 'sleeping', 'answer', 'nine', 'beeped', 'doorbell', 'camera', 'someone', 'key', 'inside', "that's", 'me', 'yellow', 'green', 'smile', 'smiled', 'text', 'Mom',
       'glad', 'sweetie', 'Pancakes', 'funny', 'next', 'own', 'Who', 'biked', 'light', 'window', 'family', 'son', 'lap', 'happy', 'exactly', 'turned', 'waiting', 'ear', 'ringing',
       'answered', 'whispering', 'understood', 'warning', 'house', 'wrong', 'really', 'clicked', 'Every', 'after', 'boy', 'face', 'waved', 'home', 'Go'}
RED = {'screaming', "Don't", 'dead', 'crying', 'snaps', 'not', 'dark', 'thing', 'become', 'place', 'goodbye', 'Run', 'shaking', "didn't"}
CYAN = set()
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


def tears(t, who, d):
    act(t, 'fx', kind='tears', at={'actor': who}, d=round(d, 3))


def attach(t, prop, who, bone='rhand', offset=(0, 0, 0), rot=(0, 0, 0), scale=None):
    Pp(t - 0.004, 'place', prop, pos=[3000, -50, 3000], yaw=0, pitch=0)       # forget how it lay on the table: its own turn would twist it in the hand
    kw = {'actor': who, 'bone': bone, 'offset': [round(v, 3) for v in offset], 'rot': list(rot)}
    if scale is not None:
        kw['scale'] = scale
    Pp(t, 'attach', prop, **kw)
    Pp(t, 'show', prop)


def kick(t, amp=0.3, d=0.35):
    act(t, 'camkick', amp=amp, d=d)



# ---- story 11 helpers
OFF = [3000, 3000]


def pose(t, who, d, ramp=0.3, **joints):
    """a hand-made pose (radians) layered on top of whatever the actor does: rSx / lSx arms forward-up, rSz / lSz out to the side, neckX nod, neckY turn, leanX"""
    act(t, 'anim', actor=who, name='pose', d=round(d, 3), pose=joints, ramp=ramp)


def ear(t, who, ph, d, ramp=0.25, x=0.78):
    """the phone held to the right ear for d seconds"""
    pose(t, who, d + 0.35, ramp, rSx=2.82, rSz=-0.2)
    attach(t + ramp * 0.6, ph, who, 'head', (x, -0.12, -0.1), (12, 90, 0))


def look_at_phone(t, who, ph, d, ramp=0.25, down=0.3):
    """the phone held up in front of the chest in the right hand, the eyes on it"""
    pose(t, who, d, ramp, rSx=1.3, rSz=-0.36, lSx=0.2, neckX=-down, neckY=-0.12)
    attach(t, ph, who, 'rhand', (-0.12, -0.42, -0.5), (62, 0, 180))


def glide(t, who, x, z, speed, yaw):
    """move without walking legs (riding a bike)"""
    act(t, 'walk', actor=who, to=[round(x, 3), round(z, 3)], speed=speed, yaw=yaw, arc=1e-6)


def off(t, *who):
    for w_ in who:
        place(t, w_, *OFF, 0)


def flat_insert(name, t, x, z, d0=2.7, d1=2.2, y=3.08, **kw):
    """looking down at a phone lying on the table (its top points away from the camera, which stands on the window side)"""
    shot(name, t, cam([x, y + d0 * 0.94, z + d0 * 0.42], [x, y, z + 0.03]), cam([x, y + d1 * 0.95, z + d1 * 0.38], [x, y, z + 0.03]), fov=(42, 40), **kw)


def hand_insert(name, t, ph, x, y, z, yaw, d0=2.55, d1=2.2, side=0.12, low=0.0, **kw):
    """a phone upright and close, filling the frame; yaw = the way its screen faces"""
    pplace(t, ph, [x, y, z], yaw=yaw)
    shot(name, t, cam(front_cam(x, z, yaw, d0, y + 0.12 - low, side=side), [x, y - low, z]), cam(front_cam(x, z, yaw, d1, y + 0.05 - low, side=side * 0.4), [x, y - low, z]), fov=(42, 40), **kw)


def cu(name, t, who, x, z, yaw, d0=5.4, d1=4.5, y=4.6, side=0.4, dy=0.2, fov=(42, 38), root=0.2, **kw):
    """a close-up from the front: y = head height in the world"""
    shot(name, t, cam(front_cam(x, z, yaw, d0, y + dy, side=side), A(who, y - root)), cam(front_cam(x, z, yaw, d1, y + dy * 0.6, side=side * 0.7), A(who, y - root)), fov=fov, **kw)


def rumble(t, d, amp=0.05, every=0.16):
    n = int(d / every)
    for q in range(n):
        kick(t + q * every, amp, 0.15)


def edge(t, d, color=(200, 30, 40), dark=(30, 0, 6), amp=0.8):
    act(t, 'edgeglow', d=round(d, 3), color=list(color), dark=list(dark), amp=amp)


# ---------------------------------------------------------------- places (see tools/gen_map_call.py)
X1, SX = 600.0, -235.0
REN_P, MOM_P, DAD_P = (-3.0, -39.4), (-6.5, -41.4), (0.5, -41.4)            # the party: standing behind the table
BEA_CH, SEAT_R, SEAT_MOM, SEAT_DAD = (3.0, -35.5), (-5.0, -39.2), (-9.0, -35.5), (3.0, -35.5)
PH = (-5.15, -36.35)                                                       # the phone lying on the table
RUG_R, RUG_M = (598.0, -2.2), (602.0, -2.2)                                 # the boys on Milo's rug, facing the tablet
H_SEAT = {'ren': -0.39, 'double': -0.39, 'mom': -0.39, 'dad': -0.51, 'bea': 0.17}
H_FLOOR = {'ren': -1.42, 'milo': -1.28}
WIN_IN = (-4.1, -29.4)                                                     # right behind the kitchen window
WIN_OUT = (-3.2, -20.8)                                                    # Ren on the lawn outside it
BELL = [-22.95, 4.75, -26.45]
KDAY = 'nightin'

# ---------------------------------------------------------------- actors
actors = {k_: copy.deepcopy(v) for k_, v in cast.items()}


def kid(name, skin, fstyle, hair, hc, hoodie, tee, pants, shoes, scale, hat=None):
    d_ = {'name': name, 'skin': list(skin), 'faceStyle': fstyle, 'face': 'smile', 'hair': hair, 'hairColor': list(hc), 'shirt': {'style': 'long', 'color': list(tee)},
          'pants': {'style': 'jeans', 'color': list(pants)}, 'shoes': list(shoes), 'num': None, 'scale': scale, 'armSpread': 0.12}
    if hat:
        d_['hatColor'] = list(hat)
    dk = [max(0, q - 30) for q in hoodie]
    d_['layers'] = coat(list(hoodie), length=1.9, open_w=0.36) + zip_edges([240, 240, 240], 0.36) + sleeves(list(hoodie), 1.8, cuff=dk, cuff_h=0.2) + [ring(leg, list(shoes), -0.79, h=0.45, grow=0.1) for leg in ('rleg', 'lleg')]
    return d_


actors['k1'] = kid('Kid 1', (238, 200, 168), 'mia', 'quiff', (214, 170, 90), (90, 60, 170), (250, 220, 90), (60, 76, 120), (240, 240, 240), 0.9)
actors['k2'] = kid('Kid 2', (150, 100, 70), 'lady', 'curtain_waves', (34, 26, 24), (230, 90, 130), (250, 250, 250), (44, 48, 70), (60, 60, 70), 0.9, hat=(250, 200, 60))
actors['k3'] = kid('Kid 3', (206, 156, 116), 'leo9', 'twists', (92, 56, 34), (50, 140, 150), (240, 130, 60), (70, 84, 110), (200, 50, 50), 0.92)
actors['k4'] = kid('Kid 4', (246, 214, 190), 'sparkle', 'bow_bunches', (196, 84, 40), (110, 180, 90), (255, 240, 200), (80, 70, 120), (240, 130, 170), 0.8, hat=(70, 170, 240))
for k_, a in actors.items():
    a['start'] = OFF + [0]

# ---------------------------------------------------------------- props
props = {}
BLUE, PURP = {'main': [60, 130, 230]}, {'main': [170, 120, 220]}


def prop(pid, m, scale=1.0, colors=None):
    props[pid] = {'model': m, 'pos': [3000, -50, 3000], 'yaw': 0, 'scale': scale, 'visible': False}
    if colors:
        props[pid]['colors'] = colors


prop('ph', 'phone_lock', colors=BLUE); prop('ph2', 'phone_talk', colors=BLUE); prop('dph', 'phone_mom', colors=BLUE); prop('mph', 'phone_mom', colors=PURP)
prop('ins', 'phone_text', colors=BLUE)
for q, c in enumerate(((240, 90, 60), (250, 250, 250), (90, 200, 140), (250, 200, 60))):
    prop(f'kph{q + 1}', 'phone_talk', colors={'main': list(c)})
prop('daph', 'phone_talk', colors={'main': [40, 44, 52]})
for pid, m, sc in (('cake', 'phone_cake', 0.7), ('hat', 'party_hat', 1.0), ('banner', 'banner', 0.56), ('num', 'num_balloons', 1.0), ('bal', 'balloons', 1.0), ('gifts', 'presents', 1.0),
                   ('stack', 'pancakes', 1.0), ('syrup', 'syrup', 1.0), ('pl1', 'pancake_plate', 1.0), ('pl2', 'pancake_plate', 1.0), ('pl3', 'pancake_plate', 1.0), ('pl4', 'pancake_plate', 1.0), ('j1', 'juice', 1.0),
                   ('ldoor', 'lock_door', 1.0), ('hdoor', 'house_door', 1.0), ('bell', 'doorbell_cam', 1.0), ('mat', 'doormat', 1.0), ('key', 'house_key', 1.0), ('tuna', 'tuna', 1.0), ('bus', 'city_bus', 1.0),
                   ('tab', 'tablet_off', 1.0), ('pop', 'popcorn', 0.7), ('can', 'soda_can', 1.0), ('bag', 'school_bag_noStraps', 1.0)):
    prop(pid, m, sc)
props['can']['colors'] = {'main': [226, 60, 60]}
prop('umb', 'umbrella_open', 1.0, {'main': [250, 200, 50], 'accent': [40, 60, 130]})
prop('dbike', 'kid_bike', 1.0, {'main': [60, 96, 78], 'accent': [120, 78, 50]})
prop('rbike', 'kid_bike', 1.0, {'main': [60, 130, 230], 'accent': [30, 30, 34]}); prop('mbike', 'kid_bike', 1.0, {'main': [240, 120, 40], 'accent': [30, 30, 34]})
PARTY = {'cake': ([-3, 3.0, -35.3], 0), 'banner': ([-3, 9.5, -43.0], 180), 'num': ([-12.5, 0.2, -38.5], 180), 'bal': ([5.0, 0.2, -40.4], 0), 'gifts': ([-11.4, 0.2, -31.2], 200)}
DINNER = {'stack': ([-1.0, 3.0, -34.9], 0), 'syrup': ([-2.9, 3.0, -34.7], 0), 'pl1': ([-5.0, 3.0, -36.45], 180), 'pl3': ([-6.6, 3.0, -35.2], 270), 'pl4': ([1.0, 3.0, -35.8], 90), 'j1': ([-6.6, 3.0, -37.2], 0)}


def lay(t, sett):
    for pid, (pos, yw) in {**PARTY, **DINNER}.items():
        if pid in sett:
            pplace(t, pid, pos, yaw=yw)
        else:
            hide(t, pid)


def family_party(t, wide=True):
    place(t, 'ren', *REN_P, 180); place(t, 'mom', *MOM_P, 172); place(t, 'dad', *DAD_P, 188)
    place(t, 'bea', *BEA_CH, 112, h=H_SEAT['bea']); anim(t, 'bea', 'sit', 60)
    attach(t, 'hat', 'dad', 'head', (0, 0.94, 0.06))


def family_dinner(t, double=True):
    place(t, 'mom', *SEAT_MOM, 285, h=H_SEAT['mom']); place(t, 'dad', *SEAT_DAD, 75, h=H_SEAT['dad']); place(t, 'bea', -3.95, -38.3, 172, h=0.62)
    if double:
        place(t, 'double', *SEAT_R, 180, h=H_SEAT['double'])
    for w_ in ('mom', 'dad', 'bea') + (('double',) if double else ()):
        anim(t, w_, 'sit', 40)


# ---------------------------------------------------------------- dialogue (lip sync): who says each quoted line, in order (None = a voice on a phone, or a written text)
SPEAKERS = [None, None, None, None, None, 'milo', None, 'ren', 'mom', 'double', None, 'double']
talk_spans, q_start = [], None
for k_, (si, w, tt) in enumerate(word_t):
    if q_start is None and w.startswith('"'):
        q_start = tt
    if q_start is not None and w.endswith('"') and (not w.startswith('"') or w.count('"') >= 2) or q_start is not None and w.endswith('",'):
        talk_spans.append((q_start, WORDS[k_]['end'] + 0.1))
        q_start = None
assert len(talk_spans) == len(SPEAKERS), (len(talk_spans), talk_spans)

# ================================================================ THE PLAN
light(0, 'nightin')
pplace(0, 'ldoor', [-24.1, 0.2, -27.3], yaw=180); pplace(0, 'bell', [-22.95, 4.4, -26.75], yaw=180); pplace(0, 'mat', [-26, 0.24, -25.0], yaw=180)

# ---------------------------------------------------------------- 0. HOOK: midnight, twelve candles, a phone that rings
t = S(0)
lay(t, PARTY); family_party(t)
for w_ in ('ren', 'mom', 'dad', 'bea'):
    face(t, w_, 'smile')
shot('S01 in this world, on your twelfth birthday (over the candles of the phone cake, push in on Ren)', t,
     cam([-3.0, 6.2, -30.6], [-3.0, 4.4, -38.6]), cam([-3.0, 5.6, -33.2], [-3.0, 4.6, -39.0]), fov=(58, 50), ease='in')
tp = W(0, 'your', 1)
pplace(t, 'ph', [PH[0], 3.08, PH[1]], yaw=180, pitch=90); model(tp - 0.05, 'ph', 'phone_call')
fx(tp, 'buzz'); fx(tp + 0.1, 'ring'); rumble(tp, 0.8, 0.035)
flat_insert('S01b your phone gets one call from tomorrow (snap down onto the ringing phone: Unknown Caller: Tomorrow)', tp - 0.05, *PH, d0=3.3, d1=2.1, ease='snap')

# ---------------------------------------------------------------- 1. at exactly midnight it rings, the voice on the other end is you, one day older
t = S(1)
fx(t, 'chime'); fx(t, 'tick')
shot('S02 at exactly midnight (the kitchen clock, both hands on twelve)', t, cam([1.6, 7.8, -34.8], [7.0, 8.4, -34.0]), cam([3.2, 8.2, -34.3], [7.0, 8.4, -34.0]), fov=(44, 38), ease='in')
tr = W(1, 'rings') if False else W(1, 'and')
model(tr, 'ph', 'phone_talk')
face(tr, 'ren', 'neutral'); ear(tr - 0.05, 'ren', 'ph', W(1, 'you') - tr + 0.05, ramp=0.05)
off(tr, 'mom', 'dad')
cu('S03 and the voice on the other end (Ren at the table, the phone at his ear)', tr, 'ren', *REN_P, 180, d0=6.6, d1=5.4, y=4.8, side=0.5, fov=(44, 40), ease='inout')
ty = W(1, 'you')
light(ty, 'day'); place(ty, 'ren', -15.0, -10.6, 180); face(ty, 'ren', 'happy'); model(ty, 'ph', 'phone_mom')
ear(ty, 'ren', 'ph', E(1) - ty, ramp=0.05); fx(ty, 'whoosh')
cu('S04 ...is you, one day older (match cut: the same Ren, the same phone, in tomorrow\'s sunshine)', ty, 'ren', -15.0, -10.6, 180, d0=6.6, d1=7.8, y=4.7, side=0.3, fov=(42, 46), ease='out')
pose(ty + 0.5, 'ren', 1.2, 0.2, lSz=-2.6)

# ---------------------------------------------------------------- 2. the calls are always boring
t = S(2)
off(t, 'ren', 'bea'); hide(t, 'ph'); hide(t, 'hat')
KS = {'k1': (SX, -13.4), 'k2': (SX - 4.1, -13.0), 'k3': (SX + 4.1, -13.0)}
for q, k_ in enumerate(('k1', 'k2', 'k3')):
    place(t, k_, *KS[k_], 180); face(t, k_, ['sleep', 'neutral', 'sleep'][q]); ear(t, k_, f'kph{q + 1}', E(2) - t + 0.2, ramp=0.05, x=0.84)
fx(t + 0.1, 'snore')
shot('S05 the calls are always boring (three kids outside the school, phones at their ears, falling asleep)', t,
     cam([SX, 5.6, 1.8], [SX, 4.2, -13.2]), cam([SX, 5.2, -0.4], [SX, 4.2, -13.2]), fov=(56, 54), ease='inout')

# ---------------------------------------------------------------- 3. Mom's call: don't eat the tuna
t = S(3)
light(t, KDAY); lay(t, {})
off(t, 'k1', 'k2', 'k3')
for q in (1, 2, 3):
    hide(t, f'kph{q}')
place(t, 'mom', *SEAT_R, 180, h=H_SEAT['mom']); anim(t, 'mom', 'sit', E(3) - t); face(t, 'mom', 'smile'); ear(t, 'mom', 'mph', E(3) - t, ramp=0.05, x=0.95)
pplace(t, 'tuna', [-5.0, 3.0, -36.6], yaw=180)
shot('S06 my mom\'s said (Mom at the table with her phone, a tuna sandwich in front of her)', t,
     cam([-3.2, 6.0, -30.6], [-5.0, 4.0, -38.4]), cam([-3.6, 5.6, -31.8], [-5.0, 4.0, -38.2]), fov=(52, 48), ease='inout')
tq = W(3, "Don't")
face(tq, 'mom', 'shock'); fx(tq, 'womp')
smoke(tq, [-4.2, 3.9, -36.6], d=1.2, n=8, size=0.6, color=[0.45, 0.8, 0.25])
shot('S07 "Don\'t eat the tuna." (snap down to the sandwich, a green whiff rising, Mom staring at it)', tq - 0.04,
     cam([-3.4, 4.7, -32.6], [-4.8, 3.7, -37.2]), cam([-3.9, 4.4, -33.4], [-4.8, 3.6, -37.2]), fov=(50, 46), ease='snap')

# ---------------------------------------------------------------- 4. Dad's call: take the bus, your bike chain snaps
t = S(4)
light(t, 'softday'); off(t, 'mom'); hide(t, 'mph'); hide(t, 'tuna')
place(t, 'dad', -78.6, 9.9, yaw_to(-78.6, 9.9, -67.0, 5.6)); face(t, 'dad', 'smile'); ear(t, 'dad', 'daph', 1.6, ramp=0.05)
pplace(t, 'bus', [-122.0, 0.1, 4.2], yaw=270); pmove(t, 'bus', [-99.0, 0.1, 4.2], 1.6, ease='out'); fx(t, 'bus')
shot('S08 my dad\'s said, "Take the bus" (Dad at the stop, phone at his ear, the bus pulling in)', t,
     cam([-65.4, 5.8, 5.0], [-80.0, 4.5, 8.0]), cam([-66.8, 5.5, 5.2], [-80.0, 4.5, 8.0]), fov=(60, 58), ease='inout')
tb = W(4, 'your')
place(tb, 'dad', -35.0, -15.6, 90); pose(tb, 'dad', 2.0, 0.05, neckX=-0.12, rSx=0.7, lSx=0.7); face(tb, 'dad', 'neutral'); hide(tb, 'daph'); hide(tb, 'bus')
ts_ = W(4, 'snaps') if True else 0
pplace(tb, 'dbike', [-38.4, 0.2, -15.6], yaw=180); limb(tb, 'dbike', 'crank', [-500, 0, 0], d=ts_ - tb + 0.02, ease='linear'); limb(tb, 'dbike', 'wheelB', [-900, 0, 0], d=ts_ - tb + 0.02, ease='linear')
model(ts_, 'dbike', 'snapped_bike'); fx(ts_, 'chainsnap'); kick(ts_, 0.16, 0.3); face(ts_, 'dad', 'shock')
shot('S09 "...your bike chain snaps." (low beside the driveway: the chain lets go and pours onto the ground)', tb - 0.04,
     cam([-46.0, 3.6, -19.4], [-37.8, 2.9, -16.0]), cam([-43.2, 2.0, -18.2], [-38.5, 1.3, -16.9]), fov=(54, 46), ease='inout')

# ---------------------------------------------------------------- 5. Milo's call: bring an umbrella; he still brags about staying dry
t = S(5)
light(t, 'rainy'); off(t, 'dad'); hide(t, 'dbike')
ta = W(5, 'and')
MX, MZ = 120.0, -10.6
act(t, 'fx', kind='rain', at=[MX, 0.2, -9.6], d=round(ta - t, 3), size=[34, 19], h=17, n=1500); fx(t, 'rain')
place(t, 'milo', MX, MZ, 180); face(t, 'milo', 'happy'); pose(t, 'milo', ta - t, 0.05, rSx=1.0, rSz=-0.2)
attach(t, 'umb', 'milo', 'rhand', (0, 0, 0)); actions[-2]['upright'] = True
place(t, 'k1', MX + 12.0, -14.6, 90); walk(t + 0.05, 'k1', MX - 14.0, -14.6, 11.0); face(t, 'k1', 'sad'); pose(t, 'k1', 3.0, 0.05, rSx=2.9, lSx=2.9, rSz=-0.3, lSz=0.3)
place(t, 'k4', MX - 13.0, -18.0, 270); walk(t + 0.1, 'k4', MX + 13.0, -18.0, 10.0); face(t, 'k4', 'shock'); pose(t, 'k4', 3.0, 0.05, rSx=2.9, lSx=2.9, rSz=-0.3, lSz=0.3)
shot('S10 my best friend Milo\'s just said, "Bring an umbrella" (Milo grinning and dry in a downpour while soaked kids run past)', t,
     cam([MX + 1.6, 5.0, 2.6], [MX, 4.9, MZ]), cam([MX + 0.8, 5.0, -0.2], [MX, 5.0, MZ]), fov=(58, 54), ease='inout')
light(ta, 'nightin'); off(ta, 'k1', 'k4'); hide(ta, 'umb')
place(ta, 'milo', X1 - 11.0, 1.1, 282); face(ta, 'milo', 'smug'); pose(ta + 0.1, 'milo', E(5) - ta + 0.5, 0.3, lSz=-1.45, lSx=0.2, neckX=0.1, rSz=0.5, rSx=-0.2)
fx(ta + 0.25, 'ding'); sparkle(ta + 0.3, [X1 - 12.6, 6.8, -2.0], n=22, radius=1.3, color=[1, 0.9, 0.5])
shot('S11 and he still brags about staying dry (his umbrella in a glass case with a gold plaque, Milo showing it off)', ta - 0.04,
     cam([X1 - 1.2, 6.2, -1.6], [X1 - 12.0, 5.4, -0.1]), cam([X1 - 2.2, 5.9, -1.2], [X1 - 12.0, 5.4, -0.1]), fov=(58, 55), ease='inout')

# ---------------------------------------------------------------- 6. everybody listens to their call, because the call is never wrong
t = S(6)
light(t, 'day'); off(t, 'milo')
ROW = {'k1': (SX - 4.0, -13.4), 'ren': (SX, -13.0), 'k2': (SX + 4.0, -13.4), 'k3': (SX - 2.1, -17.0), 'k4': (SX + 2.1, -17.0)}
hp = W(6, 'because') - t
for q, (k_, (x, z)) in enumerate(ROW.items()):
    place(t, k_, x, z, 180, h=0.0); face(t, k_, 'neutral')
    ear(t, k_, {'k1': 'kph1', 'ren': 'ph2', 'k2': 'kph2', 'k3': 'kph3', 'k4': 'kph4'}[k_], E(6) - t + 0.4, ramp=0.05, x=0.84 if k_ != 'ren' else 0.78)
    for r_ in range(3):
        pose(t + 0.3 + r_ * 0.62, k_, 0.22, 0.14, neckX=-0.26)
shot('S12 everybody listens to their call (a crowd on the school path, all on their phones, all nodding together)', t,
     cam([SX + 3.0, 7.2, 0.6], [SX, 4.0, -13.8]), cam([SX + 1.0, 6.2, -2.0], [SX, 4.2, -13.8]), fov=(62, 58), ease='inout')
tw = W(6, 'because')
face(tw, 'ren', 'smile')
cu('S13 because the call is never wrong (push in on Ren in the middle)', tw, 'ren', SX, -13.0, 180, d0=7.2, d1=5.0, y=4.8, side=0.3, fov=(46, 40), ease='in')

# ---------------------------------------------------------------- 7-8. I turned twelve last Friday: the party
t = S(7)
light(t, 'nightin'); off(t, 'k1', 'k2', 'k3', 'k4', 'ren')
for q in range(1, 5):
    hide(t, f'kph{q}')
hide(t, 'ph2')
lay(t, PARTY); family_party(t); hide(t, 'ph')
for w_ in ('ren', 'mom', 'dad', 'bea'):
    face(t, w_, 'happy')
anim(t, 'ren', 'cheer', 1.3); anim(t + 0.1, 'mom', 'cheer', 1.0); fx(t, 'cheer'); fx(t + 0.1, 'pop')
sparkle(t + 0.1, [-3.0, 7.0, -38.0], n=30, radius=3.0, color=[1, 0.8, 0.4])
shot('S14 I turned twelve last Friday (the whole kitchen: banner, balloons, cake, everyone cheering)', t,
     cam([-3.0, 7.4, -28.1], [-3.0, 5.2, -39.0]), cam([-3.0, 6.8, -29.6], [-3.0, 5.0, -39.0]), fov=(80, 74), ease='out')
t = S(8)
shot('S15 Mom baked a cake shaped like a phone (gliding over the phone cake: the 12, the app icons, the candles)', t,
     cam([-1.4, 6.5, -31.9], [-3.0, 3.7, -35.2]), cam([-3.4, 6.9, -32.4], [-3.0, 3.8, -35.4]), fov=(50, 46), ease='inout')
td = W(8, 'Dad')
face(td, 'dad', 'smile'); pose(td + 0.3, 'dad', 1.0, 0.2, rSx=2.3, rSz=-0.1); fx(td + 0.35, 'pop')
cu('S16 Dad wore a party hat (Dad, very serious under a tiny striped hat)', td, 'dad', *DAD_P, 188, d0=7.0, d1=6.0, y=5.5, side=0.3, fov=(46, 42), ease='inout')
tm = W(8, 'and')
anim(tm + 0.3, 'bea', 'cheer', 1.6, arms=True); face(tm, 'bea', 'happy')
cu('S17 and my little sister Bea stayed up to watch me get mine (Bea bouncing in her chair)', tm, 'bea', *BEA_CH, 126, d0=6.4, d1=4.8, y=3.65, side=0.2, fov=(46, 40), root=0.37, ease='inout')

# ---------------------------------------------------------------- 9-11. at midnight my phone buzzed
t = S(9)
pplace(t, 'ph', [PH[0], 3.08, PH[1]], yaw=180, pitch=90); model(t, 'ph', 'phone_lock')
tz = W(9, 'buzzed')
model(tz, 'ph', 'phone_call'); fx(tz, 'buzz'); fx(tz + 0.1, 'ring'); fx(t, 'chime'); rumble(tz, 0.8, 0.03)
face(tz + 0.1, 'ren', 'shock'); pose(t, 'ren', 3.0, 0.3, neckX=-0.35, neckY=-0.35)
for q in range(7):
    pmove(tz + q * 0.09, 'ph', [PH[0] + (0.03 if q % 2 else -0.03), 3.08, PH[1]], 0.08, yaw=180 + (3 if q % 2 else -3), pitch=90)
shot('S18 at midnight, my phone buzzed (the phone by the cake lights up and shivers across the wood, Ren above it)', t,
     cam([-6.4, 5.6, -31.6], [-4.4, 3.9, -37.6]), cam([-6.0, 5.2, -32.8], [-4.6, 3.8, -37.4]), fov=(54, 50), ease='inout')
t = S(10)
fx(t + 0.2, 'ring'); fx(t + 0.1, 'buzz'); fx(t + 1.6, 'buzz'); rumble(t, 0.7, 0.025)
flat_insert('S19 the screen said, "Unknown Caller: Tomorrow." (straight down onto the glowing screen)', t, *PH, d0=2.9, d1=2.05, ease='in')
t = S(11)
model(t + 0.35, 'ph', 'phone_talk'); fx(t + 0.35, 'pop')
pose(t, 'ren', 1.7, 0.2, rSx=1.05, rSz=0.1, neckX=-0.35)
for w_ in ('mom', 'dad', 'bea', 'ren'):
    face(t, w_, 'neutral')
pose(t + 0.2, 'mom', 9.0, 0.5, neckX=-0.25, neckY=-0.5, leanX=-0.12); pose(t + 0.2, 'dad', 9.0, 0.5, neckX=-0.25, neckY=0.5, leanX=-0.12)
shot('S20 I put it on speaker so everyone could hear (all of them leaning in over the phone)', t,
     cam([-3.0, 7.0, -28.6], [-3.0, 4.4, -38.8]), cam([-3.0, 6.4, -29.8], [-3.0, 4.4, -38.8]), fov=(74, 70), ease='inout')

# ---------------------------------------------------------------- 12-15. it was my voice, but it was screaming
t = S(12)
ts_ = W(12, 'screaming')
face(ts_ - 0.1, 'ren', 'scared'); edge(ts_ - 0.2, 5.3, amp=0.85); fx(ts_ - 0.1, 'static'); fx(ts_, 'sting')
cu('S21 it was my voice, but it was screaming (Ren\'s face as it hits him)', t, 'ren', *REN_P, 180, d0=6.6, d1=4.4, y=4.75, side=-0.3, fov=(46, 38), ease='in')
kick(ts_, 0.2, 0.5)
t = S(13)
fx(t, 'buzz'); fx(t + 0.2, 'static'); rumble(t, 1.0, 0.09, 0.12)
flat_insert('S22 "Don\'t go home tomorrow!" (the phone, the sound wave jumping, the whole table shaking)', t - 0.04, *PH, d0=2.6, d1=2.0, ease='snap')
t = S(14)
for w_ in ('mom', 'dad', 'bea'):
    face(t, w_, 'scared')
fx(t, 'static')
shot('S23 "Whatever happens..." (Mom and Dad, frozen)', t, cam([1.2, 5.8, -34.6], A('dad', 4.9)), cam([1.0, 5.7, -35.6], A('dad', 4.9)), fov=(50, 46), ease='in')
tn = W(14, 'do')
cu('S24 "...do not come home!" (snap into Ren\'s eyes)', tn - 0.04, 'ren', *REN_P, 180, d0=5.6, d1=3.5, y=4.8, side=0.0, fov=(44, 34), ease='snap', roll=(0, 5))
kick(tn, 0.22, 0.5); rumble(tn, 1.0, 0.07, 0.12)
t = S(15)
tx = W(15, 'dead')
model(tx - 0.12, 'ph', 'phone_ended'); fx(tx - 0.1, 'hangup')
flat_insert('S25 then the line went dead (the screen: Call ended)', t, *PH, d0=2.3, d1=2.7, ease='out')

# ---------------------------------------------------------------- 16-19. Bea cries, Mom laughs too loud
t = S(16)
face(t, 'bea', 'cry'); tears(t, 'bea', E(17) - t); anim(t, 'bea', 'sob', E(16) - t, arms=True)
cu('S26 Bea started crying', t, 'bea', *BEA_CH, 126, d0=5.8, d1=4.6, y=3.65, side=0.2, fov=(44, 40), root=0.37, ease='in')
t = S(17)
place(t, 'bea', -0.2, -39.1, 112, h=1.62); face(t, 'bea', 'sad'); off(t, 'dad'); hide(t, 'hat')
turn(t + 0.1, 'ren', 232, d=0.4); face(t, 'ren', 'neutral'); pose(t + 0.2, 'bea', 1.8, 0.3, rSx=1.0, lSx=1.0)
shot('S27 she asked if future me sounded scared (Bea up on her chair, looking right at him)', t,
     cam([-4.4, 6.3, -31.4], [-1.8, 4.7, -39.2]), cam([-4.0, 6.0, -32.4], [-1.8, 4.7, -39.2]), fov=(48, 46), ease='inout')
t = S(18)
off(t, 'bea'); face(t, 'ren', 'smile'); anim(t, 'ren', 'headshake', 0.6, arms=True)
cu('S28 I said no (a quick, bad lie)', t - 0.04, 'ren', *REN_P, 215, d0=4.8, d1=4.3, y=4.75, side=0.2, fov=(42, 40), ease='snap')
t = S(19)
off(t, 'bea'); turn(t, 'ren', 180, 0.1)
face(t, 'mom', 'laugh'); anim(t, 'mom', 'laugh', 1.7); fx(t, 'laugh')
tl = W(19, 'just')
face(tl, 'mom', 'smile'); face(tl + 0.75, 'mom', 'scared')
cu('S29 Mom laughed way too loud and said future me was just being dramatic (her smile drops at the end)', t, 'mom', *MOM_P, 172, d0=7.0, d1=4.8, y=4.75, side=-0.4, fov=(48, 40), ease='inout')

# ---------------------------------------------------------------- 20. that night, Dad checked every lock twice
t = S(20)
off(t, 'ren', 'mom'); hide(t, 'ph'); lay(t, {})
place(t, 'dad', -25.7, -30.0, 180); face(t, 'dad', 'scared')
tk = W(20, 'every')
pose(t, 'dad', E(20) - t, 0.2, rSx=1.75, rSz=0.02, neckX=0.02, neckY=-0.45)
for q in range(3):
    limb(t + 0.5 + q * 0.32, 'ldoor', f'lock{q + 1}', [0, 0, 90], d=0.18); fx(t + 0.5 + q * 0.32, 'deadbolt')
DAD_CAM = (cam([-30.9, 6.0, -34.4], [-26.3, 4.8, -29.0]), cam([-30.8, 5.9, -33.7], [-26.4, 4.8, -28.9]))
shot('S30 but that night, Dad (at the front door in the dim hall, his hand on the bolts)', t, *DAD_CAM, fov=(64, 60), ease='inout')
for q in range(4):
    limb(tk + q * 0.27, 'ldoor', f'lock{4 - q}', [0, 0, 0 if q else 90], d=0.14); fx(tk + q * 0.27, 'deadbolt')
    limb(tk + 1.0 + q * 0.12, 'ldoor', f'lock{4 - q}', [0, 0, 90], d=0.1)
pose(tk, 'dad', 1.6, 0.2, rSx=1.95)
shot('S31 ...checked every lock twice (close on the row of locks turning)', tk - 0.04, cam([-29.0, 5.6, -31.4], [-27.3, 5.1, -27.6]), cam([-28.6, 5.5, -30.8], [-27.3, 5.1, -27.6]), fov=(46, 42), ease='inout')

# ---------------------------------------------------------------- 21-23. the next day after school, straight to Milo's
t = S(21)
light(t, 'day'); off(t, 'dad')
place(t, 'ren', SX, -21.0, 180); walk(t, 'ren', SX, -11.0, 6.4); face(t, 'ren', 'neutral'); attach(t, 'bag', 'ren', 'back', (0, 0.04, 0.02))
place(t, 'k1', SX - 5.0, -20.0, 200); walk(t, 'k1', SX - 9.0, -11.0, 5.0); face(t, 'k1', 'happy'); place(t, 'k4', SX + 5.2, -19.6, 160); walk(t, 'k4', SX + 9.0, -11.0, 5.0); face(t, 'k4', 'happy')
fx(t, 'ding')
shot('S32 the next day after school (Ren walking out of the red doors with his backpack)', t,
     cam([SX + 1.6, 5.0, -5.0], [SX, 5.4, -20.0]), cam([SX + 1.0, 5.0, -3.0], [SX, 5.0, -18.0]), fov=(62, 60), ease='linear')
tg = W(21, 'I')
off(tg, 'k1', 'k4')
place(tg, 'ren', 122.0, -11.0, 0); walk(tg, 'ren', 122.0, -18.6, 5.4); attach(tg, 'bag', 'ren', 'back', (0, 0.04, 0.02))
place(tg, 'milo', 122.0, -24.4, 180, h=0.62); face(tg, 'milo', 'happy'); anim(tg, 'milo', 'wave', 2.0)
shot('S33 I went straight to Milo\'s (up the path to the green house, Milo waving on the step)', tg - 0.04,
     cam([128.6, 6.8, -2.2], [122.4, 4.6, -20.0]), cam([126.0, 6.0, -7.0], [122.4, 4.6, -22.6]), fov=(60, 56), ease='inout')
t = S(22)
light(t, 'nightin'); hide(t, 'bag')
place(t, 'ren', *RUG_R, 184, h=H_FLOOR['ren']) if False else None


def boys(t, d, fr='neutral', fm='neutral'):
    """Ren and Milo sitting on the rug in front of the tablet (it stands at z 1.2 and faces them)"""
    place(t, 'ren', *RUG_R, 180, h=H_FLOOR['ren']); place(t, 'milo', *RUG_M, 180, h=H_FLOOR['milo'])
    anim(t, 'ren', 'sit', d); anim(t, 'milo', 'sit', d); face(t, 'ren', fr); face(t, 'milo', fm)


pplace(t, 'tab', [X1, 1.5, 1.2]); pplace(t, 'pop', [X1 + 1.9, 1.5, 2.4]); pplace(t, 'can', [X1 - 1.8, 1.5, 2.6])
boys(t, S(33) - t)
model(t, 'ins', 'phone_sent'); fx(t + 0.3, 'text')
hand_insert('S34 I texted Mom that I was sleeping over (the message on his screen: Delivered)', t, 'ins', X1 - 2.4, 3.6, -3.4, 0, ease='inout')
t = S(23)
hide(t, 'ins'); face(t, 'ren', 'sad'); look_at_phone(t, 'ren', 'ph', E(23) - t + 0.4, ramp=0.05); model(t, 'ph', 'phone_sent')
cu('S35 she didn\'t answer (Ren staring at the phone, worried)', t, 'ren', *RUG_R, 180, d0=5.8, d1=5.2, y=3.3, side=2.0, dy=0.7, fov=(46, 42), root=-1.22, ease='in')

# ---------------------------------------------------------------- 24-27. nine o'clock: the doorbell camera
t = S(24)
hide(t, 'ph'); face(t, 'ren', 'neutral'); model(t, 'tab', 'tablet_off')
tb = W(24, 'beeped')
model(tb, 'tab', 'tablet_beep'); fx(tb, 'beep'); kick(tb, 0.05, 0.2)
face(tb + 0.1, 'milo', 'shock')
shot('S36 at nine o\'clock, Milo\'s tablet beeped (from behind the boys: the dark tablet lights up between them)', t,
     cam([X1 - 0.6, 6.2, -9.6], [X1, 2.8, 0.6]), cam([X1, 5.2, -7.0], [X1, 2.7, 1.0]), fov=(56, 50), ease='inout')
t = S(25)
shot('S37 it was our doorbell camera (the screen: someone is at your front door)', t,
     cam([X1 + 0.2, 3.5, -1.9], [X1 + 0.1, 2.75, 1.2]), cam([X1 + 0.1, 3.3, -1.4], [X1 + 0.1, 2.75, 1.2]), fov=(76, 74), ease='in')
to = W(25, 'the')
pose(to, 'ren', 3.2, 0.4, leanX=-0.16, neckX=-0.05); pose(to, 'milo', 3.2, 0.4, leanX=-0.16, neckX=-0.05)
shot('S38 the one Dad made me log into (both boys leaning in, lit by the screen)', to,
     cam([X1, 7.3, 6.6], [X1, 2.9, -2.4]), cam([X1, 7.0, 6.0], [X1, 2.9, -2.4]), fov=(62, 60), ease='inout')
t = S(26)
light(t, 'latenight')
place(t, 'double', -25.4, -7.0, 0); walk(t + 0.05, 'double', -25.3, -20.6, 8.2); face(t, 'double', 'neutral')
fx(t, 'wind'); fx(t, 'drone')
FEED = '/stories/11_call_tomorrow/assets/feed_'
shot('S39 on the screen, someone walked up to our front door (the doorbell feed, live: a figure coming up the path)', t,
     cam(BELL, [-24.9, 3.7, -14.0]), cam(BELL, [-24.7, 3.8, -16.0]), fov=(92, 88), ease='linear', feed=FEED + 'live.png')
tk = W(26, 'pulled')
place(tk, 'double', -24.6, -22.3, 0); pose(tk, 'double', 1.4, 0.25, rSx=1.25, rSz=-0.1, neckX=-0.2)
attach(tk + 0.05, 'key', 'double', 'rhand', (0, -0.55, -0.1), (90, 0, 0), scale=0.8); fx(tk + 0.2, 'ding')
shot('S40 ...pulled out a key (closer: the key swinging from his hand)', tk - 0.04,
     cam(BELL, [-24.2, 3.4, -22.6]), cam(BELL, [-24.1, 3.5, -22.8]), fov=(76, 68), ease='inout', feed=FEED + 'live2.png')
ti = W(26, 'and')
hide(ti, 'key'); hide(ti, 'ldoor'); hide(ti, 'bell'); pplace(ti, 'hdoor', [-24.1, 0.2, -27.3], yaw=180); limb(ti - 0.02, 'hdoor', 'door', [0, 0, 0], d=0.01); limb(ti, 'hdoor', 'door', [0, -96, 0], d=0.5, ease='out')
place(ti, 'double', -26.0, -23.6, 0); walk(ti + 0.12, 'double', -26.0, -33.0, 8.0); fx(ti, 'creak'); fx(ti + 0.75, 'door')
pplace(ti, 'bell', [-22.95, 4.4, -26.75], yaw=180)
shot('S41 ...and went inside (from the lawn: the green door swings open, he walks into the light)', ti - 0.04,
     cam([-25.0, 5.8, -12.0], [-26.0, 4.3, -27.0]), cam([-25.4, 5.5, -14.2], [-26.0, 4.3, -28.0]), fov=(48, 46), ease='inout')
t = S(27)
light(t, 'nightin'); off(t, 'double'); hide(t, 'hdoor'); pplace(t, 'ldoor', [-24.1, 0.2, -27.3], yaw=180); model(t, 'tab', 'tablet_walk')
face(t, 'milo', 'scared'); face(t, 'ren', 'shock'); pose(t + 0.7, 'milo', 2.2, 0.5, neckY=0.75)
shot('S42 Milo whispered, "Dude..." (both faces in the blue light, Milo slowly turning to look at Ren)', t,
     cam([X1 + 0.1, 7.1, 6.2], [X1 + 0.1, 2.9, -2.4]), cam([X1 + 0.1, 6.8, 5.6], [X1 + 0.1, 2.9, -2.4]), fov=(62, 60), ease='inout')
tt_ = W(27, "that's")
face(tt_, 'ren', 'scared'); fx(tt_, 'sting')
cu('S43 "...that\'s you." (snap to Ren)', tt_ - 0.04, 'ren', *RUG_R, 180, d0=5.6, d1=4.4, y=3.35, side=1.7, dy=0.7, fov=(44, 36), root=-1.22, ease='snap')

# ---------------------------------------------------------------- 28-32. it was me: the replay
t = S(28)
light(t, 'latenight'); DP = (-24.0, -22.7)
place(t, 'double', *DP, -16); face(t, 'double', 'neutral'); fx(t, 'heartbeat')
feed = FEED + 'replay.png'
shot('S44 it was me (the replay: he stands at the door, looking straight into the camera)', t, cam(BELL, [DP[0], 4.0, DP[1]]), cam(BELL, [DP[0], 4.2, DP[1]]), fov=(82, 76), ease='inout', feed=feed)
t = S(29)
shot('S45 same yellow face', t - 0.03, cam(BELL, [DP[0], 4.75, DP[1]]), cam(BELL, [DP[0], 4.8, DP[1]]), fov=(48, 42), ease='snap', feed=feed); fx(t, 'tick')
t = S(30)
shot('S46 same green legs', t - 0.03, cam([-23.2, 3.4, -26.6], [DP[0] - 0.1, 1.1, DP[1]]), cam([-23.2, 3.2, -26.6], [DP[0] - 0.1, 0.9, DP[1]]), fov=(58, 54), ease='snap', feed=feed); fx(t, 'tick')
t = S(31)
face(t + 0.05, 'double', 'smile')
shot('S47 same smile (it spreads)', t - 0.03, cam(BELL, [DP[0], 4.7, DP[1]]), cam(BELL, [DP[0], 4.7, DP[1]]), fov=(46, 42), ease='snap', feed=feed); fx(t, 'tick')
t = S(32)
fx(t, 'drone'); pose(t + 0.2, 'double', 1.8, 1.2, neckX=0.05); edge(t + 0.2, 2.2, color=(90, 60, 200), dark=(6, 0, 20), amp=0.7)
shot('S48 except it smiled a little too long (creeping in on the grin that will not stop)', t, cam(BELL, [DP[0], 4.72, DP[1]]), cam([-23.15, 4.75, -26.0], [DP[0], 4.62, DP[1]]), fov=(42, 27), ease='in', feed=feed)

# ---------------------------------------------------------------- 33-36. a text from Mom
t = S(33)
light(t, 'nightin'); off(t, 'double'); model(t, 'tab', 'tablet_smile')
boys(t, E(39) - t + 0.6, 'scared', 'scared')
model(t, 'ph', 'phone_text'); tz = W(33, 'buzzed')
look_at_phone(t, 'ren', 'ph', E(36) - t, ramp=0.05); fx(tz - 0.1, 'buzz'); fx(tz, 'text'); rumble(tz - 0.1, 0.5, 0.03)
shot('S49 then my phone buzzed (Ren jumps and lifts his phone)', t,
     cam([X1 - 4.6, 5.2, 4.4], [X1 - 1.9, 3.0, -2.2]), cam([X1 - 4.4, 5.0, 3.6], [X1 - 1.9, 3.0, -2.2]), fov=(48, 46), ease='inout')
t = S(34)
model(t, 'ins', 'phone_text')
hand_insert('S50 a text from Mom. "So glad you changed your mind, sweetie!" (her message, slow push in)', t, 'ins', X1 - 2.4, 3.6, -3.4, 0, d0=2.7, d1=2.2, low=0.24, ease='inout')
t = S(36)
hide(t - 0.05, 'ins'); fx(t + 0.1, 'sting'); face(t, 'ren', 'shock')
cu('S51 "Pancakes for dinner!" (Ren\'s face over the phone)', t - 0.04, 'ren', *RUG_R, 180, d0=5.6, d1=4.5, y=3.3, side=1.9, dy=0.7, fov=(46, 40), root=-1.22, ease='snap')

# ---------------------------------------------------------------- 37-43. I called her right away
t = S(37)
place(t, 'ren', X1 - 1.6, -3.4, 180); place(t, 'milo', X1 + 1.5, -7.6, 172); face(t, 'ren', 'scared'); face(t, 'milo', 'scared')
model(t, 'ph', 'phone_mom'); ear(t, 'ren', 'ph', E(39) - t + 0.3, ramp=0.05)
shot('S52 I called her right away (on his feet, phone to his ear, Milo behind him)', t,
     cam([X1 - 0.4, 5.6, 5.4], [X1 - 0.6, 4.4, -3.6]), cam([X1 - 0.5, 5.4, 4.4], [X1 - 0.6, 4.4, -3.6]), fov=(54, 50), ease='inout')
t = S(38)
face(t, 'ren', 'shock'); pose(t, 'ren', 2.2, 0.2, lSz=-0.7, lSx=0.8)
cu('S53 "Mom, I\'m not home! I\'m at Milo\'s!"', t, 'ren', X1 - 1.6, -3.4, 180, d0=6.4, d1=4.6, y=4.8, side=0.5, fov=(46, 40), ease='in')
t = S(40)
off(t, 'ren', 'milo'); hide(t, 'ph'); lay(t, DINNER); family_dinner(t); off(t, 'bea', 'dad')
place(t, 'mom', *SEAT_MOM, 262, h=H_SEAT['mom']); face(t, 'mom', 'laugh'); ear(t, 'mom', 'mph', E(43) - t, ramp=0.05, x=0.95); fx(t, 'laugh')
face(t, 'double', 'neutral'); pose(t, 'double', 30.0, 0.05, neckY=-0.95)
cu('S54 she laughed. "Very funny." (Mom at the dinner table, phone at her ear)', t, 'mom', *SEAT_MOM, 262, d0=5.6, d1=4.8, y=4.35, side=-0.3, fov=(44, 40), root=-0.19, ease='inout')
t = S(42)
tr = W(42, 'right')
turn(tr - 0.2, 'mom', 305, d=0.4); face(tr, 'mom', 'smile'); face(tr + 0.2, 'double', 'smile'); fx(tr + 0.1, 'sting')
shot('S55 "You\'re sitting right next to me." (the camera swings wide: he is right there beside her)', t - 0.04,
     cam([1.4, 5.6, -32.4], [-8.2, 4.1, -35.8]), cam([2.4, 6.0, -31.6], [-6.3, 4.1, -37.5]), fov=(46, 62), ease='inout')
t = S(43)
fx(t + 0.2, 'drone')
shot('S56 and behind her, I heard my own voice say (over Mom\'s shoulder: him, watching her phone)', t,
     cam([-13.4, 6.4, -34.8], [-6.7, 4.3, -37.7]), cam([-12.8, 6.1, -35.0], [-6.2, 4.3, -38.1]), fov=(56, 52), ease='inout')
tw = W(43, 'Who')
pose(tw - 0.1, 'double', 2.0, 0.3, neckY=-0.45, neckX=0.04)
cu('S57 "Who is it, Mom?" (his face, that smile)', tw - 0.04, 'double', *SEAT_R, 180, d0=5.6, d1=4.2, y=4.4, side=0.9, fov=(42, 36), root=-0.19, ease='in')

# ---------------------------------------------------------------- 44-46. biking home in the dark
t = S(44)
light(t, 'latenight'); hide(t, 'mph'); off(t, 'double', 'mom'); lay(t, {})
SPD, X0b = 15.0, 78.0
dur_b = S(46) - t
for w_, b_, z, dx in (('ren', 'rbike', -3.6, 0.0), ('milo', 'mbike', 0.2, 5.0)):
    sc = actors[w_].get('scale', 1.0)
    xa, xb = X0b + dx, X0b + dx - SPD * dur_b
    place(t, w_, xa + 0.92, z, 90, h=3.35 - 0.2 - 2 * sc); glide(t, w_, xb + 0.92, z, SPD, 90); anim(t, w_, 'bike', dur_b)
    pplace(t, b_, [xa, 0.12, z], yaw=90); pmove(t, b_, [xb, 0.12, z], dur_b, ease='linear')
    for lm, dg in (('wheelF', 750), ('wheelB', 750), ('crank', 516)):
        limb(t, b_, lm, [-dg * dur_b, 0, 0], d=dur_b, ease='linear')
    face(t, w_, 'scared')
fx(t, 'wind'); fx(t + 1.6, 'wind')
shot('S58 Milo and I biked home in the dark (tracking ahead of them down the empty street)', t,
     cam({'prop': 'rbike', 'off': [-15.0, 5.4, 3.0]}, {'prop': 'rbike', 'y': 3.6}), cam({'prop': 'rbike', 'off': [-12.5, 4.8, 2.8]}, {'prop': 'rbike', 'y': 3.7}), fov=(58, 58), ease='linear')
t = S(45)
fx(t, 'heartbeat'); fx(t + 0.9, 'heartbeat')
shot('S59 my legs were shaking so hard (low beside the wheels: feet slipping on the pedals)', t,
     cam({'prop': 'rbike', 'off': [-3.6, 1.9, -5.4]}, {'prop': 'rbike', 'y': 2.0}), cam({'prop': 'rbike', 'off': [-2.6, 1.7, -4.8]}, {'prop': 'rbike', 'y': 2.0}), fov=(56, 54), ease='linear', hand=0.1)
tc = W(45, 'I')
shot('S60 I could barely pedal (his terrified face over the handlebars)', tc,
     cam({'prop': 'rbike', 'off': [-7.2, 6.1, -1.4]}, {'prop': 'rbike', 'y': 5.3}), cam({'prop': 'rbike', 'off': [-5.8, 6.0, -1.0]}, {'prop': 'rbike', 'y': 5.5}), fov=(46, 44), ease='linear', hand=0.08)
t = S(46)
place(t, 'ren', -9.6, -8.8, 0); place(t, 'milo', -14.4, -8.4, 0); face(t, 'ren', 'shock')
for lm in ('wheelF', 'wheelB', 'crank'):
    limb(t, 'rbike', lm, [0, 0, 0], d=0.01); limb(t, 'mbike', lm, [0, 0, 0], d=0.01)
pplace(t, 'rbike', [-5.6, 0.12, -7.0], yaw=70); pplace(t, 'mbike', [-19.0, 0.12, -6.6], yaw=80)
fx(t, 'sting')
shot('S61 every light in my house was on (the boys tiny on the kerb in front of the blazing house)', t,
     cam([-8.6, 5.4, 11.0], [-11.4, 10.0, -27.0]), cam([-9.4, 5.2, 7.4], [-11.6, 10.8, -27.0]), fov=(70, 68), ease='out')

# ---------------------------------------------------------------- 47-53. through the kitchen window
t = S(47)
off(t, 'milo'); hide(t, 'rbike'); hide(t, 'mbike')
lay(t, DINNER); family_dinner(t)
place(t, 'ren', *WIN_OUT, 0); face(t, 'ren', 'shock')
for w_ in ('mom', 'dad', 'bea', 'double'):
    face(t, w_, 'happy')
pose(t, 'double', 11.0, 0.05, neckY=-0.8)                                                      # turned to Mom, laughing with her
for w_, t_, d_ in (('dad', 0.2, 1.4), ('mom', 1.7, 1.3), ('double', 2.6, 1.2), ('dad', 3.0, 1.2)):
    anim(t + t_, w_, 'laugh', d_, arms=True)
shot('S62 through the kitchen window, I saw my family (over Ren\'s shoulder from the dark lawn)', t,
     cam([0.8, 6.6, -11.2], [-3.2, 4.8, -28.0]), cam([0.2, 6.3, -13.4], [-3.4, 4.8, -29.0]), fov=(52, 48), ease='inout')
te = W(47, 'eating')
fx(te, 'laugh')
shot('S63 ...at the table, eating pancakes, laughing with their son (through the glass: all of them round the table)', te - 0.04,
     cam([-3.0, 6.4, -20.4], [-3.0, 4.0, -36.4]), cam([-3.0, 6.2, -21.8], [-3.0, 4.0, -36.4]), fov=(84, 78), ease='inout')
place(te, 'ren', 9.0, -19.0, 30)
t = S(48)
face(t, 'mom', 'smile'); turn(t, 'mom', 308, d=0.3)
shot('S64 Mom was smiling at him the exact way she smiles at me (Mom, all warmth)', t,
     cam([-4.0, 5.1, -35.7], A('mom', 4.4)), cam([-4.5, 5.0, -35.9], A('mom', 4.4)), fov=(48, 44), ease='in')
t = S(49)
face(t, 'bea', 'happy')
shot('S65 Bea was sitting on his lap', t, cam([-3.8, 5.6, -31.6], [-4.5, 3.8, -38.8]), cam([-4.0, 5.3, -32.6], [-4.5, 3.8, -38.8]), fov=(48, 44), ease='inout')
t = S(50)
face(t, 'double', 'happy')
cu('S66 he looked happy', t - 0.03, 'double', *SEAT_R, 180, d0=6.0, d1=5.4, y=4.45, side=1.4, dy=0.4, fov=(40, 38), root=-0.19, ease='inout')
t = S(51)
place(t, 'ren', *WIN_OUT, 0); face(t, 'ren', 'sad')
cu('S67 he looked exactly like me (cut: the same face, outside, in the dark)', t, 'ren', *WIN_OUT, 0, d0=5.2, d1=4.4, y=4.8, side=0.5, fov=(42, 38), ease='in')
t = S(52)
face(t, 'double', 'neutral'); anim(t, 'double', 'sit', 9.0)
tl = W(52, 'he')
pose(tl, 'double', 9.0, 2.0, neckY=0.0, neckX=0.0); fx(tl, 'creak'); fx(tl, 'drone')
place(t, 'bea', 0.9, -38.9, 160, h=0.62) if False else None
off(t, 'bea')
for w_ in ('mom', 'dad'):
    face(t, w_, 'happy')
shot('S68 then, slowly, he turned his head and looked right at the window (through the glass, creeping closer)', t,
     cam([-3.8, 5.5, -24.4], [-4.8, 4.4, -38.6]), cam([-4.2, 5.0, -30.4], [-4.95, 4.45, -39.0]), fov=(40, 34), ease='inout')
t = S(53)
fx(t, 'thud'); kick(t, 0.14, 0.35)
cu('S69 right at me (snap into his eyes)', t - 0.04, 'double', *SEAT_R, 180, d0=6.0, d1=3.4, y=4.45, side=0.0, dy=0.1, fov=(38, 30), root=-0.19, ease='snap')

# ---------------------------------------------------------------- 54-59. he had been waiting; he lifts a phone; mine rings
t = S(54)
face(t, 'ren', 'scared')
cu('S70 he didn\'t look surprised (Ren takes a step back)', t, 'ren', *WIN_OUT, 0, d0=5.0, d1=6.2, y=4.8, side=-0.5, fov=(42, 44), ease='out')
walk(t + 0.1, 'ren', WIN_OUT[0], WIN_OUT[1] + 1.0, 1.4, yaw=0)
t = S(55)
face(t + 0.3, 'double', 'smile')
cu('S71 he looked like he\'d been waiting (the smile comes up)', t, 'double', *SEAT_R, 180, d0=6.6, d1=4.8, y=4.45, side=0.3, dy=0.2, fov=(40, 34), root=-0.19, ease='in')
t = S(56)
model(t, 'dph', 'phone_talk'); ear(t + 0.1, 'double', 'dph', S(60) - t - 0.2, ramp=0.6)
shot('S72 he lifted a phone to his ear (still staring out at him)', t, cam([-3.4, 5.6, -30.6], [-5.0, 4.2, -39.0]), cam([-3.8, 5.3, -32.0], [-5.0, 4.3, -39.0]), fov=(44, 40), ease='inout')
t = S(57)
model(t, 'ph', 'phone_call_night'); attach(t, 'ph', 'ren', 'torso', (0.52, -1.75, -0.62), (0, 0, 0))
tr = W(57, 'ringing')
fx(t + 0.3, 'buzz'); fx(tr - 0.3, 'ring'); rumble(t + 0.3, 0.7, 0.03); rumble(tr, 0.4, 0.03)
place(t, 'ren', *WIN_OUT, 0)
shot('S73 and in my pocket, my phone (low: a purple glow in his pocket)', t,
     cam([-1.6, 2.9, -25.2], [-2.8, 1.5, -21.2]), cam([-1.8, 2.7, -24.6], [-2.8, 1.5, -21.2]), fov=(42, 38), ease='in')
ts_ = W(57, 'started')
pose(ts_, 'ren', 3.0, 0.3, rSx=1.3, rSz=-0.36, neckX=-0.3); attach(ts_ + 0.1, 'ph', 'ren', 'rhand', (-0.12, -0.42, -0.5), (62, 0, 180))
cu('S74 ...started ringing (he pulls it out, the light on his face)', ts_ - 0.02, 'ren', *WIN_OUT, 0, d0=5.8, d1=5.0, y=4.6, side=0.8, fov=(44, 42), ease='inout')
t = S(58)
model(t, 'ins', 'phone_call_night'); fx(t + 0.1, 'buzz'); fx(t + 0.6, 'ring'); fx(t + 1.5, 'buzz'); rumble(t, 0.6, 0.025)
hand_insert('S75 the screen said, "Unknown Caller: Tomorrow."', t, 'ins', -3.2, 4.4, -16.0, 180, d0=2.7, d1=2.0, ease='in')
t = S(59)
hide(t, 'ins'); model(t, 'ph', 'phone_talk'); face(t, 'ren', 'scared'); ear(t, 'ren', 'ph', S(63) - t, ramp=0.25); fx(t, 'pop')
cu('S76 I answered', t, 'ren', *WIN_OUT, 0, d0=5.0, d1=4.5, y=4.8, side=0.6, fov=(42, 40), ease='inout')

# ---------------------------------------------------------------- 60-62. it was whispering
t = S(60)
RS = (-2.4, -22.6)
place(t, 'double', *WIN_IN, 192); face(t, 'double', 'neutral'); ear(t, 'double', 'dph', S(63) - t, ramp=0.02); pose(t, 'double', S(63) - t, 0.02, neckY=0, neckX=0)
place(t, 'ren', *RS, yaw_to(*RS, *WIN_IN)); fx(t, 'drone')
shot('S77 it was my voice again, but this time it wasn\'t screaming (both on the phone, only the glass between them)', t,
     cam([3.4, 5.9, -16.0], [-3.5, 4.8, -26.4]), cam([2.4, 5.6, -17.4], [-3.4, 4.8, -26.6]), fov=(46, 42), ease='inout')
t = S(61)
face(t, 'double', 'smile')
shot('S78 it was whispering (his face right behind the window)', t, cam([-3.7, 5.1, -23.4], [WIN_IN[0], 4.85, WIN_IN[1]]), cam([-3.8, 5.0, -24.2], [WIN_IN[0], 4.85, WIN_IN[1]]), fov=(36, 34), ease='in')
t = S(62)
edge(t - 0.1, 1.6, color=(110, 40, 200), dark=(8, 0, 22), amp=0.9); fx(t, 'static')
shot('S79 "I told you not to come home." (closer still)', t, cam([-3.9, 5.0, -24.4], [WIN_IN[0], 4.8, WIN_IN[1]]), cam([-4.0, 4.9, -25.8], [WIN_IN[0], 4.75, WIN_IN[1]]), fov=(36, 30), ease='in', roll=(0, -4))

# ---------------------------------------------------------------- 63-69. that's when I understood
t = S(63)
fx(t, 'sting'); face(t, 'ren', 'shock'); model(t, 'ph', 'phone_ended'); look_at_phone(t, 'ren', 'ph', 0.9, down=0.0)
place(t, 'ren', *WIN_OUT, 0)
shot('S80 that\'s when I understood (vertigo: the world stretches behind him)', t,
     cam([-3.2, 4.9, -24.2], A('ren', 4.6)), cam([-3.2, 5.2, -26.2], A('ren', 4.6)), fov=(62, 34), ease='inout')
t = S(64)
light(t, 'memory'); hide(t, 'dph'); lay(t, PARTY); family_party(t); hide(t, 'mph'); off(t, 'double')
for w_ in ('ren', 'mom', 'dad', 'bea'):
    face(t, w_, 'scared')
pplace(t, 'ph', [PH[0], 3.08, PH[1]], yaw=180, pitch=90); model(t, 'ph', 'phone_talk'); pose(t, 'ren', 1.6, 0.05, neckX=-0.35, neckY=-0.3); fx(t, 'whoosh')
shot('S81 it wasn\'t my future warning me (a memory: the birthday call, the family round the phone)', t,
     cam([-6.0, 6.2, -30.0], [-3.6, 4.2, -38.0]), cam([-5.6, 5.8, -31.2], [-3.8, 4.2, -38.0]), fov=(60, 54), ease='inout')
t = S(65)
light(t, 'latenight'); lay(t, {}); hide(t, 'ph'); hide(t, 'hat'); off(t, 'ren', 'mom', 'dad', 'bea')
place(t, 'double', -24.6, -47.0, 180); walk(t + 0.05, 'double', -24.6, -41.4, 3.6); face(t, 'double', 'smile')
edge(t, 1.9, color=(110, 40, 200), dark=(4, 0, 12), amp=1.0); fx(t, 'drone'); fx(t + 0.1, 'thud'); fx(t + 0.9, 'thud')
shot('S82 it was the thing that wanted to become me (it comes down the dark hall toward us)', t,
     cam([-24.8, 4.0, -33.2], A('double', 4.4)), cam([-24.7, 4.3, -34.8], A('double', 4.5)), fov=(48, 40), ease='in')
t = S(66)
hide(t, 'ldoor'); pplace(t, 'hdoor', [-24.1, 0.2, -27.3], yaw=180); limb(t - 0.02, 'hdoor', 'door', [0, 0, 0], d=0.01); limb(t + 0.05, 'hdoor', 'door', [0, -100, 0], d=0.7, ease='inout')
place(t, 'double', -26.0, -24.0, 0); face(t, 'double', 'neutral'); walk(t + 0.7, 'double', -26.0, -31.6, 6.4); fx(t, 'creak')
shot('S83 it needed me out of the house (from inside: the front door opens on him standing there)', t,
     cam([-24.6, 5.2, -40.0], [-25.8, 4.4, -28.0]), cam([-24.8, 5.0, -38.0], [-25.9, 4.4, -28.0]), fov=(56, 52), ease='inout')
tp = W(66, 'so')
light(tp, 'nightin'); hide(tp, 'hdoor'); pplace(tp, 'ldoor', [-24.1, 0.2, -27.3], yaw=180)
place(tp, 'double', -15.6, -28.7, 262); walk(tp + 0.05, 'double', -16.4, -31.2, 3.4, yaw=262); face(tp + 0.5, 'double', 'smile')
shot('S84 ...so it could take my place (he steps in front of the family photo, right where Ren stands in it)', tp - 0.04,
     cam([-9.8, 6.2, -31.6], [-18.6, 5.7, -31.0]), cam([-10.8, 6.0, -31.8], [-18.4, 5.6, -31.4]), fov=(46, 42), ease='inout')
t = S(67)
light(t, 'latenight'); off(t, 'double'); lay(t, DINNER); family_dinner(t); face(t, 'double', 'smile')
for w_ in ('mom', 'dad', 'bea'):
    face(t, w_, 'happy')
pose(t, 'double', 6.0, 0.05, neckY=0.0)
place(t, 'ren', *WIN_OUT, 0); face(t, 'ren', 'sad'); model(t, 'ph', 'phone_ended'); look_at_phone(t, 'ren', 'ph', E(67) - t, ramp=0.05, down=0.35); fx(t, 'heartbeat')
cu('S85 and the call was never wrong (Ren looks down at the dead phone)', t, 'ren', *WIN_OUT, 0, d0=5.8, d1=5.0, y=4.6, side=0.8, fov=(44, 40), ease='inout')
t = S(68)
hide(t, 'ph'); off(t, 'bea'); place(t, 'ren', 9.0, -19.0, 30)
light(t, 'nightin'); attach(t, 'hat', 'double', 'head', (0, 0.58, 0.0)); fx(t + 0.2, 'pop')
anim(t, 'mom', 'laugh', 1.6, arms=True)
shot('S86 it really was me, one day older (at the table in Ren\'s party hat, between Mom and Dad)', t,
     cam([-4.2, 6.0, -29.2], [-4.6, 4.4, -38.8]), cam([-4.5, 5.5, -31.6], [-4.9, 4.5, -39.0]), fov=(52, 44), ease='in')
t = S(69)
light(t, 'latenight'); place(t, 'ren', -2.6, -19.6, 0); face(t, 'ren', 'sad'); hide(t, 'hat')
place(t, 'bea', -3.95, -38.3, 172, h=0.62)
shot('S87 just not the me standing outside in the dark (from inside, over the laughing table: Ren alone behind the glass)', t,
     cam([-1.2, 6.4, -42.0], [-2.7, 5.0, -24.0]), cam([-1.6, 6.0, -40.6], [-2.7, 4.9, -23.0]), fov=(50, 38), ease='in')

# ---------------------------------------------------------------- 70-72. the front door clicked
t = S(70)
place(t, 'ren', -26.4, -16.4, 0); walk(t, 'ren', -26.4, -23.4, 9.0); face(t, 'ren', 'scared')
tc = W(70, 'clicked.'.strip('.'))
limb(tc - 0.1, 'ldoor', 'handle', [0, 0, 0], d=0.05); fx(tc, 'lock'); kick(tc, 0.08, 0.2)
shot('S88 the front door clicked (Ren running up the path, the door shut tight)', t, cam([-22.6, 5.6, -13.4], [-26.4, 4.2, -26.0]), cam([-23.4, 5.2, -15.6], [-26.6, 4.2, -26.6]), fov=(58, 52), ease='inout')
t = S(71)
off(t, 'mom', 'dad', 'bea', 'double'); lay(t, {})
light(t, 'nightin')
for q in range(4):
    limb(t - 0.02, 'ldoor', f'lock{q + 1}', [0, 0, 90], d=0.01)
for q in range(4):
    tq = t + 0.1 + q * 0.46
    limb(tq, 'ldoor', f'lock{4 - q}', [0, 0, 0], d=0.2, ease='snap' if False else 'out'); fx(tq, 'deadbolt'); kick(tq + 0.12, 0.05, 0.18)
shot('S89 every lock turned, one after another (inside, close: each bolt slams home)', t, cam([-25.5, 5.9, -31.4], [-27.35, 5.6, -27.6]), cam([-25.7, 4.8, -31.0], [-27.35, 4.5, -27.6]), fov=(42, 40), ease='linear')
td = W(71, 'the')
place(td, 'double', -25.7, -30.0, 180); face(td, 'double', 'neutral'); pose(td, 'double', E(71) - td + 0.5, 0.05, rSx=1.75, rSz=0.02, neckY=-0.45)
fx(td + 0.6, 'pound')
shot('S90 ...the way Dad checks them every night (the same shot as Dad\'s: but it is him at the door)', td - 0.04, *DAD_CAM, fov=(64, 60), ease='inout')
tn = W(71, 'every', 1)
pose(tn, 'double', 2.0, 0.6, neckY=-1.35); face(tn + 0.25, 'double', 'smile')
t = S(72)
light(t, 'latenight'); lay(t, DINNER); family_dinner(t, double=False)
place(t, 'double', -2.2, -29.4, 178); face(t, 'double', 'smile')
place(t, 'bea', *SEAT_R, 180, h=H_SEAT['bea'])
for w_ in ('mom', 'dad', 'bea'):
    face(t, w_, 'happy')
place(t, 'ren', -4.6, -21.6, 343); face(t, 'ren', 'sad')
tw = W(72, 'waved')
anim(tw - 0.35, 'double', 'wave', 2.4); fx(tw, 'sting')
shot('S91 and through the window, the boy with my face waved goodbye (over Ren\'s shoulder, him at the glass, the family behind)', t,
     cam([-0.9, 6.0, -14.6], [-3.9, 4.9, -27.0]), cam([-0.6, 6.4, -11.6], [-3.7, 5.0, -27.0]), fov=(50, 50), ease='inout')

# ---------------------------------------------------------------- 73-75. don't listen. Go home. Run.
t = S(73)
EX = -7.0
place(t, 'ren', EX, -10.4, 180); face(t, 'ren', 'scared'); off(t, 'double', 'mom', 'dad', 'bea')
act(t, 'talk', actor='ren', d=round(E(74) - t, 3))
pose(t, 'ren', 2.7, 0.05, rSx=1.72, rSz=-0.3); attach(t, 'ph', 'ren', 'rhand', (0, -0.62, 0.62), (-90, 0, 0)); model(t, 'ph', 'phone_call_night')
fx(t, 'wind')
cu('S92 so if your phone ever rings at midnight and tells you not to go home (Ren to us, the bright house behind him)', t, 'ren', EX, -10.4, 180, d0=10.2, d1=8.0, y=4.5, side=0.5, dy=0.5, fov=(50, 48), ease='inout')
td = W(73, "don't")
hide(td, 'ph'); pose(td, 'ren', 1.2, 0.2, rSx=0.9, lSx=0.9, leanX=-0.1)
cu('S93 don\'t listen. Go home.', td - 0.03, 'ren', EX, -10.4, 180, d0=5.6, d1=4.2, y=4.8, side=-0.2, dy=0.1, fov=(42, 36), ease='in')
t = S(75)
place(t, 'double', EX + 2.5, -13.0, 176); face(t, 'double', 'smile'); face(t, 'ren', 'shock')
fx(t, 'sting'); fx(t, 'thud'); fx(t + 0.1, 'scream') if False else None
edge(t, 1.6, color=(200, 20, 40), dark=(20, 0, 4), amp=1.0); kick(t, 0.3, 0.5)
shot('S94 Run. (snap: he is standing right behind Ren)', t - 0.03, cam([EX + 1.0, 5.1, -2.6], [EX + 0.9, 4.7, -11.4]), cam([EX + 1.1, 5.0, -3.8], [EX + 1.0, 4.8, -11.8]), fov=(50, 46), ease='snap')

# ---------------------------------------------------------------- lip sync spans
for who, (a, b) in zip(SPEAKERS, talk_spans):
    if who:
        act(a - 0.1, 'talk', actor=who, d=round(b - a + 0.1, 3))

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
SCENE = ('light', 'place', 'hide', 'show', 'attach', 'model', 'face', 'anim', 'limb', 'walk')
actions.sort(key=lambda a_: a_['t'])
for s in shots:                                                          # everything that belongs to a cut happens ON the cut (else: a frame with nobody there, or people popping into their pose)
    T = s['t']
    near = [a_ for a_ in actions if T - 0.045 <= a_['t'] <= T + 0.06 and a_['a'] in SCENE]
    moved = {a_.get('actor') for a_ in near if a_['a'] == 'place' and 'actor' in a_}
    for a_ in near:
        a_['t'] = T
        if a_['a'] == 'anim' and a_['actor'] in moved:
            a_['snap'] = True
for k_, s in enumerate(shots):
    nxt = shots[k_ + 1]['t'] if k_ + 1 < len(shots) else END
    s['d'] = round(max(0.3, nxt - s['t']), 3)
for p_ in props.values():
    p_.pop('_note', None)

base = json.load(open(os.path.join(ROOT, 'stories', '03_last_words', 'story.json')))
look = dict(base['look'])
look.update(sunDir=[-0.35, 0.8, 0.45], grade='saturate(1.1) contrast(1.08)')
story = {
    'id': '11_call_tomorrow',
    'title': 'In This World, Your Phone Gets One Call From Tomorrow 📞',
    'duration': round(END, 2),
    'fps': 30,
    'map': 'call_town',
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
