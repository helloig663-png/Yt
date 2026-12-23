"""writes sheets/places_*.json for tools/places_sheet.py"""
import json, sys
D = 'stories/11_call_tomorrow/'
C = json.load(open(D + 'cast_actors.json'))
def act(k, x, z, yaw, **kw): return dict(C[k], start=[x, z, yaw], **kw)
BL = {'main': [60, 130, 230], 'accent': [30, 30, 34]}
door = {'model': 'lock_door', 'pos': [-24.1, 0.2, -27.3], 'yaw': 180}
base = {'door': door, 'bell': {'model': 'doorbell_cam', 'pos': [-22.95, 4.4, -26.75], 'yaw': 180}, 'mat': {'model': 'doormat', 'pos': [-26, 0.24, -25.0], 'yaw': 180}}
dinner = {**base, 'stack': {'model': 'pancakes', 'pos': [-3, 3.0, -35.0]}, 'syrup': {'model': 'syrup', 'pos': [-1.3, 3.0, -34.8]}, 'p1': {'model': 'pancake_plate', 'pos': [-5, 3.0, -36.9], 'yaw': 180}, 'p2': {'model': 'pancake_plate', 'pos': [-1, 3.0, -36.9], 'yaw': 180},
          'p3': {'model': 'pancake_plate', 'pos': [-6.5, 3.0, -35.5], 'yaw': 270}, 'p4': {'model': 'pancake_plate', 'pos': [0.5, 3.0, -35.5], 'yaw': 90}, 'j1': {'model': 'juice', 'pos': [-3.0, 3.0, -37.0]}}
party = {**base, 'cake': {'model': 'phone_cake', 'pos': [-3, 3.0, -35.3], 'yaw': 0, 'scale': 0.7}, 'banner': {'model': 'banner', 'pos': [-3, 9.5, -43.0], 'yaw': 180, 'scale': 0.56}, 'num': {'model': 'num_balloons', 'pos': [-12.5, 0.2, -38.5], 'yaw': 180}, 'bal': {'model': 'balloons', 'pos': [4.6, 0.2, -39.8]}, 'hat': {'model': 'party_hat', 'pos': [0.4, 6.0, -39.8]}, 'gifts': {'model': 'presents', 'pos': [-10.6, 0.2, -30.6], 'yaw': 200}}
street = {**base, 'bus': {'model': 'city_bus', 'pos': [-107.0, 0.1, 4.2], 'yaw': 270}, 'bike1': {'model': 'kid_bike', 'pos': [-34.0, 0.2, -17], 'yaw': 200, 'colors': BL}, 'mbike': {'model': 'kid_bike', 'pos': [135, 0.2, -16], 'yaw': 150, 'colors': {'main': [240, 120, 40], 'accent': [30, 30, 34]}}}
room = {'tab': {'model': 'tablet_smile', 'pos': [600, 1.5, 1.2], 'yaw': 0}, 'pop': {'model': 'popcorn', 'pos': [601.6, 1.5, 2.2], 'scale': 0.7}, 'can': {'model': 'soda_can', 'pos': [598.5, 1.5, 2.4], 'colors': {'main': [226, 60, 60]}}, 'ctl': {'model': 'controller', 'pos': [598.6, 1.5, 0.9], 'yaw': 30, 'colors': {'main': [245, 245, 248]}}}
I = lambda label, preset, pos, look, fov=58: dict(label=label, preset=preset, pos=pos, look=look, fov=fov)
SETS = {
 'a': (street, {}, [I("REN'S HOUSE (day)", 'day', [-4, 9, 21], [-12, 12, -30], 66), I("REN'S HOUSE (night, every light on)", 'latenight', [-4, 7, 18], [-12, 11.5, -30], 68), I('THE FRONT DOOR', 'latenight', [-24.5, 5.4, -13.5], [-26, 5.0, -27], 50), I("MILO'S HOUSE", 'day', [116, 8, 14], [128, 6, -28], 62),
      I('MAPLE STREET', 'day', [-60, 7, 3], [40, 6, -8], 62), I('THE SCHOOL', 'day', [-229, 7, 15], [-236, 11.5, -26], 74), I('BUS STOP', 'day', [-72, 7.4, -4], [-95, 4.2, 9], 76), I('THE STREET (night)', 'latenight', [30, 6, 4], [-40, 7, -14], 62)]),
 'b': (dinner, {'mom': act('mom', -9, -35.5, 270), 'dad': act('dad', 3, -35.5, 90), 'double': act('double', -5, -39.2, 180), 'bea': act('bea', -1, -39.2, 180), 'ren': act('ren', -3.0, -20.5, 0)},
      [I('THROUGH THE WINDOW', 'latenight', [0.2, 6.6, -12.0], [-3.2, 5.0, -30], 54), I('WINDOW, CLOSER', 'latenight', [-3, 5.8, -22.5], [-3, 4.8, -38], 60), I('KITCHEN', 'nightin', [4.8, 7.4, -29.4], [-8, 3.8, -44], 66), I('KITCHEN: stove + fridge', 'nightin', [-3, 6.0, -41.5], [-12, 5.0, -52], 60),
       I('KITCHEN toward the hall', 'nightin', [5.0, 6.4, -47.8], [-16, 4.4, -36], 62), I('INSIDE, looking out', 'nightin', [-3, 7.0, -42.0], [-3, 5.0, -27], 62), I('KITCHEN: hutch', 'nightin', [-8, 5.6, -37], [7, 5.2, -40], 58), I('KITCHEN: sink', 'nightin', [-3, 6.6, -42], [0, 5.4, -52], 60)]),
 'c': (party, {'ren': act('ren', -3.0, -39.4, 180), 'mom': act('mom', -6.2, -39.6, 190), 'dad': act('dad', 0.4, -39.8, 170), 'bea': act('bea', 1.4, -36.4, 130)}, [I('BIRTHDAY AT MIDNIGHT', 'nightin', [-3, 7.6, -27.9], [-3, 4.4, -38.4], 66), I('HALL: the front door', 'nightin', [-25.0, 5.2, -39.6], [-25.7, 5.2, -27.5], 66), I('HALL: the stairs', 'nightin', [-22.0, 5.6, -29.0], [-28.6, 5.2, -44], 64), I('THE 4 LOCKS', 'nightin', [-25.6, 5.3, -32.6], [-26.8, 4.9, -27.4], 46)]),
 'd': (room, {'ren': act('ren', 595.8, -1.9, 200), 'milo': act('milo', 604.2, -1.9, 160)}, [I("MILO'S ROOM", 'nightin', [600.5, 8.6, -11.6], [599.4, 3.4, 5], 84), I("MILO'S ROOM: door + posters", 'nightin', [603, 7.6, 10.4], [599.5, 4.0, -9], 80), I('LOFT BED', 'nightin', [592, 6.0, -6], [612, 4.6, 6], 60), I('THE UMBRELLA SHRINE', 'nightin', [595.4, 6.8, -4.2], [586, 6.2, -1.4], 56),
      I('DESK', 'nightin', [598.4, 6.6, 0.6], [594.2, 5.6, 11], 66), I('TABLET (doorbell camera)', 'nightin', [600, 4.0, -4.6], [600, 2.5, 1.4], 44)]),
}
for k, (props, actors, items) in SETS.items():
    json.dump({'map': 'call_town', 'props': props, 'actors': actors, 'items': items}, open(D + f'sheets/places_{k}.json', 'w'))

# ---- pictures rendered from the cast: family photos (day, in the garden) and the doorbell camera's view of the porch (night)
fam = {'mom': act('mom', -189.4, -18.6, 184), 'dad': act('dad', -182.4, -18.8, 176), 'ren': act('ren', -186.3, -16.2, 180), 'bea': act('bea', -183.0, -14.6, 176), }
json.dump({'map': 'call_town', 'frame': [720, 900], 'props': {}, 'actors': fam, 'items': [I('family', 'day', [-186, 5.6, -1.6], [-185.9, 3.9, -17], 44)]}, open(D + 'sheets/photo_family.json', 'w'))
for k, y, h in (('ren', 5.2, 4.6), ('bea', 4.0, 3.3)):
    json.dump({'map': 'call_town', 'frame': [720, 900], 'props': {}, 'actors': {'a': act(k, -186, -15, 178)}, 'items': [I(k, 'day', [-187, y, -7.4 if k == 'ren' else -8.8], [-186, h, -15], 38)]}, open(D + f'sheets/photo_{k}.json', 'w'))
key = {'model': 'house_key', 'scale': 0.7}
who = {'walk': act('double', -25.4, -14.5, 0), 'key': act('double', -25.9, -21.6, 0), 'smile': act('double', -24.0, -23.0, -17, face='smile')}
for k in ('empty', 'walk', 'key', 'smile'):
    look = [-24.6, 3.6, -14] if k != 'smile' else [-24.0, 4.5, -23.0]
    pr = dict(base); pr.pop('bell'); pr.pop('door')
    if k == 'key': pr['key'] = dict(key, pos=[-24.4, 2.75, -22.15])
    json.dump({'map': 'call_town', 'frame': [1024, 640], 'props': pr, 'actors': {'d': who[k]} if k in who else {}, 'items': [I(k, 'latenight', [-22.95, 4.75, -26.45], look, 84 if k != 'smile' else 66)]}, open(D + f'sheets/cam_{k}.json', 'w'))
