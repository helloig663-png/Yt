"""Story 12 places: writes sheets/places_*.json and renders them side by side (3 at a time). usage: python3 places.py [street parlour ...]"""
import json
import subprocess
import sys

D = 'stories/12_birthday_song/'
C = json.load(open(D + 'cast_actors.json'))
act = lambda k, x, z, yaw, **kw: dict(C[k], start=[x, z, yaw], **kw)
I = lambda label, preset, pos, look, fov=58: dict(label=label, preset=preset, pos=pos, look=look, fov=fov)
OPEN = {'curtL': {'scale': [0.3, 1, 1]}, 'curtR': {'scale': [0.3, 1, 1]}}
win = lambda shut: {w['id']: {**{k: v for k, v in w.items() if k != 'id'}, **({} if shut else {'limbs': OPEN})} for w in json.load(open(D + 'windows.json'))}
hat = {'model': 'party_hat', 'scale': 0.8, 'attach': {'actor': 'ren', 'bone': 'head', 'offset': [0, 0.6, 0], 'rot': [0, 0, 0]}}
CURE = {'color': [70, 150, 255], 'i': 5, 'r': 7, 'y': 0.4, 'halo': 2.4}
lights = {f'pl{k}': {'model': 'party_lights', 'pos': [x, 11.5, 0], 'yaw': 90} for k, x in enumerate((-30, -21, -12, -3, 6))}
SETS = {
 'street': (win(False), {}, [I('HUSH LANE', 'day', [-66, 8.5, 3], [0, 7.4, -13], 60), I("REN'S HOUSE", 'day', [-12, 7.5, 10.5], [-12.6, 12.4, -28], 76), I("MRS. DUFFY'S GARDEN", 'day', [22, 6.8, 1], [25.4, 5.6, -26], 70), I("OTIS'S HOUSE", 'day', [-52, 7.5, 10.5], [-54, 12.8, -28], 76)]),
 'street2': ({**win(True), 'truck': {'model': 'drippy_truck', 'pos': [20, 0.2, -4.4], 'yaw': 90}, 'hat': hat, 'reel': {'model': 'hose_reel', 'pos': [11.6, 0, -20.5], 'yaw': 180}}, {'ren': act('ren', -20.5, -18.6, 180, face='sad')},
             [I('MY BIRTHDAY: every curtain shut', 'day', [-20, 5.2, -4], [-14, 6.6, -27], 66), I('WAITING ON THE PORCH', 'day', [-18.6, 4.6, -11.2], [-20.5, 4.0, -19], 50), I('THE ICE CREAM TRUCK', 'day', [2, 6, 6], [18, 6.5, -5], 60), I('THE MILLERS (across from here)', 'day', [60, 8, 16], [62, 9.5, -28], 66)]),
 'night': ({**win(False), **lights, 'table': {'model': 'birthday_table', 'pos': [-12, 0.2, 0]}, 'cake': {'model': 'cake_12_lit', 'pos': [-12, 3.1, 0], 'yaw': 180, 'scale': 0.8, 'glow': {'color': [255, 190, 100], 'i': 16, 'r': 18, 'y': 4.4, 'halo': 0}}, 'hat': hat},
           {'ren': act('ren', -12, -4.4, 180, face='happy'), 'mom': act('mom', -7.4, -3.4, 200, face='happy'), 'otis': act('otis', -16.6, -3.4, 160, face='happy'), 'duffy': act('duffy', -3.2, -1.0, 225, face='happy'), 'mail': act('mailman', -20.8, -1.0, 135, face='happy')},
           [I('THE SONG (at night)', 'latenight', [-12, 7.2, 13], [-12, 5.4, -6], 62), I('THE STREET, LIT UP', 'latenight', [-38, 9, 9], [-6, 6, -8], 62)]),
 'parlour': ({'table': {'model': 'birthday_table', 'pos': [500, 0.2, 0]}, 'cake': {'model': 'cake_11_lit', 'pos': [500, 3.1, 0], 'yaw': 0, 'scale': 0.8, 'glow': {'color': [255, 190, 100], 'i': 6, 'r': 9, 'y': 4.4, 'halo': 0}}, 'radio': {'model': 'radio_on', 'pos': [490.2, 3.43, 9.6], 'scale': 0.8}, 'bunt': {'model': 'bunting12', 'pos': [500, 10.8, 8.6]}, 'hat': hat},
             {'ren': act('ren', 497.6, 4.6, 0, face='happy'), 'boy': act('otisboy', 502.4, 4.6, 0, face='laugh')}, [I("REN'S PARLOUR", 'day', [500, 6.4, -9.6], [500, 5.0, 8], 72), I('PARLOUR: fireplace', 'day', [508.5, 6.6, -6], [487, 4.6, 1.5], 64), I('PARLOUR: the other side', 'day', [489, 7, 7.5], [509, 4.4, -6], 66), I('PARLOUR: the radio', 'day', [492.4, 5.2, 3.4], [490, 4.6, 10], 54)]),
 'bedroom': ({'perch': {'model': 'perch', 'pos': [567.5, 0.2, -5.5], 'yaw': 0}, 'parrot': {'model': 'parrot_open', 'pos': [567.5, 4.42, -5.5], 'yaw': 20}, 'syr': {'model': 'syrup_bottle', 'pos': [558.8, 2.64, 7.9], 'scale': 0.5}}, {'ren': act('ren', 562.5, -3.0, 300)},
             [I("REN'S BEDROOM", 'day', [562, 6.6, -8.6], [557, 4.0, 7], 72), I('THE HEIGHT CHART', 'day', [566.4, 5.4, 1.4], [571.6, 4.8, 4.6], 60), I('BEDROOM: toys + desk', 'day', [567, 6.6, 6], [551, 3.8, -7], 66), I('THE PARROT', 'day', [565.6, 6.2, -12.4 + 2.8], [567.6, 5.2, -5], 50)]),
 'class': ({'cup': {'model': 'cupcake', 'pos': [619.4, 3.03, 6.5], 'scale': 0.9}}, {'bell': act('bell', 620, 9.6, 0), 'g': act('twing', 615, 2.6, 200), 'b': act('twinb', 625, 2.6, 160)}, [I("MISS BELL'S CLASS", 'day', [620, 7.6, -10.6], [620, 5.0, 9], 72), I('CLASS: her desk', 'day', [622.8, 5.6, 0.6], [619.8, 4.6, 9], 56), I('CLASS: windows', 'day', [632, 7.2, 6], [607, 4.6, -4], 66), I('CLASS: the back', 'day', [612, 7.4, 8.6], [628, 4.4, -9], 68)]),
 'kitchen': ({'prom': {'model': 'promise', 'pos': [668.2, 6.0, -2.5], 'yaw': 270, 'scale': 0.92}, 'cal': {'model': 'duffy_calendar', 'pos': [668.4, 8.3, -2.5], 'yaw': 270, 'limbs': {'page': [0, 0, 62]}}}, {'ren': act('ren', 672.8, -3.4, 80, face='shock')},
             [I("MRS. DUFFY'S KITCHEN", 'day', [686, 7.0, -8.4], [674, 3.8, 6], 72), I('KITCHEN: stove + fridge', 'day', [678, 6.6, -4.4], [680.4, 4.6, 9], 78), I('BEHIND THE CALENDAR', 'day', [674.4, 6.0, -1.4], [668, 5.9, -2.9], 58), I('KITCHEN: the back door', 'day', [671.6, 7.0, 6.6], [688, 4.0, -7], 68)]),
 'station': ({'bus1': {'model': 'city_bus', 'pos': [765, 0.1, 32], 'yaw': 0}, 'bus2': {'model': 'city_bus', 'pos': [789, 0.1, 32], 'yaw': 0}, 'hat': hat}, {'ren': act('ren', 776.0, -8.2, 200), 'lady': act('lady', 771.0, -8.6, 160)},
             [I('THE BUS STATION', 'day', [792, 9.4, -12.6], [770, 4.6, 9], 72), I('STATION: departures', 'day', [772, 6.4, -4], [756, 7.4, -1], 72), I('STATION: tickets + snacks', 'day', [766, 7.4, 10], [798, 5.4, -9], 66), I('STATION: the other wall', 'day', [779, 7, 11], [777, 6.6, -13], 76)]),
}
want = sys.argv[1:] or list(SETS)
run = []
for k in want:
    props, actors, items = SETS[k]
    json.dump({'map': 'hush_town', 'props': props, 'actors': actors, 'items': items}, open(D + f'sheets/places_{k}.json', 'w'))
code = 0
for i in range(0, len(want), 3):
    ps = [subprocess.Popen(['python3', 'tools/places_sheet.py', D + f'sheets/places_{k}.json', D + f'sheets/places_{k}.jpg', '--cols', '4']) for k in want[i:i + 3]]
    code = max([code] + [p.wait() for p in ps])
sys.exit(code)
