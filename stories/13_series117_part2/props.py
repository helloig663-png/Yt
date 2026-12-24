"""Part 2 prop sheets: writes sheets/props<k>_items.json and renders them all at once. usage: python3 props.py [1 2 3]"""
import json, os, subprocess, sys
D = 'stories/13_series117_part2/'
os.makedirs(D + 'sheets', exist_ok=True)
A = json.load(open('stories/series117/cast_actors.json'))
G = {'color': [110, 160, 255], 'i': 7, 'r': 9, 'y': -1.2, 'halo': 1.5}
it = lambda label, model, h, y=0.0, views=('front', '3/4'), limbs=None, **kw: {'label': label, 'prop': {'model': model, 'scale': 1, 'colors': {}, **kw.pop('p', {})}, 'h': h, 'y': y - 0.2, 'views': list(views), **({'limbs': limbs} if limbs else {}), **kw}
S = {
 1: [it('THE OLDEST BOOK OF PATHS', 'oldbook_closed', 3.4, dist=7.2, cy=0.1, views=('high', '3/4', 'top')), it('OPEN: first page', 'oldbook_0', 4.0, dist=7.4, cy=0.05, views=('high', '3/4', 'top')),
     it('TURNING A PAGE', 'oldbook_1', 4.0, dist=8.2, cy=0.2, views=('high', '3/4', 'front'), limbs={'page': [0, 0, -72]}), it('THE TORN PAGE', 'oldbook_torn', 4.0, dist=6.6, cy=0.05, views=('high', '3/4', 'top'))],
 2: [it('FORBIDDEN GATE (locked)', 'forbidden_gate', 10, dist=17, props_extra=[{'model': 'gate_chain'}]), it('FORBIDDEN GATE (open)', 'forbidden_gate', 10, dist=17, limbs={'gateL': [0, 72, 0], 'gateR': [0, -72, 0]}),
     it('CHAIN + PADLOCK', 'gate_chain', 3.0, dist=6.6, cy=1.45), it('PADLOCK ON THE FLOOR', 'padlock_open', 1.8, dist=5.0, cy=0.1, views=('high', '3/4')), it('TOWER DOOR', 'tower_door', 9.6, dist=16, limbs={'doorL': [0, 60, 0]})],
 3: [it("KAI'S LANTERN", 'kai_lantern', 2.4, y=2.3, cy=-0.36, dist=4.6, p={'glow': G}), it("KAI'S NOTEBOOK", 'kai_notebook', 1.7, dist=3.9, cy=0.02, views=('high', 'top')), it('BANDAGE ROLL', 'bandage_roll', 1.4, dist=3.8, cy=0.2, views=('3/4', 'high')),
     it('BANDAGE, RIPPED OFF', 'bandage_strip', 2.6, y=2.4, cy=-0.15, dx=-1.7, dist=6.6), it('BANDAGE ON THE FLOOR', 'bandage_heap', 1.6, dist=4.0, cy=0.1, views=('3/4', 'high'))],
}
want = [int(a) for a in sys.argv[1:]] or list(S)
ps = []
for k in want:
    json.dump(S[k], open(f'{D}sheets/props{k}_items.json', 'w'))
    ps.append(subprocess.Popen(['python3', 'tools/turnaround.py', f'{D}sheets/props{k}_items.json', f'{D}sheets/props{k}.jpg', '--pbr']))
sys.exit(max(p.wait() for p in ps))
