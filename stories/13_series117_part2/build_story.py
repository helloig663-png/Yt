"""Build stories/13_series117_part2/story.json (Series 117, Part 2) on the real word times of the voice (vo_words.json, Adam at 1.4x).

Helpers: the first half of stories/08_series117_part1/build_story.py (coordinates, crowd, effects) and story 11 (pose, attach). The scenes are in plan.py.
Map: shared/maps/academy.json (tools/gen_map_academy.py + tools/academy_part2.py). Cast: stories/series117/cast_actors.json.
usage: python3 stories/13_series117_part2/build_story.py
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
from academy_part2 import stair_h   # noqa: E402
from path_marks import COL as PATH_COL   # noqa: E402
from physics_fx import tumble   # noqa: E402

cast = json.load(open(os.path.join(ROOT, 'stories', 'series117', 'cast_actors.json')))
MODELS = json.load(open(os.path.join(ROOT, 'shared', 'models.json')))
NARR = open(os.path.join(HERE, 'narration.txt')).read().strip()
WORDS = json.load(open(os.path.join(HERE, 'vo_words.json')))
src = {k: open(os.path.join(ROOT, 'stories', d, 'build_story.py')).read() for k, d in (('p1', '08_series117_part1'), ('s11', '11_call_tomorrow'))}
cut = lambda k, a, b: src[k][src[k].index(a):src[k].index(b)]
exec(cut('s11', 'sentences = [', "END = WORDS[-1]['end']"))
TAIL = 2.3
END = WORDS[-1]['end'] + TAIL
exec(cut('s11', 'def S(i, frac=0.0):', '# ---------------------------------------------------------------- captions'))
KEY = {'world', 'mark', 'power', 'Ren', 'Pathless', 'episode', 'stood', 'broom', 'vanished', 'strange', 'hand', 'Trials', 'book', 'hid', 'bandages', 'sweeping', 'Kai', 'best', 'friend', 'Erudition', 'never', 'noticed', 'flinch',
       'glowed', 'Sable', 'night', 'snuck', 'forbidden', 'shelves', 'oldest', 'Paths', 'Six', 'pages', 'page', 'torn', 'word', 'Enigmata', 'morning', 'Draven', 'hall', 'violet', 'blinked', 'understood', 'tower', 'you', 'memories', 'anyone',
       'leave', 'arm', 'mean', 'silent', 'stranger', 'Who', 'only', 'shaking', 'stairs', 'pretended', 'knelt', 'stars', 'Destruction', 'whispered', 'god', 'found'}
RED = {'monster', 'attacked', 'nobody', 'Nobody', 'burned', 'laughed', 'ripped', 'blazed', 'grabbed', 'forgotten', 'erases', 'dangerous', 'blank', 'erased', 'shadow', "hadn't", 'burning', 'hiding'}
CYAN = set()
exec(cut('s11', 'chunks, cur = [], []', '# ---------------------------------------------------------------- helpers'))
exec(cut('p1', 'def fwd(yaw):', '# ---------------------------------------------------------------- actors'))
exec(cut('s11', 'def attach(t, prop, who', '# ---- story 11 helpers'))
exec(cut('s11', 'def pose(t, who, d, ramp=0.3', 'def ear(t, who'))
exec(cut('p1', '# ---------------------------------------------------------------- actors', '# ---------------------------------------------------------------- props'))
for k_ in actors:
    actors[k_]['start'] = [OFF[0], OFF[1], 0]
exec(cut('p1', '# broom grips', '# ---------------------------------------------------------------- dialogue'))
HW, CX, TW, (ALX, ALZ) = -300.0, -385.0, -470.0, (-670.0, -14.0)      # hallway, classroom, tower, altar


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


prop('crys_w', 'sort_crystal', [X0, CRADLE, 30], colors={'main': [236, 242, 255]}, visible=True, glow={'color': [220, 230, 255], 'i': 10, 'r': 16, 'y': 1.6, 'halo': 0})
prop('crys_dim', 'sort_crystal', [X0, CRADLE, 30], colors={'main': [120, 124, 136]})
prop('boulder', 'boulder', scale=1.25)
prop('broom', 'broom')
prop('mon', 'crawler', [0, 0.2, -181], yaw=180)
prop('wall', 'arena_wall', [0, 0.2, -130.0], visible=True)
prop('wallc', 'arena_wall_c1', [0, 0.2, -130.0])
prop('rubble', 'rubble', [0, 0.2, -158.5], scale=1.3)
RD, debris = random.Random(5), []
for k in range(24):
    a_ = math.radians(RD.uniform(165, 195))
    p0 = [math.sin(a_) * 30.6, RD.uniform(1.0, 17.0), -130 + math.cos(a_) * 30.6]
    v = [-math.sin(a_) * RD.uniform(4, 9) + RD.uniform(-5, 5), RD.uniform(4, 11), -math.cos(a_) * RD.uniform(10, 22)]
    prop(f'deb{k}', ('debris_l', 'debris_m', 'debris_s')[k % 3], [0, -80, 0])
    debris.append((f'deb{k}', p0, v, (RD.uniform(-500, 500), RD.uniform(-300, 300), RD.uniform(-500, 500)), (0.5, 0.35, 0.3)[k % 3]))
for k in range(3):
    prop(f'chip{k}', 'debris_s', [0, -80, 0], scale=0.8)
prop('roll', 'bandage_roll', scale=0.62)
prop('strip', 'bandage_strip', scale=0.95)
prop('heap', 'bandage_heap', scale=0.95)
prop('note', 'kai_notebook', scale=0.92)
prop('lantern', 'kai_lantern', scale=0.85, glow={'color': [120, 170, 255], 'i': 11, 'r': 17, 'y': -1.2, 'halo': 0})
prop('gate', 'forbidden_gate', [TW, 0.2, 18.0], visible=True)
prop('chain', 'gate_chain', [TW, 0.2, 18.0], visible=True)
prop('lock', 'padlock_open')
prop('door', 'tower_door', [TW, 0.2, -18.0], yaw=180, visible=True)
BOOK = [TW, 3.6, 24.4]
VG = {'color': [160, 96, 255], 'i': 5, 'r': 8, 'y': 1.3, 'halo': 0}
prop('bookc', 'oldbook_closed', BOOK, visible=True)
prop('book0', 'oldbook_0', BOOK)
prop('book1', 'oldbook_1', BOOK)
prop('bookq', 'oldbook_tornq', BOOK, glow={**VG, 'i': 2})
prop('bookt', 'oldbook_torn', BOOK, glow={**VG, 'i': 3.4})
prop('plight', 'chalk_dot', scale=0.01, glow={'color': [255, 226, 196], 'i': 16, 'r': 14, 'y': 0, 'halo': 0})      # sunlight bounced back into a face
prop('olight', 'chalk_dot', scale=0.01, glow={'color': [255, 130, 60], 'i': 12, 'r': 12, 'y': 0, 'halo': 0})        # his own mark lighting Draven's face

light(0, 'day')
exec(open(os.path.join(HERE, 'plan.py')).read())

# ================================================================ a movement written for one shot never leaks into the next scene
PLACED, drop = {}, set()
for i_ in range(len(actions) - 1, -1, -1):
    a_ = actions[i_]
    who_ = a_.get('actor') or a_.get('prop')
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
KICK = {'sting': (0.1, 0.35), 'thud': (0.1, 0.25), 'heartbeat': (0.05, 0.25), 'magic': (0.12, 0.4)}
for e in sfx:
    if e['name'] in KICK:
        actions.append({'t': e['t'], 'a': 'camkick', 'amp': KICK[e['name']][0], 'd': KICK[e['name']][1]})
places_t = {}
for a_ in actions:
    if a_['a'] == 'place' and 'actor' in a_:
        places_t.setdefault(a_['actor'], []).append(a_['t'] + 0.02)
for a_ in actions:                                              # a pose stops dead on the cut that moves the actor
    if a_['a'] == 'anim':
        for pt in sorted(places_t.get(a_['actor'], [])):
            if a_['t'] + 0.05 < pt < a_['t'] + a_['d'] + 0.22:
                a_['d'], a_['cut'] = round(max(0.05, pt - a_['t'] - 0.004), 3), True
                break
exec(cut('s11', 'shots.sort(key=lambda s: s[\'t\'])\nSCENE', "base = json.load(open(os.path.join(ROOT, 'stories', '03"))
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
look.update(sunDir=[-0.35, 0.85, 0.45], grade='saturate(1.06) contrast(1.03)')
story = {'id': '13_series117_part2', 'title': 'In This World, One Path Erases Memories (Series 117, Part 2)', 'duration': round(END, 2), 'fps': 30, 'map': 'academy', 'bgm': 'file', 'tail': TAIL,
         'lighting': {'clockTime': 14.5}, 'look': look, 'actors': actors, 'props': props, 'shots': shots, 'actions': sorted(actions, key=lambda a: a['t']), 'sfx': sorted(sfx, key=lambda e: e['t']), 'captionChunks': chunks, 'captions': []}
json.dump(story, open(os.path.join(HERE, 'story.json'), 'w'), indent=1, ensure_ascii=False)
lens = [s['d'] for s in shots]
print(f"{len(sentences)} sentences, {len(word_t)} words, {END:.1f}s, {len(shots)} shots (avg {sum(lens) / len(lens):.2f}s, min {min(lens):.2f}, max {max(lens):.2f}), {len(actions)} actions, {len(sfx)} sfx")
