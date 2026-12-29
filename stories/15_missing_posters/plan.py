# The scenes, in order (run by build_story.py). t = seconds of the finished voice; S(i) / E(i) = start / end of sentence i, W(i, word) = a word's time.
town = dict(reg='town')
# ================================================================ 0. In this world, missing posters go up before you disappear.
t = 0.0
lamps(0, 0); street(0, None); curtains(0, 1.0)
pplace(0, 'po_mail', FX_, yaw=270)
put(0, 'mail_day', 26.8, -9.1, 90, SW, 'smile'); walk(0, 'mail_day', 22.5, -8.9, 3.2, yaw=90)
fx(0.02, 'rip'); fx(0.1, 'whoosh'); ps(0, 1.3, 'leaves', [22, 8, -7], n=26, box=[6, 2, 4], vel=[-2.2, -1.0, 0.3], cols=[[0.86, 0.46, 0.16], [0.93, 0.63, 0.24]])
shot('S01 In this world, missing posters (out of the red word MISSING: a poster on a pole, a mailman coming up the street)', t, cam([21.5, 6.0, -8.5], [19.5, 5.95, -8.6]), cam([25.6, 5.5, -1.2], [20.3, 4.7, -8.7]), fov=(46, 56), ease='out')
t = W(0, 'go') - 0.04
put(t, 'mail_day', 23.4, -8.8, 88, SW, 'shock', rSx=0.3, lSx=0.3, neckX=0.08); fx(t, 'gasp')
td = W(0, 'disappear') + 0.12
shot('S01b ...go up before you disappear (his face: it is his own; and then he is gone, his letters fall)', t, cam([19.7, 5.3, -6.6], [23.4, 4.8, -8.8]), cam([19.6, 5.2, -5.6], [23.2, 2.9, -8.7]), fov=(46, 50), ease='inout')
place(td, 'mail_day', OFF[0], OFF[1], 0); fx(td, 'pop'); fx(td, 'whoosh'); kick(td, 0.4, 0.3)
smoke(td, [23.4, 3.4, -8.8], d=1.2, n=22, size=1.6, radius=1.0, color=[0.86, 0.84, 0.88]); ps(td, 1.2, 'puff', [23.4, 3.6, -8.8], n=20)
for k_ in range(4):
    actions.extend(tumble(f'letter{k_}', td, [23.2 + 0.2 * k_, 3.6 + 0.3 * k_, -8.9 + 0.12 * k_], [(-1) ** k_ * 1.6, 2.6 + 0.6 * k_, 0.8 - 0.6 * k_], spin=(200 - 90 * k_, 160, 120), ground=0.36, half=0.04, life=1.2, g=9.0)); PON.add(f'letter{k_}')

# ================================================================ 1. Three days before.
t = S(1) - 0.05
clear(t); pplace(t, 'po_mail', FZ_, yaw=180)
T3 = S(2) - 0.06
for k_ in range(6):                                                       # day, night, day, night: three days in one second
    q_ = t + (T3 - t) * k_ / 6; light(q_, 'postnight' if k_ % 2 else 'postday'); lamps(q_, k_ % 2); fx(q_, 'tick')
shot('S02 Three days before (the same poster: the sun and the moon race over it three times)', t, cam([20.4, 5.0, -2.2], [19.0, 4.85, -8.2]), cam([19.4, 5.1, -3.0], [19.0, 4.8, -8.2]), fov=(56, 52), ease='linear')

# ================================================================ 2. Your face, your name, and the exact time you'll be gone.
t = T3
light(t, 'postday'); lamps(t, 0); fx(t, 'thunk')
PC_ = lambda y, d, x=19.0: cam([x, y + 0.06, HPZ + 0.52 + d], [19.0, y, HPZ + 0.5])
shot('S03 Your face', t, PC_(5.75, 4.9, 19.2), PC_(5.72, 4.3, 19.05), fov=(42, 40), ease='drift')
t = W(2, 'your', 1) - 0.05; fx(t, 'thunk'); kick(t, 0.12, 0.15)
shot('S03b ...your name', t, PC_(4.45, 4.8, 18.9), PC_(4.45, 4.4, 18.95), fov=(42, 38), ease='drift')
t = W(2, 'and') - 0.05; fx(t, 'thunk'); fx(t + 0.3, 'tick'); fx(t + 0.6, 'tick'); fx(t + 0.9, 'tick'); fx(W(2, 'gone') - 0.05, 'womp')
shot("S03c ...and the exact time you'll be gone (LAST SEEN: MONDAY, 9 O'CLOCK)", t, PC_(4.4, 5.0, 19.05), PC_(4.38, 4.6, 19.0), fov=(42, 38), ease='inout')

# ================================================================ 3. Nobody knows who hangs them.
t = S(3) - 0.05
clear(t); light(t, 'postnight'); lamps(t, 1); fx(t, 'wind'); fx(t + 0.2, 'hoot')
lit(t, 'street', [22.6, 7.6, -5.6]); lit(t, 'warm', [24.0, 5.0, -4.6])
for k_, (p_, pos_, yw_, s_) in enumerate((('po_dino', FX_, 270, 1.0), ('po_star', [HPX, 7.9, HPZ + 0.52], 180, 0.86), ('po_teach', [24.4, 2.5, -12.3], 180, 0.72))):
    q_ = t + 0.3 + 0.27 * k_; pplace(q_, p_, pos_, yaw=yw_, scale=s_); fx(q_, 'rip'); fx(q_ + 0.05, 'thunk'); Pp(q_, 'wobble', p_, amp=5, d=0.35)
ps(t, 2.0, 'leaves', [22, 5, -7], n=30, box=[5, 2, 4], vel=[-3.4, -0.4, 0.6], cols=[[0.7, 0.36, 0.12], [0.8, 0.5, 0.2]])
shot('S04 Nobody knows who hangs them (the empty street at night: posters slap onto the pole, one, two, three, and nobody is there)', t, cam([27.6, 3.6, -2.6], [19.6, 5.6, -9.4]), cam([26.4, 3.9, -3.4], [19.8, 5.6, -9.4]), fov=(62, 58), ease='drift', hand=0.05)

# ================================================================ 4. They're always held up with purple tape, and the bottom is always torn off.
t = S(4) - 0.05
clear(t); light(t, 'postday'); lamps(t, 0); pplace(t, 'po_open', FX_, yaw=270)
fx(W(4, 'purple') - 0.1, 'rip'); fx(W(4, 'tape') - 0.03, 'thunk'); kick(W(4, 'tape') - 0.03, 0.15, 0.2)
TPE = [FX_[0] + 0.037, FX_[1] + PH / 2 - 0.08, FX_[2] + PW / 2 - 0.07]; pplace(t, 'tp0', [21.2, 7.4, -7.0], yaw=300, roll=30); Pp(t, 'move', 'tp0', to=[round(v, 3) for v in TPE], d=round(W(4, 'tape') - t - 0.03, 3), yaw=270, roll=-42, ease='in')
shot("S05 They're always held up with purple tape (a strip flies in and sticks down on the corner)", t, cam([23.4, 6.5, -6.4], [19.55, 6.0, -8.3]), cam([22.6, 6.5, -6.9], [19.55, 6.15, -8.1]), fov=(46, 40), ease='inout')
t = W(4, 'and') - 0.05
fx(W(4, 'torn') - 0.05, 'rip'); ps(W(4, 'torn') - 0.05, 1.2, 'papers', [19.8, 3.8, -8.6], n=9, box=[0.1, 0.1, 0.8], vel=[1.0, -0.6, 0.5], life=[0.7, 1.2])
shot('S05b ...and the bottom is always torn off (along the ragged edge: scraps of paper blow away)', t, cam([23.0, 4.3, -10.4], [19.5, 4.3, -8.8]), cam([23.1, 4.1, -7.0], [19.5, 4.1, -8.55]), fov=(46, 44), ease='inout')

# ================================================================ 5. So when your poster goes up, you lock yourself in your room and call Sheriff Barlow.
t = S(5) - 0.05
clear(t); pplace(t, 'po_barber', FX_, yaw=270)
put(t, 'barber_day', 22.0, -8.0, 78, SW, 'shock', d=0.3, rSx=0.2, lSx=0.2); fx(t, 'gasp')
tr_ = W(5, 'poster') - 0.02
turn(tr_, 'barber_day', 262, d=0.16); face(tr_, 'barber_day', 'scared'); walk(tr_ + 0.12, 'barber_day', 29.4, -5.0, 9.0, yaw=262)
for k_ in range(4):
    fx(tr_ + 0.15 + 0.17 * k_, 'step')
shot('S06 So when your poster goes up (the barber sees his own face, spins round and runs)', t, cam([28.0, 5.0, -2.6], [20.9, 4.6, -8.4]), cam([31.6, 3.9, -1.8], [24.0, 4.2, -8.7]), fov=(52, 54), ease='inout')
t = W(5, 'you') - 0.05
clear(t); light(t, 'bednight'); lamps(t, 1); hide(t, 'ck859')
bedroom_door(t, 55); limb(t + 0.02, 'rdoor', 'door', [0, 0, 0], d=0.16, ease='in'); limbs(t + 0.19, 'rdoor', 'bolt', 0.01, scale=[1, 1, 1]); limbs(t + 0.19, 'rdoor', 'knob', 0.01, scale=[1, 1, 1])
put(t, 'barber_day', -2.3, -44.7, 180, UP, 'scared', rSz=0.35, lSz=-0.35); lit(t, 'warm2', [0.6, U + 5.6, -39.4]); fx(t + 0.17, 'door'); kick(t + 0.17, 0.5, 0.3)
tb_ = W(5, 'yourself'); limb(tb_, 'rdoor', 'bolt', [0, 0, 90], d=0.12); fx(tb_, 'deadbolt'); limb(tb_ + 0.35, 'rdoor', 'bolt', [0, 0, 180], d=0.12); fx(tb_ + 0.35, 'deadbolt')
shot('S06b ...you lock yourself in your room (the door slams, the bolt turns twice, his back against it)', t, cam([0.2, U + 5.0, -36.4], [-1.6, U + 4.3, -45.6]), cam([0.1, U + 4.8, -38.0], [-1.4, U + 4.5, -45.6]), fov=(54, 46), ease='inout')
t = W(5, 'and') - 0.05
clear(t); light(t, 'postday'); lamps(t, 0); show(t, 'ck859'); limb(t, 'rdoor', 'bolt', [0, 0, 0], d=0.01)
place(t, 'barlow', 3.2, -10.6, 180, SW); face(t, 'barlow', 'smile'); walk(t, 'barlow', 2.6, -7.9, 4.2, yaw=184); pose(t, 'barlow', 3.0, 0.01, **HP); attach(t, 'hat', 'barlow', **HATHOLD)
fx(t + 0.15, 'step'); fx(t + 0.45, 'step'); fx(W(5, 'Sheriff') - 0.03, 'sparkle'); ps(W(5, 'Sheriff'), 0.8, 'twinkle', {'actor': 'barlow', 'y': 4.0, 'f': 1.0, 'r': -0.7}, n=14, box=[0.2, 0.2, 0.1])
shot('S06c ...and call Sheriff Barlow (low: the big friendly man steps into the sun, the star flashes)', t, cam([4.4, 1.7, -0.8], A('barlow', 4.0)), cam([3.7, 2.2, -1.2], A('barlow', 4.1)), fov=(56, 50), ease='inout')

# ================================================================ 6. He guards your door all night, holding his big brown hat.
t = S(6) - 0.05
clear(t); light(t, 'hallnight'); lamps(t, 1); bedroom_door(t, 0)
put(t, 'barlow', -1.7, -47.7, 8, UP, 'smile', **HP); attach(t, 'hat', 'barlow', **HATHOLD); lit(t, 'warm', [1.0, U + 6.2, -52.2]); lit(t, 'warm2', [-1.6, U + 4.4, -52.0])
for k_ in range(4):
    fx(t + 0.1 + 0.4 * k_, 'tick' if k_ % 2 else 'tick')
shot('S07 He guards your door all night (the hallway: he fills the door, smiling, the clock ticks)', t, cam([5.0, U + 5.2, -52.6], [-2.6, U + 4.1, -48.2]), cam([3.0, U + 5.0, -52.8], [-2.2, U + 4.2, -48.0]), fov=(66, 62), ease='inout')
t = W(6, 'holding') - 0.05
shot('S07b ...holding his big brown hat (from the star down to the hat in both hands)', t, cam([-2.7, U + 4.7, -52.6], [-1.75, U + 4.3, -47.8]), cam([-2.3, U + 3.9, -52.3], [-1.85, U + 2.4, -48.6]), fov=(56, 54), ease='inout')

# ================================================================ 7-8. He never wears it. Not even in the rain.
t = S(7) - 0.05
clear(t); light(t, 'postday'); lamps(t, 0)
put(t, 'barlow', 2.6, -7.9, 184, SW, 'smile', **HP); attach(t, 'hat', 'barlow', **HATHOLD); pose(t + 0.25, 'barlow', 0.7, 0.1, neckY=0.25); fx(t + 0.1, 'ding')
shot('S08 He never wears it (his perfect hair, close; he shakes his head a little)', t, cam([1.0, 7.2, -2.6], A('barlow', 5.0)), cam([1.6, 6.6, -3.6], A('barlow', 5.0)), fov=(44, 38), ease='drift')
t = S(8) - 0.05
light(t, 'postrain'); act(t, 'fx', kind='rain', at=[3.0, 0.1, -5.0], d=round(S(9) - t, 3), size=[34, 19], h=17, n=1500); fx(t, 'rain'); fx(t + 0.1, 'splash')
put(t, 'barlow', 2.6, -5.6, 184, RD, 'smile', **HP); attach(t, 'hat', 'barlow', **HATHOLD); ps(t, 1.6, 'crowns', [2.6, 6.2, -5.6], n=60, box=[1.4, 0.05, 0.7])
shot('S08b Not even in the rain (soaked in the middle of the road, the hat dry in his hands, the same smile)', t, cam([5.2, 4.0, 3.6], [2.6, 4.2, -5.6]), cam([4.4, 4.2, 1.8], [2.6, 4.4, -5.6]), fov=(56, 50), ease='inout')

# ================================================================ 9. My sister Goldie disappeared two years ago.
t = S(9) - 0.05
clear(t); light(t, 'postday'); lamps(t, 0); grade(t, 'recap'); flashback(t, True); curtains(t, 0.34)
put(t, 'goldie_past', -6.15, -37.4, 262, UP, 'happy', rSx=1.25, rSz=-0.35, lSx=1.1, lSz=0.3); attach(t, 'roll', 'goldie_past', 'rhand', (0, -0.2, -0.55), (-80, 0, 0), 0.6)
put(t, 'ren', -2.45, -37.4, 98, UP, 'happy', rSx=0.9, rSz=-0.4, lSx=0.9, lSz=0.4); pplace(t, 'lunch', [-4.2, U + 2.5, -37.3], yaw=180); lit(t, 'warm', [-4.0, U + 6.6, -33.6]); fx(t + 0.1, 'rip'); fx(t + 0.2, 'laugh')
shot('S09 My sister Goldie (years ago: she tapes his lunchbox, both laughing)', t, cam([-3.6, U + 5.3, -30.9], [-4.2, U + 3.7, -37.4]), cam([-4.0, U + 5.2, -31.0], [-4.2, U + 3.7, -37.4]), fov=(66, 62), ease='drift')
t = W(9, 'disappeared') - 0.04
place(t, 'goldie_past', OFF[0], OFF[1], 0); hide(t, 'roll'); face(t, 'ren', 'sad'); pose(t, 'ren', 3.0, 0.2, rSx=0.2, lSx=0.2, neckX=-0.25); fx(t, 'womp'); fx(t, 'silence')
ps(t, 1.0, 'dust', [-6.0, U + 3, -37.4], n=60, box=[1, 2, 0.6])
shot('S09b ...disappeared (the same picture without her)', t, cam([-4.0, U + 5.2, -31.0], [-4.2, U + 3.7, -37.4]), cam([-4.1, U + 5.0, -31.6], [-4.0, U + 3.7, -37.4]), fov=(62, 57), ease='drift')
t = W(9, 'two') - 0.05
clear(t); pplace(t, 'po_goldie_past', FX_, yaw=270); fx(t, 'wind')
shot('S09c ...two years ago (her poster on the pole)', t, cam([25.2, 5.0, -7.0], [19.5, 4.45, -8.6]), cam([24.6, 5.0, -7.8], [19.5, 4.4, -8.6]), fov=(46, 42), ease='drift')

# ================================================================ 10. Mom still says, "You only hang a missing poster for someone you want back."
t = S(10) - 0.05
clear(t); flashback(t, False); light(t, 'postnight'); grade(t, 'auto'); lamps(t, 1); curtains(t, 1.0)
put(t, 'mom', -4.9, -32.4, 182, GR, 'sad', neckX=0.05); lit(t, 'warm2', [-3.0, 6.0, -30.9]); pplace(t, 'frame', [FRAME[0] - 1.0, 4.0, -30.95], yaw=8, scale=0.5); lit(t, 'room', [-5, 19, -37]); fx(t, 'wind')
shot('S10 Mom still says (the dark house from the garden, one window lit, she is standing in it)', t, cam([-12.0, 5.6, -12.6], [-4.6, 7.6, -30.0]), cam([-9.6, 5.6, -17.6], [-4.8, 6.4, -30.6]), fov=(60, 52), ease='inout')
t = W(10, 'You') - 0.05
talk(t, 'mom', E(10) - t); hide(t, 'lt_room')
shot('S10b "You only hang a missing poster..." (her tired face behind the glass)', t, cam([-3.6, 6.0, -23.4], A('mom', 4.75)), cam([-4.0, 5.9, -25.4], A('mom', 4.8)), fov=(44, 38), ease='inout')
t = W(10, 'for') - 0.05
place(t, 'mom', OFF[0], OFF[1], 0); pplace(t, 'frame', [-3.5, 3.98, -31.15], yaw=20, scale=0.8); lit(t, 'warm2', [-2.4, 6.2, -33.4]); light(t, 'hallnight')
shot('S10c "...for someone you want back." (what she looks at: Goldie laughing in a golden frame)', t, cam([-2.2, 6.4, -35.6], [-3.5, 4.8, -31.1]), cam([-2.7, 5.8, -34.0], [-3.5, 4.85, -31.1]), fov=(46, 40), ease='inout')

# ================================================================ 11. Then one morning, the whole street was covered in my face.
t = S(11) - 0.05
clear(t); light(t, 'postday'); lamps(t, 0); street(t, 'ren'); pplace(t, 'frame', list(FRAME), yaw=200, scale=0.62)
place(t, 'ren', 7.4, -14.6, 180, 0.0); face(t, 'ren', 'happy'); walk(t, 'ren', 7.2, -9.6, 4.8, yaw=180, h=SW); fx(t, 'chime')
th_ = W(11, 'morning') + 0.12
face(th_, 'ren', 'neutral')
shot('S11 Then one morning (he comes down the garden path into the sun, still smiling)', t, cam([9.6, 4.2, -1.6], A('ren', 4.2)), cam([8.8, 4.6, -3.4], A('ren', 4.5)), fov=(52, 46), ease='inout')
t = W(11, 'the') - 0.05
place(t, 'ren', 4.6, -1.0, 262, RD); face(t, 'ren', 'shock'); fx(t, 'riser'); fx(t + 0.1, 'rustle')
shot('S11b ...the whole street (up from behind him: every pole, every tree, every window)', t, cam([-1.6, 4.6, -4.2], [10.0, 4.9, 3.4]), cam([-8.4, 8.8, -5.6], [13.0, 4.2, 6.0]), fov=(60, 70), ease='inout')
t = W(11, 'covered') - 0.05
put(t, 'ren', 14.6, 8.4, 6, SW, 'shock', rSz=0.12, lSz=-0.12); turn(t + 0.1, 'ren', -14, d=0.9); fx(W(11, 'my') - 0.05, 'sting'); fx(t, 'heartbeat')
shot('S11c ...was covered in my face (he stands in front of a shop: a wall of his own smiling faces behind him)', t, cam([14.0, 4.9, -6.6], [14.6, 4.6, 9.4]), cam([14.3, 5.0, -1.4], [14.6, 4.7, 9.4]), fov=(62, 50), ease='inout')

# ================================================================ 12-13. "Missing: Ren. Last seen: Friday, nine o'clock, in his bedroom."
t = S(12) - 0.05
clear(t); street(t, None); pplace(t, 'po_ren', FX_, yaw=270); fx(t, 'thunk'); kick(t, 0.2, 0.2); fx(W(12, 'Ren') - 0.04, 'thunk')
QX = lambda y, d, z=-8.6: cam([HPX + 0.52 + d, y + 0.05, z], [19.5, y, -8.6])
shot('S12 "Missing: Ren." (from the red word down to his picture and his name)', t, QX(5.8, 4.7, -8.3), QX(4.4, 4.7, -8.5), fov=(44, 44), ease='out')
t = S(13) - 0.05
put(t, 'ren', 22.4, -8.7, 90, SW, 'scared', neckX=0.05); fx(t, 'heartbeat')
shot('S12b Last seen... (his face, reading it)', t, cam([19.7, 5.5, -7.0], A('ren', 4.5)), cam([19.9, 5.2, -7.6], A('ren', 4.55)), fov=(54, 48), ease='drift')
t = W(13, 'Friday') - 0.05; place(t, 'ren', OFF[0], OFF[1], 0)
fx(t, 'thunk'); fx(W(13, 'nine') - 0.03, 'tick'); fx(W(13, 'in') - 0.03, 'thunk'); fx(W(13, 'bedroom') - 0.03, 'womp')
shot("S12c Friday, nine o'clock, in his bedroom (slowly into the red lines)", t, QX(4.45, 5.0, -8.4), QX(4.38, 4.6), fov=(42, 38), ease='in')

# ================================================================ 14-15. On Friday night, Sheriff Barlow stood outside my door. "Don't you worry, son."
t = S(14) - 0.05
clear(t); light(t, 'postnight'); lamps(t, 1); fx(t, 'wind'); lit(t, 'room', [-5, 18.4, -34.5]); curtains(t, 0.7)
shot('S14 On Friday night (the house, his window lit behind the star curtains)', t, cam([4.6, 4.4, -4.4], [-2.6, 13.4, -30]), cam([2.4, 5.4, -7.6], [-3.6, 14.4, -30]), fov=(66, 58), ease='inout')
t = W(14, 'Sheriff') - 0.05
clear(t); curtains(t, 1.0); light(t, 'hallnight'); bedroom_door(t, 0)
place(t, 'barlow', 2.2, -49.9, 90, UP); face(t, 'barlow', 'smile'); walk(t, 'barlow', -1.4, -48.2, 4.6, yaw=84); pose(t, 'barlow', 6.0, 0.01, **HP); attach(t, 'hat', 'barlow', **HATHOLD); turn(W(14, 'outside'), 'barlow', 20, d=0.3); lit(t, 'warm', [1.0, U + 6.2, -52.2])
for k_ in range(3):
    fx(t + 0.1 + 0.32 * k_, 'step'); fx(t + 0.12 + 0.32 * k_, 'clink')
shot('S14b ...Sheriff Barlow stood outside my door (spurs in the hallway; he takes his place)', t, cam([-7.6, U + 4.8, -51.6], [1.0, U + 4.2, -48.6]), cam([-6.4, U + 4.6, -52.0], [-1.0, U + 4.2, -47.6]), fov=(64, 58), ease='inout')
t = S(15) - 0.05
put(t, 'barlow', -1.4, -48.2, 14, UP, 'smile', **HP); attach(t, 'hat', 'barlow', **HATHOLD); talk(t, 'barlow', E(15) - t + 0.05); lit(t, 'warm', [0.6, U + 6.0, -52.0])
shot('S15 "Don\'t you worry, son." (looking up at him: how a boy sees him)', t, cam([-3.4, U + 2.5, -52.4], A('barlow', 4.7)), cam([-3.0, U + 2.9, -51.5], A('barlow', 4.9)), fov=(50, 42), ease='drift')

# ================================================================ 16. At eight fifty-nine, something scratched at my window.
t = S(16) - 0.05
clear(t); light(t, 'bednight'); fx(t, 'tick'); fx(t + 0.45, 'tick'); lit(t, 'warm2', [-5.2, U + 5.0, -40.8])
shot('S16 At eight fifty-nine (the red digits in the dark)', t, cam([-5.0, U + 4.2, -39.6], [-6.6, U + 3.35, -44.6]), cam([-5.7, U + 3.8, -40.9], [-6.55, U + 3.35, -44.6]), fov=(42, 38), ease='in')
t = W(16, 'something') - 0.05
place(t, 'ren', -7.7, -40.2, 250, UP + 0.9); face(t, 'ren', 'scared'); anim(t, 'ren', 'sit', 2.0); act(t + 0.22, 'anim', actor='ren', name='pose', d=1.6, pose=dict(neckY=-0.9), ramp=0.12)
for k_ in range(4):
    fx(W(16, 'scratched') + 0.02 + 0.2 * k_, 'scratch')
lit(t, 'moon2', [-4.4, U + 6.2, -35.4])
shot('S16b ...something scratched (on the edge of his bed: his head turns)', t, cam([-3.4, U + 4.2, -34.6], A('ren', 4.4)), cam([-4.2, U + 4.2, -35.8], A('ren', 4.4)), fov=(48, 42), ease='drift')
t = W(16, 'at', 1) - 0.05
clear(t); lit(t, 'moon', [-5, 17.4, -26.6])
for k_ in range(3):
    Pp(t + 0.05 + 0.22 * k_, 'wobble', 'win', amp=0.9, d=0.2)
shot('S16c ...at my window (the closed star curtains, trembling)', t, cam([-3.2, U + 5.2, -39.6], [-5.0, U + 5.3, -30.6]), cam([-4.4, U + 5.2, -36.0], [-5.0, U + 5.4, -30.6]), fov=(58, 52), ease='in', hand=0.08)

# ================================================================ 17. I pulled back the curtain.
t = S(17) - 0.05
put(t, 'ren', -4.9, -33.7, 180, UP, 'scared', rSx=1.5, rSz=0.15, lSx=1.5, lSz=-0.15); curtains(t, 0.92); curtains(W(17, 'pulled'), 0.34, 0.24, 'out'); pose(W(17, 'pulled'), 'ren', 2.0, 0.2, rSx=1.4, rSz=1.0, lSx=1.4, lSz=-1.0)
fx(W(17, 'pulled') - 0.02, 'curtain'); face(W(17, 'curtain') + 0.05, 'ren', 'shock'); lit(t, 'moon2', [-4.6, 18.6, -28.6])
shot('S17 I pulled back the curtain (from outside: the stars part and there is his face)', t, cam([-5.6, 17.0, -23.6], [-5.0, 16.7, -31]), cam([-5.2, 16.9, -25.6], [-5.0, 16.5, -33]), fov=(52, 46), ease='inout')

# ================================================================ 18. A hand was taping a poster to the glass.
SILL = 14.3
t = S(18) - 0.03
clear(t); curtains(t, 0.34); lit(t, 'moon', [-3.6, 18.4, -34.2]); PZ_ = -30.12
put(t, 'ren', -7.7, -35.2, 200, UP, 'shock', rSx=0.7, lSx=0.7)
pplace(t, 'pw_ren', [-5.0, 12.8, PZ_], yaw=0, scale=0.98); pmove(t + 0.12, 'pw_ren', [-5.0, 15.25, PZ_], 0.5, ease='out')
place(t, 'goldie', -5.0, -28.72, 0, 8.0); face(t, 'goldie', 'neutral'); pose(t, 'goldie', S(19) - 0.06 - t, 0.01, rSx=2.3, rSz=0.05, lSx=2.2, lSz=-0.05); glide(t + 0.12, 0.5, 'goldie', lambda u: (-5.0, -28.72, 0, 8.0 + 2.6 * (1 - (1 - u) ** 2)))
fx(t + 0.1, 'rustle')
for k_, q_ in enumerate((W(18, 'taping'), W(18, 'poster'), W(18, 'glass'))):
    fx(q_, 'rip'); fx(q_ + 0.1, 'thunk'); act(q_, 'anim', actor='goldie', name='pose', d=0.3, pose=dict(rSx=2.3, rSz=0.05 + 0.12 * (-1) ** k_, lSx=2.2, lSz=-0.05), ramp=0.08)
shot('S18 A hand was taping a poster to the glass (over his shoulder: it slides up from below the sill, two hands press it flat)', t, cam([-2.4, U + 6.0, -40.4], [-5.0, U + 4.6, -30.3]), cam([-3.4, U + 5.8, -37.4], [-5.0, U + 4.4, -30.3]), fov=(54, 46), ease='inout')

# ================================================================ 19. With purple tape.
t = S(19) - 0.04
place(t, 'goldie', -2.35, -28.78, 0, 12.05); pose(t, 'goldie', 1.6, 0.01, rSx=0.2, lSx=2.25, lSz=0.05)
for k_ in range(3):
    act(t + 0.12 + 0.26 * k_, 'anim', actor='goldie', name='pose', d=0.24, pose=dict(lSx=2.1, lSz=0.05 + 0.1 * (-1) ** k_), ramp=0.1)
fx(W(19, 'purple') - 0.02, 'rip'); fx(W(19, 'tape') - 0.02, 'thunk'); lit(t, 'paper', [-3.2, 17.6, -32.6])
shot('S19 With purple tape (one strip, right in front of us)', t, cam([-3.0, 17.0, -33.2], [-4.1, 16.55, -30.1]), cam([-3.4, 16.9, -32.3], [-4.15, 16.55, -30.1]), fov=(42, 36), ease='inout')

# ================================================================ 20. It was mine, but this one wasn't torn.
t = S(20) - 0.05
put(t, 'ren', -4.6, -33.2, 178, UP, 'scared', neckX=0.03); place(t, 'goldie', OFF[0], OFF[1], 0); lit(t, 'moon', [-2.6, 18.8, -28.4]); fx(t, 'heartbeat')
shot('S20 It was mine (his face past the back of the paper)', t, cam([-1.9, 17.2, -26.4], A('ren', 4.75)), cam([-2.5, 16.9, -27.4], A('ren', 4.75)), fov=(40, 34), ease='drift')
t = W(20, 'but') - 0.05
place(t, 'ren', OFF[0], OFF[1], 0); hide(t, 'lt_moon'); lit(t, 'paper', [-4.2, 17.4, -34.4]); fx(W(20, "wasn't") - 0.05, 'magic')
shot("S20b ...but this one wasn't torn (the poster in the moonlight; its lower end is still behind the sill)", t, cam([-5.6, 16.0, -36.2], [-5.0, 15.0, -30.1]), cam([-5.3, 15.8, -35.2], [-5.0, 14.9, -30.1]), fov=(44, 40), ease='drift')

# ================================================================ 21-22. For the first time, I could read the bottom line. "Last seen with: Sheriff Barlow."
t = S(21) - 0.05
fx(t, 'riser'); tl_ = W(21, 'read') - 0.06
pmove(tl_, 'pw_ren', [-5.0, 15.63, PZ_], S(22) - tl_ - 0.02, ease='inout'); fx(tl_, 'rustle'); fx(tl_ + 0.5, 'heartbeat')
shot('S21 For the first time, I could read the bottom line (it is pushed up: the edge of the paper comes out from behind the sill)', t, cam([-5.0, 15.7, -35.9], [-5.0, 15.3, -30.1]), cam([-5.0, 15.6, -35.5], [-5.0, 15.2, -30.1]), fov=(42, 40), ease='drift')
t = S(22) - 0.05
tn_ = W(22, 'Sheriff') - 0.12
pmove(tn_, 'pw_ren', [-5.0, 16.42, PZ_], 0.14, ease='out'); fx(tn_ - 0.02, 'whoosh'); fx(tn_ + 0.1, 'sting'); fx(tn_ + 0.12, 'womp'); kick(tn_ + 0.1, 1.0, 0.5); fx(t, 'silence')
shot('S22 "Last seen with..." (the black words; then the name jumps up)', t, cam([-5.0, 15.6, -35.5], [-5.0, 15.2, -30.1]), cam([-5.0, 15.5, -35.1], [-5.0, 15.35, -30.1]), fov=(40, 39), ease='drift')

# ================================================================ 23. Behind me, the door unlocked.
t = S(23) - 0.05
hide(t, 'lt_paper'); hide(t, 'pw_ren'); put(t, 'ren', -5.15, -34.9, 178, UP, 'scared'); act(t + 0.25, 'anim', actor='ren', name='pose', d=2.0, pose=dict(neckY=0.5), ramp=0.2); lit(t, 'moon', [-6.4, 18.6, -31.9]); bedroom_door(t, 0); fx(t, 'silence')
shot('S23 Behind me (his eyes go sideways; the shut door in the dark behind him)', t, cam([-4.6, U + 5.0, -31.0], [-4.35, U + 4.6, -36.0]), cam([-4.6, U + 5.0, -31.3], [-4.35, U + 4.6, -36.0]), fov=(60, 56), ease='drift')
t = W(23, 'the') - 0.05
place(t, 'ren', OFF[0], OFF[1], 0); lit(t, 'warm2', [-0.4, U + 5.6, -43.0]); limb(W(23, 'unlocked') - 0.02, 'rdoor', 'bolt', [0, 0, 90], d=0.16); fx(W(23, 'unlocked') - 0.03, 'deadbolt'); kick(W(23, 'unlocked'), 0.25, 0.2)
limb(W(23, 'unlocked') + 0.25, 'rdoor', 'knob', [0, 0, 70], d=0.3); fx(W(23, 'unlocked') + 0.25, 'squeak')
shot('S23b ...the door unlocked (the bolt turns all by itself, then the knob)', t, cam([1.4, U + 4.7, -43.4], [0.15, U + 4.25, -46.1]), cam([1.1, U + 4.5, -44.0], [0.2, U + 4.2, -46.1]), fov=(40, 34), ease='in')

# ================================================================ 24. "It's nine o'clock, Ren."
t = S(24) - 0.05
clear(t); hide(t, 'ck859'); show(t, 'ck900'); bedroom_door(t, 24); limb(t + 0.02, 'rdoor', 'door', [0, 82, 0], d=0.5, ease='out'); fx(t, 'creak'); fx(t + 0.1, 'riser')
put(t, 'barlow_night', -1.65, -47.0, 182, UP, 'smile', **HP); attach(t, 'hat', 'barlow_night', **HATHOLD); talk(t, 'barlow_night', E(24) - t + 0.05); lit(t, 'hall', [-1.6, U + 6.4, -50.4])
put(t, 'ren', -5.5, -37.4, 340, UP, 'scared', rSx=0.4, lSx=0.4)
fx(t + 0.02, 'chime')
shot('S24 "It\'s nine o\'clock, Ren." (over his shoulder: the door swings open, the big dark shape against the light)', t, cam([-4.5, U + 5.4, -31.2], [-3.5, U + 4.0, -46]), cam([-4.3, U + 5.2, -32.4], [-3.2, U + 4.1, -46]), fov=(62, 57), ease='inout')

# ================================================================ 25-26. He smiled and turned his hat over. It had no bottom.
BX, BZ = -3.2, -42.4
t = S(25) - 0.05
place(t, 'ren', OFF[0], OFF[1], 0); put(t, 'barlow_night', BX, BZ, 178, UP, 'neutral', **HP); attach(t, 'hat', 'barlow_night', **HATHOLD); lit(t, 'warm2', [-4.6, U + 6.0, -37.0]); face(W(25, 'smiled') - 0.02, 'barlow_night', 'smile'); fx(W(25, 'smiled'), 'creak')
shot('S25 He smiled (the smile grows too wide)', t, cam([-4.2, U + 5.0, -36.4], A('barlow_night', 4.8)), cam([-3.9, U + 5.1, -37.4], A('barlow_night', 4.85)), fov=(40, 34), ease='drift')
t = W(25, 'and') - 0.05
hide(t, 'hat'); pose(t, 'barlow_night', 9.0, 0.01, rSx=1.0, rSz=-0.3, lSx=1.0, lSz=0.3)
HV = [BX - 0.05, U + 2.35, -39.95]
pplace(t, 'hatv', HV, yaw=178, scale=1.03, pitch=10); pmove(W(25, 'turned'), 'hatv', HV, 0.55, yaw=178, ease='inout', pitch=134); fx(W(25, 'turned'), 'whoosh'); fx(W(25, 'over'), 'magic')
ps(W(25, 'over'), 6.0, 'enigma', [HV[0], HV[1] + 0.6, HV[2] + 0.5], n=70)
shot('S25b ...and turned his hat over (slowly, in both hands, until we look into it)', t, cam([-3.0, U + 6.1, -32.8], [-3.3, U + 3.9, -43]), cam([-3.1, U + 5.9, -34.2], [-3.25, U + 3.7, -42]), fov=(50, 48), ease='inout')
t = S(26) - 0.05
fx(t, 'riser'); fx(W(26, 'bottom') - 0.03, 'womp'); hide(t, 'lt_warm2')
shot('S26 It had no bottom (down into it)', t, cam([-3.15, U + 5.4, -36.0], [-3.25, U + 2.5, -39.9]), cam([-3.22, U + 3.75, -38.4], [-3.25, U + 2.35, -39.95]), fov=(46, 40), ease='in')

# ================================================================ 27. Just darkness, and people calling for help.
t = S(27) - 0.05
clear(t); light(t, 'hatdeep'); fx(t, 'wind'); fx(t, 'whoosh')
CALL = [dict(rSz=2.5, lSz=-2.4), dict(rSz=2.6), dict(lSz=-2.6)]
def callers(t, r=12.2):
    for k_, w_ in enumerate(TEN):
        a_ = 0.3 + 2 * math.pi * k_ / 10; place(t, w_, r * math.sin(a_), r * math.cos(a_), round(math.degrees(a_), 1), 19.7); face(t, w_, 'scared' if k_ % 2 else 'shock'); pose(t, w_, 6.0, 0.01, neckX=0.7, **CALL[k_ % 3])
        for q_ in range(5):                                                        # waving up at the light
            act(t + 0.12 * (k_ % 4) + 0.55 * q_, 'anim', actor=w_, name='pose', d=0.3, pose={j_: v_ * 1.15 for j_, v_ in CALL[k_ % 3].items()}, ramp=0.12)
callers(t); lit(t, 'ten', [0, 32, 0]); lit(t, 'deep', [0, 8, 0])
shot('S27 Just darkness (falling into the hat: a brown throat winding down into violet)', t, cam([0.6, 66, 1.6], [0, 0, 0]), cam([1.2, 53, 2.0], [0, 6, 0]), fov=(62, 80), ease='out', reg='hat', roll=[-24, 6])
t = W(27, 'people') - 0.05
fx(t, 'echo'); fx(t + 0.1, 'yell'); fx(t + 0.5, 'echo')
shot('S27b ...and people calling for help (all ten on the sweatband, arms up)', t, cam([1.2, 51, 2.0], [0, 6, 0]), cam([0.6, 47.0, 1.2], [0, 10, 0]), fov=(86, 93), ease='inout', reg='hat', roll=[6, 12])

# ================================================================ 28-29. "I love those posters," he said. "Everybody stays right where I can find them."
t = S(28) - 0.05
clear(t); light(t, 'bednight'); put(t, 'barlow_night', BX, BZ, 178, UP, 'smile', rSx=0.8, rSz=-0.3, lSx=0.8, lSz=0.3); pplace(t, 'hatv', [HV[0], HV[1] - 0.5, HV[2]], yaw=178, scale=1.03, pitch=60); lit(t, 'hall', [-1.6, U + 6.4, -49.4]); lit(t, 'warm2', [-5.0, U + 4.2, -37.4]); lit(t, 'deep', [BX, U + 2.6, -39.0])
hide(t, 'lt_deep'); talk(t, 'barlow_night', E(28) - 0.75 - t); fx(t, 'heartbeat')
shot('S28 "I love those posters," he said (from below, the glow of the hat on his chin)', t, cam([-4.4, U + 3.3, -35.6], A('barlow_night', 4.6)), cam([-4.1, U + 3.6, -37.0], A('barlow_night', 4.75)), fov=(46, 38), ease='drift')
t = S(29) - 0.05
clear(t); light(t, 'hatdeep'); act(t - 0.02, 'place', actor='barlow_big', pos=[0, -43], yaw=180, h=60); ON.add('barlow_big'); face(t, 'barlow_big', 'smile'); pose(t, 'barlow_big', 4.0, 0.01, rootX=-1.45); talk(t, 'barlow_big', E(29) - t + 0.05)
lit(t, 'big', [2, 42, 10]); lit(t, 'deep', [0, 27, 0]); fx(t, 'rumble'); fx(t, 'echo'); kick(t, 0.5, 0.8)
shot('S29 "Everybody stays right where I can find them." (from the bottom of the hat: his face fills the sky)', t, cam([1.0, 20.4, 3.4], [-0.2, 60, -0.4]), cam([0.6, 25.0, 2.6], [-0.2, 60, -0.6]), fov=(78, 66), ease='inout', reg='hat', roll=[-5, 3])

# ================================================================ 30. He lifted the hat over my head.
t = S(30) - 0.05
clear(t); light(t, 'bednight'); lit(t, 'hall', [-1.6, U + 6.4, -49.4]); lit(t, 'moon2', [-2.6, U + 7.0, -32.0])
put(t, 'ren', -5.0, -33.0, 0, UP, 'scared', rSx=0.25, rSz=0.1, lSx=1.2, lSz=0.2, neckX=0.45, leanX=0.12); put(t, 'barlow_night', -5.0, -37.0, 180, UP, 'smile', rSx=2.3, rSz=-0.1, lSx=0.35, lSz=-0.2, neckX=-0.2)
pplace(t, 'hatv', [-5.0, U + 4.8, -34.9], yaw=180, scale=1.05, pitch=0); pmove(t, 'hatv', [-5.0, U + 7.0, -33.9], 0.55, yaw=180, ease='out', pitch=0); fx(t, 'riser'); fx(W(30, 'lifted'), 'whoosh')
shot('S30 He lifted the hat (from the side: the big man, the small boy against the window, the hat going up between them)', t, cam([1.8, U + 4.8, -31.6], [-5.0, U + 4.8, -35.0]), cam([1.2, U + 4.4, -31.6], [-5.0, U + 5.1, -34.9]), fov=(72, 72), ease='inout')
t = W(30, 'over') - 0.05
place(t, 'ren', OFF[0], OFF[1], 0); pplace(t, 'hatv', [-5.0, U + 8.4, -33.6], yaw=180, scale=1.05, pitch=-8); pmove(t, 'hatv', [-5.0, U + 5.9, -33.1], S(31) - t, yaw=180, ease='in', pitch=0); fx(t, 'heartbeat'); fx(t + 0.3, 'heartbeat')
shot('S30b ...over my head (from his eyes: the dark opening comes down on us, the smile above it)', t, cam([-5.0, U + 4.4, -32.6], [-5.0, U + 8.2, -34.6]), cam([-5.0, U + 4.4, -32.7], [-5.0, U + 8.0, -34.2]), fov=(74, 70), ease='in', hand=0.1)

# ================================================================ 31. Then the window shattered, and a girl landed on his back.
t = S(31) - 0.05
clear(t); hide(t, 'pw_ren'); lit(t, 'moon2', [-5.0, U + 6.4, -34.6]); TX = W(31, 'shattered') - 0.05
glide(t, TX - t, 'goldie', lambda u: (-5.0, -20.4 - 8.0 * u, 0, 9.9 + 2.2 * math.sin(math.pi * 0.5 * u))); ON.add('goldie'); face(t, 'goldie', 'angry'); pose(t, 'goldie', 3.0, 0.01, rSx=1.6, lSx=1.6, rHx=0.9, lHx=-0.5)
fx(t, 'riser'); fx(TX - 0.25, 'yell')
shot('S31 Then the window (from inside: she comes running over the porch roof)', t, cam([-3.6, U + 4.4, -40.0], [-5.0, U + 5.2, -30.4]), cam([-3.9, U + 4.4, -39.4], [-5.0, U + 5.2, -30.4]), fov=(52, 50), ease='in')
hide(TX, 'win'); show(TX, 'winb'); curtains(TX, 0.34); XR = random.Random(5)
for k_, (pid, p0) in enumerate(SHARDS):
    v_ = [(p0[0] + 5.0) * XR.uniform(1.6, 3.4) + XR.uniform(-1, 1), XR.uniform(1.0, 7.0), -XR.uniform(9, 20)]
    actions.extend(tumble(pid, TX, p0, v_, spin=(XR.uniform(-420, 420), XR.uniform(-300, 300), XR.uniform(-420, 420)), ground=U, half=0.04, rest=0.25, friction=0.5, life=1.5)); PON.add(pid)
glide(TX, 0.62, 'goldie', lambda u: (-5.0 + 0.1 * u, -28.4 - 9.4 * u, 0, 12.1 + 1.9 * math.sin(math.pi * u) - 0.2 * u)); pose(TX, 'goldie', 0.62, 0.05, rSx=2.6, lSx=2.6, rHx=1.0, lHx=-0.7)
fx(TX, 'shatter'); fx(TX + 0.03, 'crash'); fx(TX + 0.1, 'shatter'); kick(TX, 2.2, 0.9); ps(TX, 0.9, 'sparks', [-5, U + 5, -31], n=70, cols=[[0.8, 0.9, 1], [1, 1, 1]])
shot('S31b ...shattered (the glass bursts at us, she flies through it)', TX, cam([-3.9, U + 4.2, -40.6], [-5.0, U + 5.4, -31.0]), cam([-3.4, U + 3.6, -42.6], [-5.0, U + 6.0, -33.0]), fov=(58, 64), ease='out', roll=[-4, 3])
t = W(31, 'and') - 0.05
BKX, BKZ = -4.8, -40.4
RIDE = dict(rSx=1.5, rSz=-0.4, lSx=1.5, lSz=0.4, rHx=0.9, lHx=0.9)
tl_ = W(31, 'landed') - 0.05
B0Z = -38.6                                                               # he spins away from the flying glass: his back is to the window
put(t, 'ren', -9.2, -34.4, 250, UP, 'shock', rSx=0.6, lSx=0.6); put(t, 'barlow_night', BKX, B0Z, 60, UP, 'neutral', d=tl_ - t, rSx=1.3, lSx=1.3, neckX=-0.3); turn(t, 'barlow_night', 2, d=0.25); lit(t, 'hall', [-1.6, U + 6.4, -49.4]); lit(t, 'moon2', [-3.6, U + 7.6, -33.4]); lit(t, 'warm2', [-2.0, U + 5.6, -43.6]); face(tl_, 'barlow_night', 'shock')
glide(t, tl_ - t, 'goldie', lambda u: (-4.8, -32.4 + (B0Z + 1.6 + 32.4) * u, 0, UP + 3.4 + 1.1 * math.sin(math.pi * u) - 0.4 * u)); face(t, 'goldie', 'angry'); pose(t, 'goldie', 4.0, 0.05, **RIDE)
pose(tl_, 'barlow_night', 3.0, 0.06, rSz=1.4, lSz=-1.5, leanX=-0.14, neckX=-0.2); fx(tl_, 'thud'); fx(tl_, 'yell'); kick(tl_, 1.2, 0.5); act(tl_, 'anim', actor='goldie', name='pose', d=0.2, pose=dict(neckX=-0.2), ramp=0.05)
lands('hat', tl_, [-2.4, U + 4.2, -40.6], [1.6, 7.0, 6.0], spin=(260, 90, 200), ground=U, half=0.5, life=1.3)
shot('S31c ...and a girl landed on his back (he spins away from the glass; she lands on him, the hat flies out of his hands)', t, cam([-3.4, U + 3.6, -45.4], [-4.8, U + 4.8, -38]), cam([-3.8, U + 3.8, -45.0], [-4.8, U + 5.0, -38]), fov=(66, 60), ease='inout')

# ================================================================ 32-34. "Goldie?!" "The hat, Ren! Put it on him!"
t = S(32) - 0.05
clear(t); put(t, 'ren', -9.2, -34.6, 250, UP, 'shock', rSx=0.6, lSx=0.6); talk(t, 'ren', E(32) - t); lit(t, 'moon2', [-6.0, U + 6.4, -32.6]); fx(t, 'gasp')
shot('S32 "Goldie?!" (his face)', t, cam([-4.6, U + 5.0, -36.0], A('ren', 4.7)), cam([-5.6, U + 5.0, -35.6], A('ren', 4.75)), fov=(42, 34), ease='snap')
t = S(33) - 0.05
clear(t); put(t, 'barlow_night', BKX, B0Z, 2, UP, 'angry', d=0.8, rSz=1.7, lSz=-1.2, leanX=-0.16, neckX=-0.25); put(t, 'goldie', -4.8, B0Z + 1.6, 0, UP + 3.0, 'angry', **RIDE); talk(t, 'goldie', E(34) - t); lit(t, 'hall', [-1.6, U + 6.4, -49.4]); lit(t, 'moon2', [-3.8, U + 8.0, -34.0]); lit(t, 'warm2', [-3.0, U + 7.6, -42.0])
for k_ in range(5):                                                      # he bucks and turns, she hangs on
    q_ = t + 0.1 + 0.32 * k_; yw_ = 2 + (14 if k_ % 2 else -14); turn(q_, 'barlow_night', yw_, d=0.28); fx(q_, 'stomp')
kick(t, 0.6, 0.4)
shot('S33 "The hat, Ren!" (she hangs on to him, her curls flying, shouting at us)', t, cam([-5.8, U + 6.9, -42.8], A('goldie', 4.6)), cam([-5.5, U + 7.1, -41.9], A('goldie', 4.7)), fov=(46, 40), ease='snap', hand=0.12)
t = S(34) - 0.05
put(t, 'barlow_night', BKX, BKZ, 176, UP, 'angry', rSz=1.7, lSz=-1.2, leanX=-0.16, neckX=-0.25); put(t, 'goldie', -4.7, -42.0, 178, UP + 3.0, 'angry', **RIDE); pplace(t, 'hat', [-6.3, U + 0.03, -33.7], yaw=20, scale=0.95); Pp(t, 'fade', 'hat', to=1, d=0.01); place(t, 'ren', -7.0, -36.6, 186, UP); face(t, 'ren', 'angry'); pose(t, 'ren', 2.0, 0.1, rSx=1.1, lSx=1.1, leanX=-0.5, neckX=0.35); fx(t + 0.2, 'whoosh')
pmove(t + 0.35, 'hat', [-6.9, U + 2.0, -34.7], 0.25, yaw=0, ease='out')
shot('S34 "Put it on him!" (he snatches the hat from the rug, the fight behind him)', t, cam([-6.2, U + 2.2, -30.9], [-5.8, U + 3.5, -38.4]), cam([-5.9, U + 2.6, -31.0], [-5.7, U + 3.9, -38.4]), fov=(70, 66), ease='inout')

# ================================================================ 35. I pulled it down over his head.
t = S(35) - 0.05
ta_ = W(35, 'down') - 0.03
clear(t); lit(t, 'hall', [-1.6, U + 6.4, -49.4]); lit(t, 'moon2', [-4.2, U + 7.4, -33.6]); lit(t, 'warm2', [-0.6, U + 6.0, -38.0])
put(t, 'barlow_capped', BKX, BKZ, 180, UP, 'shock', rSz=1.0, lSz=-1.0, neckX=0.2)
glide(t, 1.05, 'ren', lambda u: (-4.8, -35.6 - 2.3 * min(1, u * 1.8), 0, UP + 3.1 * math.sin(math.pi * min(1, u * 1.15) ** 0.8))); ON.add('ren'); face(t, 'ren', 'brace'); pose(t, 'ren', 1.2, 0.01, rSx=2.7, lSx=2.7, rSz=-0.15, lSz=0.15, rHx=0.5, lHx=-0.6)
HY = U + 5.75
pplace(t, 'hat', [-4.8, U + 6.6, -37.2], yaw=180, scale=1.12); pmove(t, 'hat', [-4.8, U + 8.4, -40.2], ta_ - t, yaw=180, ease='out'); pmove(ta_, 'hat', [-4.8, HY, -40.4], 0.13, yaw=180, ease='in'); fx(t, 'yell'); fx(ta_ + 0.1, 'thud'); fx(ta_ + 0.12, 'womp'); kick(ta_ + 0.12, 1.4, 0.5)
ps(ta_ + 0.12, 1.0, 'enigma', [-4.8, HY, -40.4], n=90, start=True)
shot('S35 I pulled it down over his head (he jumps; both hands ram it down over the face)', t, cam([1.4, U + 6.0, -35.6], [-4.8, U + 5.3, -38.9]), cam([0.8, U + 5.8, -36.0], [-4.8, U + 5.0, -39.4]), fov=(78, 72), ease='inout')

# ================================================================ 36. His whole body folded up into it, boots last, and the hat dropped to the floor.
t = S(36) - 0.05
clear(t); lit(t, 'hall', [-1.6, U + 6.4, -49.4]); lit(t, 'moon2', [-3.4, U + 7.4, -33.6])
place(t, 'ren', OFF[0], OFF[1], 0); place(t, 'goldie', OFF[0], OFF[1], 0)
pplace(t, 'hat', [-4.8, HY, -40.4], yaw=180, scale=1.12); tf0, tf1 = W(36, 'folded') - 0.12, W(36, 'boots') - 0.06
place(t, 'barlow_capped', BKX, BKZ, 180, UP); face(t, 'barlow_capped', 'shock'); act(t, 'grow', actor='barlow_capped', to=1.14, d=0.01)
for k_ in range(9):
    act(t + 0.02 + 0.16 * k_, 'anim', actor='barlow_capped', name='pose', d=0.16, pose=dict(rSz=1.2 + (0.9 if k_ % 2 else 0), lSz=-1.2 - (0 if k_ % 2 else 0.9), rHx=0.4 * (-1) ** k_, lHx=-0.4 * (-1) ** k_, twist=0.3 * (-1) ** k_), ramp=0.05)
act(tf0, 'grow', actor='barlow_capped', to=0.2, d=round(tf1 - tf0, 3))
sc_ = lambda u: 1.14 + (0.2 - 1.14) * (u * u * (3 - 2 * u))
glide(tf0, tf1 - tf0 - 0.06, 'barlow_capped', lambda u: (BKX, BKZ, 180 + 900 * u * u, HY + 0.2 - 0.2 - 4.55 * sc_(u)))
fx(tf0, 'whoosh'); fx(tf0 + 0.05, 'riser'); ps(tf0, tf1 - tf0 + 0.8, 'enigma', [-4.8, U + 3.6, -40.4], n=120, ring=[1.4, 1.4]); ps(tf0, 1.4, 'dust', [-4.8, U + 2, -40.4], n=60, box=[2, 2, 2]); kick(tf0, 0.8, 0.9)
Pp(tf0, 'wobble', 'hat', amp=7, d=round(tf1 - tf0, 2))
shot('S36 His whole body folded up into it (spinning, smaller and smaller, up into the hat)', t, cam([-4.0, U + 3.8, -31.4], [-4.8, U + 4.4, -40.4]), cam([-4.5, U + 4.4, -33.6], [-4.8, U + 5.0, -40.4]), fov=(60, 52), ease='inout')
t = tf1
place(t, 'barlow_capped', OFF[0], OFF[1], 0); hide(t, 'hat'); pplace(t, 'hatb', [-4.8, HY + 1.4, -40.4], yaw=180, scale=1.12, roll=180); tb_ = W(36, 'last') + 0.12
Pp(t, 'wobble', 'hatb', amp=14, d=round(tb_ - t, 2))
for k_ in range(3):
    fx(t + 0.12 * k_, 'clink')
hide(tb_, 'hatb'); pplace(tb_, 'hat', [-4.8, HY, -40.4], yaw=180, scale=1.12); fx(tb_, 'pop'); fx(tb_ + 0.02, 'gulp'); ps(tb_, 0.6, 'puff', [-4.8, HY - 0.4, -40.4], n=16); td_ = W(36, 'dropped') - 0.03
shot('S36b ...boots last (two kicking boots sticking out of the hat, then: gone)', t, cam([-3.4, U + 4.4, -33.4], [-4.8, U + 6.4, -40.4]), cam([-3.7, U + 4.6, -34.4], [-4.8, U + 6.4, -40.4]), fov=(50, 46), ease='drift')
t = W(36, 'and') - 0.05
pplace(t, 'hat', [-4.8, HY, -40.4], yaw=180, scale=1.12); lands('hat', td_, [-4.8, HY, -40.4], [0.2, 0.0, 1.6], spin=(20, 60, 14), ground=U, half=0.02, rest=0.24, friction=0.5, life=1.1); fx(td_ + 0.62, 'thud'); fx(td_ + 0.9, 'thunk'); ps(td_ + 0.62, 1.0, 'puff', [-4.8, U + 0.3, -39.6], n=16)
face(td_ + 0.7, 'ren', 'neutral'); fx(td_ + 0.9, 'silence')
shot('S36c ...and the hat dropped to the floor (between the two of them; it wobbles and lies still)', t, cam([-3.6, U + 1.9, -31.8], [-4.8, U + 4.2, -40.0]), cam([-4.2, U + 1.5, -33.2], [-4.8, U + 1.3, -39.6]), fov=(56, 48), ease='inout')

# ================================================================ 37. Goldie was the only one who ever climbed out.
t = S(37) - 0.05
clear(t); light(t, 'postnight'); grade(t, 'recap'); flashback(t, True); lamps(t, 1)
GX_, GZ_ = 23.6, -9.4
pplace(t, 'hatv', [GX_, 0.36 + 1.42, GZ_], yaw=0, scale=1.12, pitch=180); lit(t, 'street', [26.6, 6.6, -5.4]); lit(t, 'warm2', [21.6, 4.6, -5.6])
tc_ = W(37, 'only') - 0.2; tj_ = W(37, 'climbed') + 0.1
act(t, 'grow', actor='goldie_past', to=0.3, d=0.01); act(tc_, 'grow', actor='goldie_past', to=0.84, d=round(tj_ - tc_, 3))
glide(tc_, tj_ - tc_, 'goldie_past', lambda u: (GX_, GZ_ + 0.1, 180, -0.4 + 1.9 * u)); ON.add('goldie_past'); face(tc_, 'goldie_past', 'scared'); pose(tc_, 'goldie_past', 1.2, 0.01, rSx=2.4, rSz=0.3, lSx=2.4, lSz=-0.3)
for k_ in range(3):
    Pp(tc_ + 0.2 * k_, 'wobble', 'hatv', amp=5, d=0.2); fx(tc_ + 0.25 * k_, 'rustle')
glide(tj_, 0.28, 'goldie_past', lambda u: (GX_ - 0.9 * u, GZ_ + 2.4 * u, 180, 1.5 + 0.8 * math.sin(math.pi * u) - 1.35 * u)); fx(tj_ + 0.26, 'thud'); face(tj_ + 0.3, 'goldie_past', 'neutral'); fx(t, 'magic')
ps(tc_, 1.6, 'enigma', [GX_, 2.0, GZ_], n=70)
shot('S37 Goldie was the only one who ever climbed out (at night on the pavement: two arms, her glasses, and out)', t, cam([27.4, 4.4, 1.6], [GX_, 2.7, GZ_]), cam([26.4, 4.2, 0.6], [GX_ - 0.4, 3.0, GZ_ + 0.8]), fov=(50, 48), ease='inout')

# ================================================================ 38. Every night, she hung posters to warn us.
t = S(38) - 0.05
clear(t); flashback(t, False); grade(t, 'auto'); light(t, 'hidenight')
put(t, 'goldie', -3.6, -1.4, 4, 12.1, 'neutral', rSx=0.9, rSz=-0.2, lSx=0.9, lSz=0.2, neckX=-0.3); lit(t, 'warm2', [-1.0, 18.6, 2.0]); fx(t, 'rustle')
shot('S38 Every night (her treehouse: whole posters on a string, she works by lantern light)', t, cam([2.8, 18.4, 7.4], [-2.4, 16.9, -4.6]), cam([1.0, 18.0, 4.8], [-2.6, 16.9, -4.6]), fov=(66, 60), ease='inout', reg='hide')
t = W(38, 'she') - 0.05
clear(t); light(t, 'postnight'); lamps(t, 1); lit(t, 'street', [23.0, 7.4, -5.0]); lit(t, 'warm2', [21.8, 6.4, -6.4])
put(t, 'goldie', 21.5, -8.4, 92, SW, 'neutral', rSx=0.3, lSx=1.75, lSz=0.0, neckX=0.05); pplace(t, 'pw2_ren', [HPX, 5.1, HPZ + 0.54], yaw=180); fx(t + 0.1, 'rip'); fx(t + 0.4, 'thunk'); fx(t + 0.65, 'rip'); fx(t + 0.9, 'thunk')
act(t + 0.3, 'anim', actor='goldie', name='pose', d=0.3, pose=dict(lSx=2.05), ramp=0.1); tg_ = W(38, 'warn') - 0.1; act(tg_, 'anim', actor='goldie', name='pose', d=1.0, pose=dict(neckY=1.1), ramp=0.15)
shot('S38b ...she hung posters to warn us (at the pole, the whole sheet with the line on it; she looks round at us)', t, cam([20.8, 5.0, -0.2], [20.0, 4.5, -8.4]), cam([20.4, 5.0, -0.8], [19.95, 4.6, -8.4]), fov=(56, 54), ease='inout')

# ================================================================ 39. And every morning, he tore off the only line that mattered.
t = S(39) - 0.05
clear(t); light(t, 'postday'); lamps(t, 0); pplace(t, 'pw2_ren', [HPX, 5.1, HPZ + 0.54], yaw=180)
put(t, 'barlow', 16.1, -7.9, 268, SW, 'smile', rSx=1.2, rSz=0.0, lSx=0.6, lSz=0.1, neckY=-0.55); attach(t, 'hat', 'barlow', 'lhand', (0.0, -0.4, -1.0), (-30, 0, 0), 0.92); fx(t, 'chime')
tt_ = W(39, 'tore') - 0.03
shot('S39 And every morning, he tore (the same pole in the sun: the sheriff takes hold of the poster)', t, cam([16.6, 5.0, 0.6], [17.5, 4.4, -8.2]), cam([16.9, 4.9, -0.2], [17.6, 4.4, -8.2]), fov=(56, 53), ease='drift')
hide(tt_, 'pw2_ren'); pplace(tt_, 'po2_ren', [HPX, 5.1 + (WH - PH) / 2, HPZ + 0.54], yaw=180); fx(tt_, 'rip'); fx(tt_ + 0.06, 'rip'); kick(tt_, 0.35, 0.25)
act(tt_, 'anim', actor='barlow', name='pose', d=3.0, pose=dict(rSx=0.75, rSz=0.45), ramp=0.12); attach(tt_, 'strip2', 'barlow', 'rhand', (0.6, -0.75, 0.0), (-90, -90, 0), 0.8)
t = W(39, 'the') - 0.05
put(t, 'barlow', 15.9, -6.4, 178, SW, 'smile', rSx=1.3, rSz=-0.12, lSx=0.3); attach(t, 'strip2', 'barlow', 'rhand', (0.1, -0.5, -0.45), (-90, 0, 0), 1.0); attach(t, 'hat', 'barlow', 'lhand', (0.0, -0.4, -1.0), (-30, 0, 0), 0.92)
fx(W(39, 'line'), 'womp')
shot('S39b ...off the only line that mattered (the strip in his fist: LAST SEEN WITH: SHERIFF BARLOW, and the smile over it)', t, cam([14.0, 4.9, 2.6], [14.7, 4.3, -6.4]), cam([14.1, 4.8, 1.4], [14.65, 4.3, -6.4]), fov=(56, 52), ease='inout')

# ================================================================ 40. We turned the hat over and shook it.
t = S(40) - 0.05
clear(t); light(t, 'bednight'); lamps(t, 1); lit(t, 'hall', [-1.6, U + 6.4, -49.4]); lit(t, 'moon2', [-4.6, U + 7.6, -33.0]); lit(t, 'warm2', [-4.8, U + 6.6, -35.4])
HOLDH = dict(rSx=1.35, rSz=-0.15, lSx=1.35, lSz=0.15)
put(t, 'ren', -7.12, -38.4, 270, UP, 'neutral', **HOLDH); put(t, 'goldie', -1.88, -38.4, 90, UP, 'neutral', **HOLDH)
pplace(t, 'hat', [-4.5, U + 3.6, -38.4], yaw=0, scale=1.12, pitch=180); pmove(t + 0.15, 'hat', [-4.5, U + 4.1, -38.4], 0.4, yaw=0, ease='inout', pitch=0); fx(t + 0.15, 'whoosh'); tk_ = W(40, 'shook') - 0.1
for k_ in range(9):
    q_ = tk_ + 0.075 * k_; pmove(q_, 'hat', [-4.5, U + (4.8 if k_ % 2 == 0 else 3.9), -38.4], 0.07, yaw=0); fx(q_, 'rustle')
    for w_ in ('ren', 'goldie'):
        act(q_, 'anim', actor=w_, name='pose', d=0.075, pose=dict(rSx=1.4 + 0.28 * (-1) ** k_, lSx=1.4 + 0.28 * (-1) ** k_), ramp=0.03)
fx(tk_, 'rattle'); face(tk_, 'ren', 'brace')
shot('S40 We turned the hat over and shook it (one on each side, up and down)', t, cam([-4.2, U + 5.0, -30.9], [-4.5, U + 4.0, -38.4]), cam([-4.4, U + 4.6, -31.1], [-4.5, U + 3.8, -38.4]), fov=(76, 72), ease='inout')

# ================================================================ 41. Ten people fell out.
t = S(41) - 0.05
clear(t); lit(t, 'hall', [-1.6, U + 6.4, -49.4]); lit(t, 'room', [-4.4, U + 8.2, -36.0]); hide(t, 'winb'); bedroom_door(t, 82)
for k_, (w_, x_, z_, y_, h_, f_) in enumerate(CROWD[::-1]):                 # ten: one thud after the other, the last ones in front
    fall(t + 0.07 * k_, w_, x_, z_, y_, h_, f_, drop_=min(5.5, 20.6 - h_ - 5.6))
    if w_ in HELD:
        attach(t + 0.07 * k_, 'hd_' + w_, w_, **HELD[w_]); act(t + 0.07 * k_ + 0.26, 'anim', actor=w_, name='pose', d=4.0, pose=ARMS[w_], ramp=0.1)
kick(t, 0.8, 1.0); ps(t + 0.2, 1.6, 'puff', [-4.4, U + 0.4, -38], n=30, box=[3, 0.1, 4])
shot('S41 Ten people fell out (from the corner of the room: they drop in one after the other, in pajamas, still holding what they held)', t, cam([-0.6, U + 9.2, -31.0], [-4.9, U + 2.3, -39.2]), cam([-0.8, U + 9.2, -31.0], [-4.9, U + 1.9, -39.0]), fov=(99, 97), ease='drift')

# ================================================================ 42. We stopped shaking before number eleven.
t = S(42) - 0.05
clear(t); show(t, 'winb'); lit(t, 'hall', [-1.6, U + 6.4, -49.4]); lit(t, 'moon2', [-4.6, U + 7.6, -33.0]); lit(t, 'warm2', [-4.8, U + 5.4, -34.8])
put(t, 'ren', -7.12, -38.4, 270, UP, 'shock', **HOLDH); put(t, 'goldie', -1.88, -38.4, 90, UP, 'shock', **HOLDH)
pplace(t, 'hatb', [-4.5, U + 4.35 + 1.5, -38.4], yaw=180, scale=1.05, roll=180); Pp(t, 'wobble', 'hatb', amp=8, d=0.9); fx(t, 'clink'); fx(t + 0.3, 'clink'); fx(t + 0.02, 'sting')
tq_ = W(42, 'number') - 0.08
act(W(42, 'stopped'), 'anim', actor='ren', name='pose', d=0.8, pose=dict(neckY=0.0, neckX=-0.15), ramp=0.1)
hide(tq_, 'hatb'); pplace(tq_, 'hat', [-4.5, U + 4.35, -38.4], yaw=180, scale=1.05); pmove(tq_ + 0.02, 'hat', [-4.5, U + 0.03, -38.4], 0.2, yaw=180, ease='in'); fx(tq_, 'gulp'); fx(tq_ + 0.2, 'thud'); fx(tq_ + 0.22, 'stomp'); kick(tq_ + 0.2, 0.9, 0.4)
for w_, s_ in (('ren', 1), ('goldie', -1)):
    act(tq_ + 0.17, 'anim', actor=w_, name='pose', d=2.0, pose=dict(rSx=0.75, lSx=0.75, leanX=-0.5), ramp=0.12); face(tq_ + 0.2, w_, 'angry' if w_ == 'goldie' else 'brace')
ps(tq_ + 0.2, 1.0, 'puff', [-4.5, U + 0.3, -38.4], n=18)
shot('S42 We stopped shaking before number eleven (a pair of spurred boots slides out; they look at it, and slam the hat down on the floor)', t, cam([-4.5, U + 4.4, -30.9], [-4.5, U + 3.9, -38.4]), cam([-4.4, U + 4.0, -31.2], [-4.5, U + 2.7, -38.4]), fov=(74, 70), ease='inout')

# ================================================================ 43. The next day, there was one last poster on our street.
t = S(43) - 0.05
clear(t); light(t, 'postday'); lamps(t, 0); bedroom_door(t, 0); hide(t, 'winb'); show(t, 'win'); curtains(t, 0.34); street(t, None); LP = [0, 5.2, 8.16]
pplace(t, 'pw_barlow', LP, yaw=0); lit(t, 'street', [1.4, 7.6, 1.6]); fx(t, 'chime'); place(t, 'ren', 9.6, 3.6, 70, RD); face(t, 'ren', 'smile'); walk(t, 'ren', 2.9, 5.9, 3.6, yaw=72)
shot('S43 The next day, there was one last poster on our street (the clean street in the sun, one white sheet on a pole, Ren walking up to it)', t, cam([-12.6, 7.4, -3.4], [3.0, 4.6, 7.4]), cam([-8.0, 5.8, -1.4], [1.6, 4.7, 7.8]), fov=(60, 52), ease='inout')

# ================================================================ 44-45. "Missing: Sheriff Barlow. Last seen with: Ren."
t = S(44) - 0.05
clear(t); pplace(t, 'pw_barlow', LP, yaw=0); lit(t, 'street', [1.4, 7.6, 1.6]); fx(t, 'thunk'); fx(W(44, 'Sheriff') - 0.03, 'thunk')
QZ = lambda y, d, x=0.0: cam([x, y + 0.05, 8.14 - d], [0, y, 8.14])
shot('S44 "Missing: Sheriff Barlow." (his picture, his name)', t, QZ(6.0, 5.0, -0.4), QZ(5.95, 4.7, -0.2), fov=(44, 44), ease='inout')
t = S(45) - 0.05
fx(t, 'thunk'); fx(W(45, 'Ren') - 0.05, 'ding'); kick(W(45, 'Ren') - 0.03, 0.2, 0.2)
shot('S45 "Last seen with: Ren." (down to the purple name)', t, QZ(4.25, 5.0, 0.2), QZ(4.2, 4.6, 0.05), fov=(42, 38), ease='inout')

# ================================================================ 46-47. Mom was right. You only hang a missing poster for someone you want back.
t = S(46) - 0.05
clear(t); place(t, 'mom', 5.7, -15.4, 262, 0.0); face(t, 'mom', 'happy'); place(t, 'goldie', 8.0, -15.1, 98, 0.0); face(t, 'goldie', 'happy')
pose(t, 'mom', 4.0, 0.01, rSx=1.3, rSz=-0.1, lSx=1.3, lSz=0.25, neckY=-0.55); pose(t, 'goldie', 4.0, 0.01, rSx=1.3, rSz=-0.25, lSx=1.3, lSz=0.1, neckY=0.6); fx(t, 'chime'); fx(t + 0.1, 'hb1')
shot('S46 Mom was right (on the garden path: she holds Goldie and does not let go)', t, cam([10.4, 5.4, -6.0], [6.8, 4.0, -15.3]), cam([9.4, 5.0, -7.6], [6.8, 4.2, -15.3]), fov=(48, 42), ease='inout')
t = S(47) - 0.05
put(t, 'mom', 5.7, -15.4, 216, 0.0, 'smile', rSx=0.9, rSz=-0.2, lSx=1.2, lSz=0.2); put(t, 'goldie', 8.6, -16.8, 120, 0.0, 'happy', rSx=1.2, lSx=1.0)
ps(t, 3.0, 'leaves', [7, 9, -12], n=26, box=[6, 2, 4], vel=[0.8, -1.2, 0.2], cols=[[0.86, 0.46, 0.16], [0.93, 0.63, 0.24]])
shot('S47 You only hang a missing poster (her face: the first smile in two years)', t, cam([8.6, 5.2, -11.0], A('mom', 4.7)), cam([8.2, 5.0, -11.8], A('mom', 4.7)), fov=(38, 32), ease='drift')
t = W(47, 'for') - 0.05
clear(t); pplace(t, 'pw_barlow', LP, yaw=0); lit(t, 'street', [1.4, 7.6, 1.6]); put(t, 'ren', 2.3, 5.6, 40, RD, 'smile', neckX=0.02); act(t + 0.5, 'anim', actor='ren', name='pose', d=2.0, pose=dict(neckY=-0.8), ramp=0.2)
shot('S47b ...for someone you want back (Ren looks from the two of them back to the poster)', t, cam([-0.9, 5.2, 0.4], A('ren', 4.7)), cam([-0.4, 5.0, 1.4], A('ren', 4.75)), fov=(46, 40), ease='drift')

# ================================================================ 48. So I took it down.
t = S(48) - 0.05
tw_ = W(48, 'took') - 0.05; clear(t); pplace(t, 'pw_barlow', LP, yaw=0); lit(t, 'street', [1.4, 7.6, 1.6])
put(t, 'ren', 1.7, 5.4, 150, RD, 'smile', d=tw_ - t + 0.1, lSx=1.7, lSz=0.25); fx(tw_, 'rip'); fx(tw_ + 0.08, 'rip')
hide(tw_, 'pw_barlow'); attach(tw_, 'pw_barlow', 'ren', 'lhand', (0.2, -0.6, -0.7), (-90, 0, 0), 0.75); act(tw_, 'anim', actor='ren', name='pose', d=5.0, pose=dict(lSx=1.05, lSz=0.05), ramp=0.2); turn(tw_ + 0.08, 'ren', 20, d=0.35)
ps(t, 3.6, 'leaves', [2, 9, 2], n=30, box=[8, 2, 6], vel=[1.0, -1.1, 0.2], cols=[[0.86, 0.46, 0.16], [0.93, 0.63, 0.24]])
shot('S48 So I took it down (he tears it off the pole and turns round, smiling)', t, cam([-1.2, 5.0, -2.6], [1.2, 4.4, 6.0]), cam([-0.6, 4.9, -1.6], [1.4, 4.4, 5.8]), fov=(52, 48), ease='inout')
tw_ = E(48) + 0.1; t = tw_
place(t, 'ren', 2.6, 3.4, 22, RD); walk(t, 'ren', 7.0, -8.0, 5.6, yaw=20, h=SW); face(t, 'ren', 'happy'); attach(t, 'pw_barlow', 'ren', 'lhand', (-0.6, 0.2, 0.0), (0, 90, 0), 0.75)
for k_ in range(6):
    fx(t + 0.1 + 0.3 * k_, 'step')
shot('S48b (he walks home with the poster under his arm, to the two waiting on the path)', t, cam([-0.6, 6.4, 7.4], [6.4, 4.2, -10.0]), cam([1.4, 7.6, 5.6], [6.8, 4.6, -12.0]), fov=(52, 48), ease='drift')
place(tw_, 'mom', 5.3, -13.8, 200, 0.0); place(tw_, 'goldie', 9.7, -14.3, 164, 0.0); face(tw_, 'mom', 'happy'); face(tw_, 'goldie', 'happy'); anim(tw_ + 0.05, 'goldie', 'wave', 4.0)
