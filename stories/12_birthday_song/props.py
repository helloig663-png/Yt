"""Story 12 prop sheets: writes sheets/props1..4_items.json and renders them all at once. usage: python3 props.py [1 2 3 4]"""
import json
import subprocess
import sys

D = 'stories/12_birthday_song/'
G = {'color': [70, 150, 255], 'i': 5, 'r': 7, 'y': 0.4, 'halo': 2.6}
it = lambda label, model, h, y=0, views=('front', '3/4'), limbs=None, colors=None, **kw: {'label': label, 'prop': {'model': model, 'scale': 1, 'colors': colors or {}, **kw.pop('p', {})}, 'h': h, 'y': y - 0.2, 'views': list(views), **({'limbs': limbs} if limbs else {}), **kw}
OPEN = {'curtL': {'scale': [0.3, 1, 1]}, 'curtR': {'scale': [0.3, 1, 1]}}
WC = {'main': [214, 70, 80], 'accent': [250, 248, 240], 'belly': [60, 110, 120]}
S = {
 1: [it('WINDOW (curtains open)', 'hush_window', 6.4, 3.4, limbs=OPEN, colors=WC, cy=0, dist=15), it('WINDOW (curtains shut)', 'hush_window', 6.4, 3.4, colors=WC, cy=0, dist=15), it('RADIO (on)', 'radio_on', 2.4, dist=6), it('RADIO (off)', 'radio_off', 2.4, dist=6),
     it('ICE CREAM TRUCK', 'drippy_truck', 14.5, dist=29, views=('3/4', 'left'))],
 2: [it("REN'S CAKE (11, lit)", 'cake_11_lit', 4.2, views=('front', 'high')), it('CAKE (12, lit)', 'cake_12_lit', 4.2, views=('front', 'high')), it('THE TWIN WHO GOT A SONG', 'twin_cake', 3.1, dist=6.4), it("THE TWIN WHO DIDN'T", 'cupcake', 1.6), it('BIRTHDAY TABLE', 'birthday_table', 4.2, dist=11)],
 3: [it('PARROT', 'parrot', 3.4, 1.1, views=('front', '3/4', 'side')), it('SINGING', 'parrot_open', 3.4, 1.1, views=('front', '3/4', 'side'), limbs={'wingL': [0, 0, -50], 'wingR': [0, 0, 50]}), it('JINGLE BELLS', 'parrot_open_santa', 3.6, 1.1, views=('front', '3/4', 'side')), it('PERCH', 'perch', 5.2, views=('front', '3/4')), it("MRS. DUFFY'S CALENDAR", 'duffy_calendar', 5.4, 5.4, cy=-0.45, views=('front', '3/4')), it('THE PROMISE', 'promise', 3.6, 2.0, cy=0, views=('front', '3/4'))],
 4: [it('COUGH SYRUP', 'syrup_bottle', 2.8), it('SPOON', 'syrup_spoon', 1.8, 0.6, cy=0, views=('3/4', 'high')), it("OTIS'S SUITCASE", 'suitcase', 3.0, dist=7.5), it('HOSE REEL', 'hose_reel', 3.8), it('HOSE + WATER', 'hose_gun', 3.6, 3.0, cy=-0.2, views=('3/4', 'side'), props_extra=[{'model': 'water_jet', 'dpos': [0, 0.42, -1.4]}], dist=9)],
 5: [it("DOCTOR'S BAG", 'doctor_bag', 2.9, dist=7), it("DOCTOR'S BAG (open)", 'doctor_bag_open', 3.1, dist=7, views=('front', '3/4', 'high')), it('THE CURE', 'blue_bottle', 1.9, p={'glow': G}), it('WALKING CANE', 'walking_cane', 3.6, 3.0, cy=-0.4, views=('3/4', 'side')), it('HAIRBRUSH MICROPHONE', 'hairbrush', 2.8, 0.9, cy=0.2), it('FIVE DOLLARS', 'bill5', 1.6, 0.5, cy=0, views=('front', 'top')), it('CLIPBOARD', 'clipboard', 2.6, 1.4, cy=0)],
}
want = [int(a) for a in sys.argv[1:]] or list(S)
ps = []
for k in want:
    json.dump(S[k], open(f'{D}sheets/props{k}_items.json', 'w'))
    ps.append(subprocess.Popen(['python3', 'tools/turnaround.py', f'{D}sheets/props{k}_items.json', f'{D}sheets/props{k}.jpg']))
sys.exit(max(p.wait() for p in ps))
