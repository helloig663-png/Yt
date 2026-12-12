"""Build stories/04_dragon_egg/story.json from the approved narration + a shot/action plan.

Timing here is estimated (Adam at 1.4x is about 3.45 words/s). Once the real voiceover arrives,
tools/retime_to_vo.py warps every shot/action/sfx to the voice and sets exact word captions.
usage: python3 stories/04_dragon_egg/build_story.py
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
sentences = re.findall(r'(?:Mr\.|[^.?!])+[.?!]+"?\s*', NARR + ' ')
sentences = [s.strip() for s in sentences if s.strip()]
K = 1 / (3.45 * 6.8)
word_t = []          # (sentence index, word, start)
sent_t = []          # (start, end)
t = 0.0
for si, sen in enumerate(sentences):
    st = t
    for w in sen.split():
        clean = re.sub(r"[^\w']", '', w)
        word_t.append((si, w, round(t, 3)))
        t += (len(clean) + 2.5) * K
        if re.search(r'[.?!]"?$', w):
            t += 0.28
        elif w.endswith(','):
            t += 0.12
    sent_t.append((st, t))
END = t + 0.6


def S(i, frac=0.0):
    """time at sentence i (+ fraction of its length)"""
    a, b = sent_t[i]
    return round(a + (b - a) * frac, 3)


def find(phrase):
    for i, s in enumerate(sentences):
        if s.startswith(phrase):
            return i
    raise KeyError(phrase)


def W(phrase, word):
    """time of the first occurrence of `word` in the sentence starting with `phrase`"""
    si = find(phrase)
    for (wi_s, w, tt) in word_t:
        if wi_s == si and re.sub(r"[^\w']", '', w).lower() == word.lower():
            return tt
    raise KeyError(word)


# ---------------------------------------------------------------- captions (chunks of <= 4 words; key words yellow)
KEY = {'dragon', 'egg', 'brave', 'Mia', 'school', 'bus', 'tiny', 'stone', 'Forever', 'scared', 'dark', 'diving', 'backpack',
       'wiggled', 'anyway', 'fire', 'asleep', 'midnight', 'Pip', 'gone', 'Whisper', 'Woods', 'stuck', 'shaking', 'breathe',
       'heartbeat', 'howled', 'Ren', 'owl', 'ran', 'running', 'cheered', 'cracked', 'quiet', 'tiniest', 'mouse', 'Blue', 'yellow',
       'wings', 'pocket', 'woods', 'thirteenth', 'tenth', 'letters', 'dog', 'stone'}
chunks = []
cur = []
for (si, w, tt) in word_t:
    clean = re.sub(r"[^\w']", '', w)
    cur.append(('{y}' if clean in KEY else '') + w)
    if len(cur) == 1:
        c_t = tt
    if len(cur) >= 4 or re.search(r'[.?!,"]$', w):
        chunks.append({'t': c_t, 'text': ' '.join(cur)})
        cur = []
if cur:
    chunks.append({'t': c_t, 'text': ' '.join(cur)})

# ---------------------------------------------------------------- helpers: camera
def fwd(yaw):
    r = math.radians(yaw)
    return (-math.sin(r), -math.cos(r))


def right(yaw):
    r = math.radians(yaw)
    return (math.cos(r), -math.sin(r))


def front_cam(x, z, yaw, dist, ch, side=0.0):
    f, r = fwd(yaw), right(yaw)
    return [round(x + f[0] * dist + r[0] * side, 3), ch, round(z + f[1] * dist + r[1] * side, 3)]


shots = []


def shot(name, t0, frm, to, fov=(48, 44), ease='inout', shake=None):
    s = {'id': name, 't': round(t0, 3), 'ease': ease, 'fov': list(fov), 'from': frm, 'to': to}
    if shake:
        s['shake'] = shake
    shots.append(s)


def cam(pos, look):
    return {'pos': pos, 'look': look}


def A(actor, y):
    return {'actor': actor, 'y': y}


actions = []


def act(t, a, **kw):
    e = {'t': round(t, 3), 'a': a}
    e.update(kw)
    actions.append(e)


def face(t, who, f):
    act(t, 'face', actor=who, face=f)


def anim(t, who, name, d):
    act(t, 'anim', actor=who, name=name, d=round(d, 3))


def place(t, who, x, z, yaw, h=0.0):
    act(t - 0.02, 'place', actor=who, pos=[x, z], yaw=yaw, h=h)


def walk(t, who, x, z, speed, h=None, yaw=None):
    kw = {'to': [x, z], 'speed': speed}
    if h is not None:
        kw['h'] = h
    if yaw is not None:
        kw['yaw'] = yaw
    act(t, 'walk', actor=who, **kw)


def P(t, a, prop, **kw):
    e = {'t': round(t, 3), 'a': a, 'prop': prop}
    e.update(kw)
    actions.append(e)


sfx = []


def fx(t, name):
    sfx.append({'t': round(t, 3), 'name': name})


OFF = [500, 500]   # parking spot far away


def hatch(t, egg, bot, top, pos, dragon, scale_to, scale=1.0, shell=(0.85, 0.7, 0.45)):
    """a real hatch: a first crack appears (wobble), cracks run round the shell with light leaking out and chips flying
    (harder wobble), then the top breaks off and tumbles while the dragon grows out of the broken shell.
    Needs props <egg>_c1 / <egg>_c2 (models egg_c1 / egg_c2) with the egg's colours."""
    x, y, z = pos
    c1, c2 = egg + '_c1', egg + '_c2'
    P(t - 1.15, 'place', c1, pos=[x, y, z], yaw=0, scale=scale); P(t - 1.1, 'hide', egg); P(t - 1.1, 'show', c1)
    P(t - 1.1, 'wobble', c1, d=0.35, amp=6); fx(t - 1.1, 'crack')
    act(t - 1.1, 'fx', kind='shards', at=[x, y + 0.8 * scale, z - 0.4 * scale], d=0.5, n=4, color=list(shell))
    P(t - 0.6, 'place', c2, pos=[x, y, z], yaw=0, scale=scale); P(t - 0.55, 'hide', c1); P(t - 0.55, 'show', c2)
    P(t - 0.55, 'wobble', c2, d=0.5, amp=13); fx(t - 0.55, 'crack')
    act(t - 0.55, 'fx', kind='shards', at=[x, y + 0.75 * scale, z], d=0.6, n=10, color=list(shell))
    act(t - 0.5, 'fx', kind='sparkle', at=[x, y + 0.75 * scale, z], d=0.5, n=6, radius=0.6 * scale, color=[1.0, 0.8, 0.4])
    P(t, 'hide', c2)
    P(t - 0.02, 'place', bot, pos=[x, y, z], yaw=0, scale=scale); P(t, 'show', bot)
    P(t - 0.02, 'place', top, pos=[x, y, z], yaw=0, scale=scale); P(t, 'show', top)
    P(t, 'move', top, to=[x + 1.1 * scale, y + 1.6 * scale, z + 0.6 * scale], pitch=130, roll=40, d=0.32, ease='out')
    P(t + 0.32, 'move', top, to=[x + 1.7 * scale, y - 0.55 * scale, z + 1.0 * scale], pitch=170, roll=60, d=0.35, ease='in')
    act(t, 'fx', kind='shards', at=[x, y + 0.9 * scale, z], d=0.8, n=26, color=list(shell))
    act(t + 0.05, 'fx', kind='smoke', at=[x, y + 0.8 * scale, z], d=0.5, n=16)
    act(t + 0.1, 'fx', kind='sparkle', at=[x, y + 1.2 * scale, z], d=1.0, n=16, radius=1.5)
    fx(t, 'crack'); fx(t + 0.05, 'pop'); fx(t + 0.15, 'sparkle')
    if dragon:
        P(t + 0.05, 'show', dragon)
        P(t + 0.05, 'scale', dragon, to=scale_to, d=0.55, ease='out')

# ---------------------------------------------------------------- actors
actors = {k: copy.deepcopy(v) for k, v in cast.items()}
for k in actors:
    actors[k]['start'] = [OFF[0], OFF[1], 0]
    actors[k]['face'] = 'smile'
# two background kids (distinct looks, natural skin)
actors['kid1'] = {"name": "Kid", "skin": [130, 86, 60], "faceStyle": "anime", "face": "smile", "hair": "short", "hairColor": [24, 20, 20],
                  "shirt": {"style": "hoodie", "color": [250, 160, 40], "patch": {"kind": "star", "color": [255, 255, 255], "x": 0.5, "y": 0.45}},
                  "pants": {"style": "pants", "color": [60, 60, 66], "stripe": [250, 250, 250]}, "shoes": [240, 240, 240], "num": None, "start": [500, 500, 0]}
actors['kid2'] = {"name": "Kid", "skin": [244, 200, 170], "faceStyle": "lashes", "face": "smile", "hair": "curly", "hairColor": [220, 150, 60],
                  "shirt": {"style": "tee", "color": [120, 200, 170], "color2": [255, 255, 255], "pattern": "polka", "collar": [255, 255, 255]},
                  "pants": {"style": "skirt", "color": [90, 80, 160], "socks": [255, 255, 255]}, "shoes": [250, 120, 160], "num": None, "start": [500, 500, 0]}

# ---------------------------------------------------------------- props
C = lambda m, a, b: {'main': m, 'accent': a, 'belly': b}
E4 = lambda top, mid, base=(198, 168, 98), pit=(112, 88, 50): {'main': list(top), 'accent': list(mid), 'belly': list(base), 'pit': list(pit)}
EGG_REN = E4((34, 52, 130), (66, 118, 210))
EGG_MIA = E4((110, 26, 26), (178, 60, 44))
EGG_KID = E4((30, 80, 40), (70, 150, 80))
EGG_S = 0.75                      # held eggs: small enough to cradle in both arms
HOLD = [0, -0.25, -0.45]          # egg against the belly, between the forearms (with anim 'cradle')
EGG_KID2 = E4((70, 40, 110), (140, 96, 200))
EGG_DEMO = E4((96, 60, 36), (150, 100, 60))
props = {
    'backpack': {'model': 'backpack', 'attach': {'actor': 'ren', 'bone': 'back', 'offset': [0, 0, 0.45], 'rot': [0, 0, 0]}},
    'renegg': {'model': 'egg', 'scale': 0.66, 'colors': EGG_REN,
               'attach': {'actor': 'ren', 'bone': 'back', 'offset': [0, 0.4, 0.45], 'rot': [0, 0, 0]}},
    'handegg': {'model': 'egg', 'visible': False, 'scale': 0.66, 'colors': EGG_REN},
    'renegg_c1': {'model': 'egg_c1', 'visible': False, 'scale': 0.66, 'colors': EGG_REN},
    'renegg_c2': {'model': 'egg_c2', 'visible': False, 'scale': 0.66, 'colors': EGG_REN},
    'miaegg_c1': {'model': 'egg_c1', 'visible': False, 'scale': EGG_S, 'colors': EGG_MIA},
    'miaegg_c2': {'model': 'egg_c2', 'visible': False, 'scale': EGG_S, 'colors': EGG_MIA},
    'kidegg_c1': {'model': 'egg_c1', 'visible': False, 'scale': EGG_S, 'colors': EGG_KID},
    'kidegg_c2': {'model': 'egg_c2', 'visible': False, 'scale': EGG_S, 'colors': EGG_KID},
    'renegg_bot': {'model': 'egg_bottom', 'visible': False, 'scale': 0.66, 'colors': EGG_REN},
    'renegg_top': {'model': 'egg_top', 'visible': False, 'scale': 0.66, 'colors': EGG_REN},
    'miaegg_bot': {'model': 'egg_bottom', 'visible': False, 'scale': EGG_S, 'colors': EGG_MIA},
    'miaegg_top': {'model': 'egg_top', 'visible': False, 'scale': EGG_S, 'colors': EGG_MIA},
    'kidegg_bot': {'model': 'egg_bottom', 'visible': False, 'scale': EGG_S, 'colors': EGG_KID},
    'kidegg_top': {'model': 'egg_top', 'visible': False, 'scale': EGG_S, 'colors': EGG_KID},
    'flash': {'model': 'flashlight', 'visible': False, 'light': 80},
    'miaegg': {'model': 'egg', 'visible': False, 'scale': EGG_S, 'colors': EGG_MIA},
    'kidegg': {'model': 'egg', 'visible': False, 'scale': EGG_S, 'colors': EGG_KID},
    'kid2egg': {'model': 'egg', 'visible': False, 'scale': EGG_S, 'colors': EGG_KID2},
    'babygreen': {'model': 'dragon', 'visible': False, 'scale': 0.3, 'colors': C([90, 190, 90], [250, 220, 80], [200, 240, 170]), 'flap': {'amp': 0.5, 'freq': 9}},
    'miadragon': {'model': 'dragon', 'visible': False, 'scale': 3.0, 'colors': C([205, 40, 44], [250, 186, 56], [245, 150, 96]), 'flap': {'amp': 0.25, 'freq': 2.2}, 'hover': {'amp': 0.08, 'freq': 1.5}},
    'mailtiny': {'model': 'dragon', 'visible': False, 'scale': 0.25, 'colors': C([70, 170, 110], [240, 230, 120], [200, 240, 200]), 'flap': {'amp': 0.6, 'freq': 14}, 'hover': {'amp': 0.25, 'freq': 4}},
    'letter': {'model': 'letter', 'visible': False},
    'dog': {'model': 'dog', 'visible': False},
    'dogsleep': {'model': 'dog_sleep', 'visible': False},
    'demoegg': {'model': 'egg', 'visible': False, 'colors': EGG_DEMO},
    'stone': {'model': 'egg_stone', 'pos': [17.8, 0.8, 23.4], 'yaw': 180},
    'miadragon_laugh': {'model': 'dragon_laugh', 'visible': False, 'scale': 3.0, 'colors': C([205, 40, 44], [250, 186, 56], [245, 150, 96]), 'flap': {'amp': 0.3, 'freq': 3}},
    'grandragon': {'model': 'dragon', 'visible': False, 'scale': 3.0, 'colors': C([150, 90, 200], [250, 200, 230], [220, 190, 250]), 'flap': {'amp': 0.2, 'freq': 1.6}, 'hover': {'amp': 0.06, 'freq': 1.2}},
    'momdragon': {'model': 'dragon', 'visible': False, 'scale': 3.0, 'colors': C([60, 150, 170], [240, 240, 200], [180, 230, 220]), 'flap': {'amp': 0.2, 'freq': 1.8}},
    'shoes': {'model': 'shoes', 'pos': [-14.4, 0.22, -46.7], 'yaw': -20, 'visible': False},
    'prints': {'model': 'footprints', 'pos': [-12, 0.22, -49.0], 'yaw': 0, 'visible': False},
    'eyes': {'model': 'eyes', 'visible': False},
    'owl': {'model': 'owl', 'visible': False},
    'tiny': {'model': 'dragon', 'visible': False, 'scale': 0.03, 'colors': C([60, 120, 235], [255, 214, 40], [160, 205, 255]), 'flap': {'amp': 0.7, 'freq': 16}},
}

# ---------------------------------------------------------------- dialogue: who says each quoted line (lip sync)
SPEAKERS = ['grandma', 'mom', 'ren', 'pip', 'mia', 'grandma']   # in script order
talk_spans, q_start = [], None
for k, (si, w, tt) in enumerate(word_t):
    if w.startswith('"'):
        q_start = tt
    if q_start is not None and w.endswith('"'):            # '"Pip!"' opens and closes on one word
        nxt = word_t[k + 1][2] if k + 1 < len(word_t) else tt + 0.6
        talk_spans.append((q_start, min(nxt, tt + 0.9)))
        q_start = None
assert len(talk_spans) == len(SPEAKERS), talk_spans


# ================================================================ THE PLAN (sentence by sentence)
i_hook = find('In this world')
i_hatch = find('And it hatches')
i_mia = find('Mia jumped')
i_mail = find('The mailman')
i_stone = find('And if your egg')
i_forever = find('Forever.')
i_hobbs = find('Old Mr. Hobbs')
i_dust = find('Every morning')
i_me = find('And me?')
i_most = find("I'm the most scared")
i_dogs = find("I'm scared of dogs")
i_dark = find("I'm scared of the dark")
i_dive = find("I'm scared of the diving")
i_bag = find('My egg has been')
i_gma = find('My grandma always')
i_kiddo = find("It's being scared")
i_never = find("I don't think")
i_night = find('The night before')
i_climb = find('I climbed')
i_edge = find('I got to the edge')
i_sneeze = find("Mia's dragon laughed")
i_dog = find('I stood next')
i_asleep = find('The dog fell')
i_nocrack = find("My egg didn't")
i_midnight = find('And at midnight')
i_mom = find('Then my mom')
i_seen = find('"Have you seen')
i_gone = find('My little sister')
i_shoes = find('Her shoes')
i_nobody = find('Nobody goes')
i_notdrag = find('Not even the dragons')
i_trees = find('The trees grow')
i_grown = find('All the grown-ups')
i_couldnt = find('Nobody could go')
i_except = find('Nobody except')
i_legs = find('My legs')
i_flash = find('My flashlight')
i_breathe = find('I was so scared')
i_went = find('And I went in')
i_heart = find('It was so dark')
i_branch = find('Branches')
i_howl = find('Something howled')
i_kept = find('But I kept')
i_pip = find('"Pip!"')
i_voice = find('And then, a tiny')
i_well = find('She was sitting')
i_picked = find('I picked')
i_wayout = find("I don't remember")
i_remember = find('I just remember')
i_burst = find('We burst')
i_crack1 = find('And then my egg cracked')
i_crack2 = find('Then cracked again')
i_quiet = find('Everybody went quiet')
i_out = find('Out of my bag')
i_mouse = find('Smaller than')
i_blue = find('Blue,')
i_mialaugh = find('Mia laughed')
i_thats = find('"That\'s it?"')
i_gmanot = find("But Grandma didn't")
i_smiled = find('She just smiled')
i_now = find('Now, every time')
i_bus = find("Mia's dragon is the size")
i_pocket = find('Mine fits')
i_only = find('But only one')

# ---------------------------------------------------------------- 1. hook (day, street): kids with eggs
X0 = -44
place(0, 'mia', X0, -10.5, 180); place(0, 'kid1', X0 - 4.5, -10.6, 185); place(0, 'kid2', X0 + 4.6, -10.4, 175)
for who, egg in (('mia', 'miaegg'), ('kid1', 'kidegg'), ('kid2', 'kid2egg')):
    P(0, 'attach', egg, actor=who, bone='chest', offset=HOLD, rot=[0, 0, 0]); P(0, 'show', egg)
    anim(0, who, 'cradle', S(i_hatch) - 0.05)
face(0, 'mia', 'happy'); face(0, 'kid1', 'happy'); face(0, 'kid2', 'smile')
shot('S1 hook: push in on kids holding eggs', 0, cam([X0, 4.2, 4], [X0, 3.8, -10.5]), cam([X0, 4.4, -3.2], [X0, 4.2, -10.5]), fov=(50, 44), ease='out')
shot('S1b egg close-up', W('In this world', 'tenth'), cam([X0 - 0.6, 3.8, -4.8], [X0, 3.2, -10.5]), cam([X0 - 0.5, 3.7, -5.6], [X0, 3.2, -10.5]), fov=(40, 36))
fx(0, 'riser')
# hatch demo on the kid1 egg -> baby green dragon
th = W('And it hatches', 'brave')
P(S(i_hatch) - 0.02, 'detach', 'kidegg', pos=[X0 - 4.5, 0.2, -8.6], yaw=0)
place(S(i_hatch), 'kid1', X0 - 4.5, -11.9, 185)   # step back so the hatchling doesn't touch his legs
shot('S2 the egg on the ground', S(i_hatch), cam([X0 - 6.5, 2.6, -3.4], [X0 - 4.5, 1.0, -8.6]), cam([X0 - 6.2, 2.4, -4.0], [X0 - 4.5, 1.0, -8.6]), fov=(42, 38), ease='out')
P(th - 0.02, 'place', 'babygreen', pos=[X0 - 4.5, 0.25, -8.6], yaw=200, scale=0.02)
hatch(th, 'kidegg', 'kidegg_bot', 'kidegg_top', [X0 - 4.5, 0.2, -8.6], 'babygreen', 0.3, scale=EGG_S)
face(th, 'kid1', 'happy'); anim(th, 'kid1', 'cheer', 1.2)

# ---------------------------------------------------------------- 2. Mia's dive (pool, day)
tm = S(i_mia)
P(tm - 0.03, 'hide', 'miaegg')
place(tm, 'mia', 203.6, -40, -90, 12.13)   # at the tip of the board (tip x 204.25, top y 12.33)
face(tm, 'mia', 'smug')
shot('S3 low angle up the high dive', tm, cam([208, 2.5, -30], [201, 13, -40]), cam([207, 2.5, -31], [202, 14.5, -40]), fov=(55, 50), ease='out')
tj = W('Mia jumped', 'jumped') + 0.25
act(tj, 'walk', actor='mia', to=[208.0, -40], speed=3.8, h=-1.0, yaw=-90, arc=8)   # a real jump: up off the tip, then falls clear of the board
anim(tj, 'mia', 'jump', 1.2)
face(tj, 'mia', 'laugh')
fx(tj, 'whoosh')
ts = tj + 1.1
act(ts, 'fx', kind='splash', at=[207.8, 0.9, -40], d=1.4, n=160, size=1.6, height=1.0)   # crown of droplets + foam + ripple rings on the water
fx(ts, 'splash')
shot('S4 Mia jumps', W('Mia jumped', 'diving'), cam([215, 7, -24], [206.5, 8, -40]), cam([215, 5, -25], [207.5, 3, -40]), fov=(50, 46))
# her egg hatches into a bus-sized dragon on the deck
tb = W('Mia jumped', 'dragon')
place(tb - 0.4, 'mia', 200, -24, 160, 0.8)
face(tb, 'mia', 'happy')
P(tb - 1.2, 'place', 'miaegg', pos=[205, 1.0, -21.5], yaw=0); P(tb - 1.2, 'show', 'miaegg')
P(tb + 0.2, 'place', 'miadragon', pos=[220, 1.0, -24], yaw=90, scale=0.3)
hatch(tb + 0.25, 'miaegg', 'miaegg_bot', 'miaegg_top', [205, 1.0, -21.5], 'miadragon', 3.0, scale=EGG_S)
act(tb + 0.3, 'fx', kind='smoke', at=[214, 3, -24], d=0.8, n=40)
fx(tb + 0.3, 'roar')
anim(tb + 0.4, 'mia', 'cheer', 1.4)
shot('S5 bus-sized dragon', tb, cam([207, 6, 4], [210, 5, -22]), cam([212, 10, 18], [216, 9, -24]), fov=(56, 64), ease='out', shake=0.05)

# ---------------------------------------------------------------- 3. mailman vs dog (street, day)
tml = S(i_mail)
place(tml, 'mailman', 40, -10.5, 180)
P(tml - 0.02, 'place', 'dog', pos=[40, 0.2, -5.5], yaw=0); P(tml, 'show', 'dog')
face(tml, 'mailman', 'angry'); anim(tml, 'mailman', 'arms_out', 1.6)
shot('S6 mailman faces the dog', tml, cam([46, 3.0, -2.5], [40, 3.0, -8]), cam([45, 3.2, -3.5], [40, 3.6, -9]), fov=(52, 46), shake=0.03)
fx(tml + 0.2, 'bark')
tt2 = W('The mailman', 'his')
P(tt2 - 0.02, 'hide', 'dog')
face(tt2, 'mailman', 'smug')
P(tt2 - 0.02, 'place', 'mailtiny', pos=[41.8, 4.6, -10.5], yaw=180); P(tt2, 'show', 'mailtiny')
P(tt2 - 0.02, 'place', 'letter', pos=[41.8, 4.4, -11.6], yaw=90); P(tt2, 'show', 'letter')
P(W('The mailman', 'delivers'), 'move', 'mailtiny', to=[47, 4.0, -13.5], d=1.2)
P(W('The mailman', 'delivers'), 'move', 'letter', to=[47, 3.8, -14.6], d=1.2)
shot('S7 his tiny dragon delivers letters', tt2, cam([44.5, 5.2, -5.0], {'prop': 'mailtiny', 'y': 0}), cam([47.5, 5.0, -8.0], {'prop': 'mailtiny', 'y': 0}), fov=(44, 40))
fx(tt2, 'sparkle')

# ---------------------------------------------------------------- 4. 13 -> stone ; Mr. Hobbs
tst = S(i_stone)
P(tst - 0.02, 'place', 'demoegg', pos=[17.8, 0.8, 23.4], yaw=180); P(tst, 'show', 'demoegg'); P(tst, 'hide', 'stone')
shot('S8 an unhatched egg', tst, cam([17.0, 2.2, 19.0], [17.8, 1.3, 23.4]), cam([17.2, 2.0, 20.0], [17.8, 1.3, 23.4]), fov=(40, 36))
tsn = W('And if your egg', 'stone')
P(tsn, 'hide', 'demoegg'); P(tsn, 'show', 'stone')
act(tsn, 'fx', kind='smoke', at=[17.8, 1.4, 23.4], d=0.6, n=30)
fx(tsn, 'stone')
shot('S9 FOREVER (snap)', S(i_forever), cam([17.5, 2.3, 19.6], [17.8, 1.4, 23.4]), cam([17.6, 2.1, 20.5], [17.8, 1.4, 23.4]), fov=(36, 28), ease='out', shake=0.04)
fx(S(i_forever), 'womp')
th2 = S(i_hobbs)
place(th2, 'hobbs', 15.6, 23.4, -90)
face(th2, 'hobbs', 'smile')
shot('S10 Mr. Hobbs on his porch', th2, cam([24, 4.4, 15], [16.5, 3.8, 23.4]), cam([22.5, 4.4, 16.5], [16.5, 4.0, 23.4]), fov=(48, 44))
anim(S(i_dust), 'hobbs', 'dust', sent_t[i_dust][1] - S(i_dust) + 0.3)
face(S(i_dust), 'hobbs', 'happy')
shot('S11 he dusts it every morning', S(i_dust), cam([19.5, 4.7, 19.5], A('hobbs', 4.5)), cam([19.0, 4.7, 20.3], A('hobbs', 4.5)), fov=(44, 40))

# ---------------------------------------------------------------- 5. And me? (Ren)
tr = S(i_me)
place(tr, 'ren', -15, -10.5, 180)
face(tr, 'ren', 'scared'); anim(tr, 'ren', 'shiver', S(i_dogs) - tr)
shot('S12 And me? snap in on Ren', tr, cam([-15, 4.4, -1], A('ren', 4.4)), cam([-15, 4.6, -5.5], A('ren', 4.6)), fov=(46, 40), ease='out')
fx(tr, 'whoosh')
td = S(i_dogs)
P(td - 0.02, 'place', 'dog', pos=[-19.5, 0.2, -7.5], yaw=-125); P(td, 'show', 'dog')
anim(td, 'ren', 'scared', 1.4); face(td, 'ren', 'scared')
shot('S13 scared of dogs', td, cam([-12.5, 3.8, 3.0], [-17, 2.6, -8.5]), cam([-13.0, 3.8, 1.6], [-17, 2.8, -8.8]), fov=(52, 50), shake=0.05)
fx(td + 0.1, 'bark')
tdk = S(i_dark)
P(tdk, 'hide', 'dog')
place(tdk, 'ren', -12, -54.5, 180)   # facing us, the dark woods behind him
face(tdk, 'ren', 'scared'); anim(tdk, 'ren', 'shiver', 1.6)
shot('S14 scared of the dark woods', tdk, cam([-13.4, 4.8, -48.2], A('ren', 4.4)), cam([-13.1, 4.7, -49.3], A('ren', 4.5)), fov=(50, 46))
tdv = S(i_dive)
place(tdv, 'ren', 186.5, -44, -60, 0.8)
face(tdv, 'ren', 'scared'); anim(tdv, 'ren', 'lookup', 1.8)
shot('S15 scared of the diving board', tdv, cam([181.5, 3.8, -47.5], [190, 9, -42]), cam([182.0, 3.9, -47.0], [190, 9.4, -42]), fov=(64, 60))

# ---------------------------------------------------------------- 6. egg in the backpack, three years
tbg = S(i_bag)
place(tbg, 'ren', -15, -10.5, 0)
face(tbg, 'ren', 'sad')
shot('S16 the egg in my backpack (from behind)', tbg, cam([-12.6, 5.4, -4.4], [-15, 3.7, -10.5]), cam([-13.4, 5.2, -5.4], [-15, 3.8, -10.5]), fov=(40, 36))
twig = W('My egg has been', 'wiggled')
shot('S16b ...not even wiggled (static close)', W('My egg has been', 'hasn\'t'), cam([-15.5, 5.0, -7.2], [-15, 4.0, -10.0]), cam([-15.5, 5.0, -7.2], [-15, 4.0, -10.0]), fov=(34, 34), ease='linear')

# ---------------------------------------------------------------- 7. grandma (front porch, day)
tg = S(i_gma)
place(tg, 'grandma', -13.6, -24.4, 160); place(tg, 'ren', -16.0, -21.8, 200)   # staggered: Ren a step in front, so arms never meet (bodies are 4 wide)
face(tg, 'grandma', 'smile'); face(tg, 'ren', 'neutral')
P(tg - 0.02, 'place', 'grandragon', pos=[6, 0.2, -1], yaw=95); P(tg, 'show', 'grandragon')
shot('S17 grandma on the porch', tg, cam([-15.2, 4.8, -12.6], [-14.9, 4.0, -24]), cam([-15.2, 4.8, -13.8], [-14.9, 4.1, -24]), fov=(48, 46))
shot('S17c grandma says (medium, her line)', W('My grandma always', 'Being'), cam(front_cam(-13.6, -24.4, 160, 5.6, 4.8, 0.9), A('grandma', 4.4)), cam(front_cam(-13.6, -24.4, 160, 5.0, 4.8, 0.8), A('grandma', 4.4)), fov=(44, 42))
tk = S(i_kiddo)
anim(tk, 'grandma', 'nod', 1.6); face(tk, 'grandma', 'happy')
shot('S18 grandma close: scared and doing it anyway', tk, cam(front_cam(-13.6, -24.4, 160, 4.4, 4.8, -0.6), A('grandma', 4.6)),
     cam(front_cam(-13.6, -24.4, 160, 3.7, 4.8, -0.5), A('grandma', 4.6)), fov=(42, 38))
face(W("It's being scared", 'anyway'), 'ren', 'smile')
shot('S18b Ren listens', W("It's being scared", 'doing'), cam(front_cam(-16.0, -21.8, 200, 4.0, 4.7, 0.6), A('ren', 4.6)), cam(front_cam(-16.0, -21.8, 200, 3.6, 4.7, 0.5), A('ren', 4.6)), fov=(42, 40))
tnv = S(i_never)
place(tnv, 'grandma', -8, -5.5, 120)
anim(tnv, 'grandma', 'laugh', 1.5); face(tnv, 'grandma', 'laugh')
shot('S19 fearless grandma + her bus-sized dragon', tnv, cam([-4, 5, 10], A('grandma', 4.5)), cam([-2, 7, 18], [4, 8, -2]), fov=(50, 62))
fx(tnv + 0.3, 'roar')

# ---------------------------------------------------------------- 8. the night before (dusk)
tn = S(i_night)
act(tn, 'light', preset='dusk', d=0.6)
P(tn, 'hide', 'grandragon')
place(tn, 'ren', -15, -10.5, 180)
face(tn, 'ren', 'angry')
shot('S20 the night before: Ren decides', tn, cam([-15, 3.2, -3], A('ren', 4.6)), cam([-15, 3.6, -5], A('ren', 4.8)), fov=(52, 46), ease='out')
fx(tn, 'riser')
tc = S(i_climb)
place(tc, 'ren', 189.4, -40, -90, 0.8)
walk(tc + 0.05, 'ren', 189.6, -40, 0.16, h=10.9, yaw=-90)
anim(tc, 'ren', 'climb', sent_t[i_climb][1] - tc + 0.2)
face(tc, 'ren', 'scared')
shot('S21 climbing the ladder', tc, cam([185.5, 4, -32], A('ren', 3.5)), cam([185.5, 10.5, -32], A('ren', 4.2)), fov=(50, 50), ease='linear')
te = S(i_edge)
place(te, 'ren', 203.2, -40, -90, 12.13)
anim(te, 'ren', 'lookdown', W('I got to the edge', 'climbed') - te)
face(te, 'ren', 'scared')
shot('S22 the edge, looking down', te, cam([196.0, 21.5, -43.5], [208, 1.0, -40]), cam([196.8, 21.0, -43.0], [208, 1.0, -40]), fov=(60, 54), shake=0.04)
tbk = W('I got to the edge', 'climbed')
walk(tbk, 'ren', 195.5, -40, 5.0, yaw=-90)
face(tbk, 'ren', 'sad')
shot('S23 ...and climbed right back', tbk, cam([206, 9, -28], A('ren', 4)), cam([205, 9.5, -29], A('ren', 4)), fov=(50, 50))
tsz = S(i_sneeze)
place(tsz, 'mia', 206, -25.5, 200, 0.8)
P(tsz - 0.02, 'place', 'miadragon', pos=[226, 1.0, -24], yaw=90, scale=3.0); P(tsz, 'show', 'miadragon')
face(tsz, 'mia', 'laugh')
tfi = W("Mia's dragon laughed", 'sneezed')
# the dragon laughs: laughing face (eyes squeezed shut, jaw open), rocking back and bouncing, until it sneezes
P(tsz - 0.03, 'place', 'miadragon_laugh', pos=[226, 1.0, -24], yaw=90, scale=3.0)
P(tsz, 'hide', 'miadragon'); P(tsz, 'show', 'miadragon_laugh')
P(tsz, 'laugh', 'miadragon_laugh', d=tfi - tsz, amp=9, bounce=0.9, freq=14)
P(tfi - 0.03, 'hide', 'miadragon_laugh'); P(tfi - 0.03, 'show', 'miadragon')
fx(tsz + 0.1, 'laugh')
shot("S24 Mia's dragon laughs", tsz, cam([199, 17.5, -19], [218, 16.8, -24]), cam([201, 17.8, -20], [218, 16.8, -24]), fov=(50, 46))
act(tfi, 'fx', kind='fire', at={'prop': 'miadragon', 'local': [0, 4.65, -4.4]}, dir=[-1, 0.2, 0.3], d=0.9, size=3.0, speed=20)
fx(tfi, 'fire')
shot('S25 ...it sneezed fire', W("Mia's dragon laughed", 'so'), cam([218, 12, 16], [212, 13, -24]), cam([216, 12.5, 18], [208, 13, -24]), fov=(62, 66), shake=0.08)

# ---------------------------------------------------------------- 9. the neighbor's dog
tdg = S(i_dog)
P(tdg, 'hide', 'miadragon')
place(tdg, 'ren', -20, -10.5, 180)
P(tdg - 0.02, 'place', 'dog', pos=[-24.0, 0.2, -10.2], yaw=-90); P(tdg, 'show', 'dog')
face(tdg, 'ren', 'scared'); anim(tdg, 'ren', 'shiver', sent_t[i_dog][1] - tdg)
shot('S26 stood next to the dog for a minute', tdg, cam([-21, 3.6, -2.5], [-21.6, 3.0, -10.4]), cam([-21.2, 3.6, -3.6], [-21.6, 3.2, -10.4]), fov=(48, 44), ease='linear')
tas = S(i_asleep)
P(tas, 'hide', 'dog'); P(tas - 0.02, 'place', 'dogsleep', pos=[-24.0, 0.2, -10.2], yaw=-90); P(tas, 'show', 'dogsleep')
face(tas, 'ren', 'neutral')
act(tas + 0.2, 'fx', kind='sparkle', at=[-23.2, 2.0, -10.2], d=1.0, color=[0.8, 0.85, 1.0], n=10, radius=1.2)
shot('S27 the dog fell asleep', tas, cam([-22.4, 2.8, -4.2], [-22.6, 1.0, -10.2]), cam([-22.4, 2.6, -4.8], [-22.6, 1.0, -10.2]), fov=(42, 38))
fx(tas, 'snore')
tnc = S(i_nocrack)
P(tnc, 'hide', 'dogsleep'); P(tnc, 'hide', 'renegg')
P(tnc, 'attach', 'handegg', actor='ren', bone='chest', offset=HOLD, rot=[0, 0, 0]); P(tnc, 'show', 'handegg')
anim(tnc, 'ren', 'cradle', S(i_mom) - tnc); face(tnc, 'ren', 'sad')
place(tnc, 'ren', -15, -10.5, 180)
shot('S28 my egg didn\'t even crack', tnc, cam([-14.6, 4.2, -6.2], [-15, 3.0, -11.4]), cam([-14.7, 4.0, -6.8], [-15, 3.0, -11.4]), fov=(38, 34))
tmd = S(i_midnight)
act(tmd, 'light', preset='night', d=0.8)
face(tmd, 'ren', 'sad')
shot('S29 at midnight: stone', tmd, cam([-15, 4.7, -4.5], A('ren', 4.4)), cam([-15, 4.7, -6.2], A('ren', 4.5)), fov=(44, 38), ease='out')
fx(tmd, 'tick')

# ---------------------------------------------------------------- 10. mom: have you seen Pip? (backyard, night)
tmo = S(i_mom)
place(tmo, 'ren', -13.6, -48.4, 0)   # beside the door, so mom doesn't run into him
P(tmo, 'hide', 'handegg'); P(tmo, 'show', 'renegg')
place(tmo, 'mom', -12, -44.6, 0)
walk(tmo + 0.15, 'mom', -10.2, -49.5, 13)
face(tmo, 'mom', 'scared'); face(tmo, 'ren', 'shock')
shot('S30 mom comes running out', tmo, cam([-7.5, 4.6, -56], [-11.5, 4.0, -47]), cam([-8, 4.6, -55], [-11, 4.2, -48]), fov=(48, 44))
fx(tmo, 'door')
tse = S(i_seen)
anim(tse, 'mom', 'yell', sent_t[i_seen][1] - tse)
shot('S31 "Have you seen Pip?"', tse, cam([-12.2, 4.8, -53.6], A('mom', 4.6)), cam([-12.0, 4.8, -52.8], A('mom', 4.6)), fov=(42, 36), shake=0.04)
tgo = S(i_gone)
face(tgo, 'ren', 'scared')
shot('S32 my little sister was gone (snap on Ren)', tgo, cam(front_cam(-13.6, -48.4, 0, 6.5, 4.7), A('ren', 4.6)), cam(front_cam(-13.6, -48.4, 0, 3.2, 4.8), A('ren', 4.7)), fov=(44, 36), ease='out')
fx(tgo, 'womp')
tsh = S(i_shoes)
P(tsh, 'show', 'shoes'); P(tsh, 'show', 'prints')
shot('S33 her shoes by the back door', tsh, cam([-17.8, 3.0, -49.0], [-14.4, 0.5, -46.7]), cam([-17.6, 2.8, -48.7], [-14.4, 0.5, -46.7]), fov=(44, 40))
tfp = W('Her shoes', 'footprints')
shot('S34 footprints into the Whisper Woods', tfp, cam([-12.6, 1.6, -47.5], [-12, 0.6, -70]), cam([-12.4, 1.8, -51.5], [-12, 1.5, -72]), fov=(50, 46), ease='linear')

# ---------------------------------------------------------------- 11. nobody goes in
tnb = S(i_nobody)
shot('S35 KEEP OUT sign', tnb, cam([-16.6, 4.6, -47.6], [-17.1, 4.2, -57.4]), cam([-16.7, 4.5, -48.6], [-17.1, 4.2, -57.4]), fov=(50, 46))
fx(tnb, 'wind')
tnd = S(i_notdrag)
place(tnd, 'mailman', -30, -52, 0)
P(tnd - 0.02, 'place', 'mailtiny', pos=[-30, 5.0, -54.5], yaw=0); P(tnd, 'show', 'mailtiny'); P(tnd, 'hide', 'letter')
P(S(i_trees), 'move', 'mailtiny', to=[-30, 5.0, -63.2], d=1.0, ease='out')
face(tnd, 'mailman', 'scared')
shot('S36 not even the dragons', tnd, cam([-27.2, 5.6, -49.4], [-30, 5, -55]), cam([-27.6, 5.6, -50.4], [-30, 5, -55.5]), fov=(46, 42))
tsk = W('The trees grow', 'stuck')
act(tsk, 'fx', kind='sparkle', at={'prop': 'mailtiny', 'local': [0, 4, 0]}, d=0.6, color=[1, 1, 0.6], n=8, radius=1.0)
shot('S37 even the smallest gets stuck', S(i_trees), cam([-29.2, 5.6, -58.8], [-30, 5.4, -63.2]), cam([-29.4, 5.5, -59.6], [-30, 5.4, -63.2]), fov=(42, 38), shake=0.05)
fx(tsk, 'stuck')

# ---------------------------------------------------------------- 12. the grown-ups at the edge
tgr = S(i_grown)
crowd = {'mom': (-24.5, -55.5), 'grandma': (-19.5, -55.5), 'hobbs': (-7.5, -55.5), 'mailman': (-3.0, -55.5), 'mia': (1.5, -55)}   # >= 4.5 apart: bodies are 4 wide with arms
for who, (x, z) in crowd.items():
    place(tgr, who, x, z, 0)
    face(tgr, who, 'scared')
P(tgr, 'hide', 'mailtiny')
P(tgr - 0.02, 'place', 'miadragon', pos=[14, 0.2, -46], yaw=0, scale=3.0); P(tgr, 'show', 'miadragon')
P(tgr - 0.02, 'place', 'momdragon', pos=[-39, 0.2, -50], yaw=-90, scale=3.0); P(tgr, 'show', 'momdragon')
place(tgr, 'ren', -12, -50, 0)
P(tgr, 'attach', 'flash', actor='ren', bone='rhand', offset=[0, 0, 0], rot=[-90, 0, 0]); P(tgr, 'show', 'flash')
anim(tgr, 'ren', 'hold', S(i_picked) + 0.3 - tgr)   # flashlight arm until he drops it to carry Pip
anim(W('All the grown-ups', 'yelling'), 'mom', 'yell', 2.0); anim(W('All the grown-ups', 'yelling') + 0.2, 'grandma', 'yell', 1.8)
face(W('All the grown-ups', 'yelling'), 'mom', 'shock')
shot('S38 grown-ups with bus-sized dragons (pan, from behind)', tgr, cam([-28, 9, -46.5], [-23, 3.5, -57]), cam([-6, 9, -46.5], [-3, 3.5, -57]), fov=(64, 64), ease='linear')
fx(W('All the grown-ups', 'yelling'), 'yell')
shot('S39 mom yells her name', W('All the grown-ups', 'yelling'), cam(front_cam(-24.5, -55.5, 0, 4.0, 4.8, 0.6), A('mom', 4.6)), cam(front_cam(-24.5, -55.5, 0, 3.4, 4.8, 0.5), A('mom', 4.6)), fov=(44, 40))
tcg = S(i_couldnt)
P(tcg - 0.02, 'place', 'miadragon', pos=[7, 0.2, -46], yaw=0, scale=3.0)
P(tcg, 'move', 'miadragon', to=[7, 0.2, -50.5], d=0.6, ease='out')
act(tcg + 0.6, 'fx', kind='smoke', at=[7, 12, -63], d=0.6, n=24)
shot("S40 Mia's dragon can't fit", tcg, cam([7, 34, -16], [7, 5, -60]), cam([7, 33, -18], [7, 5, -60]), fov=(50, 48), shake=0.07)
fx(tcg + 0.6, 'crash')
tex = S(i_except)
face(tex, 'ren', 'scared'); anim(tex, 'ren', 'shiver', S(i_went) - tex)
shot('S41 ...except a kid with no dragon', tex, cam([-12, 4.6, -60], A('ren', 4.4)), cam([-12, 4.7, -57], A('ren', 4.6)), fov=(48, 40), ease='out')
fx(tex, 'riser')

# ---------------------------------------------------------------- 13. shaking ; going in
tl = S(i_legs)
shot('S42 my legs were shaking', tl, cam([-10.6, 1.8, -56.0], [-12, 1.8, -50]), cam([-10.7, 1.7, -56.6], [-12, 1.8, -50]), fov=(50, 48), shake=0.06)
tfl = S(i_flash)
shot('S43 my flashlight was shaking', tfl, cam([-9.5, 2.5, -53.6], {'prop': 'flash', 'y': 0.3}), cam([-9.7, 2.5, -53.2], {'prop': 'flash', 'y': 0.3}), fov=(42, 40), shake=0.08)
tbr = S(i_breathe)
shot("S44 so scared I couldn't breathe", tbr, cam(front_cam(-12, -50, 0, 3.0, 4.8), A('ren', 4.7)), cam(front_cam(-12, -50, 0, 2.4, 4.8), A('ren', 4.7)), fov=(40, 34), shake=0.05)
fx(tbr, 'heartbeat')
tw = S(i_went)
face(tw, 'ren', 'angry')
walk(tw + 0.1, 'ren', -12, -58, 3.2)
walk(tw + 0.1 + 8 / 3.2, 'ren', -8, -68, 3.2)
shot('S45 and I went in anyway', tw, cam([-12.6, 5.4, -46.6], [-11, 3.8, -64]), cam([-12.4, 5.4, -48.2], [-10, 3.8, -66]), fov=(50, 46), ease='linear')
fx(tw, 'whoosh')

# ---------------------------------------------------------------- 14. inside the woods (night)
th3 = S(i_heart)
act(th3, 'light', preset='woods', d=0.5)
place(th3, 'ren', -8, -68, 180 + 22)
walk(th3 + 0.05, 'ren', -14, -78, 3.0)
face(th3, 'ren', 'scared')
for who in ('mom', 'grandma', 'hobbs', 'mailman', 'mia'):
    place(th3, who, OFF[0], OFF[1], 0)
for d in ('miadragon', 'grandragon', 'momdragon'):
    P(th3, 'hide', d)
shot('S46 so dark I could hear my heartbeat', th3, cam([-6.0, 4.6, -73.5], A('ren', 4.5)), cam([-10.5, 4.6, -82.5], A('ren', 4.5)), fov=(48, 46), ease='linear')
fx(th3, 'heartbeat'); fx(th3 + 0.9, 'heartbeat')
tbch = S(i_branch)
anim(tbch, 'ren', 'scared', 1.4)
shot('S47 branches grabbed at my arms', tbch, cam([-13.8, 4.8, -74.2], A('ren', 4.4)), cam([-14.4, 4.7, -75.6], A('ren', 4.4)), fov=(44, 40), shake=0.06)
fx(tbch, 'rustle')
thw = S(i_howl)
face(thw, 'ren', 'shock'); anim(thw, 'ren', 'scared', 1.4)
P(thw - 0.02, 'place', 'eyes', pos=[-9.5, 4.0, -87.5], yaw=150); P(thw, 'show', 'eyes')
shot('S48 something howled (eyes in the dark)', thw, cam([-14.8, 5.6, -75.6], [-9.5, 4.0, -87.5]), cam([-14.6, 5.5, -76.4], [-9.5, 4.0, -87.5]), fov=(40, 32), ease='out')
fx(thw, 'howl')
tkg = S(i_kept)
P(tkg, 'hide', 'eyes')
place(tkg, 'ren', -14, -78, 180 - 34)
walk(tkg + 0.05, 'ren', -6, -90, 4.2)
face(tkg, 'ren', 'angry')
shot('S49 but I kept going (low angle)', tkg, cam([-8.5, 1.4, -88], A('ren', 4.4)), cam([-7.6, 1.6, -89.4], A('ren', 4.6)), fov=(54, 50), ease='linear')
tpp = S(i_pip)
place(tpp, 'ren', -6, -90, 180 - 40)
anim(tpp, 'ren', 'yell', sent_t[i_pip][1] - tpp + 0.3); face(tpp, 'ren', 'shock')
shot('S50 "Pip!" (crane up)', tpp, cam([-3.6, 6, -86.5], A('ren', 4)), cam([-2.8, 9.4, -84.5], A('ren', 3.5)), fov=(46, 58), ease='out')
fx(tpp, 'echo')
tvc = S(i_voice)
walk(tvc, 'ren', 2, -100, 4.0)
face(tvc, 'ren', 'scared')
place(tvc, 'pip', 5.0, -108.6, 210, -1.4)
anim(tvc, 'pip', 'sit_hold', S(i_burst) - tvc + 0.5)   # arms around the owl, inside Ren's arms when carried; face(tvc, 'pip', 'sad')
P(tvc, 'attach', 'owl', actor='pip', bone='chest', offset=[0, -0.5, -0.5], rot=[0, 0, 0]); P(tvc, 'show', 'owl')
shot('S51 a tiny voice: "Ren?"', tvc, cam([-1.0, 4.4, -96], [5, 2.6, -108.6]), cam([1.2, 4.0, -100], [5, 2.6, -108.6]), fov=(46, 40), ease='linear')
fx(W('And then, a tiny', 'Ren'), 'sparkle')

# ---------------------------------------------------------------- 15. Pip by the well
twl = S(i_well)
shot('S52 Pip by the old well, crying', twl, cam(front_cam(5.0, -108.6, 210, 4.8, 3.5), [5.0, 2.9, -108.6]), cam(front_cam(5.0, -108.6, 210, 4.0, 3.3), [5.0, 2.9, -108.6]), fov=(46, 42))
shot('S53 the lost baby owl', W('She was sitting', 'holding'), cam(front_cam(5.0, -108.6, 210, 4.2, 2.8), {'prop': 'owl', 'y': 0.4}), cam(front_cam(5.0, -108.6, 210, 3.6, 2.7), {'prop': 'owl', 'y': 0.4}), fov=(40, 36))
fx(W('She was sitting', 'owl'), 'hoot')
tpk = S(i_picked)
place(tpk, 'ren', 3.0, -106.0, 210 - 180 + 180)
act(tpk + 0.35, 'ride', actor='pip', on='ren', offset=[0, 0.9, -1.35])
face(tpk + 0.35, 'pip', 'scared')
anim(tpk + 0.35, 'ren', 'carry', S(i_burst) + 2.0 - tpk)
P(tpk + 0.3, 'hide', 'flash')   # he needs both arms to carry her
face(tpk, 'ren', 'angry')
run = [(2, -100), (-6, -90), (-14, -78), (-8, -68), (-12, -58), (-12, -52.5)]
tt3 = tpk + 0.55
for (x, z) in run:
    walk(tt3, 'ren', x, z, 15)
    prev = run[run.index((x, z)) - 1] if run.index((x, z)) else (3.0, -106.0)
    tt3 += math.hypot(x - prev[0], z - prev[1]) / 15
shot('S54 I picked her up and ran', tpk, cam([-1.0, 5.0, -95.0], A('ren', 4.0)), cam([-9.5, 5.0, -84.5], A('ren', 4.0)), fov=(50, 50), ease='linear')
fx(tpk + 0.55, 'whoosh')
two = S(i_wayout)
shot('S55 running away into the dark (from behind)', two, cam([1.5, 5.2, -99.0], A('ren', 4.0)), cam([-1.0, 5.2, -95.5], A('ren', 4.0)), fov=(46, 40), ease='linear', shake=0.05)
trm = S(i_remember)
shot('S56 just running (low, passing)', trm, cam([-5.0, 1.2, -66], A('ren', 4)), cam([-6.0, 1.4, -64], A('ren', 4)), fov=(56, 56), ease='linear', shake=0.06)

# ---------------------------------------------------------------- 16. burst out ; the town cheers
tbu = S(i_burst)
act(tbu, 'light', preset='night', d=0.35)
cheer_pos = {'mom': (-17.5, -51.5, -90), 'grandma': (-20.5, -54, -70), 'hobbs': (-5.6, -51.5, 90), 'mailman': (-3.5, -54.5, 70), 'mia': (-6.5, -56.4, 110)}
for who, (x, z, y) in cheer_pos.items():
    place(tbu, who, x, z, y)
    face(tbu + 0.6, who, 'happy')
    anim(tbu + 0.6, who, 'cheer', 1.6)
P(tbu - 0.02, 'place', 'miadragon', pos=[14, 0.2, -47], yaw=-20, scale=1.9); P(tbu, 'show', 'miadragon')
P(tbu - 0.02, 'place', 'grandragon', pos=[-34, 0.2, -47], yaw=20); P(tbu, 'show', 'grandragon')
shot('S57 we burst out of the trees', tbu, cam([-3, 7.5, -47], [-12, 4, -53.5]), cam([-3.5, 7.8, -47.3], [-12, 4, -53.5]), fov=(60, 64), ease='out')
act(tbu + 0.6, 'fx', kind='sparkle', at=[-12, 7.5, -52.5], d=1.4, n=30, radius=4)
fx(tbu + 0.6, 'cheer')
tc1 = S(i_crack1)
act(tc1 - 0.05, 'unride', actor='pip')
place(tc1, 'pip', -9.3, -49.6, 150)   # a step away from Ren (no arm overlap)
face(tc1, 'ren', 'shock'); face(tc1, 'pip', 'shock')
for who in cheer_pos:
    face(tc1 + 0.1, who, 'shock')
place(tc1, 'ren', -12, -52.5, 180)
twk = W('And then my egg cracked', 'cracked')
BAG = dict(actor='ren', bone='back', offset=[0, 0.4, 0.45], rot=[0, 180, 0])   # cracked side faces out of the bag (to camera)
P(twk - 0.03, 'attach', 'renegg_c1', **BAG); P(twk, 'hide', 'renegg'); P(twk, 'show', 'renegg_c1')
act(twk, 'fx', kind='shards', at={'prop': 'renegg_c1', 'local': [0, 0.8, -0.4]}, d=0.5, n=5)
P(twk, 'wobble', 'renegg_c1', d=0.4, amp=9)
shot('S58 crack', tc1, cam([-12, 4.4, -56.4], [-12, 3.9, -52.0]), cam([-12, 4.4, -55.8], [-12, 3.9, -52.0]), fov=(38, 34), shake=0.05)
fx(twk, 'crack')
tc2 = S(i_crack2)
P(tc2 + 0.22, 'attach', 'renegg_c2', **BAG); P(tc2 + 0.25, 'hide', 'renegg_c1'); P(tc2 + 0.25, 'show', 'renegg_c2')
act(tc2 + 0.25, 'fx', kind='shards', at={'prop': 'renegg_c2', 'local': [0, 0.75, 0]}, d=0.6, n=12)
act(tc2 + 0.3, 'fx', kind='sparkle', at={'prop': 'renegg_c2', 'local': [0, 0.75, 0]}, d=0.6, n=6, radius=0.5, color=[1.0, 0.8, 0.4])
P(tc2 + 0.25, 'wobble', 'renegg_c2', d=0.5, amp=15)
shot('S59 crack again (closer)', tc2, cam([-12, 4.4, -55.6], [-12, 4.0, -53.0]), cam([-12, 4.4, -55.2], [-12, 4.0, -53.0]), fov=(34, 30), shake=0.08)
fx(tc2 + 0.25, 'crack')
tq = S(i_quiet)
shot('S60 everybody went quiet', tq, cam([-12, 8.5, -46.7], [-12, 4.0, -56]), cam([-12, 8.6, -46.8], [-12, 4.0, -56]), fov=(64, 62), ease='linear')
fx(tq, 'silence')

# ---------------------------------------------------------------- 17. the tiniest dragon
tou = S(i_out)
P(tou, 'hide', 'renegg_c2')
P(tou, 'attach', 'renegg_bot', actor='ren', bone='back', offset=[0, 0.4, 0.45], rot=[0, 0, 0]); P(tou, 'show', 'renegg_bot')
P(tou - 0.02, 'place', 'renegg_top', pos=[-12, 3.6, -53.45], yaw=0, scale=0.66); P(tou, 'show', 'renegg_top')
P(tou, 'move', 'renegg_top', to=[-12.8, 5.0, -54.4], pitch=140, roll=30, d=0.35, ease='out')
P(tou + 0.35, 'move', 'renegg_top', to=[-13.3, 0.25, -55.2], pitch=175, roll=50, d=0.45, ease='in')
act(tou, 'fx', kind='shards', at=[-12, 4.3, -53.5], d=0.7, n=20, color=[0.4, 0.55, 0.95])
fx(tou, 'crack')
P(tou, 'attach', 'tiny', actor='ren', bone='back', offset=[0, 0.92, 0.55], rot=[0, 180, 0]); P(tou, 'show', 'tiny')
P(W('Out of my bag', 'anyone'), 'attach', 'tiny', actor='ren', bone='torso', offset=[0.62, 1.13, -0.1], rot=[0, 0, 0])   # standing on the backpack strap
face(tou, 'ren', 'shock')
shot('S61 out of my bag crawled the tiniest dragon', tou, cam([-12.3, 5.0, -55.6], [-12, 4.2, -53.3]), cam([-12.2, 4.9, -55.1], [-12, 4.2, -53.3]), fov=(38, 34))
act(W('Out of my bag', 'tiniest'), 'fx', kind='sparkle', at={'prop': 'tiny', 'local': [0, 0.5, 0]}, d=0.9, n=14, radius=1.2)
fx(W('Out of my bag', 'tiniest'), 'sparkle')
tms = S(i_mouse)
face(tms, 'ren', 'happy')
shot('S62 smaller than a mouse', tms, cam([-13.2, 4.55, -51.4], [-12.62, 4.42, -52.5]), cam([-13.0, 4.5, -51.7], [-12.62, 4.42, -52.5]), fov=(30, 26))
tbl = S(i_blue)
act(tbl, 'fx', kind='sparkle', at={'prop': 'tiny', 'local': [0, 0.5, 0]}, d=0.9, n=10, radius=1)
shot('S63 blue, with little yellow wings', tbl, cam([-13.25, 4.62, -52.1], [-12.62, 4.42, -52.5]), cam([-13.15, 4.6, -52.2], [-12.62, 4.42, -52.5]), fov=(30, 28))
fx(tbl, 'flutter')
tml2 = S(i_mialaugh)
anim(tml2, 'mia', 'pointlaugh', sent_t[i_thats][1] - tml2); face(tml2, 'mia', 'laugh')
shot('S64 Mia laughed: "That\'s it?"', tml2, cam(front_cam(-6.5, -56.4, 110, 4.6, 4.9), A('mia', 4.7)), cam(front_cam(-6.5, -56.4, 110, 3.8, 4.9), A('mia', 4.7)), fov=(44, 40))
fx(tml2, 'laugh')
tgn = S(i_gmanot)
face(tgn, 'grandma', 'neutral')
shot("S65 but Grandma didn't laugh", tgn, cam(front_cam(-20.5, -54, -70, 4.2, 4.8), A('grandma', 4.6)), cam(front_cam(-20.5, -54, -70, 3.6, 4.8), A('grandma', 4.6)), fov=(42, 38))
tsm = S(i_smiled)
face(tsm, 'grandma', 'smile'); anim(tsm, 'grandma', 'nod', 1.2)
shot('S66 she just smiled', tsm, cam(front_cam(-20.5, -54, -70, 3.4, 4.8), A('grandma', 4.7)), cam(front_cam(-20.5, -54, -70, 3.0, 4.8), A('grandma', 4.7)), fov=(38, 36))
face(W('She just smiled', 'tiny'), 'ren', 'happy')
shot('S67 "the tiny ones fit in the woods" (Ren + tiny)', W('She just smiled', 'tiny'), cam([-12.7, 4.9, -49.6], [-12.3, 4.5, -52.5]), cam([-12.7, 4.85, -50.1], [-12.3, 4.5, -52.5]), fov=(38, 34))

for who, (a, b) in zip(SPEAKERS, talk_spans):
    act(a - 0.25, 'talk', actor=who, d=round(b - a + 0.25, 3))   # mouth opens only where the voice is loud anyway

# ---------------------------------------------------------------- 18. ending (day): the town calls me
tnw = S(i_now)
act(tnw, 'light', preset='day', d=0.01)
for who in ('mom', 'grandma', 'hobbs', 'mailman', 'pip'):
    place(tnw, who, OFF[0], OFF[1], 0)
P(tnw, 'hide', 'flash'); P(tnw, 'hide', 'grandragon'); P(tnw, 'hide', 'renegg_bot'); P(tnw, 'hide', 'renegg_top'); P(tnw, 'hide', 'shoes'); P(tnw, 'hide', 'prints')
place(tnw, 'ren', -12, -57, 0)
walk(tnw + 0.1, 'ren', -8, -68, 4.5)
face(tnw, 'ren', 'smug')
P(tnw - 0.02, 'place', 'tiny', pos=[-11, 4.5, -61], yaw=0, scale=0.03); P(tnw, 'move', 'tiny', to=[-7.5, 4.8, -71], d=3.0, ease='linear')
for k in range(6):
    act(tnw + k * 0.5, 'fx', kind='sparkle', at=[-11 + 3.5 * k / 6, 4.6, -61 - 10 * k / 6], d=0.6, n=8, radius=0.6, color=[0.6, 0.8, 1.0])
props['tiny']['hover'] = {'amp': 0.15, 'freq': 6}
shot('S68 every time a kid gets lost, they call me', tnw, cam([-13, 6, -45], [-10, 4, -64]), cam([-12.5, 5.5, -48], [-9, 4, -66]), fov=(52, 48), ease='linear')
fx(tnw, 'riser')
tbs = S(i_bus)
place(tbs, 'mia', 14, -54, 150)
face(tbs, 'mia', 'angry')
P(tbs - 0.02, 'place', 'miadragon', pos=[7, 0.2, -50.5], yaw=0, scale=3.0); P(tbs, 'show', 'miadragon')
shot("S69 Mia's dragon: size of a bus (stuck outside)", tbs, cam([14, 30, -20], [8, 5, -58]), cam([13, 29, -22], [8, 5, -58]), fov=(52, 48))
tpo = S(i_pocket)
P(tpo, 'attach', 'tiny', actor='ren', bone='chest', offset=[0.45, -0.15, -0.12], rot=[0, 0, 0])
place(tpo, 'ren', -8, -68, 200)
face(tpo, 'ren', 'happy')
shot('S70 mine fits in my pocket', tpo, cam([-7.75, 3.75, -66.0], [-8.2, 3.5, -67.3]), cam([-7.85, 3.7, -66.3], [-8.2, 3.5, -67.3]), fov=(32, 28))
fx(tpo, 'pop')
ton = S(i_only)
P(ton - 0.02, 'place', 'tiny', pos=[-6.0, 5.0, -72], yaw=200, scale=0.03)
for k in range(8):
    act(ton + k * 0.45, 'fx', kind='sparkle', at=[-6 + 4 * k / 8, 5.0 + 1.5 * k / 8, -72 - 14 * k / 8], d=0.6, n=8, radius=0.6, color=[0.6, 0.8, 1.0])
P(ton, 'move', 'tiny', to=[-2, 6.5, -86], d=END - ton, ease='linear')
place(ton, 'ren', -8, -68, 200)
walk(ton + 0.2, 'ren', -6, -90, 3.5)
face(ton, 'ren', 'smile')
shot('S71 only one has been in the woods (pull back)', ton, cam([-9, 5, -63], A('ren', 4)), cam([-11, 6.5, -59.5], A('ren', 3.5)), fov=(48, 58), ease='inout')
fx(ton, 'sparkle')

# ---------------------------------------------------------------- assemble
shots.sort(key=lambda s: s['t'])
for i, s in enumerate(shots):
    nxt = shots[i + 1]['t'] if i + 1 < len(shots) else END
    s['d'] = round(max(0.3, nxt - s['t']), 3)

base = json.load(open(os.path.join(ROOT, 'stories', '03_last_words', 'story.json')))
look = dict(base['look'])
look.update(sunDir=[-0.35, 0.85, 0.3], grade='saturate(1.15) contrast(1.08) sepia(0.08)')
story = {
    'id': '04_dragon_egg',
    'title': 'In This World, Every Kid Gets A Dragon Egg 🥚',
    'duration': round(END, 2),
    'fps': 30,
    'map': 'dragon_town',
    'bgm': 'youtube' if False else 'file',
    'lighting': {'clockTime': 14.5},
    'look': look,
    'actors': actors,
    'props': props,
    'shots': shots,
    'actions': sorted(actions, key=lambda a: a['t']),
    'sfx': sorted(sfx, key=lambda e: e['t']),
    'mist': {'x': [-60, 70], 'z': [-150, -61], 'y': [0.3, 2.4], 'n': 420, 'color': [0.62, 0.72, 0.78], 'opacity': 0.2, 'size': [7, 14]},
    'captionChunks': chunks,
    'captions': [],
}
json.dump(story, open(os.path.join(HERE, 'story.json'), 'w'), indent=1, ensure_ascii=False)
print(f"{len(sentences)} sentences, {len(word_t)} words, {END:.1f}s, {len(shots)} shots, {len(actions)} actions, {len(sfx)} sfx")
lens = [s['d'] for s in shots]
print(f"shot length avg {sum(lens) / len(lens):.2f}s  min {min(lens):.2f}  max {max(lens):.2f}")
