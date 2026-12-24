# The scenes of Part 2, in order (run by build_story.py). t = seconds of the finished voice; S(i) / E(i) = start / end of sentence i, W(i, word) = a word's time.
# ================================================================ 0. In this world, everyone is born with a mark that gives them a power
t = 0.0
ROW = [('smash1', 'destruction'), ('archer', 'hunt'), ('reader', 'erudition'), ('pres', 'preservation'), ('healer', 'abundance'), ('s_harm2', 'harmony')]
tw = 0.12
for k, (who, pth) in enumerate(ROW):
    x = -11.0 + k * 4.4
    place(t, who, x, 4.0, 0); face(t, who, 'happy')
    tk = tw + 0.09 * k
    anim(tk, who, 'raise_mark', 2.6, arms=True)
    ps(tk + 0.2, 2.2, 'enigma', {'actor': who, 'y': 4.0, 'f': 0.6, 'r': 2.2}, n=26, cols=[c01(PC[pth]), [1, 1, 1]], start=True)
    fx(tk + 0.2, 'sparkle')
shot('S01 In this world, everyone (dolly along the six kids, the fountain and the castle behind them)', t, cam([-8.5, 3.4, -10.5], [-4.5, 5.6, 6.0]), cam([3.5, 4.2, -11.5], [0.8, 6.4, 8.0]), fov=(62, 58), ease='inout')
tm = W(0, 'mark')
shot('S01b ...is born with a mark (insert: the Destruction mark burning on a forearm)', tm - 0.12, cam([-8.6, 4.8, 0.0], [-8.8, 4.4, 3.6]), cam([-8.7, 4.6, 1.1], [-8.8, 4.3, 3.6]), fov=(42, 34), ease='drift')
tb = W(0, 'power') + 0.1
t = W(0, 'gives') + 0.06
clear(t, 'smash1')
place(t, 'smash1', OFF[0], OFF[1], 0)
DR = (4.0, -112.0)
place(t, 'draven', *DR, 0); face(t, 'draven', 'angry')
BOULDER = [DR[0] + 0.7, 0.2, DR[1] - 4.5]
Pp(t, 'model', 'boulder', model='boulder')
pplace(t, 'boulder', BOULDER, yaw=6, scale=1.25)
anim(tb - 0.16, 'draven', 'punch', 0.95); fx(tb - 0.14, 'whoosh')
fx(tb, 'punch'); fx(tb + 0.02, 'crack'); fx(tb + 0.1, 'debris'); kick(tb, 1.1, 0.5)
Pp(tb, 'model', 'boulder', model='boulder_split')
shards(tb, [BOULDER[0], 3.2, BOULDER[2] + 1.6], n=40, color=[0.55, 0.52, 0.48])
smoke(tb, [BOULDER[0], 1.4, BOULDER[2]], d=1.4, n=36, size=2.6, radius=2.4, color=DUST)
act(tb, 'fx', kind='burst', at=[BOULDER[0], 3.6, BOULDER[2] + 1.8], color=c01(PC['destruction']), d=0.6, size=0.4, ground=0.2)
ps(tb, 1.0, 'sparks', [BOULDER[0], 3.6, BOULDER[2] + 1.8], n=60)
for k, (vx, vy, vz) in enumerate(((-5, 7, -7), (6, 9, -5), (1, 11, -9))):
    actions.extend(tumble(f'chip{k}', tb, [BOULDER[0] + vx * 0.1, 3.4, BOULDER[2] - 1.8], [vx, vy, vz], spin=(400, 200, -300), half=0.25, rest=0.3, friction=0.6, life=1.5)); PON.add(f'chip{k}')
shot('S01c ...that gives them a power (Draven\'s fist splits a boulder)', t, cam([DR[0] - 2.4, 8.4, DR[1] - 15.6], [DR[0] + 0.3, 3.9, DR[1] - 2.0]), cam([DR[0] - 1.0, 6.4, DR[1] - 14.6], [DR[0] + 0.5, 3.7, DR[1] - 2.4]), fov=(50, 55), ease='out', roll=[-3, 2])

# ================================================================ 1-2. Everyone except Ren. The whole school called him "Pathless."
t = S(1) - 0.04
clear(t)
REN_D = (X0, 27.6)
place(t, 'ren', *REN_D, 180, DAIS_H); face(t, 'ren', 'smile'); anim(t, 'ren', 'point', 1.0)
CROWD_HALL = [('draven', -6.9, 16.5), ('smash1', -2.3, 16.5), ('s_harm2', 2.3, 16.5), ('s_abun2', 6.9, 16.5), ('s_hunt2', -9.2, 11.5), ('archer', -4.6, 11.5), ('milo', 0.0, 11.5), ('healer', 4.6, 11.5), ('s_pres2', 9.2, 11.5)]
for who, dx, z in CROWD_HALL:
    place(t, who, X0 + dx, z, yaw_to(X0 + dx, z, X0, 30.0)); face(t, who, 'smile')
tr = W(1, 'Ren') - 0.06
hide(tr, 'crys_w'); show(tr, 'crys_dim'); PON.add('crys_dim'); fx(tr, 'womp')
face(tr, 'ren', 'sad')
shot('S02 Everyone except (Ren touches the sorting crystal)', t, cam([X0 - 7.6, 8.8, 26.8], [X0, 8.6, 28.6]), cam([X0 - 6.6, 8.8, 27.6], [X0, 8.8, 28.8]), fov=(50, 44), ease='in')
place(tr, 'ren', *REN_D, 0, DAIS_H); anim(tr + 0.02, 'ren', 'show_mark', S(2) - tr + 0.2)
cu('S02b ...Ren (his bare hand; the crystal has gone grey behind him)', tr, 'ren', *REN_D, 0, 6.6, 5.6, y=4.5, side=1.4, h=DAIS_H, fov=(46, 42))
t = S(2) - 0.05
anim(t, 'ren', 'sad', 2.2)
for k, (who, dx, z) in enumerate(CROWD_HALL):
    if who == 'milo':
        face(t, who, 'sad'); continue
    face(t, who, 'laugh'); anim(t + 0.04 * k, who, 'pointlaugh' if k % 2 == 0 else 'laugh', 2.3)
fx(t, 'laugh'); fx(t + 0.7, 'laugh')
shot('S03 The whole school (over Ren\'s shoulder: the hall laughing up at him)', t, cam([X0 - 3.0, 10.8, 31.0], [X0 - 1.0, 5.0, 15.0]), cam([X0 - 3.4, 10.5, 30.6], [X0 - 1.0, 5.0, 15.0]), fov=(58, 52), ease='inout')
tq = W(2, 'Pathless') - 0.28
DY = yaw_to(X0 - 6.9, 16.5, X0, 30.0)
face(tq, 'draven', 'smug'); anim(tq, 'draven', 'point', 1.4)
shot('S03b ...called him "Pathless." (Draven, smirking, points)', tq, cam(front_cam(X0 - 6.9, 16.5, DY, 6.4, 5.0, 1.2), A('draven', 4.6)), cam(front_cam(X0 - 6.9, 16.5, DY, 5.2, 5.0, 0.8), A('draven', 4.7)), fov=(46, 40), ease='snap')

# ================================================================ 3. In the last episode, a monster attacked, and Ren stood in front of it with nothing but a broom
t = S(3) - 0.06
clear(t); hide(t, 'crys_dim'); show(t, 'crys_w')
grade(t, 'recap'); flashback(t, True)
for who, x, z, yw in (('draven', -4.6, -137.0, 0), ('pres', -8.2, -134.4, 0), ('archer', 11.6, -141.0, 0), ('smash2', -7.6, -130.0, 0)):
    place(t, who, x, z, yw); face(t, who, 'shock'); anim(t, who, 'shock', 2.0)
fx(t, 'rumble'); kick(t, 0.5, 0.9)
hide(t, 'wall'); show(t, 'wallc'); PON.add('wallc')
TB = W(3, 'monster') - 0.1
shot('S04 In the last episode (the arena: the south wall cracks and glows)', t, cam([4.0, 7.4, -118.0], [0.0, 6.0, -159.0]), cam([2.6, 6.6, -122.6], [0.0, 6.4, -159.0]), fov=(56, 48), ease='in')
hide(TB, 'wallc'); show(TB, 'rubble'); show(TB, 'mon'); PON.update(('rubble', 'mon'))
fx(TB, 'wallbreak'); fx(TB + 0.25, 'debris'); fx(TB + 0.1, 'scream'); kick(TB, 1.6, 0.9)
shards(TB, [0, 4.0, -160.0], n=50, color=[0.58, 0.52, 0.48], d=1.0)
smoke(TB, [0, 6.0, -158], d=1.8, n=100, size=6.0, radius=7.0, color=DUST)
for pid, p0, v, sp, half in debris:
    actions.extend(tumble(pid, TB, p0, v, spin=sp, half=half, rest=0.3, friction=0.6, life=5.0, fade_at_rest=99)); PON.add(pid)
pplace(TB, 'mon', [0, 0.2, -178], yaw=180)
pmove(TB, 'mon', [0, 0.2, -156], 1.0, ease='out', stomp=24, freq=5, sway=3)
limb(TB + 0.3, 'mon', 'jaw', [-34, 0, 0], d=0.25, ease='out'); fx(TB + 0.35, 'roar'); kick(TB + 0.4, 1.0, 0.8)
shot('S04b ...a monster attacked (it bursts through at the lens, roaring)', TB - 0.06, cam([6.0, 4.2, -128.0], [0.0, 6.5, -157.0]), cam([5.0, 3.4, -131.0], [0.0, 8.0, -152.0]), fov=(62, 54), ease='out', roll=[4, -4])
t = W(3, 'and') + 0.02
clear(t, 'mon', 'rubble')
REN_STAND = (2.6, -139.2)
pplace(t, 'mon', [0, 0.2, -156], yaw=180); limb(t, 'mon', 'jaw', [-20, 0, 0], d=0.01)
place(t, 'ren', *REN_STAND, 0); face(t, 'ren', 'angry')
anim(t, 'ren', 'arms_out', S(5) - t, arms=True)
attach(t, 'broom', 'ren', **BROOM_ARMOUT)
place(t, 'milo', 3.8, -135.0, 0); face(t, 'milo', 'cry'); pose(t, 'milo', 6.0, 0.01, rootX=-1.48, bob=0.5, rSx=2.6, lSx=2.6, rSz=-0.3, lSz=0.3, neckX=-0.5, rHx=-0.3, lHx=0.2)      # already flat on his face
limb(t + 0.05, 'mon', 'armR', [104, 0, 0], d=0.7, ease='out'); fx(t + 0.1, 'stomp')
shot('S05 ...and Ren stood in front of it (low, behind Milo: Ren, arms spread, the claw going up)', t, cam([4.6, 1.3, -129.6], [1.8, 7.4, -150.0]), cam([4.2, 1.2, -130.6], [1.4, 9.4, -150.0]), fov=(66, 62), ease='out', roll=[2, 4])
t = W(3, 'nothing') - 0.06
face(t, 'ren', 'brace')
shot('S05b ...with nothing but a broom (his face, eyes screwed shut, the broom in his fist)', t, cam([7.4, 4.8, -149.4], [3.7, 3.9, -139.0]), cam([6.8, 4.6, -148.0], [3.7, 4.1, -139.0]), fov=(52, 46), ease='out')
fx(t + 0.3, 'heartbeat')

# ================================================================ 4. The monster vanished, and a strange mark burned onto his hand
t = S(4) - 0.05
TF = W(4, 'vanished') - 0.2
limb(t, 'mon', 'armR', [40, 0, 0], d=max(0.1, TF - t), ease='in')
act(TF, 'fx', kind='burst', at=[REN_STAND[0] + 2.2, 4.2, REN_STAND[1] - 0.6], color=VIO, d=1.2, size=0.9, ground=0.25)
act(TF, 'edgeglow', d=S(5) - TF, amp=0.9, color=[118, 24, 196], dark=[8, 0, 22])
fx(TF, 'magic'); fx(TF, 'whoosh'); kick(TF, 1.2, 0.8)
ps(TF, 1.0, 'enigma', {'actor': 'ren', 'y': 3.4}, n=120, ring=[1.6, 1.6], out=3.0, size=[0.3, 0.05], start=True)
act(TF + 0.04, 'disintegrate', prop='mon', d=1.5, dir=[0.12, 0.3, -1.0], wind=[-0.55, 0.45, -0.75], n=600, color=[0.07, 0.06, 0.075], amp=9.0, size=1.0)
fx(TF + 0.1, 'dust')
shot('S06 The monster vanished (side on: violet light, and it crumbles to ash)', t, cam([22.0, 6.6, -140.0], [2.4, 5.8, -146.0]), cam([20.0, 6.4, -141.0], [1.6, 6.4, -148.0]), fov=(60, 56), ease='inout')
t = W(4, 'and') + 0.02
clear(t); hide(t, 'mon'); hide(t, 'rubble'); show(t, 'wall')
place(t, 'ren_marked', *REN_STAND, 0); face(t, 'ren_marked', 'shock')
anim(t, 'ren_marked', 'raise_mark', S(5) - t)
MK = {'actor': 'ren_marked', 'y': 4.0, 'f': 0.6, 'r': 2.2}
ps(t, S(5) - t, 'enigma', MK, n=60); ps(t, S(5) - t, 'hush', MK, n=20)
fx(t + 0.1, 'burn')
shot('S07 ...and a strange mark (Ren raises his hand: violet fire)', t, cam(front_cam(*REN_STAND, 0, 10.0, 5.0, 2.0), [3.5, 4.5, -140.0]), cam(front_cam(*REN_STAND, 0, 8.6, 4.8, 1.8), [3.5, 4.5, -140.0]), fov=(48, 43), ease='inout')
tb = W(4, 'burned') + 0.1
fx(tb, 'sting')
shot('S07b ...burned onto his hand (extreme close-up: the hooded eye)', tb, cam([4.9, 4.3, -144.0], [4.8, 4.1, -140.75]), cam([4.8, 4.2, -143.0], [4.8, 4.1, -140.75]), fov=(38, 30), ease='drift')

# ================================================================ 5-6. After the Path Trials, nobody remembered the monster. Nobody except Ren.
t = S(5) - 0.05
REN_K = (4.6, -134.6)
YK = yaw_to(*REN_K, 3.0, -129.0)
place(t, 'ren_marked', *REN_K, YK); face(t, 'ren_marked', 'confused'); anim(t, 'ren_marked', 'hold_low', 2.6, arms=True)
BACK = [('draven', -2.6, -124.4), ('archer', 6.6, -122.4), ('s_hunt2', 11.0, -126.6), ('pres', -7.2, -128.6), ('smash2', 2.0, -119.6), ('healer', 11.4, -120.6), ('milo', 1.4, -128.8)]
for k, (who, x, z) in enumerate(BACK):
    place(t, who, x, z, yaw_to(x, z, *REN_K)); face(t, who, 'confused' if who != 'milo' else 'smile')
    anim(t + 0.25 + 0.1 * k, who, 'shrug' if k % 2 else 'headshake', 2.6, arms=True)
angs = [204.5, 213.5, 222.5, 231.5, 240.5, 249.5, 258.5, 267.5, 276.5, 285.5, 294.5, 303.5, 312.5, 321.5, 330.5, 339.5, 22.5, 31.5, 40.5, 49.5, 58.5, 67.5]
for k in range(1, NCROWD):                                      # (seat 0 is inside the gate pillar)
    tier = (k * 2) % 4
    x, z, yw, h = seat(tier, angs[k])
    place(t, f'c{k}', x, z, yw, h); anim(t, f'c{k}', 'sit', 6.0); face(t, f'c{k}', 'smile')
shot('S08 After the Path Trials, nobody remembered (behind Ren: everyone shrugs, the stands calm)', t, cam([10.5, 7.2, -145.0], [2.4, 4.4, -127.0]), cam([8.8, 6.8, -143.4], [2.4, 4.6, -127.0]), fov=(60, 56), ease='inout')
t = S(6) - 0.05
face(t, 'ren_marked', 'scared'); anim(t, 'ren_marked', 'show_mark', 1.8)
ps(t, 1.7, 'enigma', {'actor': 'ren_marked', 'y': 4.2, 'f': 1.4, 'r': 1.0}, n=20)
fx(t + 0.5, 'heartbeat')
shot('S09 Nobody except Ren (dolly zoom on his face)', t, cam(front_cam(*REN_K, YK, 9.5, 5.0, -2.0), A('ren_marked', 4.5)), cam(front_cam(*REN_K, YK, 5.8, 4.8, -1.6), A('ren_marked', 4.6)), fov=(30, 50), ease='inout')

# ================================================================ 7-8. And now he had a mark that wasn't in any book. So he hid it.
t = S(7) - 0.05
clear(t); light(t, 'hallday'); grade(t, 'auto'); flashback(t, False)
RB = (CX - 0.6, 11.2)
place(t, 'ren_marked', CX - 3.3, 7.9, 0); face(t, 'ren_marked', 'confused')        # nearer to us for the wide shot, seen down the aisle
anim(t, 'ren_marked', 'raise_mark', S(8) - t)
ps(t, S(8) - t + 0.3, 'enigma', {**MK}, n=30); ps(t, S(8) - t, 'hush', {**MK}, n=8, op=0.35)
shot("S10 And now he had a mark that wasn't in any book (in front of the six Paths on the blackboard, his arm up)", t, cam([CX - 2.4, 8.0, -4.0], [CX - 0.5, 4.6, 14.6]), cam([CX - 4.2, 7.7, -3.0], [CX - 0.7, 4.9, 14.6]), fov=(78, 77), ease='inout')      # user: all six Paths in the picture, from the first frame to the last
fx(t + 0.2, 'magic')
t = S(8) - 0.05
place(t, 'ren_marked', *RB, 0); face(t, 'ren_marked', 'scared'); pose(t, 'ren_marked', 1.4, 0.12, rSx=-0.95, rSz=-0.2, lSx=0.35, lSz=-0.1, leanX=0.08, neckY=0.55)
pose(t + 0.55, 'ren_marked', 0.8, 0.14, rSx=-0.95, rSz=-0.2, lSx=0.35, lSz=-0.1, leanX=0.08, neckY=-0.55)
cu('S11 So he hid it (his arm goes behind his back, his eyes go left and right)', t, 'ren_marked', *RB, 0, 6.8, 5.8, y=4.1, side=0.8, fov=(46, 42)); fx(t, 'rustle')

# ================================================================ 9. He wrapped his hand in bandages and told everyone he burned it sweeping
t = S(9) - 0.05
clear(t); light(t, 'day'); grade(t, 'golden')
SEAT = (X1 - 8.0, -14.5)
place(t, 'ren_marked', *SEAT, 180, 0.4); face(t, 'ren_marked', 'sad'); anim(t, 'ren_marked', 'sit', 2.0)
tz = W(9, 'bandages') + 0.1
attach(t, 'roll', 'ren_marked', 'lhand', (0, -0.35, -0.2), (0, 90, 0))
for k in range(5):                                             # the roll goes round and round his forearm
    q = t + 0.02 + k * 0.2
    pose(q, 'ren_marked', 0.24, 0.1, rHx=1.5, lHx=1.5, rSx=1.25, rSz=-0.42, lSx=(1.55, 1.2)[k % 2], lSz=(0.62, 0.95)[k % 2], neckX=-0.35, neckY=-0.2)
fx(t + 0.1, 'rustle'); fx(t + 0.6, 'rustle')
ps(t, tz - t, 'enigma', {'actor': 'ren_marked', 'y': 3.4, 'f': 1.3, 'r': 1.0}, n=16)
shot('S12 He wrapped his hand (on the bench in the training hall)', t, cam([SEAT[0] - 5.4, 5.0, SEAT[1] + 7.0], [SEAT[0] + 0.3, 3.5, SEAT[1] + 0.4]), cam([SEAT[0] - 4.4, 4.7, SEAT[1] + 5.6], [SEAT[0] - 0.1, 3.4, SEAT[1] + 0.6]), fov=(50, 44), ease='inout')
clear(tz)
place(tz, 'ren_bandaged', *SEAT, 180, 0.4); face(tz, 'ren_bandaged', 'sad')
pose(tz, 'ren_bandaged', 1.2, 0.01, rHx=1.5, lHx=1.5, rSx=1.45, rSz=-0.32, lSx=1.35, lSz=0.62, neckX=-0.35)
pplace(tz, 'roll', [SEAT[0] - 3.0, 2.3, SEAT[1] - 0.1], yaw=30)
shot('S12b ...in bandages (tied tight)', tz, cam([SEAT[0] - 3.8, 5.8, SEAT[1] + 7.0], [SEAT[0] - 0.7, 3.9, SEAT[1] + 1.0]), cam([SEAT[0] - 3.2, 5.5, SEAT[1] + 6.2], [SEAT[0] - 0.7, 3.8, SEAT[1] + 1.0]), fov=(48, 43), ease='drift')
t = W(9, 'told') - 0.05
clear(t)
RT_ = (X1 - 3.0, 2.0)
place(t, 'ren_bandaged', *RT_, 0); face(t, 'ren_bandaged', 'smile'); anim(t, 'ren_bandaged', 'raise_mark', 1.6, arms=True)
attach(t, 'broom', 'ren_bandaged', 'lhand', (0, 3.4, -0.25), (0, 0, 0))
for who, x, z in (('s_hunt2', X1 - 8.6, -3.2), ('smash1', X1 + 4.8, -2.4), ('s_harm2', X1 + 1.6, -7.0)):
    place(t, who, x, z, yaw_to(x, z, *RT_)); face(t, who, 'confused')
tb = W(9, 'burned')
face(tb, 'ren_bandaged', 'laugh'); face(tb + 0.35, 'smash1', 'smug'); face(tb + 0.4, 's_harm2', 'smile'); anim(tb + 0.2, 's_hunt2', 'shrug', 1.0, arms=True)
shot('S13 ...and told everyone he burned it sweeping (broom in one hand, the bandage held up, a nervous grin)', t, cam([X1 - 5.6, 6.4, -13.4], [X1 - 2.7, 4.4, 1.0]), cam([X1 - 5.0, 6.0, -11.6], [X1 - 2.7, 4.4, 1.0]), fov=(56, 50), ease='inout')

# ================================================================ 10-11. And when he told them about the monster, they laughed. Only one person didn't laugh.
t = S(10) - 0.05
clear(t); light(t, 'day'); grade(t, 'auto')
RF = (0.0, 6.4)
place(t, 'ren_bandaged', *RF, 0); face(t, 'ren_bandaged', 'shock')
KIDS = [('smash1', -6.2, -0.6), ('s_hunt2', -3.3, 0.6), ('archer', 3.3, 0.6), ('s_harm2', 6.2, -0.6), ('smash2', -8.6, -4.0), ('s_pres2', 8.6, -4.0)]
for who, x, z in KIDS:
    place(t, who, x, z, yaw_to(x, z, *RF)); face(t, who, 'neutral')
pose(t, 'ren_bandaged', 1.0, 0.15, rSx=1.4, lSx=1.4, rSz=0.5, lSz=-0.5)
tmn = W(10, 'monster') - 0.15
pose(tmn, 'ren_bandaged', 1.6, 0.12, rSx=2.5, lSx=2.5, rSz=0.55, lSz=-0.55, leanX=-0.12, neckX=0.12)            # claws up: "it was THIS big"
shot('S14 And when he told them about the monster (over their shoulders: Ren, arms up like claws, the fountain behind him)', t, cam([3.0, 6.4, -9.6], [0.0, 4.8, 8.0]), cam([1.0, 6.0, -8.0], [0.0, 5.0, 8.0]), fov=(56, 48), ease='inout')
tl = W(10, 'laughed') - 0.12
for k, (who, x, z) in enumerate(KIDS):
    face(tl, who, 'laugh'); anim(tl + 0.03 * k, who, 'pointlaugh' if k % 2 == 0 else 'laugh', 4.0)
face(tl + 0.1, 'ren_bandaged', 'sad'); pose(tl + 0.1, 'ren_bandaged', 3.0, 0.3, rSx=0.2, lSx=0.2, neckX=-0.3)
fx(tl, 'laugh'); fx(tl + 0.6, 'laugh'); fx(S(11), 'laugh')
KF = (0.0, -9.4)
place(tl - 0.04, 'kai', *KF, 180); face(tl - 0.04, 'kai', 'neutral')
shot('S15 ...they laughed (from behind Ren: all of them pointing)', tl - 0.04, cam([-3.4, 6.6, 13.4], [0.2, 4.4, 1.0]), cam([-1.6, 6.0, 12.0], [0.0, 4.4, 0.0]), fov=(56, 50), ease='out')
t = S(11) - 0.05
place(t, 'ren_bandaged', OFF[0], OFF[1], 0)
shot("S16 Only one person didn't laugh (the camera pushes between them to Kai, standing at the back)", t, cam([0.0, 5.4, 9.0], [0.0, 4.6, -9.0]), cam([0.0, 5.0, -1.4], [0.0, 4.6, -9.4]), fov=(54, 44), ease='inout')

# ================================================================ 12-13. Kai, his best friend, an Erudition kid, the only one who never called him "Pathless." But Kai noticed things.
t = S(12) - 0.05
clear(t, 'kai')
place(t, 'kai', *KF, 180); face(t, 'kai', 'smile'); fx(t, 'ding')
shot('S17 Kai, his best friend (hero shot: low, half orbit, the scarf, the goggles)', t, cam(front_cam(*KF, 180, 8.6, 2.6, -3.4), A('kai', 3.8)), cam(front_cam(*KF, 180, 7.0, 3.4, 1.6), A('kai', 4.1)), fov=(48, 42), ease='out')
te = W(12, 'an') - 0.04
anim(te, 'kai', 'raise_mark', 1.4, arms=True); face(te, 'kai', 'happy')
KM = [KF[0] - 2.2, 4.1, KF[1] + 0.6]
ps(te, 1.3, 'enigma', {'actor': 'kai', 'y': 4.0, 'f': 0.6, 'r': 2.2}, n=36, cols=[[0.4, 0.66, 1], [0.85, 0.94, 1]])
fx(te + 0.15, 'magic')
shot('S17b ...an Erudition kid (his mark lights up blue)', te, cam([KM[0] + 0.7, 4.9, KM[2] + 7.6], [KM[0] + 1.1, 4.5, KM[2]]), cam([KM[0] + 0.6, 4.7, KM[2] + 6.4], [KM[0] + 1.0, 4.5, KM[2]]), fov=(48, 43), ease='drift')
t = W(12, 'the', 0) - 0.04
clear(t)
RIM = 0.7                                                       # sitting on the fountain's rim (top y 2.4)
place(t, 'kai', 2.35, 13.2, -14, RIM + 0.03); place(t, 'ren_bandaged', -2.35, 13.2, 14, RIM)
for who in ('kai', 'ren_bandaged'):
    anim(t, who, 'sit', 2.4); face(t, who, 'smile')
pose(t, 'kai', 2.2, 0.01, rHx=1.5, lHx=1.5, rSx=0.35, lSx=0.9, lSz=-0.85, neckY=0.42)                                # an arm round his friend's side
pose(t + 0.3, 'ren_bandaged', 2.0, 0.3, rHx=1.5, lHx=1.5, rSx=0.3, lSx=0.3, neckY=-0.35)
face(W(12, 'never'), 'ren_bandaged', 'happy'); face(W(12, 'never') + 0.2, 'kai', 'laugh')
shot('S18 ...the only one who never called him "Pathless." (the two of them on the rim of the fountain, laughing)', t, cam([-6.4, 5.4, -1.6], [0.6, 4.1, 14.0]), cam([-3.6, 4.9, 0.0], [0.4, 4.1, 14.0]), fov=(52, 47), ease='inout')
t = S(13) - 0.05
clear(t); light(t, 'hallday')
KS = (CX, 2.5)                                                  # Kai's seat in the middle of the class (seat top 2.2: h 0.02)
place(t, 'kai', *KS, 180, 0.02); face(t, 'kai', 'neutral'); anim(t, 'kai', 'sit', 1.8)
pose(t, 'kai', 1.8, 0.01, rHx=1.5, lHx=1.5, rSx=0.9, lSx=0.9, neckY=0.0)
tn = W(13, 'noticed') - 0.05
pose(tn, 'kai', 1.2, 0.2, rHx=1.5, lHx=1.5, rSx=0.9, lSx=0.9, neckY=0.85); face(tn, 'kai', 'confused')
RSW = (CX - 3.6, -11.6)
place(t, 'ren_bandaged', *RSW, 180); face(t, 'ren_bandaged', 'sad'); attach(t, 'broom', 'ren_bandaged', **BROOM_SWEEP); anim(t, 'ren_bandaged', 'sweep', 2.4)
for who, x, z in (('reader', CX + 8.5, 2.5), ('s_ero2', CX - 8.5, 2.5), ('s_abun2', CX + 8.5, -3.5)):
    place(t, who, x, z, 180, 0.02); anim(t, who, 'sit', 8.0); face(t, who, 'neutral')
fx(tn + 0.1, 'ding')
cu('S19 But Kai noticed things (his head turns, one eyebrow up)', t, 'kai', *KS, 180, 6.8, 5.0, y=4.6, side=-1.6, side1=-1.0, dy=0.7, fov=(46, 36), ease='snap')

# ================================================================ 14. He noticed Ren flinch every time his hand glowed through the bandage
t = S(14) - 0.05
tf = W(14, 'flinch') - 0.1
shot('S20 He noticed Ren flinch (past Kai: Ren at the back of the class with his broom, the bandage flares, he jerks)', t, cam([CX - 2.0, 6.6, 7.4], [CX - 3.4, 4.0, -11.0]), cam([CX - 2.4, 6.2, 5.8], [CX - 3.6, 4.0, -11.0]), fov=(44, 34), ease='inout')
place(tf, 'ren_bandaged', OFF[0], OFF[1], 0)
place(tf, 'ren_glow', *RSW, 180); face(tf, 'ren_glow', 'shock')
attach(tf, 'broom', 'ren_glow', 'lhand', (0, 3.4, -0.25), (0, 0, 0))
pose(tf, 'ren_glow', 0.35, 0.06, rSx=1.5, rSz=0.75, lSx=0.5, leanX=-0.22, neckX=0.15, twist=0.25)
pose(tf + 0.3, 'ren_glow', 2.4, 0.12, rSx=1.15, rSz=-0.55, lSx=0.55, lSz=0.1, leanX=0.16, neckX=-0.3)
fx(tf, 'burn'); kick(tf, 0.2, 0.3)
GL = {'actor': 'ren_glow', 'y': 3.4, 'f': 1.2, 'r': 1.0}
ps(tf, 2.6, 'enigma', GL, n=34); ps(tf, 2.6, 'hush', GL, n=8, op=0.35)
tg = W(14, 'his') - 0.02
face(tg, 'ren_glow', 'scared')
shot('S20b ...every time his hand glowed through the bandage (close: violet light between the strips)', tg, cam([RSW[0] - 3.4, 4.6, RSW[1] + 6.2], [RSW[0] - 0.9, 3.8, RSW[1] + 0.6]), cam([RSW[0] - 2.8, 4.2, RSW[1] + 5.0], [RSW[0] - 0.9, 3.6, RSW[1] + 0.7]), fov=(46, 38), ease='drift')
tn = W(14, 'through') + 0.02
pplace(tn, 'note', [CX + 0.55, 3.27, 4.62], yaw=4)
place(tn, 'kai', OFF[0], OFF[1], 0)                                 # (seen through his eyes: his goggles would fill the frame)
shot("S20c ...the bandage (Kai's notebook: Ren's hand, it GLOWS?!)", tn, cam([CX + 0.6, 6.7, 2.7], [CX + 0.55, 3.3, 4.62]), cam([CX + 0.55, 6.2, 2.9], [CX + 0.55, 3.3, 4.62]), fov=(50, 47), ease='drift'); fx(tn, 'scratch')

# ================================================================ 15. He noticed Mr Sable watching Ren in every class
t = S(15) - 0.05
clear(t, 'note')
R1 = (CX + 2.0, -12.6)
place(t, 'ren_bandaged', *R1, 180); face(t, 'ren_bandaged', 'sad'); attach(t, 'broom', 'ren_bandaged', **BROOM_SWEEP); anim(t, 'ren_bandaged', 'sweep', 1.6)
place(t, 'sable', CX + 7.0, -16.4, 160); face(t, 'sable', 'neutral')
fx(t + 0.1, 'heartbeat')
shot('S21 He noticed Mr Sable (behind Ren, in the doorway: the headmaster, not moving)', t, cam([CX + 1.0, 5.8, 0.6], [CX + 3.8, 4.5, -14.0]), cam([CX + 1.5, 5.6, -0.8], [CX + 4.4, 4.6, -14.6]), fov=(52, 47), ease='inout')
t = W(15, 'watching') + 0.02
clear(t); light(t, 'day'); grade(t, 'golden')
R2 = (X1 - 2.3, -2.6)
place(t, 'ren_bandaged', *R2, 0); face(t, 'ren_bandaged', 'sad'); attach(t, 'broom', 'ren_bandaged', **BROOM_SWEEP); anim(t, 'ren_bandaged', 'sweep', 1.4)
place(t, 'sable', X1 + 1.8, 7.0, 10); face(t, 'sable', 'neutral'); fx(t, 'heartbeat')
shot('S21b ...watching Ren (the training hall: he is there again)', t, cam([X1 - 0.8, 5.4, -14.2], [X1 - 0.6, 4.7, 4.0]), cam([X1 - 0.6, 5.2, -12.6], [X1 - 0.2, 4.8, 6.0]), fov=(50, 43), ease='inout')
t = W(15, 'every') - 0.03
clear(t); grade(t, 'arcane')
R3 = (X0 - 1.6, 6.0)
place(t, 'ren_bandaged', *R3, 0); face(t, 'ren_bandaged', 'scared'); attach(t, 'broom', 'ren_bandaged', **BROOM_SWEEP); anim(t, 'ren_bandaged', 'sweep', 1.4)
place(t, 'sable', X0 + 1.9, 13.0, 8); face(t, 'sable', 'neutral'); fx(t, 'heartbeat'); fx(t + 0.1, 'riser')
shot('S21c ...in every class (the great hall: closer each time)', t, cam([X0 - 0.6, 5.0, -3.4], [X0 + 0.4, 5.0, 10.0]), cam([X0 + 0.2, 5.0, -1.2], [X0 + 1.2, 5.2, 13.0]), fov=(48, 38), ease='in')

# ================================================================ 16. And one night, Kai snuck into the tower's forbidden shelves and opened the oldest Book of Paths
t = S(16) - 0.05
clear(t); light(t, 'night'); grade(t, 'auto')
fx(t, 'howl')
shot('S22 And one night (the Erudition tower against the stars)', t, cam([46.0, 5.0, 57.0], [80.0, 34.0, 96.0]), cam([47.0, 8.0, 59.0], [81.0, 56.0, 96.0]), fov=(62, 56), ease='inout')
t = W(16, 'Kai') - 0.08
light(t, 'hallmoon')
place(t, 'kai', TW - 0.6, 3.0, 180); face(t, 'kai', 'scared')
attach(t, 'lantern', 'kai', 'lhand', (0, -0.15, -0.1), (0, 0, 0), upright=True)
walk(t, 'kai', TW - 0.6, 13.4, 7.6, yaw=180)
pose(t, 'kai', 2.2, 0.01, lSx=1.15, lSz=-0.25, leanX=0.16)
for k in range(4):
    fx(t + 0.15 + k * 0.33, 'step')
show(t, 'chain')
shot("S23 ...Kai snuck into the tower's (behind him: the lantern, the gate, FORBIDDEN)", t, cam([TW + 2.2, 6.6, -4.6], [TW - 0.6, 6.0, 16.0]), cam([TW + 1.4, 6.8, 0.6], [TW - 0.4, 7.0, 18.0]), fov=(58, 54), ease='inout')
tg = W(16, 'forbidden') + 0.12
fx(tg - 0.1, 'lock'); hide(tg, 'chain'); pplace(tg, 'lock', [TW + 1.7, 0.2, 16.6], yaw=30, scale=0.9)
limb(tg + 0.02, 'gate', 'gateL', [0, 76, 0], d=0.8, ease='out'); limb(tg + 0.02, 'gate', 'gateR', [0, -76, 0], d=0.8, ease='out'); fx(tg, 'creak')
place(tg, 'kai', TW - 0.2, 15.0, 180); face(tg, 'kai', 'scared'); walk(tg + 0.3, 'kai', TW, 21.4, 5.4, yaw=180); pose(tg, 'kai', 2.6, 0.01, lSx=1.2, lSz=-0.3, rSx=1.3, rSz=0.2, leanX=0.1)
shot('S23b ...forbidden shelves (from inside: the gates swing in, his face in the blue light)', tg, cam([TW - 2.6, 5.6, 29.4], [TW + 0.2, 5.0, 17.0]), cam([TW - 1.8, 5.4, 28.4], [TW + 0.1, 4.7, 19.0]), fov=(56, 50), ease='inout')
KB = (TW, 21.4)
t = W(16, 'oldest') - 0.12
place(t, 'kai', *KB, 180); pose(t, 'kai', 2.0, 0.01, lSx=1.2, lSz=-0.6, rSx=1.3, rSz=-0.2, neckX=-0.35)
BV = lambda h, z, x=0.0, dz=0.0: cam([TW + x, h, z], [TW + x * 0.4, 3.75, 24.35 + dz])                             # looking down on the book from the reader's side
shot('S24 ...and opened the oldest Book of Paths (looking down: six gems, one empty socket; it falls open in a puff of dust)', t, BV(10.8, 22.5, 0.6, 0.8), BV(10.3, 22.7, 0.1, 0.8), fov=(57, 55), ease='inout')
to = W(16, 'Paths') - 0.1
hide(to, 'bookc'); pplace(to, 'book0', BOOK); fx(to, 'thud'); fx(to, 'flutter')
ps(to, 1.4, 'puff', [TW, 4.0, 24.3], n=26, box=[1.8, 0.1, 1.4], size=[0.4, 1.5], op=0.35, cols=[[0.75, 0.7, 0.8]])
ps(to, 1.6, 'motes', [TW, 4.0, 24.3], box=[1.8, 0.1, 1.4], n=40, start=True)

# ================================================================ 17-20. Six Paths. Six pages. But between them, one page had been torn out. All that was left was one word: "Enigmata."
t = S(17) - 0.05
shot('S25 Six Paths. Six pages (the pages turn under the camera)', t, BV(10.3, 22.7, 0.0, 0.8), BV(9.7, 22.9, -0.1, 0.75), fov=(55, 54), ease='drift')
t1 = t + 0.08
limb(t1, 'book0', 'page', [0, 0, -168], d=0.5, ease='inout'); fx(t1, 'flutter')
hide(t1 + 0.5, 'book0'); pplace(t1 + 0.5, 'book1', BOOK)
t2 = S(18) + 0.02
limb(t2, 'book1', 'page', [0, 0, -168], d=0.5, ease='inout'); fx(t2, 'flutter')
hide(t2 + 0.5, 'book1'); pplace(t2 + 0.5, 'bookq', BOOK)
t = S(19) - 0.05
fx(t + 0.1, 'riser')
shot('S26 But between them, one page (a slow push down the torn edge)', t, cam([TW - 0.1, 8.4, 21.9], [TW - 0.3, 3.8, 24.7]), cam([TW - 0.6, 6.8, 22.4], [TW - 0.7, 3.8, 24.2]), fov=(50, 46), ease='inout')
t = W(19, 'had') - 0.05
face(t, 'kai', 'shock'); pose(t, 'kai', 2.4, 0.1, lSx=1.2, lSz=-0.6, rSx=1.5, rSz=0.3, neckX=-0.3, leanX=0.05); fx(t, 'gasp')
shot('S26b ...had been torn out (across the book: Kai, violet light on his face)', t, cam([TW + 2.4, 5.4, 28.4], [TW + 0.1, 4.7, 21.4]), cam([TW + 1.8, 5.2, 27.4], [TW + 0.1, 4.7, 21.4]), fov=(48, 42), ease='out')
t = S(20) - 0.05
face(t, 'kai', 'confused'); pose(t, 'kai', 2.4, 0.3, lSx=1.0, lSz=-0.5, rSx=1.35, rSz=-0.25, neckX=-0.55, leanX=0.3)
shot('S27 All that was left was one word (over his shoulder, he bends down to it)', t, cam([TW - 1.5, 8.4, 18.9], [TW - 0.2, 4.0, 24.0]), cam([TW - 1.8, 7.7, 19.6], [TW - 0.4, 3.9, 24.0]), fov=(50, 42), ease='inout')
t = W(20, 'burned') - 0.05
ti = W(20, 'Enigmata') - 0.06
hide(ti, 'bookq'); pplace(ti, 'bookt', BOOK)                           # the letters burn themselves into the scrap as the word is said
shot('S27b ...burned into the edge: "Enigmata." (the word fills the frame and catches light)', t, cam([TW - 0.6, 7.3, 21.6], [TW - 0.84, 3.8, 23.6]), cam([TW - 0.8, 6.5, 22.1], [TW - 0.86, 3.8, 23.5]), fov=(54, 51), ease='inout')
WD = [TW - 0.86, 4.1, 23.5]
fx(t, 'burn'); fx(ti, 'sting'); kick(ti, 0.25, 0.5)
ps(t, S(21) - t, 'enigma', WD, box=[0.85, 0.02, 0.18], ring=None, n=46, size=[0.07, 0.01], vel=[0, 0.5, 0], jit=0.15, out=0)
act(ti, 'fx', kind='burst', at=[WD[0], 5.4, WD[2]], color=VIO, d=1.1, size=0.03, ground=0)
act(ti, 'edgeglow', d=S(21) - ti, amp=0.85, color=[118, 24, 196], dark=[8, 0, 22])

# ================================================================ 21-22. The next morning, Draven grabbed Ren in the hall. "What are you hiding, Pathless?"
t = S(21) - 0.05
clear(t); light(t, 'hallday'); grade(t, 'auto')
hide(t, 'lock'); show(t, 'bookc')
RH = (HW - 6.15, -4.25)                                          # his back against the Destruction classroom's door
DH = (HW - 3.7, -4.25)
place(t, 'ren_bandaged', HW + 0.2, 6.0, 0); face(t, 'ren_bandaged', 'neutral'); attach(t, 'broom', 'ren_bandaged', 'lhand', (0, 3.4, -0.25), (0, 0, 0))
walk(t, 'ren_bandaged', HW + 0.2, -2.0, 7.0, yaw=0)
for who, x, z, yw, z2 in (('s_harm2', HW + 3.6, -9.0, 180, 4.0), ('healer', HW - 3.4, 12.0, 0, 2.0)):
    place(t, who, x, z, yw); face(t, who, 'smile'); walk(t, who, x, z2, 5.0, yaw=yw)
shot('S28 The next morning (the hall in sunlight, Ren with his broom)', t, cam([HW + 0.8, 4.4, -14.0], [HW - 0.2, 5.4, 6.0]), cam([HW + 0.6, 4.2, -12.0], [HW - 0.2, 5.0, 4.0]), fov=(60, 54), ease='inout')
fx(t, 'chime')
tg = W(21, 'grabbed') - 0.12
clear(tg)
place(tg, 'draven', DH[0] + 1.6, DH[1], 90); walk(tg, 'draven', *DH, 14.0, yaw=90); face(tg, 'draven', 'angry')
place(tg, 'ren_bandaged', RH[0] + 1.6, RH[1], 270); walk(tg, 'ren_bandaged', *RH, 14.0, yaw=270); face(tg, 'ren_bandaged', 'shock')
GRAB = dict(rSx=1.45, rSz=0.02, lSx=1.35, lSz=0.05, leanX=0.12)
pose(tg, 'draven', 2.9, 0.06, **GRAB)
pose(tg, 'ren_bandaged', 2.9, 0.08, rSx=0.7, rSz=0.45, lSx=0.5, lSz=-0.45, leanX=-0.1, neckX=0.18)
fx(tg + 0.02, 'whoosh'); fx(tg + 0.12, 'thud'); fx(tg + 0.12, 'door'); kick(tg + 0.12, 0.9, 0.45)
pplace(tg, 'broom', [HW - 1.2, 0.34, -7.4], yaw=64, pitch=90)
smoke(tg + 0.12, [RH[0] - 0.5, 4.0, RH[1]], d=0.7, n=10, size=1.2, color=DUST)
pplace(tg, 'plight', [HW - 6.6, 6.4, -1.4])
shot('S29 ...Draven grabbed Ren in the hall (slammed against the door)', tg, cam([HW - 3.4, 5.4, 6.0], [HW - 4.9, 4.4, -4.25]), cam([HW - 3.9, 5.0, 4.6], [HW - 4.9, 4.5, -4.25]), fov=(50, 46), ease='out', roll=[-4, 0])
t = S(22) - 0.05
q0, q1 = S(22), E(22)
talk(q0 - 0.03, 'draven', q1 - q0 + 0.1)
face(t, 'ren_bandaged', 'scared')
shot('S30 "What are you hiding, Pathless?" (past Ren\'s shoulder: Draven, close)', t, cam([HW - 7.0, 5.9, -0.7], [DH[0] - 0.1, 4.6, DH[1]]), cam([HW - 6.5, 5.6, -1.2], [DH[0] - 0.1, 4.7, DH[1]]), fov=(48, 40), ease='drift')

# ================================================================ 23-24. He ripped the bandage off, and the mark blazed violet. Draven stumbled back.
t = S(23) - 0.05
tr = W(23, 'ripped') - 0.02
pose(t, 'draven', tr - t + 0.02, 0.1, rSx=1.45, rSz=0.02, lSx=1.25, lSz=-0.1, leanX=0.14)
pose(t, 'ren_bandaged', tr - t + 0.02, 0.1, rSx=1.05, rSz=0.12, lSx=0.5, lSz=-0.45, leanX=-0.08)
shot('S31 He ripped the bandage off (close on the two hands: the cloth tears away)', t, cam([HW - 3.2, 5.6, 2.8], [HW - 5.0, 3.9, -2.7]), cam([HW - 3.5, 5.3, 2.2], [HW - 4.9, 3.9, -2.7]), fov=(46, 44), ease='out')
place(tr, 'ren_bandaged', OFF[0], OFF[1], 0)
place(tr, 'ren_marked', *RH, 270); face(tr, 'ren_marked', 'shock')
pose(tr, 'ren_marked', 0.8, 0.02, rSx=1.2, rSz=0.3, lSx=0.5, lSz=-0.45, leanX=-0.08, neckY=-0.3)
pose(tr, 'draven', 1.2, 0.14, rSx=1.2, rSz=0.1, lSx=0.9, lSz=-1.55, leanX=-0.05, twist=-0.3)
attach(tr, 'strip', 'draven', 'lhand', (0, -0.2, 0), (0, 70, -20)); fx(tr, 'rip'); kick(tr, 0.5, 0.3)
ps(tr, 0.8, 'puff', {'actor': 'ren_marked', 'y': 3.0, 'f': 1.2, 'r': 1.6}, n=10, size=[0.15, 0.6], op=0.4, cols=[[0.95, 0.92, 0.86]])
tz = W(23, 'and') + 0.02
TBL = W(23, 'blazed') - 0.05
grade(TBL - 0.1, 'violet', 0.2)
anim(tz, 'ren_marked', 'raise_mark', S(24) - tz + 0.3)
face(tz, 'ren_marked', 'shock'); face(TBL, 'draven', 'shock')
MR = {'actor': 'ren_marked', 'y': 4.0, 'f': 0.6, 'r': 2.2}
ps(tz, 3.2, 'enigma', MR, n=60)
ps(TBL, 2.2, 'enigma', MR, n=130, ring=[0.8, 0.8], out=2.4, size=[0.3, 0.04], start=True); ps(TBL, 2.6, 'hush', MR, n=30, start=True)
act(TBL, 'fx', kind='burst', at=[RH[0] + 0.9, 4.4, RH[1] + 2.2], color=VIO, d=1.3, size=0.12, ground=0.05)
act(TBL, 'edgeglow', d=S(25) - TBL, amp=1.0, color=[118, 24, 196], dark=[8, 0, 22])
fx(TBL, 'magic'); fx(TBL + 0.05, 'burn'); kick(TBL, 0.9, 0.7)
shot('S32 ...and the mark blazed violet (over Draven\'s shoulder: Ren\'s arm goes up like a torch)', tz, cam([HW + 0.8, 5.8, 1.2], [HW - 5.9, 4.6, -3.1]), cam([HW + 0.2, 5.5, 0.6], [HW - 5.9, 4.6, -3.0]), fov=(50, 45), ease='out')
t = S(24) - 0.05
walk(t, 'draven', HW + 1.6, -4.6, 7.4, yaw=90); pose(t, 'draven', 1.3, 0.1, rSx=1.7, rSz=0.75, lSx=1.6, lSz=-0.8, leanX=-0.3, neckX=0.15)
hide(t, 'strip'); pplace(t, 'heap', [HW - 3.6, 0.36, -6.6], yaw=20)
for k in range(3):
    fx(t + 0.1 + k * 0.24, 'step')
shot('S33 Draven stumbled back (the violet light throws him across the hall)', t, cam([HW - 2.0, 4.8, 9.4], [HW - 2.6, 4.2, -4.4]), cam([HW - 0.4, 4.8, 9.0], [HW + 0.4, 4.2, -4.4]), fov=(58, 56), ease='out', roll=[3, 0])

# ================================================================ 25-27. Then he blinked... and walked away like nothing had happened. Like he'd forgotten.
t = S(25) - 0.05
DB = (HW + 1.6, -4.6)
place(t, 'draven', *DB, 90); face(t, 'draven', 'shock')
grade(t, 'auto', 0.5)
tb = W(25, 'blinked')
for q in (tb + 0.02, tb + 0.3):
    face(q, 'draven', 'blink'); face(q + 0.12, 'draven', 'neutral')
pplace(t, 'plight', [HW - 2.4, 6.6, -3.0])
fx(tb + 0.3, 'silence')
cu('S34 Then he blinked (Draven: the fear goes out of his face)', t, 'draven', *DB, 90, 6.0, 5.0, y=4.6, side=0.9, fov=(44, 38))
t = W(25, 'and') - 0.06
anim(t, 'ren_marked', 'hold_low', 3.0, arms=True); face(t, 'ren_marked', 'confused')
place(t, 'draven', HW + 1.2, -5.4, 0); walk(t, 'draven', HW + 0.8, -26.0, 5.6, yaw=0)
for k in range(5):
    fx(t + 0.2 + k * 0.36, 'step')
shot('S35 ...and walked away like nothing had happened (from behind: he strolls off down the hall)', t, cam([HW - 1.6, 5.2, 5.6], [HW - 0.6, 4.6, -14.0]), cam([HW - 1.2, 5.0, 4.0], [HW - 0.2, 4.6, -18.0]), fov=(54, 48), ease='inout')
t = S(26) - 0.05
anim(t, 'ren_marked', 'show_mark', 1.4); face(t, 'ren_marked', 'scared')
ps(t, 1.2, 'enigma', {'actor': 'ren_marked', 'y': 4.2, 'f': 1.4, 'r': 1.0}, n=18)
shot("S36 Like he'd forgotten (low, past the torn bandage: Ren looks at his hand)", t, cam([HW + 1.0, 2.0, -5.9], [HW - 5.6, 3.5, -4.1]), cam([HW + 0.2, 2.3, -5.5], [HW - 5.8, 3.8, -4.1]), fov=(54, 48), ease='inout')

# ================================================================ 28-29. That's when Kai understood. He pulled Ren into the empty tower.
t = S(27) - 0.05
KP = (HW - 6.4, 11.7)                                             # peering round the edge of the side passage
KY = yaw_to(*KP, HW - 3.0, -3.0)
place(t, 'kai', *KP, KY); face(t, 'kai', 'shock')
pose(t, 'kai', 1.6, 0.01, rSx=0.8, lSx=0.9, leanX=0.12)
fx(t + 0.2, 'heartbeat'); fx(W(27, 'understood') - 0.1, 'sting')
pplace(t, 'plight', [HW - 3.6, 6.4, 7.6])
cu('S37 That\'s when Kai understood (at the corner: he saw everything)', t, 'kai', *KP, KY, 7.6, 4.8, y=4.6, side=1.0, side1=0.5, fov=(48, 34), ease='snap')
t = S(28) - 0.05
clear(t); grade(t, 'tense')
limb(t - 0.02, 'door', 'doorL', [0, 0, 0], d=0.01); limb(t - 0.02, 'door', 'doorR', [0, 0, 0], d=0.01)
limb(t + 0.02, 'door', 'doorL', [0, 84, 0], d=0.24, ease='out'); limb(t + 0.02, 'door', 'doorR', [0, -84, 0], d=0.24, ease='out')     # pushed open into the room, ahead of him; fx(t + 0.04, 'door'); kick(t + 0.1, 0.4, 0.3)
KT, RT2 = (TW + 2.1, 0.0), (TW - 2.1, 0.0)
place(t, 'kai', TW + 0.35, -21.6, 180); walk(t, 'kai', TW + 1.3, -3.4, 13.0, yaw=180); face(t, 'kai', 'scared'); pose(t, 'kai', 1.6, 0.01, lSx=-0.75, lSz=0.35)
place(t, 'ren_marked', TW - 0.35, -25.0, 180); walk(t, 'ren_marked', TW - 0.35, -14.4, 13.0, yaw=180); walk(t + 0.83, 'ren_marked', TW - 2.2, -6.6, 13.0, yaw=180); face(t, 'ren_marked', 'shock'); pose(t, 'ren_marked', 1.6, 0.01, rSx=1.35, rSz=0.0)
for k in range(5):
    fx(t + 0.1 + k * 0.24, 'step')
shot('S38 He pulled Ren into the empty tower (the doors fly open, Kai drags him in by the hand)', t, cam([TW + 6.4, 6.0, 7.0], [TW + 0.2, 4.4, -14.0]), cam([TW + 5.2, 5.4, 6.0], [TW + 0.4, 4.2, -7.0]), fov=(56, 50), ease='inout')

# ================================================================ 30-33. "The monster. Draven. It was you. Your Path erases memories."
t = S(29) - 0.05
limb(t, 'door', 'doorL', [0, 0, 0], d=0.01); limb(t, 'door', 'doorR', [0, 0, 0], d=0.01); fx(t, 'thud')
place(t, 'kai', *KT, 90); place(t, 'ren_marked', *RT2, 270)
face(t, 'kai', 'angry'); face(t, 'ren_marked', 'confused')
talk(S(29) - 0.03, 'kai', E(32) - S(29) + 0.1)
pose(t, 'kai', 1.0, 0.1, rSx=0.7, lSx=0.7, rSz=0.25, lSz=-0.25, leanX=0.06)
shot('S39 "The monster." (over Ren\'s shoulder: Kai, putting it together)', t, cam([TW - 4.4, 6.0, 3.4], [KT[0] - 0.1, 4.6, 0.0]), cam([TW - 4.0, 5.8, 3.0], [KT[0] - 0.1, 4.7, 0.0]), fov=(44, 38), ease='drift')
t = S(30) - 0.05
face(t, 'ren_marked', 'shock')
shot('S40 "Draven." (Ren: it lands)', t, cam([TW + 4.4, 6.0, 3.4], [RT2[0] + 0.1, 4.6, 0.0]), cam([TW + 3.8, 5.8, 2.9], [RT2[0] + 0.1, 4.7, 0.0]), fov=(44, 38), ease='drift')
t = S(31) - 0.05
anim(t, 'kai', 'point', 0.95); face(t, 'ren_marked', 'scared'); fx(t + 0.1, 'whoosh')
pose(t + 0.1, 'ren_marked', 1.0, 0.12, rSx=0.5, lSx=0.5, leanX=-0.12)
shot('S41 "It was you." (side on: Kai\'s finger, Ren leaning back)', t, cam([TW + 1.4, 4.9, 13.6], [TW, 4.3, 0.0]), cam([TW + 0.6, 4.8, 12.6], [TW, 4.4, 0.0]), fov=(58, 55), ease='out')
t = S(32) - 0.05
anim(t, 'ren_marked', 'raise_mark', 1.2); face(t, 'ren_marked', 'sad')
ps(t, 1.8, 'enigma', MR, n=40); ps(t, 1.8, 'hush', MR, n=10, op=0.4)
MW = [RT2[0] + 0.7, 4.15, RT2[1] + 2.2]
shot('S42 "Your Path..." (the mark on his raised arm, smoking)', t, cam([MW[0] + 6.6, 5.2, MW[2] + 1.4], [MW[0] - 0.4, 4.5, MW[2] - 1.1]), cam([MW[0] + 5.6, 5.0, MW[2] + 1.0], [MW[0] - 0.4, 4.5, MW[2] - 1.0]), fov=(46, 41), ease='drift')
t = W(32, 'erases') + 0.02
face(t, 'kai', 'scared'); pose(t, 'kai', 1.4, 0.15, rSx=0.55, lSx=0.55, rSz=0.2, lSz=-0.2, leanX=-0.08); fx(t, 'heartbeat')
cu('S43 "...erases memories." (Kai, close: he is afraid of him now)', t, 'kai', *KT, 90, 6.2, 5.2, y=4.6, side=2.6, side1=2.2, fov=(44, 37))

# ================================================================ 34-36. Ren begged him not to tell anyone. But Kai said it was too dangerous, that Mr Sable had to know. He turned to leave.
t = S(33) - 0.05
face(t, 'ren_marked', 'cry')
pose(t, 'ren_marked', 2.0, 0.15, rSx=1.25, rSz=-0.5, lSx=1.25, lSz=0.5, leanX=0.16, neckX=0.12, rHx=0.0)
walk(t, 'ren_marked', TW - 1.0, 0.0, 1.4, yaw=270)
shot('S44 Ren begged him not to tell anyone (hands pressed together)', t, cam([TW + 3.4, 6.2, 5.2], A('ren_marked', 4.2)), cam([TW + 3.2, 5.8, 4.0], A('ren_marked', 4.4)), fov=(48, 42), ease='inout')
t = S(34) - 0.05
face(t, 'kai', 'sad'); anim(t, 'kai', 'headshake', 1.5, arms=True); walk(t, 'kai', TW + 3.4, 0.0, 1.0, yaw=90)
shot('S45 But Kai said it was too dangerous (he backs away, shaking his head)', t, cam([TW - 4.4, 5.8, 4.4], [TW + 2.4, 4.5, 0.0]), cam([TW - 3.4, 5.6, 4.0], [TW + 2.9, 4.5, 0.0]), fov=(44, 40), ease='inout')
t = W(34, 'that') - 0.05
place(t, 'sable', HW, 26.0, 0); face(t, 'sable', 'neutral'); grade(t, 'arcane')
fx(t, 'riser'); fx(t + 0.3, 'heartbeat')
shot('S46 ...that Mr Sable had to know (cut away: the headmaster alone at the end of the hall, the key on his chest)', t, cam([HW + 0.8, 3.4, 13.0], A('sable', 4.2)), cam([HW + 0.4, 3.8, 17.4], A('sable', 4.4)), fov=(48, 40), ease='in')
t = S(35) - 0.05
grade(t, 'tense')
place(t, 'sable', OFF[0], OFF[1], 0)
place(t, 'kai', TW + 2.2, -1.0, 0); face(t, 'kai', 'sad'); walk(t, 'kai', TW + 1.5, -5.0, 4.6, yaw=0)
place(t, 'ren_marked', TW - 1.6, 1.4, yaw_to(TW - 1.6, 1.4, TW + 1.2, -5.0)); face(t, 'ren_marked', 'shock')
for k in range(2):
    fx(t + 0.2 + k * 0.4, 'step')
shot('S47 He turned to leave (Kai walks at the camera, Ren behind him)', t, cam([TW + 3.4, 5.0, -13.8], [TW + 0.8, 4.4, -2.4]), cam([TW + 3.0, 4.9, -13.0], [TW + 0.8, 4.4, -3.0]), fov=(50, 46), ease='inout')

# ================================================================ 37-39. Ren grabbed his arm. He didn't mean to. The mark burned, the room went silent, and Kai's eyes went blank.
t = S(36) - 0.05
KG, RG = (TW + 1.5, -5.0), (TW - 1.5, -3.05)                       # his right hand on Kai's left arm
place(t, 'kai', *KG, 0); face(t, 'kai', 'shock')
place(t, 'ren_marked', RG[0], RG[1] + 1.6, 0); walk(t, 'ren_marked', *RG, 9.0, yaw=0); face(t, 'ren_marked', 'scared')
HOLD = dict(rSx=1.5, rSz=0.0, lSx=0.3, leanX=0.1)
pose(t, 'ren_marked', 1.05, 0.08, **HOLD); pose(t + 0.12, 'kai', 1.0, 0.1, lSx=-0.18, neckY=0.5, leanX=0.05)
fx(t + 0.12, 'thunk'); kick(t + 0.15, 0.45, 0.3)
HND = [TW, 3.75, -4.4]
shot('S48 Ren grabbed his arm (the hand closes on the sleeve)', t, cam([TW - 8.2, 5.6, -8.6], [TW - 0.5, 4.1, -3.8]), cam([TW - 7.0, 5.2, -8.0], [TW - 0.3, 4.0, -4.0]), fov=(52, 46), ease='out')
t = S(37) - 0.05
face(t, 'ren_marked', 'shock'); pose(t, 'ren_marked', 1.0, 0.01, **HOLD, neckX=-0.1)
shot("S49 He didn't mean to (Ren's face: he sees what his hand is doing)", t, cam([TW - 3.6, 5.6, -9.6], A('ren_marked', 4.6)), cam([TW - 3.2, 5.4, -8.8], A('ren_marked', 4.6)), fov=(42, 36), ease='drift')
t = S(38) - 0.05
TB2 = W(38, 'burned') - 0.1
pose(t, 'ren_marked', 2.4, 0.01, **HOLD); pose(t, 'kai', 2.4, 0.01, lSx=-0.18, neckY=0.35, neckX=0.12)
face(t, 'kai', 'shock')
HP = {'actor': 'ren_marked', 'y': 3.55, 'f': 1.35, 'r': 1.5}
ps(t, 3.8, 'enigma', HP, n=80, ring=[0.6, 0.6]); ps(TB2, 3.0, 'hush', HP, n=26, start=True)
ps(TB2, S(39) - TB2 - 0.5, 'memory', {'actor': 'kai', 'y': 4.9}, to=HP, n=260, start=True)
act(TB2, 'fx', kind='burst', at=[HND[0], 4.2, HND[2]], color=VIO, d=1.2, size=0.12, ground=0.1)
act(TB2, 'edgeglow', d=W(38, 'silent') - TB2 + 0.4, amp=1.1, color=[118, 24, 196], dark=[8, 0, 22])
grade(TB2, 'violet', 0.15)
fx(TB2, 'magic'); fx(TB2, 'burn'); kick(TB2, 1.0, 0.8)
shot("S50 The mark burned (side on: violet fire from his hand, gold light streaming out of Kai's head)", t, cam([TW - 9.4, 5.6, -10.4], [TW - 0.1, 4.5, -3.9]), cam([TW - 8.4, 5.3, -9.8], [TW - 0.1, 4.5, -4.0]), fov=(52, 49), ease='inout')
t = W(38, 'the', 1) - 0.05
fx(W(38, 'silent') - 0.1, 'silence'); fx(t, 'wind')
grade(t, 'erased', 0.7)
shot('S51 ...the room went silent (high up under the great lamp: two small figures on the glowing book, the colour draining away)', t, cam([TW + 4.0, 17.0, 9.0], [TW + 0.3, 1.0, -4.0]), cam([TW + 3.0, 18.6, 8.0], [TW + 0.3, 1.0, -4.0]), fov=(50, 54), ease='drift')
t = W(38, 'and') - 0.05
KE = yaw_to(*KG, TW - 4.0, -11.0)
place(t, 'kai', *KG, 0); pose(t, 'kai', 1.6, 0.01, lSx=-0.1, neckY=0.35); face(t, 'kai', 'shock')
tbk = W(38, 'eyes') + 0.12
face(tbk, 'kai', 'blank'); fx(tbk, 'erase'); fx(tbk + 0.1, 'womp')
shot("S52 ...and Kai's eyes went blank (closer and closer: the amber goes out)", t, cam([TW - 0.6, 5.1, -11.0], A('kai', 4.6)), cam([TW + 0.2, 4.9, -9.4], A('kai', 4.65)), fov=(38, 28), ease='inout')

# ================================================================ 40. Then Kai looked at him like a stranger and asked, "Who are you?"
t = S(39) - 0.05
KA, RA = (TW + 2.2, -4.6), (TW - 2.2, -3.4)
YKA, YRA = yaw_to(*KA, *RA), yaw_to(*RA, *KA)
place(t, 'kai', *KA, YKA); face(t, 'kai', 'blank'); place(t, 'ren_marked', *RA, YRA); face(t, 'ren_marked', 'scared')
face(W(39, 'him'), 'kai', 'confused'); pose(W(39, 'him'), 'kai', 1.6, 0.4, neckY=0.12, neckX=0.06, leanX=-0.05)
grade(t, 'lonely', 1.2)
shot('S53 Then Kai looked at him like a stranger (over Ren\'s shoulder)', t, cam([TW - 6.6, 6.2, -6.6], [KA[0] - 0.4, 4.5, KA[1]]), cam([TW - 5.8, 6.0, -6.4], [KA[0] - 0.2, 4.6, KA[1]]), fov=(46, 40), ease='drift')
t = W(39, 'Who') - 0.18
q0, q1 = W(39, 'Who'), E(39)
talk(q0 - 0.03, 'kai', q1 - q0 + 0.1); face(t, 'kai', 'confused')
place(t, 'ren_marked', OFF[0], OFF[1], 0)
cu('S54 "Who are you?" (Kai, close: nothing there)', t, 'kai', *KA, YKA, 6.0, 5.0, y=4.6, side=1.0, side1=0.7, fov=(42, 36))

# ================================================================ 41-42. Ren had just erased his only friend. He ran out of the tower, shaking.
t = S(40) - 0.05
place(t, 'ren_marked', *RA, YRA)
face(t, 'ren_marked', 'sad'); face(W(40, 'only'), 'ren_marked', 'cry'); pose(t, 'ren_marked', 2.2, 0.3, rSx=0.15, lSx=0.15, neckX=-0.12)
fx(t + 0.2, 'heartbeat')
shot('S55 Ren had just erased his only friend (from his face, pulling back until the two are far apart)', t, cam([TW + 1.0, 5.6, 0.0 - 9.4], A('ren_marked', 4.6)), cam([TW + 1.6, 7.4, -14.6], [TW, 4.2, -3.8]), fov=(38, 50), ease='inout')
t = S(41) - 0.05
limb(t, 'door', 'doorL', [0, -84, 0], d=0.4, ease='out'); limb(t, 'door', 'doorR', [0, 84, 0], d=0.4, ease='out'); fx(t + 0.1, 'door')
place(t, 'ren_marked', TW - 1.4, -5.6, 0); walk(t, 'ren_marked', TW + 0.8, -25.0, 13.0, yaw=0); anim(t, 'ren_marked', 'sobrun', 1.8, arms=True)
place(t, 'kai', TW + 3.4, -2.0, yaw_to(TW + 3.4, -2.0, TW, -18.0)); face(t, 'kai', 'confused')
for k in range(5):
    fx(t + 0.06 + k * 0.24, 'step')
SA = 243.0
SX_, SZ_ = TW + math.sin(math.radians(SA)) * 15.6, math.cos(math.radians(SA)) * 15.6
SH = stair_h(SA) - 0.2
shot('S56 He ran out of the tower, shaking (from high on the stairs, looking down)', t, cam([TW - 11.4, 12.6, 3.0], [TW - 0.6, 2.6, -10.0]), cam([TW - 11.8, 12.2, 2.0], [TW - 0.6, 3.0, -15.0]), fov=(52, 46), ease='inout')

# ================================================================ 43-46. He never saw the shadow on the stairs. Draven. The mark hadn't erased his memory. He had only pretended to forget.
t = S(42) - 0.05
light(t, 'towerdim'); grade(t, 'tense')
YS = yaw_to(SX_, SZ_, TW, -6.0)
place(t, 'draven', SX_, SZ_, YS, SH); face(t, 'draven', 'neutral'); pose(t, 'draven', 3.4, 0.01, rSx=0.1, lSx=0.1, neckX=-0.1)
fx(t + 0.2, 'riser')
shot('S57 He never saw the shadow on the stairs (from the floor the camera climbs the steps to a dark figure)', t, cam([TW - 3.4, 3.4, -5.0], [TW - 13.0, 3.0, -11.4]), cam([TW - 4.0, 4.4, -5.4], [SX_ + 0.2, SH + 4.4, SZ_]), fov=(54, 44), ease='inout')
t = S(43) - 0.05
light(t, 'hallday'); pplace(t, 'olight', [SX_ + 2.6, SH + 5.2, SZ_ + 1.2])
face(t, 'draven', 'smug'); fx(t, 'sting'); kick(t, 0.5, 0.4)
F_ = front_cam(SX_, SZ_, YS, 7.4, SH + 4.9, 0.9); G_ = front_cam(SX_, SZ_, YS, 5.4, SH + 4.9, 0.6)
shot('S58 Draven (he leans into the light, smirking)', t, cam(F_, A('draven', 4.6)), cam(G_, A('draven', 4.65)), fov=(46, 36), ease='snap')
t = S(44) - 0.05
clear(t); grade(t, 'recap'); flashback(t, True)
place(t, 'draven', *DH, 90); face(t, 'draven', 'shock'); pose(t, 'draven', 1.8, 0.01, rSx=1.2, rSz=0.3, lSx=1.1, lSz=-0.3, leanX=-0.1)
place(t, 'ren_marked', *RH, 270); face(t, 'ren_marked', 'shock'); anim(t, 'ren_marked', 'raise_mark', 1.8)
ps(t, 1.7, 'enigma', MR, n=110, ring=[0.8, 0.8], out=2.0, size=[0.26, 0.04]); ps(t, 1.7, 'hush', MR, n=20)
act(t + 0.05, 'fx', kind='burst', at=[RH[0] + 0.9, 4.4, RH[1] + 2.2], color=VIO, d=1.4, size=0.2, ground=0)
pplace(t, 'plight', [HW - 6.4, 6.0, -6.8]); fx(t, 'magic')
face(W(44, 'erased'), 'draven', 'angry')
shot("S59 The mark hadn't erased his memory (the hall again: the violet light in his eyes - and they narrow)", t, cam([HW - 7.0, 5.7, -7.6], [DH[0], 4.6, DH[1]]), cam([HW - 6.9, 5.4, -7.0], [DH[0], 4.7, DH[1]]), fov=(52, 42), ease='inout')
t = S(45) - 0.05
place(t, 'draven', HW + 1.2, -5.4, 0); walk(t, 'draven', HW + 0.8, -13.4, 4.6, yaw=0); face(t, 'draven', 'neutral')
anim(t, 'ren_marked', 'hold_low', 2.0, arms=True); face(t, 'ren_marked', 'confused')
face(W(45, 'pretended') - 0.02, 'draven', 'smug'); fx(W(45, 'pretended'), 'sting')
pplace(t, 'plight', [HW - 1.6, 6.4, -17.0]); hide(t, 'olight')
shot('S60 He had only pretended to forget (the shot we never saw: his face as he walks away)', t, cam([HW + 0.2, 4.7, -14.0], A('draven', 4.6)), cam([HW - 0.4, 4.7, -18.6], A('draven', 4.6)), fov=(46, 36), ease='linear')

# ================================================================ 47. And that night, Draven knelt under the stars, his Destruction mark burning, and whispered to the god above him, "I found him."
t = S(46) - 0.05
clear(t); light(t, 'altarnight'); grade(t, 'auto'); flashback(t, False)
AK = (ALX, ALZ + 0.6)
place(t, 'draven', *AK, 180, 1.2); face(t, 'draven', 'neutral'); anim(t, 'draven', 'kneel', 9.0)
fx(t, 'wind'); fx(t + 0.3, 'fire')
shot('S61 And that night, Draven knelt under the stars (low behind him: the Destruction Sovereign fills the sky)', t, cam([ALX + 1.6, 4.4, ALZ - 10.4], [ALX + 0.2, 6.0, ALZ + 10.0]), cam([ALX + 1.0, 3.6, ALZ - 8.6], [ALX + 0.2, 16.5, ALZ + 26.0]), fov=(66, 70), ease='inout')
t = W(46, 'his') - 0.06
pose(t, 'draven', 2.2, 0.01, rHx=1.55, lHx=-0.2, bob=-1.0, leanX=0.1, rSx=0.5, rSz=-0.1, lSz=-2.35, lSx=0.2, neckY=0.3)
LM = {'actor': 'draven', 'y': 3.2, 'f': 0.7, 'r': -2.2}
FIRE = [[1, 0.6, 0.2], [1, 0.36, 0.1], [1, 0.86, 0.5]]
ps(t, 2.0, 'enigma', LM, n=80, cols=FIRE, size=[0.2, 0.03]); ps(t, 2.0, 'sparks', LM, n=26, burst=False, every=None)
act(t + 0.1, 'fx', kind='burst', at=[AK[0] + 2.2, 4.8, AK[1] + 1.2], color=c01(PC['destruction']), d=1.6, size=0.03, ground=0)
fx(t, 'burn'); fx(t, 'fire'); pplace(t, 'olight', [AK[0] - 0.4, 5.6, AK[1] + 4.6])
shot('S62 ...his Destruction mark burning (his raised arm, the broken ring on fire)', t, cam([AK[0] + 2.8, 5.0, AK[1] + 8.4], [AK[0] + 1.0, 4.6, AK[1]]), cam([AK[0] + 2.4, 4.8, AK[1] + 7.4], [AK[0] + 1.2, 4.6, AK[1]]), fov=(48, 43), ease='drift')
t = W(46, 'and', 1) - 0.05
anim(t, 'draven', 'kneel', 5.0); pose(t, 'draven', 4.8, 0.4, rHx=1.55, lHx=-0.2, bob=-1.0, leanX=0.1, rSx=0.6, rSz=-0.3, lSx=0.6, lSz=0.3, neckX=0.42)
shot('S63 ...and whispered to the god above him (from above, past the fire: his face turned up to the sky)', t, cam([AK[0] - 3.4, 9.6, AK[1] + 9.6], [AK[0], 3.8, AK[1]]), cam([AK[0] - 2.4, 8.0, AK[1] + 8.0], [AK[0], 4.0, AK[1]]), fov=(48, 42), ease='inout')
t = W(46, 'I') - 0.12
q0, q1 = W(46, 'I'), E(46)
talk(q0 - 0.03, 'draven', q1 - q0 + 0.1); face(t, 'draven', 'smug')
shot('S64 "I found him." (Draven, close, lit by his own mark)', t, cam([AK[0] + 1.3, 5.0, AK[1] + 7.0], A('draven', 3.9)), cam([AK[0] + 0.9, 4.8, AK[1] + 5.4], A('draven', 3.9)), fov=(44, 36), ease='drift')
t = E(46) + 0.12
act(t + 0.15, 'fx', kind='burst', at=[ALX, 76.0, 88.0], color=c01(PC['destruction']), d=2.0, size=9.0, ground=0)
act(t, 'edgeglow', d=END - t, amp=1.1, color=[230, 84, 20], dark=[26, 4, 0])
fx(t, 'sting'); fx(t + 0.12, 'roar'); fx(t + 0.1, 'rumble'); kick(t + 0.12, 0.9, 1.4); kick(t + 0.9, 0.5, 1.2)
ps(t, 2.4, 'embers', [ALX, 2.0, ALZ + 14.0], box=[12, 1, 10], n=160, vel=[0, 7.0, 1.0], jit=2.0, size=[0.3, 0.06], cols=FIRE, life=[0.8, 2.0])
shot('S65 (the god hears him: its symbol flares, the camera rushes up at it)', t, cam([ALX + 0.6, 4.6, ALZ - 6.0], [ALX, 34.0, 92.0]), cam([ALX, 16.0, ALZ + 18.0], [ALX, 72.0, 92.0]), fov=(66, 44), ease='in')
