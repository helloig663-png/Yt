"""Build stories/18_kind_flowers/story.json on the real word times of the voice (vo_words.json).

Helpers: Part 1 (coordinates, crowd, effects), story 11 (pose, attach), like Part 2. The scenes are in plan.py.
Maps: kind_street, kind_in (sets18.py; a shot says reg=...). Cast: cast_actors.json.
usage: python3 stories/18_kind_flowers/build_story.py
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
sys.path[:0] = [HERE, os.path.join(ROOT, 'tools')]
from path_marks import COL as PATH_COL   # noqa: E402
from sets18 import CHART, DOOR_M, DOOR_MI, DOOR_R, MAP18, STEP_R   # noqa: E402
import flowers as Fl   # noqa: E402
from physics_fx import tumble   # noqa: E402

cast = json.load(open(os.path.join(HERE, 'cast_actors.json')))
MODELS = json.load(open(os.path.join(ROOT, 'shared', 'models.json')))
NARR = open(os.path.join(HERE, 'narration.txt')).read().strip()
WORDS = json.load(open(os.path.join(HERE, 'vo_words.json')))
src = {k: open(os.path.join(ROOT, 'stories', d, 'build_story.py')).read() for k, d in (('p1', '08_series117_part1'), ('s11', '11_call_tomorrow'))}
cut = lambda k, a, b: src[k][src[k].index(a):src[k].index(b)]
exec(cut('s11', 'sentences = [', "END = WORDS[-1]['end']"))
TAIL = 2.2
END = WORDS[-1]['end'] + TAIL
exec(cut('s11', 'def S(i, frac=0.0):', '# ---------------------------------------------------------------- captions'))
KEY = {'world', 'flowers', 'flower', 'kind', 'daisy', 'tulip', 'sunflower', 'life', 'lunch', 'garden', 'Bell', 'bakery', 'mower', 'One', 'one', 'me', 'Moss', 'bikes', 'cats', 'school', 'Hundreds', 'Roses', 'tulips', 'sunflowers', 'door', 'His', 'his', 'mine', 'map', 'first', 'sack', 'sixty-three', 'Sixty-three', 'doors', 'sun', 'pajamas', 'everywhere', 'Thousands', 'footsteps', 'trail', 'same', 'soup', 'blankets', 'laughed', 'healthy', 'two', 'number', 'next', 'everybody', 'Everybody', 'grass'}
RED = {'nobody', 'nothing', 'worse', 'last', 'weed', 'yelled', 'steals', 'leave', 'Sunday', 'list', 'signed', 'black', 'sick', 'weak', 'hide', 'without', 'bad', 'red', 'cross', 'never', 'shouting', 'Get', 'off', 'tore'}
CYAN = set()
exec(cut('s11', 'chunks, cur = [], []', '# ---------------------------------------------------------------- helpers'))
exec(cut('p1', 'def fwd(yaw):', '# ---------------------------------------------------------------- actors'))
exec(cut('s11', 'def attach(t, prop, who', '# ---- story 11 helpers'))
exec(cut('s11', 'def pose(t, who, d, ramp=0.3', 'def ear(t, who'))
actors = {k_: {**copy.deepcopy(v_), 'start': [OFF[0], OFF[1], 0]} for k_, v_ in cast.items()}
SW, RD = 0.0, 0.0                                                        # standing on the sidewalk, on the road; indoors everything is h 0


def grade(t, name, d=0.01):
    act(t, 'grade', name=name, d=d)
def flashback(t, on): act(t, 'flashback', on=on); fx(t - 0.34, 'flashback')   # the memory look (engine flashbackLook) from here / until here, with its own sound


def ps(t, d, type_, at, **kw):
    """an emitter of the particle system"""
    act(t, 'fx', kind='ps', type=type_, at=at, d=round(d, 3), **kw)


def talk(t, who, d):
    act(t, 'talk', actor=who, d=round(d, 3))


def cu(name, t, who, x, z, yaw, d0=5.6, d1=4.6, y=4.6, side=0.5, side1=None, dy=0.25, fov=(44, 40), h=0.0, **kw):
    """a face, from the front, a touch to one side, always drifting in"""
    s1 = side * 0.6 if side1 is None else side1
    shot(name, t, cam(front_cam(x, z, yaw, d0, h + y + dy, side), A(who, y)), cam(front_cam(x, z, yaw, d1, h + y + dy * 0.7, s1), A(who, y)), fov=fov, **kw)


ON, PON = set(), set()
_place, _pplace, _attach = place, pplace, attach


def place(t, who, x, z, yaw, h=0.0):
    (ON.add if x < 1900 else ON.discard)(who)
    _place(t, who, x, z, yaw, h)


def pplace(t, prop, pos, yaw=0, **kw):
    PON.add(prop)
    _pplace(t, prop, pos, yaw, **kw)


def attach(t, prop, who, bone='rhand', offset=(0, 0, 0), rot=(0, 0, 0), scale=None, upright=False):
    PON.add(prop)
    _attach(t, prop, who, bone, offset, rot, scale)
    if upright:
        actions[-2]['upright'] = True


def clear(t, *keep):
    """everybody and every loose prop off stage, except the ones named"""
    for w in list(ON):
        if w not in keep:
            place(t, w, OFF[0], OFF[1], 0)
    for p in list(PON):
        if p not in keep:
            hide(t, p)
            PON.discard(p)


# ================================================================ props
props = {}


def prop(pid, model, pos=None, yaw=0, scale=1.0, colors=None, visible=False, **kw):
    props[pid] = {'model': model, 'pos': pos or [3000, -50, 3000], 'yaw': yaw, 'scale': scale, 'visible': visible, **kw}
    if colors:
        props[pid]['colors'] = colors


exec(open(os.path.join(HERE, 'stage.py')).read())
light(0, 'kindday')
exec(open(os.path.join(HERE, 'plan.py')).read())

# ================================================================ a movement written for one shot never leaks into the next scene
PLACED, drop = {}, set()
for i_ in range(len(actions) - 1, -1, -1):
    a_ = actions[i_]
    who_ = a_.get('actor') or a_.get('prop')
    if a_.get('glide'):                                              # a scene's own movement written as many small steps
        continue
    if a_['a'] == 'place':
        PLACED.setdefault(who_, []).append(a_['t'])
    elif a_['a'] in ('walk', 'turn', 'move', 'face') and any(a_['t'] > p_ + 0.03 for p_ in PLACED.get(who_, [])):
        drop.add(i_)
for i_ in sorted(drop):
    print('  leaked past its shot, dropped:', {k: v for k, v in actions[i_].items() if k in ('t', 'a', 'actor', 'prop', 'to', 'face')})
actions[:] = [a_ for i_, a_ in enumerate(actions) if i_ not in drop]

# ================================================================ camera polish, then assemble
shots.sort(key=lambda q: q['t'])
for k_, s_ in enumerate(shots):
    if not any(x in s_ for x in ('orbit', 'hand', 'roll')):
        if isinstance(s_['to']['look'], dict):
            s_['orbit'] = 5 if k_ % 2 else -5
        else:
            s_['hand'] = 0.03
KICK = {'sting': (0.1, 0.35), 'thud': (0.1, 0.25)}
for e in sfx:
    if e.get('name') in KICK:
        actions.append({'t': e['t'], 'a': 'camkick', 'amp': KICK[e['name']][0], 'd': KICK[e['name']][1]})
places_t = {}
for a_ in actions:
    if a_['a'] == 'place' and 'actor' in a_ and not a_.get('glide'):
        places_t.setdefault(a_['actor'], []).append(a_['t'] + 0.02)
for a_ in actions:                                              # a pose stops dead on the cut that moves the actor
    if a_['a'] == 'anim':
        for pt in sorted(places_t.get(a_['actor'], [])):
            if a_['t'] + 0.05 < pt < a_['t'] + a_['d'] + 0.22:
                a_['d'], a_['cut'] = round(max(0.05, pt - a_['t'] - 0.004), 3), True
                break
exec(cut('s11', 'shots.sort(key=lambda s: s[\'t\'])\nSCENE', "base = json.load(open(os.path.join(ROOT, 'stories', '03"))
for v_ in actors.values():                         # narrow strips on the body: never flush with its lower edge, nor with the sleeves beside them
    for q in v_.get('layers', []):
        if q.get('on') == 'torso' and q.get('shape') == 'block' and 'rot' not in q:
            if abs(q['pos'][1] - q['size'][1] / 2 + 1) < 0.004:
                q['size'] = [q['size'][0], round(q['size'][1] - 0.02, 4), q['size'][2]]; q['pos'] = [q['pos'][0], round(q['pos'][1] + 0.01, 4), q['pos'][2]]
            if abs(abs(q['pos'][0]) - 0.985) < 0.004 and q['size'][2] == 1.2:
                q['size'] = [q['size'][0], q['size'][1], 1.232]
for v_ in actors.values():                         # the lowest layer of each shoe sits clearly below the foot (right 0.012, left 0.019): a lifted foot shows its sole
    for leg in ('rleg', 'lleg'):
        L = [q for q in v_.get('layers', []) if q.get('on') == leg and q.get('shape') == 'block' and 'rot' not in q]
        low = min(L, key=lambda q: q['pos'][1] - q['size'][1] / 2, default=None)
        if low:
            bot = low['pos'][1] - low['size'][1] / 2
            if -1.006 < bot < -0.98:
                low['pos'] = [low['pos'][0], round(low['pos'][1] + (-1.012 if leg == 'rleg' else -1.019) - bot, 4), low['pos'][2]]
base = json.load(open(os.path.join(ROOT, 'stories', '03_last_words', 'story.json')))
look = dict(base['look'])
look.update(sunDir=[-0.35, 0.85, 0.45], grade='saturate(1.06) contrast(1.03)', volumetric=1)
story = {'id': '18_kind_flowers', 'title': 'In This World, Flowers Grow Where Kind People Walk', 'duration': round(END, 2), 'fps': 30, 'map': 'kind_street', 'bgm': 'file', 'tail': TAIL,
         'lighting': {'clockTime': 14.5}, 'look': look, 'actors': actors, 'props': props, 'shots': shots, 'actions': sorted(actions, key=lambda a: a['t']), 'sfx': sorted(sfx, key=lambda e: e['t']), 'captionChunks': chunks, 'captions': [], 'blooms': BL['street'], 'bloomsBy': BL}
json.dump(story, open(os.path.join(HERE, 'story.json'), 'w'), indent=1, ensure_ascii=False)
lens = [s['d'] for s in shots]
print(f"{len(sentences)} sentences, {len(word_t)} words, {END:.1f}s, {len(shots)} shots (avg {sum(lens) / len(lens):.2f}s, min {min(lens):.2f}, max {max(lens):.2f}), {len(actions)} actions, {len(sfx)} sfx")
