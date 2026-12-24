"""Build stories/12_birthday_song/story.json ("In This World, You Only Get Older When Someone Sings You Happy Birthday").

Word times: vo_words.json (the real voice at its final speed) when it exists, else words_est.json (est_words.py).
Map: shared/maps/hush_town.json (tools/gen_map_hush.py lists the key spots). Props: bday_models.py. Helpers shared with story 11.
usage: python3 stories/12_birthday_song/build_story.py
"""
import copy
import json
import random
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from layers import buttons, coat, flat_collar, lapels, ring, round_skirt, sleeves, tie, vest, zip_edges   # noqa: E402

cast = json.load(open(os.path.join(HERE, 'cast_actors.json')))
NARR = open(os.path.join(HERE, 'narration.txt')).read().strip()
_w = os.path.join(HERE, 'vo_words.json')
WORDS = json.load(open(_w if os.path.exists(_w) else os.path.join(HERE, 'words_est.json')))
_s11 = open(os.path.join(ROOT, 'stories', '11_call_tomorrow', 'build_story.py')).read()
cut = lambda a, b: _s11[_s11.index(a):_s11.index(b)]
exec(cut('sentences = [', "END = WORDS[-1]['end']"))
END = WORDS[-1]['end'] + 2.4
exec(cut('def S(i, frac=0.0):', '# ---------------------------------------------------------------- captions'))
KEY = {'world', 'older', 'sings', 'Happy', 'Birthday', 'same', 'age', 'twins', 'one', 'song', 'nine', 'eight', 'Miss', 'Bell', 'ears', 'twenty-nine', '1985', 'yourself', 'tried', 'eleven', 'seventy', 'years',
       'quiet', 'off', 'shut', 'ice', 'cream', 'hat', 'porch', 'wait', 'nobody', 'mom', 'Maybe', 'next', 'year', 'sweetie', 'syrup', 'cake', 'always', 'Otis', 'loud', 'windows', 'shook', 'twelve', 'together', 'twenty',
       'suitcase', 'mailman', 'five', 'dollars', 'birth', 'Duffy', 'hose', 'parrot', 'Jingle', 'Bells', 'knew', 'guarding', 'snuck', 'kitchen', 'calendar', 'paper', 'signed', 'every', 'family', 'first', 'name', 'best', 'friend',
       'ran', 'bus', 'station', 'lady', 'birthday', 'smiled', 'sing', 'working', 'growing', 'old', 'man', 'White', 'hair', 'cane', "doctor's", 'bag', 'gap', 'teeth', 'anywhere', 'Ren', 'knocked', 'door', 'promise', 'alive',
       'why', 'back', 'blue', 'bottle', 'drop', 'opened', 'came', 'Even', 'Mom', 'candles', 'street', 'sang', 'once', 'eighty-two', 'week', 'Radios', 'Curtains', 'Nobody', 'catch', 'up'}
RED = {'never', 'left', 'blasted', "weren't", 'NEVER', 'coughed', 'harder', 'gave', "couldn't", 'breathe', 'STOP', 'shaking', 'sick', 'past', "didn't", 'cough', 'without', 'No'}
CYAN = set()
exec(cut('chunks, cur = [], []', '# ---------------------------------------------------------------- helpers'))
exec(cut('def fwd(yaw):', '# ---- story 11 helpers'))
OFF = [3000, 3000]
exec(cut('def pose(t, who, d, ramp=0.3', 'def ear(t, who'))
exec(cut('def off(t, *who):', 'def flat_insert('))
exec(cut('def cu(name, t, who', '# ---------------------------------------------------------------- places'))


# ================================================================ story 12 helpers
def upright(t, prop, who, off_=(0, -0.1, 0), bone='rhand', scale=None):
    """held in the fist and always standing straight up, turned with the holder"""
    attach(t, prop, who, bone, off_, (0, 0, 0), scale)
    actions[-2]['upright'] = True


def grow(t, who, to, d=0.01):
    act(t, 'grow', actor=who, to=to, d=round(d, 3))


def talk(t, who, d):
    act(t, 'talk', actor=who, d=round(d, 3))


def say(si, who, w0=None, w1=None):
    """lips move with the words of sentence si"""
    a = W(si, w0) if w0 else S(si)
    b = W(si, w1) if w1 else E(si)
    talk(a - 0.05, who, b - a + 0.1)


def curtains(t, wid, shut, d=0.45):
    for side in ('curtL', 'curtR'):
        actions.append({'t': round(t, 3), 'a': 'limb', 'prop': wid, 'limb': side, 'scale': [1.0 if shut else 0.3, 1, 1], 'd': round(d, 3), 'ease': 'out'})


def rattle(t, d, amp=1.0):
    """the parlour window really shakes: the frame jolts in the wall, both casements bang on their hinges, the curtains whip"""
    ST = 0.0667                                               # one knock = two frames, so the eye sees each one
    r, n, P0 = random.Random(int(t * 100)), int(d / ST), [500, 7.0, 10.85]
    for q in range(n):
        s, e = (1 if q % 2 else -1), amp * min(1, 0.55 + q * 0.08) * min(1, (n - q) / 3)
        tq = t + q * ST
        pmove(tq, 'w_par', [P0[0] + s * 0.2 * e * r.uniform(0.7, 1.2), P0[1] + r.uniform(-1, 1) * 0.17 * e, P0[2] - 0.1 * e * (q % 2)], 0.05)
        actions[-1]['roll'] = round(s * r.uniform(1.2, 2.4) * e, 2)
        pmove(tq, 'bunt', [500 - s * 0.14 * e, 10.8 + r.uniform(-1, 1) * 0.16 * e, 8.6], 0.045)
        for w_, k in (('sashL', 1), ('sashR', -1)):
            limb(tq, 'w_par', w_, [0, k * e * (r.uniform(18.0, 32.0) if (q + (k > 0)) % 2 else 2.0), 0], d=0.05)
        if q % 2 == 0:
            for w_, k in (('cuL', 1), ('cuR', -1)):
                limb(tq, 'w_par', w_, [r.uniform(5, 16) * e, 0, k * s * r.uniform(3, 8) * e], d=0.095)
    te = t + n * ST
    pmove(te, 'w_par', P0, 0.06); actions[-1]['roll'] = 0; pmove(te, 'bunt', [500, 10.8, 8.6], 0.06)
    for w_ in ('sashL', 'sashR', 'cuL', 'cuR'):
        limb(te, 'w_par', w_, [0, 0, 0], d=0.1)


NOTE_COL = [(255, 206, 70), (255, 120, 170), (110, 200, 255), (150, 230, 130), (200, 150, 255), (255, 160, 80)]
_note = [0]


def notes(t, d, at, n=5, spread=1.4, rise=3.0, s=0.62, yaw=180, drift=0.0):
    """glowing music notes that pop up at 'at' and float away (t .. t+d)"""
    for k in range(n):
        pid = f'nt{_note[0] % 28}'
        _note[0] += 1
        t0 = t + d * 0.62 * k / max(1, n - 1)
        life = max(0.55, min(1.5, t + d - t0))
        a = k * 2.4
        p0 = [at[0] + math.cos(a) * spread * 0.35, at[1] + 0.1 * (k % 3), at[2] + math.sin(a) * spread * 0.35]
        p1 = [at[0] + math.cos(a) * spread + drift, at[1] + rise * (0.75 + 0.12 * (k % 4)), at[2] + math.sin(a) * spread * 0.6]
        pplace(t0, pid, p0, yaw=yaw, scale=0.08)
        Pp(t0, 'scale', pid, to=s * (0.85 + 0.1 * (k % 4)), d=0.18)
        pmove(t0, pid, p1, life, ease='out')
        Pp(t0 + life - 0.2, 'scale', pid, to=0.02, d=0.2)
        hide(t0 + life, pid)


def sing(t, who, d, f='happy'):
    face(t, who, f)
    talk(t, who, d)


def cough(t, who, d=1.0, hard=False):
    face(t, who, 'brace')
    n = 3 if hard else 2
    for k in range(n):
        tk = t + k * 0.3
        pose(tk, who, 0.24, 0.08, rSx=2.05, rSz=-0.62, lSx=0.7, lSz=0.35, leanX=-0.38 if hard else -0.24, neckX=-0.32, bob=-0.1)
        kick(tk, 0.1 if hard else 0.06, 0.18)
    pose(t + n * 0.3 - 0.05, who, max(0.2, d - n * 0.3), 0.12, rSx=1.95, rSz=-0.6, lSx=0.6, lSz=0.35, leanX=-0.24, neckX=-0.28)
    fx(t, 'coughs' if hard else 'cough')


def seat_h(top, s=1.0, sink=0.12):
    return round(top + (0.58 - sink) * s - 0.2 - 2 * s, 3)


def sit_at(t, who, x, z, yaw, top, d, sink=0.12):
    place(t, who, x, z, yaw, h=seat_h(top, SC.get(who, 1.0), sink))
    anim(t, who, 'sit', d)


# ================================================================ the people
RS = 0.86                                                      # Ren is eleven: shorter than the grown-ups
actors = {k_: copy.deepcopy(v) for k_, v in cast.items()}
actors['ren']['scale'] = RS
actors['ren2'] = copy.deepcopy(actors['ren'])                   # Ren in the past, next to Otis (never both on screen)
del actors['ren2']


def grown(name, skin, fstyle, hair, hc, top, shirt, pants, shoes_c, kind='cardigan', scale=1.0, hat=None, hc2=None):
    """background grown-ups: layered clothes, sculpted hair, the same look in every shot"""
    d_ = {'name': name, 'skin': list(skin), 'faceStyle': fstyle, 'face': 'smile', 'hair': hair, 'hairColor': list(hc), 'num': None, 'scale': scale, 'armSpread': 0.13,
          'shirt': {'style': 'long', 'color': list(shirt)}, 'pants': {'style': 'pants', 'color': list(pants)}, 'shoes': list(shoes_c)}
    if hat:
        d_['hatColor'] = list(hat)
    if hc2:
        d_['hairColor2'] = list(hc2)
    dk = [max(0, q - 32) for q in top]
    if kind == 'cardigan':
        L = coat(list(top), length=1.9, open_w=0.5) + sleeves(list(top), 1.84, cuff=dk, cuff_h=0.18) + buttons([250, 240, 214], 0.32, [0.2, -0.15, -0.5])
    elif kind == 'suit':
        L = tie(list(dk), z=-0.56) + coat(list(top), length=2.0, open_w=0.7) + lapels(dk, 0.7) + sleeves(list(top), 1.86)
    elif kind == 'dress':
        L = coat(list(top), length=1.96, open_w=0.04) + sleeves(list(top), 1.3, cuff=dk, cuff_h=0.16) + round_skirt(list(top), length=1.25, top=0.02, hem=(2.9, 1.9), hem_c=dk) + flat_collar([250, 248, 240])
    else:
        L = coat(list(top), length=1.9, open_w=0.36) + zip_edges([240, 240, 240], 0.36) + sleeves(list(top), 1.8, cuff=dk, cuff_h=0.2)
    d_['layers'] = L + [ring(leg, list(shoes_c), -0.8 + (0.012 if leg == 'lleg' else 0), h=0.4, grow=0.08) for leg in ('rleg', 'lleg')]
    return d_


# the street
actors['n1'] = grown('Ada', (112, 74, 52), 'lady', 'coils', (40, 28, 24), (232, 150, 60), (250, 240, 214), (74, 60, 90), (110, 60, 40), 'dress')
actors['n2'] = grown('Mr. Novak', (238, 200, 172), 'dad11', 'quiff_beard', (150, 74, 36), (70, 120, 90), (250, 246, 236), (92, 80, 66), (70, 46, 32), 'cardigan', hc2=(150, 74, 36))
actors['n3'] = grown('Rosa', (206, 152, 112), 'mom11', 'curtain_waves', (40, 28, 28), (196, 70, 90), (255, 236, 200), (60, 70, 110), (240, 236, 226), 'dress', hat=(250, 206, 90))
actors['n4'] = grown('Walt', (90, 58, 42), 'confident', 'twists', (28, 22, 20), (76, 110, 170), (250, 206, 90), (50, 54, 70), (230, 230, 236), 'zip')
actors['n5'] = grown('Mr. Webb', (246, 214, 190), 'elder', 'quiff', (196, 196, 202), (120, 100, 150), (240, 240, 246), (84, 84, 96), (50, 40, 40), 'cardigan')
# strangers at the bus station
actors['s1'] = grown('Traveller 1', (240, 206, 178), 'dad7', 'quiff', (206, 160, 84), (60, 70, 96), (250, 250, 250), (52, 60, 84), (40, 30, 30), 'suit')
actors['s2'] = grown('Traveller 2', (150, 100, 70), 'lady', 'curtain_waves', (120, 50, 34), (90, 160, 150), (250, 250, 250), (60, 60, 80), (120, 70, 50), 'dress', hat=(240, 130, 90))
actors['s3'] = grown('Traveller 3', (222, 176, 138), 'milo11', 'twists', (90, 56, 34), (214, 96, 60), (240, 236, 220), (70, 84, 110), (240, 240, 240), 'zip')
actors['s4'] = grown('Traveller 4', (120, 80, 56), 'wx10', 'quiff_beard', (30, 24, 22), (110, 90, 70), (230, 236, 240), (60, 56, 60), (50, 40, 34), 'suit', hc2=(30, 24, 22))
actors['s5'] = grown('Traveller 5', (250, 220, 198), 'mia', 'coils', (170, 70, 40), (150, 110, 190), (255, 246, 230), (70, 60, 90), (90, 60, 60), 'cardigan')
actors['doc'] = grown('The doctor', (236, 198, 170), 'elder', 'quiff', (120, 116, 116), (250, 250, 248), (190, 210, 230), (70, 74, 88), (40, 34, 34), 'suit')
# pupils
KID = [('k1', (238, 200, 168), 'mia', 'quiff', (214, 170, 90), (90, 60, 170), (250, 220, 90), None), ('k2', (150, 100, 70), 'sparkle', 'bow_bunches', (34, 26, 24), (230, 90, 130), (250, 250, 250), (250, 200, 60)),
       ('k3', (206, 156, 116), 'leo9', 'twists', (92, 56, 34), (50, 140, 150), (240, 130, 60), None)]
for k_, sk, fs, hr, hc, tp, sh, ht in KID:
    actors[k_] = grown(k_, sk, fs, hr, hc, tp, sh, (60, 76, 120), (240, 240, 240), 'zip', scale=0.78, hat=ht)
SC = {k_: v.get('scale', 1.0) for k_, v in actors.items()}
HY = {k_: round(0.2 + 4.62 * s_, 2) for k_, s_ in SC.items()}    # the height of each head
for a in actors.values():
    a['start'] = OFF + [0]

# ================================================================ the props
props = {}


def prop(pid, m, scale=1.0, colors=None, **kw):
    props[pid] = {'model': m, 'pos': [3000, -50, 3000], 'yaw': 0, 'scale': scale, 'visible': False, **kw}
    if colors:
        props[pid]['colors'] = colors


for k_ in range(28):
    prop(f'nt{k_}', 'note1' if k_ % 2 else 'note2', 0.6, {'main': list(NOTE_COL[k_ % 6])})
WINS = {w_['id']: w_ for w_ in json.load(open(os.path.join(HERE, 'windows.json')))}
for wid, w_ in WINS.items():
    props[wid] = {k_: v for k_, v in w_.items() if k_ != 'id'}
props['w_par'] = {'model': 'par_window', 'pos': [500, 7.0, 10.85], 'yaw': 0}     # the parlour's big window: always there, rattles on cue
CANDLE = {'color': [255, 190, 100], 'i': 7, 'r': 11, 'y': 4.4, 'halo': 0}
for pid, m, sc in (('table', 'birthday_table', 1.0), ('twcake', 'twin_cake', 0.9), ('cup', 'cupcake', 1.0), ('cake', 'cake_11_lit', 0.8), ('radio', 'radio_on', 0.8), ('bunt', 'bunting12', 1.0), ('truck', 'drippy_truck', 1.0),
                   ('syr', 'syrup_bottle', 0.62), ('spoon', 'syrup_spoon', 0.8), ('bill', 'bill5', 1.0), ('gun', 'hose_gun', 0.9), ('jet', 'water_jet', 1.0), ('reel', 'hose_reel', 1.0), ('perch', 'perch', 1.0), ('par', 'parrot', 1.0),
                   ('cal', 'duffy_calendar', 1.0), ('prom', 'promise', 0.92), ('clip', 'clipboard', 0.8), ('cane', 'walking_cane', 1.0), ('bagc', 'doctor_bag', 0.62), ('bago', 'doctor_bag_open', 0.62), ('brush', 'hairbrush', 0.72),
                   ('case', 'suitcase', 0.72), ('hat', 'party_hat', 0.82), ('hat2', 'party_hat', 0.82), ('bus1', 'city_bus', 1.0), ('bus2', 'city_bus', 1.0), ('minic', 'cake_12_lit', 0.42)):
    prop(pid, m, sc)
props['cake']['glow'] = CANDLE
prop('plight', 'cork12', 0.05, glow={'color': [255, 236, 210], 'i': 28, 'r': 22, 'y': 0, 'halo': 0})     # daylight bounced under a porch roof
prop('cure', 'blue_bottle', 0.5, glow={'color': [80, 160, 255], 'i': 4, 'r': 6, 'y': 0.4, 'halo': 2.2, 'haloOpacity': 0.45})
for k_ in range(5):
    prop(f'pl{k_}', 'party_lights')
prop('nglow', 'cork12', 0.05, glow={'color': [255, 200, 130], 'i': 11, 'r': 30, 'y': 0, 'halo': 0})   # the warm light of the street party

# ================================================================ places
MILT = (60.2, -18.4)                                          # the twins' table on the Millers' path
PERCH = (567.4, -5.4)
STEP = (-20.5, -20.55)                                         # sitting on the edge of Ren's porch
STEP_H = round(0.8 + 0.5 * RS - 0.2 - 2 * RS, 3)
ROCK1, ROCK2, ROCK_TOP = (-55.57, -23.5), (-51.4, -23.5), 2.24
PARTY = (-12.0, 0.0)                                           # the cake table in the street
RST, LST = (782.0, -4.6), (778.2, -4.2)                         # Ren and the lady at the station
HAT_AT = (0, 0.6, 0)


def hat_on(t, who='ren', pid='hat'):
    attach(t, pid, who, 'head', HAT_AT)


def windows(t, shut, d=0.01, ids=None):
    for w_ in ids or WINS:
        curtains(t, w_, shut, d)


def clear(t, *keep):
    """everybody and every hand prop off stage, except the ones named"""
    for w_ in actors:
        if w_ not in keep and w_ in ON:
            off(t, w_)
            ON.discard(w_)
    for p_ in list(PON):
        if p_ not in keep:
            hide(t, p_)
            PON.discard(p_)


ON, PON = set(), set()
_place, _pplace, _attach = place, pplace, attach


def place(t, who, x, z, yaw, h=0.0):
    if x < 2000:
        ON.add(who)
    _place(t, who, x, z, yaw, h)


def pplace(t, prop_, pos, yaw=0, scale=None, show=True, pitch=None):
    if not prop_.startswith(('nt', 'w_')):
        PON.add(prop_)
    _pplace(t, prop_, pos, yaw, scale, show, pitch)


def attach(t, prop_, *a, **kw):
    PON.add(prop_)
    _attach(t, prop_, *a, **kw)


light(0, 'softday')
windows(0, False)
hide(0, 'nglow')

exec(open(os.path.join(HERE, 'plan.py')).read())

# a movement written for one shot must not leak into the next (a faster voice makes shots shorter): anything planned BEFORE a character
# or prop is re-placed on a cut, but timed after that cut, is dropped
PLACED, drop = {}, set()
for i_ in range(len(actions) - 1, -1, -1):
    a_ = actions[i_]
    who_ = a_.get('actor') or a_.get('prop')
    if a_['a'] in ('place', 'pplace') or (a_['a'] in ('move', 'prop', 'pmove') and not a_.get('d')):
        PLACED.setdefault(who_, []).append(a_['t'])
    elif a_['a'] not in ('light',) and any(a_['t'] > p_ + 0.03 for p_ in PLACED.get(who_, [])):
        drop.add(i_)
for i_ in sorted(drop):
    print('  leaked past its shot, dropped:', {k: v for k, v in actions[i_].items() if k in ('t', 'a', 'actor', 'prop', 'name', 'to', 'face')})
actions[:] = [a_ for i_, a_ in enumerate(actions) if i_ not in drop]

# ================================================================ camera polish, then assemble (as in story 11)
for s_ in shots:
    if isinstance(s_['to']['look'], dict) and 'actor' in s_['to']['look']:
        s_['fov'] = [max(s_['fov'][0], 38), max(s_['fov'][1], 34)]
for k_, s_ in enumerate(sorted(shots, key=lambda q: q['t'])):
    if not any(x in s_ for x in ('orbit', 'hand', 'roll')):
        if isinstance(s_['to']['look'], dict):
            s_['orbit'] = 5 if k_ % 2 else -5
        else:
            s_['hand'] = 0.025
exec(cut('KICK = {', '# poses end when the actor moves'))
places_t = {}
for a_ in actions:
    if a_['a'] == 'place' and 'actor' in a_:
        places_t.setdefault(a_['actor'], []).append(a_['t'] + 0.02)
for a_ in actions:                                              # a pose never outlives its scene: it stops dead on the cut that moves the actor
    if a_['a'] == 'anim':
        for pt in sorted(places_t.get(a_['actor'], [])):
            if a_['t'] + 0.05 < pt < a_['t'] + a_['d'] + 0.22:
                a_['d'], a_['cut'] = round(max(0.05, pt - a_['t'] - 0.004), 3), True
                break
exec(cut('# ---------------------------------------------------------------- assemble', "base = json.load(open(os.path.join(ROOT, 'stories', '03"))
for v_ in actors.values():                         # soles sit clearly below the foot (right 0.012, left 0.024): a lifted foot shows its sole
    for q in v_.get('layers', []):
        if q.get('on') in ('rleg', 'lleg') and q.get('shape') == 'block' and 'rot' not in q:
            bot = q['pos'][1] - q['size'][1] / 2
            if -1.006 < bot < -0.98:
                q['pos'] = [q['pos'][0], round(q['pos'][1] + (-1.012 if q['on'] == 'rleg' else -1.024) - bot, 4), q['pos'][2]]
base = json.load(open(os.path.join(ROOT, 'stories', '03_last_words', 'story.json')))
look = dict(base['look'])
look.update(sunDir=[-0.35, 0.8, 0.45], grade='saturate(1.1) contrast(1.06)')
story = {'id': '12_birthday_song', 'title': 'In This World, You Only Get Older When Someone Sings You Happy Birthday 🎂', 'duration': round(END, 2), 'fps': 30, 'map': 'hush_town', 'bgm': 'file', 'tail': 2.2,
         'lighting': {'clockTime': 14.5}, 'look': look, 'actors': actors, 'props': props, 'shots': shots, 'actions': sorted(actions, key=lambda a: a['t']), 'sfx': sorted(sfx, key=lambda e: e['t']), 'captionChunks': chunks, 'captions': []}
json.dump(story, open(os.path.join(HERE, 'story.json'), 'w'), indent=1, ensure_ascii=False)
lens = [s['d'] for s in shots]
print(f"{len(sentences)} sentences, {len(word_t)} words, {END:.1f}s, {len(shots)} shots (avg {sum(lens) / len(lens):.2f}s, min {min(lens):.2f}, max {max(lens):.2f}), {len(actions)} actions, {len(sfx)} sfx")
