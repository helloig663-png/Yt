"""Part 2 place sheets: writes sheets/places<k>.json and renders them all at once. usage: python3 places.py [draft] [1 2 3]"""
import json, os, subprocess, sys
D = 'stories/13_series117_part2/'
os.makedirs(D + 'sheets', exist_ok=True)
A = json.load(open('stories/series117/cast_actors.json'))
HW, CX, TW, AX, AZ = -300, -385, -470, -670, -14
at = lambda k, x, z, yaw, h=0, face=None: dict(A[k], start=[x, z, yaw], **({'h': h} if h else {}), **({'face': face} if face else {}))
P = lambda label, preset, pos, look, fov=60: {'label': label, 'preset': preset, 'pos': pos, 'look': look, 'fov': fov}
S = {
 1: dict(actors={'ren': at('ren_bandaged', HW - 0.4, 0, 0), 'kai': at('kai', HW - 8.6, 12.4, 250)},
         items=[P('HALLWAY', 'hallday', [HW - 1.5, 6.5, -31], [HW + 0.6, 6.2, 10], 66), P('HALLWAY: window side', 'hallday', [HW - 6.0, 5.2, -14], [HW + 7, 5.4, 2], 66),
                P('HALLWAY: doors + side passage', 'hallday', [HW + 5.6, 5.4, -4], [HW - 7, 5.0, 14], 66), P('HALLWAY: notice board', 'hallday', [HW + 4.2, 5.2, -13.6], [HW - 7.4, 5.4, -12.8], 60)]),
 2: dict(actors={'reader': at('reader', CX, 2.5, 180, 0.02), 'ren': at('ren_bandaged', CX - 3.5, -12.0, 180), 'sable': at('sable', CX + 7.0, -16.2, 180)},
         items=[P('CLASSROOM', 'hallday', [CX + 2.5, 7.6, -13.4], [CX - 0.5, 5.2, 14], 68), P('CLASSROOM: from the board', 'hallday', [CX + 0.5, 7.2, 13.4], [CX + 1.5, 4.0, -14], 66), P("CLASSROOM: Mr Sable's doorway", 'hallday', [CX - 0.6, 5.6, -4.0], [CX + 6.4, 5.0, -16], 56),
                P('CLASSROOM: shelves', 'hallday', [CX + 8, 6.4, 6], [CX - 14, 6.4, -3], 60)]),
 3: dict(actors={'kai': at('kai', TW + 2.4, 0.5, 90), 'ren': at('ren_bandaged', TW - 2.4, 0.5, 270)}, props={'gate': {'model': 'forbidden_gate', 'pos': [TW, 0.2, 18.0]}, 'door': {'model': 'tower_door', 'pos': [TW, 0.2, -18.0], 'yaw': 180}, 'book': {'model': 'oldbook_torn', 'pos': [TW, 3.6, 24.6]}},
         items=[P('ERUDITION TOWER (day)', 'hallday', [TW - 6, 7.5, -15], [TW + 3, 8.5, 10], 70), P('TOWER: the stairs', 'hallday', [TW + 11, 7.0, 4], [TW - 13, 7.5, -7], 66), P('TOWER (night): the gate', 'hallmoon', [TW + 2.0, 6.0, 4.5], [TW, 7.2, 19], 60),
                P('TOWER: the way out', 'hallday', [TW + 1.0, 6.5, 11.5], [TW, 6.5, -18], 62)]),
 4: dict(actors={'draven': at('draven', AX, AZ + 0.6, 180, 1.2), 'kai': at('kai', TW - 0.4, 21.6, 180)}, props={'gate': {'model': 'forbidden_gate', 'pos': [TW, 0.2, 18.0], 'limbs': {'gateL': [0, 78, 0], 'gateR': [0, -78, 0]}}, 'book': {'model': 'oldbook_torn', 'pos': [TW, 3.6, 24.6], 'glow': {'color': [160, 96, 255], 'i': 5, 'r': 7, 'y': 1.3, 'halo': 0}}},
         items=[P('THE TORN PAGE', 'hallmoon', [TW - 0.7, 7.6, 21.9], [TW - 0.75, 3.7, 24.3], 40), P('FORBIDDEN ARCHIVE', 'hallmoon', [TW + 1.8, 7.4, 15.0], [TW - 0.6, 4.4, 27], 66), P('FORBIDDEN ARCHIVE: inside', 'hallmoon', [TW + 3.6, 6.8, 29.6], [TW - 2.4, 4.2, 21], 66), P('DESTRUCTION ALTAR', 'altarnight', [AX + 2.2, 3.4, AZ - 14.0], [AX, 15.5, AZ + 24], 72),
                P('ALTAR: from the front', 'altarnight', [AX - 5.0, 5.2, AZ + 11.5], [AX, 4.6, AZ - 2], 62)]),
 5: dict(actors={'ren': at('ren_marked', TW - 2.1, 1.2, 205, face='shock'), 'kai': at('kai', TW + 1.9, 1.2, 150, face='blank')}, props={'door': {'model': 'tower_door', 'pos': [TW, 0.2, -18.0], 'yaw': 180}},
         fx=[{'type': 'enigma', 'at': {'actor': 'ren', 'y': 2.3, 'f': 0.25, 'r': 1.5}}, {'type': 'hush', 'at': {'actor': 'ren', 'y': 2.3, 'f': 0.25, 'r': 1.5}}, {'type': 'memory', 'n': 220, 'at': [TW + 1.9, 4.9, 1.2], 'to': {'actor': 'ren', 'y': 2.4, 'f': 0.6, 'r': 1.5}}],
         items=[P("THE MARK BURNS, KAI'S MEMORY GOES", 'hallmoon', [TW - 1.6, 5.6, 14.2], [TW - 1.3, 3.9, 1.2], 50), P('THE MARK, CLOSE UP', 'hallday', [TW - 4.6, 4.4, 9.4], [TW - 3.0, 3.2, 1.6], 46)]),
 6: dict(actors={'kai': at('kai', 2.6, 12.9, 0, 0.18), 'ren': at('ren_bandaged', -2.6, 12.9, 0, 0.18)}, props={'lan': {'model': 'kai_lantern', 'pos': [CX - 0.4, 5.9, 4.6], 'yaw': 0, 'glow': {'color': [110, 160, 255], 'i': 6, 'r': 9, 'y': -1.2, 'halo': 0}}},
         items=[P('FOUNTAIN: water shader', 'day', [7.5, 6.4, 1.5], [0, 3.4, 19], 58), P('FOUNTAIN: close', 'day', [-6.6, 4.6, 13.0], [0.4, 2.7, 20], 56), P('GLASS: flasks', 'hallday', [CX - 9.6, 7.6, -1.6], [CX - 14.4, 7.2, -4.6], 40), P('GLASS: lantern, goggles', 'hallmoon', [CX + 0.4, 5.2, 1.0], [CX - 0.4, 4.7, 4.8], 40)]),
}
want = [int(a) for a in sys.argv[1:] if a.isdigit()] or list(S)
draft = 'draft' in sys.argv
ps = []
for k in want:
    fx = S[k].pop('fx', None)
    q = {'map': 'academy', **({'fx': fx} if fx else {}), 'look': {'sunDir': [-0.35, 0.85, -0.4], **({'shadow': 2048} if draft else {})}, **({'frame': [360, 640]} if draft else {}), **S[k]}
    json.dump(q, open(f'{D}sheets/places{k}.json', 'w'))
    ps.append(subprocess.Popen(['python3', 'tools/places_sheet.py', f'{D}sheets/places{k}.json', f'{D}sheets/places{k}.jpg']))
sys.exit(max(p.wait() for p in ps))
