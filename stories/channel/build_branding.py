"""Channel art scenes for Ren_story, rendered with the story engine (then text is added by tools/compose_branding.mjs).
usage: python3 stories/channel/build_branding.py  -> stories/channel/banner.json (2560x1440) and avatar.json (800x800)
YouTube banner: 2560x1440, the part every device shows is the centre 1546x423. Ren + the name go inside it.
"""
import copy, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
base = json.load(open(os.path.join(HERE, '..', '04_dragon_egg', 'story.json')))
OFF = [600, 600]


def scene(frame, shots, acts, props_on):
    st = copy.deepcopy(base)
    for k, p in st['props'].items():
        p['visible'] = False; p.pop('attach', None)
    for k, d in props_on.items():
        st['props'][k].update(d); st['props'][k]['visible'] = True
    a = [{'t': 0, 'a': 'place', 'actor': x, 'pos': [OFF[0], OFF[1] + 10 * i], 'yaw': 0} for i, x in enumerate(st['actors']) if x != 'ren']
    t = 0
    for sh in shots:
        sh.setdefault('t', t); sh.setdefault('d', 1); sh.setdefault('ease', 'linear'); sh.setdefault('to', sh['from']); t += 1
    st.update(frame=frame, shots=shots, actions=a + acts, sfx=[], captions=[], captionChunks=[], duration=t, title='Ren_story')
    st.pop('voiceEnv', None); st.pop('mist', None)
    return st


REN = [-15, -10.5]
ren_acts = lambda pos, h=0.0: [{'t': 0, 'a': 'place', 'actor': 'ren', 'pos': pos, 'yaw': 180, 'h': h},
                               {'t': 0, 'a': 'anim', 'actor': 'ren', 'name': 'wave', 'd': 99},
                               {'t': 0, 'a': 'face', 'actor': 'ren', 'face': 'happy'}]
# the tiny blue dragon stands on Ren's left shoulder (he waves with the right arm)
TINY = {'attach': {'actor': 'ren', 'bone': 'torso', 'offset': [-0.75, 1.0, 0.0], 'rot': [0, 0, 0]}, 'scale': 0.16, 'hover': {'amp': 0.0, 'freq': 1}}
# banner: 1 stud = 60 px at Ren's distance (19.2 at fov 64). Ren (6.7 studs with the arm up) fits the 423 px safe strip,
# at x ~ 750 px; the name goes to his right (compose step); eggs at his feet, Mia's dragon on the right edge (desktop/TV only)
CX = REN[0] + 8.8
banner = scene([2560, 1440], [{'id': 'banner', 'fov': [64, 64], 'from': {'pos': [CX, 3.7, REN[1] + 19.2], 'look': [CX, 3.55, REN[1]]}}],   # camera on the road: no lamp posts in front
               ren_acts(REN), {
                   'tiny': dict(TINY),
                   'miaegg': {'pos': [REN[0] - 4.0, 0.25, REN[1] + 1.2], 'yaw': 20, 'scale': 1.0},
                   'kidegg': {'pos': [REN[0] - 5.6, 0.25, REN[1] + 0.3], 'yaw': -30, 'scale': 0.9},
                   'kid2egg': {'pos': [REN[0] - 7.4, 0.25, REN[1] + 1.4], 'yaw': 60, 'scale': 1.05},
                   'miadragon': {'pos': [16.0, 0.2, -17.5], 'yaw': 215, 'scale': 1.7},
               })
json.dump(banner, open(os.path.join(HERE, 'banner.json'), 'w'))
# avatar: Ren on the pool deck with open sky behind, camera a little low, face centred for the circle crop
RA = [214.0, -58.0]
avatar = scene([800, 800], [{'id': 'avatar', 'fov': [27, 27], 'from': {'pos': [RA[0] + 0.1, 3.6, RA[1] + 8.5], 'look': [RA[0] + 0.25, 5.55, RA[1]]}}],
               ren_acts(RA, 0.8), {'tiny': dict(TINY)})
json.dump(avatar, open(os.path.join(HERE, 'avatar.json'), 'w'))
# the same picture at 1080x1080 for TikTok and Instagram (both crop to a circle)
avatar_hd = copy.deepcopy(avatar); avatar_hd['frame'] = [1080, 1080]
json.dump(avatar_hd, open(os.path.join(HERE, 'avatar_1080.json'), 'w'))
print('wrote banner.json, avatar.json, avatar_1080.json')
