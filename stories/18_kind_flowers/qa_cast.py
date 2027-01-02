"""everybody of the cast in a row on the street map: stacked clothes that lie flush (flicker).   python3 stories/18_kind_flowers/qa_cast.py"""
import json, os, subprocess
C = json.load(open('stories/18_kind_flowers/cast_actors.json')); s = json.load(open('preview/.places/kind_moss/story.json')); M = json.load(open('shared/models.json')); acts = []; props = {}
for k, w in enumerate(C): acts.append({'t': 0, 'a': 'place', 'actor': w, 'pos': [300 + 9 * k, 300], 'yaw': 0, 'h': 0})
for k, m in enumerate(['sack_shut', 'sack_open', 'sack_slung', 'map18', 'map_hand', 'list18', 'list_sheet', 'chart18', 'sign18', 'mower18', 'cat_sit', 'cat_grey', 'cat_eat', 'cat_curl', 'cat_bowl', 'lantern18', 'jar18_tulip', 'jar18_rose', 'door_moss', 'door_ren18', 'door_bell', 'blanket18', 'wrench18', 'oilcan18', 'bread18', 'moss_band']): props[m] = {'model': m, 'pos': [300 + 9 * k, 6, 330], 'yaw': 0, 'scale': 1}
s.update(actors={w: {**c, 'start': [300 + 9 * k, 300, 0]} for k, (w, c) in enumerate(C.items())}, props=props, actions=acts, blooms=[], shots=s['shots'][:1]); json.dump(s, open('preview/.review/qa18_cast.json', 'w'))
o = subprocess.run(['node', 'tools/qa_zfight.mjs', 'preview/.review/qa18_cast.json', '500'], capture_output=True, text=True, env={**os.environ, 'ZF_TIMES': '1.0'}).stdout; print('\n'.join(l[:190] for l in o.split('\n') if 'samples' not in l and 'map[' not in l)[-5200:])
