# The scenes of Part 3, in order (run by build_story.py). t = seconds of the finished voice; S(i) / E(i) = start / end of sentence i, W(i, word) = a word's time.
PACK = ['smash1', 'smash2', 's_dest3', 'c3', 'c4', 'c10', 'c15', 'c16']                    # the Destruction kids (Draven leads them)
# ================================================================ 0. In this world, everyone is born with a mark that gives them a power
t = 0.0
act(0, 'meteors', k=0, d=0.01); act(0, 'eyes', on=True); lamps(0, 0)
ROW = [('archer', 'hunt', 2.2, -1.4), ('smash1', 'destruction', -2.4, -1.0), ('reader', 'erudition', 5.6, 2.6), ('pres', 'preservation', -5.8, 2.8), ('healer', 'abundance', 8.5, 6.0), ('s_harm2', 'harmony', -8.7, 6.2)]
for k, (who, pth, x, z) in enumerate(ROW):
    place(t, who, x, z, 0); face(t, who, 'happy' if k else 'smile')
    tk = 0.02 + 0.13 * k
    anim(tk, who, 'raise_mark', 3.0, arms=True)
    ps(tk + 0.05, 2.6, 'enigma', MARK(who), n=30, cols=[c01(PC[pth]), [1, 1, 1]], start=True); fx(tk + 0.1, 'sparkle')
shot('S01 In this world, everyone is born with a mark (from one glowing arm back to all six, the castle behind them)', t, cam([5.6, 4.0, -7.2], [4.0, 4.3, 0.0]), cam([0.2, 5.8, -23.6], [0.0, 6.4, 6.0]), fov=(50, 66), ease='out')
t = W(0, 'gives') - 0.05
clear(t); lamps(t, 1)
PB, SB = (X1 + 4.4, 1.4), (X1 - 1.6, 1.4)
place(t, 'pres', *PB, 90); face(t, 'pres', 'angry'); anim(t, 'pres', 'shield_up', S(1) - t)
pplace(t, 'hshield', [X1 + 2.0, 0.2, 1.4], yaw=90, scale=0.85); fx(t, 'shieldup')
place(t, 'smash1', *SB, 270); face(t, 'smash1', 'angry')
tb = W(0, 'power') - 0.02
anim(tb - 0.16, 'smash1', 'punch', 1.0); fx(tb - 0.14, 'whoosh'); fx(tb, 'punch'); fx(tb + 0.03, 'clink'); kick(tb, 0.9, 0.45)
act(tb, 'fx', kind='burst', at=[X1 + 1.7, 4.0, 1.4], color=c01(PC['preservation']), d=0.7, size=0.16, ground=0.1)
ps(tb, 0.9, 'sparks', [X1 + 1.5, 4.0, 1.4], n=70, cols=[c01(PC['preservation']), c01(PC['destruction'])]); Pp(tb, 'wobble', 'hshield', amp=3, d=0.35)
shot('S01b ...that gives them a power (a fist on a golden shield)', t, cam([X1 - 5.6, 5.8, -12.0], [X1 + 1.8, 3.9, 2.0]), cam([X1 - 4.4, 5.4, -11.4], [X1 + 1.8, 4.0, 2.6]), fov=(64, 58), ease='out')

# ================================================================ 1-2. Everyone except Ren. The whole school called him "Pathless," until a strange mark burned onto his hand.
t = S(1) - 0.04
clear(t)
RT0 = (X1 + 0.3, 9.4)
place(t, 'ren', *RT0, 0); face(t, 'ren', 'sad'); attach(t, 'broom', 'ren', 'lhand', (0, 3.4, -0.25), (0, 0, 0)); anim(t, 'ren', 'show_mark', S(2) - t + 0.1)
fx(W(1, 'Ren') - 0.05, 'womp')
cu('S02 Everyone except Ren (the kid with the broom looks at his bare arm)', t, 'ren', *RT0, 0, 8.6, 5.8, y=4.4, side=1.3, side1=0.8, fov=(48, 40), ease='snap')
t = S(2) - 0.05
clear(t); light(t, 'hallday'); grade(t, 'auto')
tu = W(2, 'until') - 0.08
place(t, 'ren', HW + 0.2, 13.0, 0); face(t, 'ren', 'sad'); attach(t, 'broom', 'ren', 'lhand', (0, 3.4, -0.25), (0, 0, 0)); walk(t, 'ren', HW + 0.2, 13.0 - 5.6 * (tu - t), 5.6, yaw=0); pose(t, 'ren', tu - t, 0.05, neckX=-0.28)
for k, (who, dx, z) in enumerate((('smash2', -4.2, 1.2), ('s_hunt2', 3.8, 2.0), ('archer', -4.4, 6.6), ('c1', 4.3, 7.4), ('s_dest3', -4.2, 12.4), ('s_harm2', 4.4, 13.0), ('c5', -4.4, -3.6), ('c2', 4.4, -3.0))):
    place(t, who, HW + dx, z, yaw_to(HW + dx, z, HW + 0.2, 7.0)); face(t, who, 'laugh'); anim(t + 0.05 * (k % 3), who, 'pointlaugh' if k % 2 == 0 else 'laugh', 3.0)
fx(t, 'laugh'); fx(t + 0.75, 'laugh')
shot('S03 The whole school called him "Pathless" (he walks at us between two rows of laughing kids)', t, cam([HW + 0.9, 5.6, -5.0], [HW + 0.2, 4.6, 12.0]), cam([HW - 0.3, 5.2, -13.0], [HW + 0.2, 4.5, 4.0]), fov=(42, 38), ease='linear')
t = tu
clear(t); lamps(t, 0); light(t, 'day'); grade(t, 'recap'); flashback(t, True)
REN_STAND = (2.6, -139.2)
place(t, 'ren_marked', *REN_STAND, 0); face(t, 'ren_marked', 'shock'); anim(t, 'ren_marked', 'raise_mark', S(3) - t)
ps(t, S(3) - t, 'enigma', MARK('ren_marked'), n=70); ps(t, S(3) - t, 'hush', MARK('ren_marked'), n=20)
fx(t + 0.1, 'burn')
tb = W(2, 'burned') - 0.04
shot('S03b ...until a strange mark (the arena, low: his arm goes up in violet fire)', t, cam(front_cam(*REN_STAND, 0, 9.0, 1.9, 3.4), [3.4, 4.6, -139.6]), cam(front_cam(*REN_STAND, 0, 8.0, 2.3, 2.8), [3.6, 4.7, -139.6]), fov=(52, 47), ease='inout')
fx(tb, 'sting'); edge(tb, S(3) - tb, **VIOLET_EDGE)
shot('S03c ...burned onto his hand (extreme close-up: the hooded eye)', tb, cam([5.4, 4.6, -144.4], [4.8, 4.15, -140.75]), cam([4.9, 4.2, -142.9], [4.8, 4.1, -140.75]), fov=(38, 30), ease='drift')

# ================================================================ 3-4. In the last episode, he found out what it does. It erases memories.
t = S(3) - 0.05
clear(t); lamps(t, 1); light(t, 'hallday'); rate(t, 0.01, 0.35); rate(S(8) - 0.05, 0.01, 1.0)
KT, RT2 = (TW + 2.3, 0.0), (TW - 2.3, 0.0)
place(t, 'kai', *KT, 90); face(t, 'kai', 'angry'); place(t, 'ren_marked', *RT2, 270); face(t, 'ren_marked', 'shock')
pose(t, 'kai', 2.6, 0.01, rSx=0.7, lSx=0.7, rSz=0.25, lSz=-0.25)
tf = W(3, 'found') - 0.05
anim(tf, 'ren_marked', 'show_mark', S(4) - tf); face(tf + 0.25, 'kai', 'scared'); fx(tf, 'magic')
ps(tf, S(4) - tf, 'enigma', {'actor': 'ren_marked', 'y': 4.4, 'f': 1.2, 'r': 1.1}, n=50); ps(tf, S(4) - tf, 'hush', {'actor': 'ren_marked', 'y': 4.4, 'f': 1.2, 'r': 1.1}, n=12)
shot('S04 In the last episode, he found out what it does (the tower: the camera comes down round the two of them)', t, cam([TW + 9.6, 11.6, 8.4], [TW, 3.8, 0.0]), cam([TW + 2.2, 6.0, 12.4], [TW, 4.2, 0.0]), fov=(54, 50), ease='inout')
t = S(4) - 0.05
KG, RG = (TW + 1.5, -5.0), (TW - 1.5, -3.05)                       # his right hand on Kai's left arm
HOLD = dict(rSx=1.5, rSz=0.0, lSx=0.3)
place(t, 'kai', *KG, 0); face(t, 'kai', 'shock'); place(t, 'ren_marked', *RG, 0); face(t, 'ren_marked', 'shock')
pose(t, 'ren_marked', 1.6, 0.01, **HOLD); pose(t, 'kai', 1.6, 0.01, lSx=-0.18, neckY=0.35, neckX=0.12)
HP = {'actor': 'ren_marked', 'y': 3.55, 'f': 1.35, 'r': 1.5}
HND = [TW, 3.75, -4.4]
ps(t, S(5) - t, 'enigma', HP, n=80, ring=[0.6, 0.6]); ps(t, S(5) - t, 'hush', HP, n=14); ps(t, S(5) - t, 'memory', {'actor': 'kai', 'y': 5.0}, to=HP, n=420, size=[0.34, 0.12]); grade(t, 'recapfire'); grade(S(5) - 0.05, 'recap')
act(t + 0.05, 'fx', kind='burst', at=[HND[0], 4.2, HND[2]], color=VIO, d=1.1, size=0.12, ground=0.1); fx(t, 'magic'); fx(t + 0.1, 'erase'); kick(t + 0.1, 0.7, 0.5)
shot("S05 It erases memories (gold light streams out of Kai's head into Ren's hand)", t, cam([TW - 6.4, 5.8, -11.4], [TW + 0.2, 4.5, -4.3]), cam([TW - 5.0, 5.4, -11.0], [TW + 0.2, 4.5, -4.4]), fov=(52, 47), ease='inout')

# ================================================================ 5. One touch, and his best friend, Kai, forgot he ever existed.
t = S(5) - 0.05
pose(t, 'ren_marked', 0.9, 0.01, **HOLD); pose(t, 'kai', 0.9, 0.01, lSx=-0.18, neckY=0.5)
ps(t, 0.9, 'enigma', HP, n=40, ring=[0.5, 0.5]); fx(t + 0.05, 'thunk')
shot('S06 One touch (the hand on the sleeve)', t, cam([TW - 6.0, 6.0, -8.2], [TW - 0.4, 3.9, -4.1]), cam([TW - 5.2, 5.6, -7.8], [TW - 0.4, 3.9, -4.1]), fov=(42, 36), ease='drift')
t = W(5, 'and') - 0.05
pose(t, 'kai', 2.0, 0.01, lSx=-0.1, neckY=0.35); face(t, 'kai', 'shock'); pose(t, 'ren_marked', 2.0, 0.01, **HOLD)
tk = W(5, 'forgot') - 0.12
face(tk, 'kai', 'blank'); fx(tk, 'erase'); fx(tk + 0.08, 'womp'); fx(tk - 0.4, 'heartbeat')
shot("S06b ...and his best friend, Kai (his face: the amber goes out of his eyes)", t, cam([TW + 0.2, 5.3, -12.4], A('kai', 4.6)), cam([TW + 0.6, 4.9, -9.8], A('kai', 4.65)), fov=(42, 30), ease='inout')
t = W(5, 'he') - 0.05
place(t, 'kai', TW + 0.8, -5.6, 0); face(t, 'kai', 'blank'); walk(t, 'kai', TW + 1.8, -10.0, 3.6, yaw=0); pose(t, 'kai', 2.0, 0.01, neckX=0.0)
place(t, 'ren_marked', TW - 1.6, -2.6, yaw_to(TW - 1.6, -2.6, TW + 1.4, -12.0)); face(t, 'ren_marked', 'cry'); pose(t, 'ren_marked', 2.0, 0.2, rSx=1.4, rSz=0.05, lSx=0.3)
shot('S06c ...forgot he ever existed (Kai walks off as if nobody were there, Ren reaches after him)', t, cam([TW - 1.6, 5.2, -15.8], [TW + 0.2, 4.3, -4.0]), cam([TW - 2.2, 5.1, -15.0], [TW - 0.2, 4.3, -3.0]), fov=(50, 46), ease='drift')

# ================================================================ 6. And Draven, the school bully, saw everything.
t = S(6) - 0.05
clear(t)
SA = 243.0
SX_, SZ_ = TW + math.sin(math.radians(SA)) * 15.6, math.cos(math.radians(SA)) * 15.6
SH, YS = stair_h(SA) - 0.2, yaw_to(TW + math.sin(math.radians(SA)) * 15.6, math.cos(math.radians(SA)) * 15.6, TW, -6.0)
light(t, 'towerdim'); fx(t + 0.1, 'riser')
place(t, 'draven', SX_, SZ_, YS, SH); face(t, 'draven', 'neutral'); pose(t, 'draven', 3.0, 0.01, rSx=0.1, lSx=0.1, neckX=-0.1)
ts = W(6, 'saw') - 0.12
shot('S07 And Draven, the school bully (a dark figure up on the stairs)', t, cam([TW - 3.6, 2.6, -4.6], [SX_ + 1.4, SH + 2.6, SZ_]), cam([TW - 4.6, 3.6, -5.2], [SX_ + 0.2, SH + 4.2, SZ_]), fov=(56, 46), ease='inout')
light(ts, 'hallday'); pplace(ts, 'olight', [SX_ + 2.6, SH + 5.2, SZ_ + 1.2]); face(ts, 'draven', 'smug'); fx(ts, 'sting'); kick(ts, 0.4, 0.4)
shot('S07b ...saw everything (he leans into the light, smirking)', ts, cam(front_cam(SX_, SZ_, YS, 6.8, SH + 4.9, 0.9), A('draven', 4.6)), cam(front_cam(SX_, SZ_, YS, 5.2, SH + 4.9, 0.6), A('draven', 4.65)), fov=(46, 36), ease='snap')

# ================================================================ 7. That night, he knelt under the stars and whispered to his god, the Destruction Sovereign, "I found him."
t = S(7) - 0.05
clear(t); light(t, 'altarnight'); grade(t, 'recapfire')
AK = (ALX, ALZ + 0.6)
place(t, 'draven', *AK, 180, 1.2); face(t, 'draven', 'neutral'); anim(t, 'draven', 'kneel', 9.0)
fx(t, 'wind'); fx(t + 0.3, 'fire')
shot('S08 That night, he knelt under the stars (from the sky down to him, small on the burning altar)', t, cam([ALX + 9.0, 17.0, ALZ + 17.0], [ALX, 3.4, ALZ + 0.6]), cam([ALX + 4.6, 8.6, ALZ + 12.4], [ALX, 3.6, ALZ + 0.6]), fov=(56, 48), ease='inout')
t = W(7, 'and') - 0.05
pose(t, 'draven', 3.4, 0.1, rHx=1.55, lHx=-0.2, bob=-1.0, leanX=0.1, rSx=0.6, rSz=-0.3, lSz=-2.35, lSx=0.2, neckX=0.42)
LM = {'actor': 'draven', 'y': 3.2, 'f': 0.7, 'r': -2.2}
ps(t, 4.0, 'enigma', LM, n=80, cols=FIRE, size=[0.2, 0.03]); ps(t, 4.0, 'embers', LM, n=30, box=[0.3, 0.4, 0.3]); fx(t, 'burn')
pplace(t, 'olight', [AK[0] - 0.4, 5.6, AK[1] + 4.6])
shot('S08b ...and whispered to his god (close, from below: his mark burning, his face turned up)', t, cam([AK[0] - 3.6, 2.8, AK[1] + 7.6], [AK[0] + 0.7, 4.2, AK[1]]), cam([AK[0] - 2.8, 2.9, AK[1] + 6.8], [AK[0] + 0.7, 4.3, AK[1]]), fov=(50, 45), ease='inout')
t = W(7, 'the', 1) - 0.06
fx(t, 'rumble'); kick(t, 0.5, 1.0)
shot('S08c ...the Destruction Sovereign (past his raised arm the god fills the sky)', t, cam([ALX + 1.8, 3.4, ALZ - 9.0], [ALX, 24.0, 92.0]), cam([ALX + 1.0, 3.2, ALZ - 7.4], [ALX, 50.0, 92.0]), fov=(66, 58), ease='inout')
t = W(7, 'I') - 0.12
q0, q1 = W(7, 'I'), E(7)
talk(q0 - 0.03, 'draven', q1 - q0 + 0.1); face(t, 'draven', 'smug')
shot('S08d "I found him." (Draven, close)', t, cam([AK[0] + 1.5, 5.0, AK[1] + 7.0], A('draven', 3.9)), cam([AK[0] + 1.0, 4.8, AK[1] + 5.4], A('draven', 3.9)), fov=(44, 36), ease='drift')

# ================================================================ 8. The next morning, the sky over the academy turned red.
t = S(8) - 0.05
clear(t); lamps(t, 0); light(t, 'day'); grade(t, 'auto'); flashback(t, False)
YARD = [('archer', -5.6, -4.0, 215), ('s_abun2', -8.4, -6.0, 40), ('reader', 5.6, -2.6, 140), ('s_pres2', 9.2, -5.4, 320), ('s_harm2', -2.8, 0.6, 200), ('c6', 2.4, 1.4, 160), ('milo', 0.2, -5.0, 160)]
for who, x, z, yw in YARD:
    place(t, who, x, z, yw); face(t, who, 'smile')
walk(t, 's_harm2', -2.0, 2.6, 3.0, yaw=180); walk(t, 'archer', -5.0, -2.4, 2.6, yaw=200)
tr = W(8, 'sky') - 0.05
light(tr, 'redsky', 1.5); fx(t, 'chime'); fx(tr - 0.3, 'riser'); fx(tr + 0.5, 'rumble'); fx(tr + 0.2, 'wind'); kick(tr + 0.6, 0.35, 1.2)
for k, (who, x, z, yw) in enumerate(YARD):
    turn(tr + 0.25 + 0.06 * k, who, 180 + (k * 37 % 30) - 15, 0.4); face(tr + 0.4 + 0.05 * k, who, 'shock'); pose(tr + 0.4 + 0.05 * k, who, 4.0, 0.35, neckX=0.42, rSx=0.2, lSx=0.2)
tw_ = W(8, 'turned') - 0.1
shot('S09 The next morning, the sky over the academy (a blue morning; the red spreads across it)', t, cam([3.4, 3.2, -21.0], [0.6, 8.0, 40.0]), cam([1.4, 2.6, -17.6], [0.2, 27.0, 72.0]), fov=(66, 72), ease='inout')
shot('S09b ...turned red (the kids, all looking up, red light on their faces)', tw_, cam([2.6, 2.6, 13.4], [-0.4, 5.0, -4.0]), cam([1.6, 2.4, 11.4], [-0.4, 5.0, -4.0]), fov=(56, 48), ease='inout')
pplace(tw_, 'olight', [0.0, 9.0, 8.0], scale=0.01)

# ================================================================ 9. Every Destruction mark in the school burned at once, and a voice shook the walls.
t = S(9) - 0.05
clear(t); lamps(t, 1)
D3 = [('smash1', X0 - 3.4, 2.2, 20, 'redgreat'), ('smash2', HW + 0.6, -4.0, 0, 'redhall'), ('s_dest3', X1 + 0.6, 3.0, 0, 'day')]
ta = [t, t + (W(9, 'burned') - t) * 0.36, t + (W(9, 'burned') - t) * 0.68]
for k, (who, x, z, yw, lt_) in enumerate(D3):
    q = ta[k]
    light(q, lt_); grade(q, 'crimson'); place(q, who, x, z, yw); face(q, who, 'shock' if k != 1 else 'brace'); anim(q, who, 'raise_mark', 1.4); ignite(q + 0.02, who, 1.2); fx(q, 'burn'); kick(q, 0.35, 0.25)
    f, r = fwd(yw), rgt(yw); M_ = [x + r[0] * 2.2 + f[0] * 0.6, 4.1, z + r[1] * 2.2 + f[1] * 0.6]
    shot(f'S10{"abc"[k]} Every Destruction mark ({("the great hall", "the hallway", "the training hall")[k]}: an arm catches fire)', q, cam([M_[0] + f[0] * 5.4 + r[0] * 0.8, 4.6, M_[2] + f[1] * 5.4 + r[1] * 0.8], [M_[0] - r[0] * 0.8, 4.3, M_[2] - r[1] * 0.8]),
         cam([M_[0] + f[0] * 4.6 + r[0] * 0.4, 4.5, M_[2] + f[1] * 4.6 + r[1] * 0.4], [M_[0] - r[0] * 0.7, 4.3, M_[2] - r[1] * 0.7]), fov=(48, 42), ease='out')
t = W(9, 'burned') - 0.05
clear(t); light(t, 'redgreat')
HALL = [('smash1', -4.4, 3.0, 12), ('smash2', 3.6, 5.6, -10), ('s_dest3', -0.6, 9.4, 4), ('c3', 7.6, 10.2, -20), ('c4', -8.2, 9.0, 20)]
for k, (who, dx, z, yw) in enumerate(HALL):
    place(t, who, X0 + dx, z, yw); face(t, who, 'shock' if k % 2 else 'angry'); anim(t, who, 'raise_mark', 1.7); ignite(t, who, W(9, 'and') - t + 0.3, 0.7)
rate(t, 0.01, 0.55); rate(W(9, 'and') - 0.05, 0.01, 1.0)
for who, dx, z in (('healer', 4.4, -3.4), ('reader', -5.9, -2.6), ('s_pres2', 5.8, 1.0)):
    place(t, who, X0 + dx, z, yaw_to(X0 + dx, z, X0, 8.0)); face(t, who, 'scared'); anim(t, who, 'scared', 5.0)
walk(t, 'healer', X0 + 5.4, -7.0, 4.0, yaw=200)
shot('S10d ...burned at once (the great hall: five burning arms, everybody else backs away)', t, cam([X0 + 3.4, 5.6, -13.6], [X0 - 0.4, 5.0, 8.0]), cam([X0 + 1.8, 5.2, -11.6], [X0 - 0.4, 5.0, 8.0]), fov=(60, 55), ease='inout'); fx(t, 'fire')
t = W(9, 'and') - 0.05
for k, (who, dx, z, yw) in enumerate(HALL):
    pose(t + 0.1, who, 3.0, 0.15, rSx=1.3, rSz=-0.5, lSx=1.2, lSz=0.4, leanX=-0.16, neckX=0.35); face(t, who, 'shock')
fx(t, 'rumble'); fx(t + 0.15, 'roar'); fx(t + 0.5, 'debris'); fx(t + 0.9, 'rumble'); kick(t + 0.05, 1.5, 1.6)
ps(t, 2.0, 'dust', [X0, 17.0, 6.0], box=[13, 4, 12], n=260, vel=[0, -4.0, 0], life=[1.2, 2.6], size=[0.16, 0.1], op=0.9, cols=[[0.8, 0.66, 0.56]]); ps(t + 0.1, 1.8, 'ash', [X0, 16.0, 4.0], box=[12, 3, 10], n=90, vel=[0, -5.0, 0], life=[1.0, 2.2], size=[0.26, 0.26])
place(t, 'reader', OFF[0], OFF[1], 0)
shot('S10e ...and a voice shook the walls (from the floor: dust comes down from the ceiling, everything shakes)', t, cam([X0 - 5.6, 2.2, -9.8], [X0 + 1.0, 9.4, 12.0]), cam([X0 - 4.6, 2.0, -8.4], [X0 + 0.8, 10.6, 12.0]), fov=(66, 62), ease='inout', roll=[-3, 4])

# ================================================================ 10. "Bring me the Pathless boy."
t = S(10) - 0.12
clear(t); lamps(t, 0); light(t, 'redsky'); grade(t, 'crimson'); act(t, 'meteors', k=1, d=0.01); show(t, 'sov')
for who, x, z, yw in (('healer', -3.6, -3.0, 184), ('reader', 3.2, -4.0, 174), ('s_harm2', 0.4, 5.4, 178), ('milo', -0.6, -1.6, 180)):
    place(t, who, x, z, yw); face(t, who, 'shock'); pose(t, who, 6.0, 0.01, neckX=0.42, rSx=0.3, lSx=0.3)
act(t, 'fx', kind='burst', at=[0, 150, 140], color=c01(PC['destruction']), d=1.2, size=9.0, ground=0); fx(t, 'godcall'); sfx.append({'t': round(S(10) - 0.05, 3), 'file': 'stories/14_series117_part3/vo/god.wav', 'gain': 0.8}); fx(t + 0.3, 'meteor'); fx(t + 1.1, 'meteor')
for w_ in ('Bring', 'me', 'Pathless', 'boy'):
    kick(W(10, w_), 0.8, 0.28); fx(W(10, w_), 'stomp')
edge(t, S(11) - t, amp=1.0)
shot('S11 "Bring me the Pathless boy." (the Destruction Sovereign over the castle, meteors falling round him)', t, cam([3.0, 3.0, -25.0], [0.4, 33.0, 72.0]), cam([0.6, 4.4, -19.6], [0.0, 38.0, 72.0]), fov=(66, 73), ease='out')

# ================================================================ 11. The Destruction Sovereign had heard Draven's prayer.
t = S(11) - 0.05
clear(t)
DP = (-2.6, 2.2)
place(t, 'draven', *DP, 186); face(t, 'draven', 'happy'); pose(t, 'draven', 1.1, 0.01, neckX=0.45, rSz=0.5, lSz=-0.5)
th = W(11, 'heard') - 0.1
turn(th, 'draven', 366, 0.45); face(th + 0.2, 'draven', 'smug'); pose(th + 0.45, 'draven', 3.0, 0.25, neckX=-0.06, rSx=0.15, rSz=0.12, lSx=0.15, lSz=-0.3)
ps(th, 3.0, 'embers', {'actor': 'draven', 'y': 2.6, 'f': 0.2, 'r': -1.5}, n=60, box=[0.5, 0.4, 0.5], size=[0.1, 0.02]); fx(th + 0.3, 'burn')
shot("S12 The Destruction Sovereign had heard Draven's prayer (he turns round to us, grinning, his god behind him)", t, cam([-4.6, 1.6, -7.4], [-1.6, 17.5, 40.0]), cam([-3.4, 2.1, -5.3], [-1.9, 15.5, 40.0]), fov=(76, 72), ease='inout')

# ================================================================ 12. Within minutes, every Destruction kid was hunting Ren.
t = S(12) - 0.05
clear(t)
tq = W(12, 'every') + 0.1
RUN = [('draven', 0.2, 1.6), ('smash1', -4.4, 3.4), ('smash2', 4.6, 3.8), ('s_dest3', -8.6, 6.0), ('c3', 9.0, 5.8), ('c4', -2.4, 8.4), ('c15', 2.8, 8.8)]
for k, (who, x, z) in enumerate(RUN):
    place(t, who, x, z, 0); face(t, who, 'angry'); walk(t + 0.02 * k, who, x * 0.8, z - 24.0, 15.0, yaw=0)
    ps(t, 2.2, 'embers', {'actor': who, 'y': 2.4, 'f': 0.2, 'r': 1.6 if who != 'draven' else -1.6}, n=24, box=[0.3, 0.3, 0.3], size=[0.14, 0.03])
for k in range(8):
    fx(t + 0.05 + 0.13 * k, 'step')
fx(t, 'rumble')
shot('S13 Within minutes, every Destruction kid (the pack comes at us across the courtyard, the god above them)', t, cam([1.8, 1.4, -14.0], [-0.2, 9.4, 20.0]), cam([1.2, 1.2, -19.6], [0.0, 7.4, 10.0]), fov=(72, 70), ease='linear')
t = tq
clear(t); hide(t, 'sov'); lamps(t, 1); light(t, 'redhall'); grade(t, 'crimson')
for k, (who, dx, z) in enumerate((('draven', 0.2, 17.0), ('smash1', -2.7, 19.0), ('smash2', 2.4, 19.4), ('s_dest3', -0.2, 22.0), ('c3', -2.8, 24.6), ('c4', 2.2, 25.0), ('c10', 0.2, 27.6))):
    place(t, who, HW + dx, z, 0); face(t, who, 'angry'); walk(t, who, HW + dx, z - 24.0, 13.0, yaw=0)
    ps(t, 2.2, 'embers', {'actor': who, 'y': 2.4, 'f': 0.2, 'r': 1.6 if who != 'draven' else -1.6}, n=24, box=[0.3, 0.3, 0.3], size=[0.14, 0.03])
for who, dx, z, yw in (('reader', 5.2, 6.0, 90), ('healer', -5.7, 3.0, 270), ('s_harm2', 5.2, -3.6, 90)):
    place(t, who, HW + dx, z, yw); face(t, who, 'scared'); anim(t, who, 'scared', 3.0)
for k in range(8):
    fx(t + 0.05 + 0.14 * k, 'step')
shot('S13b ...was hunting Ren (they storm down the hallway, kids flatten themselves against the walls)', t, cam([HW + 1.0, 2.4, 2.6], [HW - 0.2, 4.6, 18.0]), cam([HW + 0.4, 2.4, -14.6], [HW, 4.4, 0.0]), fov=(62, 58), ease='linear')

# ================================================================ 13. Ren ran through the halls with his bandaged hand, past Kai, who didn't even look at him.
t = S(13) - 0.05
clear(t)
tp, td = W(13, 'past') - 0.08, W(13, 'who') + 0.0
place(t, 'ren_bandaged', HW + 0.2, 20.0, 0); face(t, 'ren_bandaged', 'scared'); walk(t, 'ren_bandaged', HW + 0.2, 20.0 - 13.0 * (tp - t), 13.0, yaw=0)
ps(t, tp - t, 'enigma', {'actor': 'ren_bandaged', 'y': 2.4, 'f': 0.3, 'r': 1.5}, n=30)
for k, (who, dx, z) in enumerate((('draven', 1.8, 38.0), ('smash1', -2.4, 39.0), ('smash2', 0.2, 41.0))):
    place(t, who, HW + dx, z - 8.0, 0); face(t, who, 'angry'); walk(t, who, HW + dx, z - 8.0 - 13.0 * (tp - t), 13.0, yaw=0)
for k in range(int((td - t) / 0.24)):
    fx(t + 0.05 + 0.24 * k, 'step')
fx(t + 0.3, 'heartbeat'); fx(t + 1.2, 'heartbeat')
z1 = 20.0 - 13.0 * (tp - t)
shot('S14 Ren ran through the halls with his bandaged hand (running at us, the pack behind him)', t, cam([HW - 1.6, 3.6, 8.6], [HW + 0.3, 4.4, 21.0]), cam([HW - 0.6, 3.4, z1 - 8.6], [HW + 0.3, 4.2, z1]), fov=(56, 52), ease='linear', hand=0.12)
t = tp
KP = (HW + 4.7, -12.6)
place(t, 'kai', *KP, 58); face(t, 'kai', 'neutral'); pose(t, 'kai', 4.0, 0.01, rSx=0.95, rSz=-0.3, lSx=0.95, lSz=0.3, neckX=-0.5)
attach(t, 'note', 'kai', 'lhand', (0.42, -0.5, -0.32), (58, 0, 0), scale=0.8)
place(t, 'ren_bandaged', HW + 0.4, -2.6, 0); face(t, 'ren_bandaged', 'shock'); walk(t, 'ren_bandaged', HW + 0.2, -11.4, 9.0, yaw=0); pose(t + 0.1, 'ren_bandaged', 1.6, 0.25, neckY=-0.75, lSx=0.2)
for who in ('draven', 'smash1', 'smash2'):
    place(t, who, OFF[0], OFF[1], 0)
shot("S14b ...past Kai, who didn't even look at him (Ren runs up, looks at him; the camera ends on Kai, who turns a page)", t, cam([HW - 3.8, 5.0, -22.4], [HW + 2.6, 4.2, -9.0]), cam([HW + 0.4, 4.9, -19.2], [HW + 4.5, 4.4, -12.6]), fov=(56, 42), ease='inout')
t = td
face(t, 'ren_bandaged', 'sad'); place(t, 'ren_bandaged', HW + 0.4, -11.0, 0); face(t, 'ren_bandaged', 'sad'); walk(t, 'ren_bandaged', HW - 1.4, -22.0, 9.5, yaw=0); pose(t, 'ren_bandaged', 0.8, 0.01, neckY=-0.9)
fx(t + 0.2, 'womp')

# ================================================================ 14-15. He ran until a hand pulled him into the dark. Mr Sable.
t = S(14) - 0.05
clear(t); light(t, 'redpass')
PX_, PZ_ = HW - 8.6, 12.75                                          # Mr Sable, in the side passage
tg = W(14, 'hand') + 0.02
place(t, 'ren_bandaged', HW - 3.4, 27.0, 0); face(t, 'ren_bandaged', 'scared'); walk(t, 'ren_bandaged', HW - 4.0, 27.0 - 14.0 * (tg - t), 14.0, yaw=0); pose(t, 'ren_bandaged', tg - t, 0.05, neckY=0.8)
place(t, 'sable', PX_, PZ_ + 0.2, 262); face(t, 'sable', 'neutral'); pose(t, 'sable', tg - t, 0.01, rSx=0.2, lSx=0.2); pose(tg - 0.14, 'sable', 1.2, 0.08, rSx=1.5, rSz=-0.12, lSx=0.2)
pplace(t, 'vlight', [HW - 10.4, 7.4, 11.9])
zr = 27.0 - 14.0 * (tg - t)
for k in range(int((tg - t) / 0.22)):
    fx(t + 0.04 + 0.22 * k, 'step')
ti = W(14, 'into') - 0.06
place(tg + 0.02, 'ren_bandaged', HW - 4.4, PZ_ + 0.2, 300); face(tg, 'ren_bandaged', 'shock'); walk(tg + 0.04, 'ren_bandaged', HW - 6.0, PZ_, 12.0, yaw=300); pose(tg + 0.02, 'ren_bandaged', 1.0, 0.05, leanX=0.25, rSx=0.8, rSz=0.7, lSx=0.6, lSz=-0.8, neckX=0.2)
fx(tg, 'thunk'); fx(tg, 'whoosh'); fx(tg + 0.05, 'gasp'); kick(tg, 0.6, 0.3)
shot('S15 He ran until a hand (a corner, a dark opening: a sleeve full of stars shoots out)', t, cam([HW + 1.6, 5.2, 2.6], [HW - 4.6, 4.4, 17.0]), cam([HW + 0.4, 5.0, 4.6], [HW - 6.4, 4.5, 13.0]), fov=(56, 48), ease='inout')
place(ti, 'ren_bandaged', HW - 6.0, PZ_ + 0.1, 84); face(ti, 'ren_bandaged', 'shock'); walk(ti, 'ren_bandaged', HW - 8.4, PZ_ + 0.1, 5.0, yaw=84); pose(ti, 'ren_bandaged', 1.6, 0.01, leanX=0.14, rSx=1.3, rSz=0.3, lSx=1.0, lSz=-0.6)
place(ti, 'sable', HW - 9.8, PZ_ - 1.7, 262); pose(ti, 'sable', 1.4, 0.01, rSx=1.2, rSz=0.2, neckY=-0.4)
for k, (who, z) in enumerate((('smash1', 24.0), ('smash2', 27.0), ('s_dest3', 30.0))):
    place(ti, who, HW - 1.0 + 0.8 * k, z, 0); face(ti, who, 'angry'); walk(ti + 0.25, who, HW - 1.0 + 0.8 * k, z - 30.0, 15.0, yaw=0)
shot('S15b ...pulled him into the dark (from inside: the bright hallway shrinks, the pack storms past outside)', ti, cam([HW - 13.0, 5.0, PZ_ + 0.5], [HW - 6.0, 4.4, PZ_ + 0.2]), cam([HW - 13.8, 5.0, PZ_ + 0.4], [HW - 6.0, 4.3, PZ_ + 0.1]), fov=(56, 58), ease='inout')
t = S(15) - 0.06
clear(t); hide(t, 'vlight'); pplace(t, 'plight', [HW - 7.0, 7.0, PZ_ + 1.6])
place(t, 'sable', HW - 11.6, PZ_, 270); face(t, 'sable', 'neutral'); pose(t, 'sable', 1.4, 0.3, neckX=-0.06); fx(t, 'heartbeat')
shot('S16 Mr Sable (his face comes out of the dark)', t, cam([HW - 5.6, 5.4, PZ_ - 0.9], A('sable', 4.75)), cam([HW - 6.4, 5.3, PZ_ - 0.6], A('sable', 4.85)), fov=(38, 31), ease='snap')

# ================================================================ 16. The headmaster locked the door and finally told him the truth.
t = S(16) - 0.05
clear(t); light(t, 'office'); grade(t, 'crimson')
slide(t - 0.03, 'odoor', 'bolt1', [-0.9, 0, 0], 0.01); slide(t - 0.03, 'odoor', 'bolt2', [-0.9, 0, 0], 0.01); limb(t - 0.03, 'odoor', 'bar', [0, 0, 82], d=0.01); limb(t - 0.03, 'odoor', 'door', [0, -40, 0], d=0.01)
SD = (OX - 2.7, 108.1)
place(t, 'sable', *SD, 12, HO); face(t, 'sable', 'neutral'); pose(t, 'sable', 0.5, 0.01, rSx=1.4, rSz=-0.1, lSx=1.2)
limb(t, 'odoor', 'door', [0, 0, 0], d=0.22, ease='in'); fx(t + 0.2, 'door'); kick(t + 0.2, 0.4, 0.25)
tl = W(16, 'locked') - 0.05
limb(tl, 'odoor', 'bar', [0, 0, 0], d=0.2, ease='in'); fx(tl + 0.16, 'thunk'); slide(tl + 0.22, 'odoor', 'bolt1', [0, 0, 0], 0.12); slide(tl + 0.4, 'odoor', 'bolt2', [0, 0, 0], 0.12); fx(tl + 0.3, 'deadbolt'); fx(tl + 0.48, 'deadbolt')
pose(tl, 'sable', 1.4, 0.12, rSx=1.75, rSz=-0.3, lSx=0.4)
shot('S17 The headmaster locked the door (the bar drops, two bolts slam home)', t, cam([OX + 2.6, OF + 5.6, 116.0], [OX - 0.4, OF + 4.7, 104.0]), cam([OX + 1.8, OF + 5.1, 113.4], [OX + 0.1, OF + 4.5, 104.0]), fov=(56, 49), ease='inout')
pplace(t, 'plight', [OX + 0.8, OF + 7.4, 112.0])
t = W(16, 'and') - 0.05
clear(t); show(t, 'cloth')
SP, RP = (OX - 7.6, 112.6), (OX - 4.6, 117.6)
place(t, 'sable', *SP, 118, HO); face(t, 'sable', 'neutral'); pose(t, 'sable', 0.4, 0.01, rSx=2.3, rSz=0.3)
place(t, 'ren_bandaged', *RP, 84, HO); face(t, 'ren_bandaged', 'confused'); pose(t, 'ren_bandaged', 4.0, 0.01, neckX=0.25)
tc = t + 0.16
pose(tc, 'sable', 1.6, 0.18, rSx=0.7, rSz=0.5, leanX=0.1); fx(tc, 'curtain'); fx(tc + 0.1, 'whoosh')
pmove(tc, 'cloth', [OX - 11.0, OF + 3.2, 113.0], 0.42, yaw=268, ease='in'); Pp(tc + 0.16, 'fade', 'cloth', to=0, d=0.26)
ps(tc + 0.1, 1.4, 'puff', [OX - 10.8, OF + 9.0, 116.8], n=30, box=[0.4, 2.2, 3.0], size=[0.4, 1.6], op=0.3, cols=[[0.75, 0.66, 0.7]])
face(tc + 0.35, 'ren_bandaged', 'shock')
shot('S17b ...and finally told him the truth (he pulls the cloth off the old painting; the camera goes into it)', t, cam([OX + 3.4, OF + 6.6, 117.4], [OX - 12.0, OF + 8.4, 116.7]), cam([OX - 4.0, OF + 9.4, 116.9], [OX - 12.0, OF + 9.95, 116.82]), fov=(58, 46), ease='in')

# ================================================================ 17-18. Long ago, there were seven Paths. The seventh was Enigmata, the Path of memory.
t = S(17) - 0.05
clear(t); light(t, 'day'); grade(t, 'longago'); flashback(t, True); pplace(t, 'cloth', [OX - 11.2, -40, 116.8], show=False); hide(t, 'cloth')
for q_, *_ in SIGNS:
    show(t, 'sg_' + q_)
KIDS7 = [('eni_girl', 0.0, HZ_ - 6.4, 180, 5.2), ('eni_boy', -2.35, HZ_ - 1.2, 177, 2.5), ('eni_little', 2.3, HZ_ - 1.2, 183, 2.5)]
for who, x, z, yw, h in KIDS7:
    place(t, who, x, z, yw, h); face(t, who, 'serious'); pose(t, who, 3.0, 0.01, rSz=0.25, lSz=-0.25)
attach(t, 'cards', 'eni_boy', **CARDS); attach(t, 'doll', 'eni_little', **DOLL); pose(t, 'eni_boy', 3.0, 0.01, lSx=1.75, lSz=0.1, rSz=0.16); pose(t, 'eni_little', 3.0, 0.01, lSx=1.15, lSz=0.42, rSz=0.1)
fx(t + 0.1, 'chime')
shot('S18 Long ago, there were seven Paths (seven stones on the hill, seven signs in the sky)', t, cam([0, 3.6, HZ_ + 30.5], [0, 9.6, HZ_ - 6]), cam([0, 5.0, HZ_ + 27.0], [0, 11.2, HZ_ - 6]), fov=(76, 73), ease='inout')
t = S(18) - 0.05
act(t + 0.15, 'fx', kind='burst', at=[SEVENTH[0], SEVENTH[1] + 5.0, SEVENTH[2] + 1.6], color=VIO, d=1.6, size=0.3, ground=0); fx(t + 0.1, 'magic')
place(t, 'eni_girl', 0.0, HZ_ - 5.8, 180, 5.2); pose(t, 'eni_girl', 2.6, 0.4, rSz=2.45, rSx=0.2, neckX=0.05)
ps(t + 0.2, 2.4, 'enigma', {'actor': 'eni_girl', 'y': 4.0, 'f': 0.6, 'r': 2.2}, n=70)
shot('S19 The seventh was Enigmata, the Path of memory (from the glowing eye in the stone down to the girl and her mark)', t, cam([1.2, 12.6, HZ_ + 3.2], [0.2, 11.8, HZ_ - 9.0]), cam([-0.8, 9.0, HZ_ + 4.6], [0.9, 9.9, HZ_ - 6.0]), fov=(44, 50), ease='inout')

# ================================================================ 19. Its kids could make anyone forget anything, even the gods.
t = S(19) - 0.05
VP = (-3.2, HZ_ + 8.3)
place(t, 't_hunt', *VP, yaw_to(*VP, 0.4, HZ_ - 1.0), HG); face(t, 't_hunt', 'shock'); face(t + 0.75, 't_hunt', 'blank')
place(t, 'eni_girl', 1.7, HZ_ + 7.6, yaw_to(1.7, HZ_ + 7.6, *VP), HG); pose(t, 'eni_girl', 2.6, 0.2, rSx=1.6, rSz=0.15, neckX=0.02)
GH = {'actor': 'eni_girl', 'y': 3.6, 'f': 2.0, 'r': 1.3}
ps(t, 2.4, 'memory', {'actor': 't_hunt', 'y': 5.2}, to=GH, n=460, size=[0.34, 0.12]); grade(t, 'longfire'); grade(W(19, 'even') - 0.08, 'longago'); ps(t, 2.4, 'enigma', GH, n=60, ring=[0.4, 0.4]); fx(t, 'magic'); fx(t + 0.6, 'erase')
place(t, 'eni_boy', -2.6, HZ_ - 1.2, 188, 2.5); place(t, 'eni_little', 2.6, HZ_ - 1.2, 168, 2.5)
te = W(19, 'even') - 0.08
shot('S20 Its kids could make anyone forget anything (side on: gold memories stream out of a grown man into her open hand)', t, cam([7.0, 6.0, HZ_ + 18.4], [-0.9, 4.1, HZ_ + 7.8]), cam([5.6, 5.6, HZ_ + 18.0], [-0.9, 4.2, HZ_ + 7.8]), fov=(62, 57), ease='inout')
for k, q_ in enumerate(('destruction', 'preservation', 'hunt', 'erudition', 'abundance', 'harmony')):
    Pp(te + 0.18 + 0.1 * k, 'fade', 'sg_' + q_, to=0, d=0.28); fx(te + 0.2 + 0.1 * k, 'pop' if k % 2 else 'erase')
shot('S20b ...even the gods (the signs in the sky go out one after another, only the eye stays)', te, cam([0, 5.0, HZ_ + 24.0], [0, 24.0, HZ_ - 40]), cam([0, 5.0, HZ_ + 22.0], [0, 31.0, HZ_ - 40]), fov=(72, 66), ease='inout')

# ================================================================ 20. So the Sovereigns hunted every Enigmata mark until none were left, burned the page out of the books, and made the whole world forget.
t = S(20) - 0.05
clear(t); light(t, 'altarnight'); grade(t, 'longago')
for q_, *_ in SIGNS:
    hide(t, 'sg_' + q_)
tn = W(20, 'until') - 0.05
tb = W(20, 'burned') - 0.08
NL = len(LIGHTS)
order = sorted(range(NL), key=lambda k: (LIGHTS[k][0] - VX) * 0.4 + LIGHTS[k][2] * -0.25 + (k * 7 % 11))
for k in range(NL):
    show(t, f'ml{k}')
for j, k in enumerate(order):                                     # out, one after another, the last one just before the page burns
    q = t + 0.55 + (tb - t - 0.75) * j / NL
    hide(q, f'ml{k}')
HIT = [5, 9, 20, 31]
for j, k in enumerate(HIT):
    q = t + 0.35 + j * (tb - t - 0.6) / 4
    pplace(q, f'beam{j}', [LIGHTS[k][0], LIGHTS[k][1] - 1, LIGHTS[k][2]], yaw=0); hide(q + (tb - t - 0.6) / 4 + 0.15, f'beam{j}')
    fx(q, 'thud'); fx(q, 'whoosh'); kick(q, 0.45, 0.35)
fx(t, 'rumble')
shot('S21 So the Sovereigns hunted every Enigmata mark (the dark valley, violet lights in the windows, beams coming down)', t, cam([VX + 3.0, 19.0, -38.0], [VX, 27.0, 60.0]), cam([VX + 1.0, 17.0, -32.0], [VX, 28.0, 60.0]), fov=(74, 71), ease='inout')
pass
t = tb
light(t, 'agofire'); grade(t, 'longfire'); hide(t, 'st7'); show(t, 'st7d')
tm = W(20, 'and') - 0.03
burn(t - 0.55, 'ob0', tm - t + 0.75); burn(t - 0.7, 'ob1', tm - t + 0.6); burn(t - 0.4, 'ob2', tm - t + 0.8)
for k in range(3):
    show(t, f'ob{k}'); burnfx(t, tm - t + 0.1, f'ob{k}', 1.0 if k == 0 else 0.6)
fx(t, 'fire'); fx(t + 0.05, 'burn'); fx(t + 0.6, 'match')
shot('S21c ...burned the page out of the books (the seventh page burns away, one word is left)', t, cam([HX_ + 2.1, 7.0, TABLE[2] + 6.0], [HX_ + 0.7, 2.75, TABLE[2] + 0.1]), cam([HX_ + 1.5, 5.8, TABLE[2] + 4.5], [HX_ + 0.6, 2.7, TABLE[2] + 0.1]), fov=(50, 47), ease='inout')
t = tm
for k in range(3):
    hide(t, f'ob{k}')
light(t, 'day'); grade(t, 'longago'); hide(t, 'st7d'); show(t, 'st7b')
for who, x, z, yw, h in (('reader', -2.3, HZ_ + 9.4, 184, HG), ('healer', 2.5, HZ_ + 9.2, 176, HG), ('s_harm2', -0.1, HZ_ + 4.1, 180, 1.55), ('s_hunt2', -6.6, HZ_ + 7.0, 190, HG), ('pres', 6.8, HZ_ + 6.8, 170, HG)):
    place(t, who, x, z, yw, h); face(t, who, 'shock'); face(W(20, 'whole') + 0.1 * len(who) % 0.4, who, 'blank')
    ps(t, 2.4, 'memory', {'actor': who, 'y': 5.3}, to=[HX_, 17, HZ_ - 14], n=80)
fx(t + 0.2, 'erase'); fx(W(20, 'whole'), 'womp')
shot('S21d ...and made the whole world forget (everybody stares into nothing, the seventh stone is rubble)', t, cam([HX_ + 1.4, 4.8, HZ_ + 21.0], [HX_ + 0.2, 6.6, HZ_ - 7]), cam([HX_ - 0.4, 4.4, HZ_ + 18.6], [HX_ + 0.2, 6.8, HZ_ - 7]), fov=(56, 53), ease='inout')

# ================================================================ 21-22. "But I remember," Mr Sable said. "Because I was there."
t = S(21) - 0.05
clear(t); light(t, 'office'); grade(t, 'crimson'); flashback(t, False)
SK, RK = (OX + 2.5, 118.2), (OX - 2.6, 118.0)
place(t, 'sable', *SK, 88, HO); face(t, 'sable', 'neutral'); place(t, 'ren_bandaged', *RK, 272, HO); face(t, 'ren_bandaged', 'shock')
q0, q1 = S(21), W(21, 'remember') + 0.55
talk(q0 - 0.03, 'sable', q1 - q0); pose(t, 'sable', 2.4, 0.01, rSx=0.35, rSz=-0.2, lSx=0.35, lSz=0.2)
pplace(t, 'plight', [OX - 1.0, OF + 6.6, 115.4])
shot('S22 "But I remember," Mr Sable said (close, the fire in his glasses)', t, cam([OX - 2.6, OF + 5.6, 113.6], A('sable', 4.75)), cam([OX - 1.6, OF + 5.5, 114.4], A('sable', 4.85)), fov=(42, 35), ease='inout')
t = S(22) - 0.05
tj = t
clear(tj); light(tj, 'agonight'); grade(tj, 'longago'); flashback(tj, True); hide(tj, 'st7b'); show(tj, 'st7d')
place(tj, 'sable_boy', HX_ - 13.0, HZ_ + 10.4, 236, HG); face(tj, 'sable_boy', 'scared'); pose(tj, 'sable_boy', 2.0, 0.01, rSx=1.1, rSz=0.1)
place(tj, 'eni_girl', HX_ - 9.0, HZ_ + 9.8, 118, HG); face(tj, 'eni_girl', 'serious'); pose(tj, 'eni_girl', 2.0, 0.01, lSx=1.1, lSz=-0.1, leanX=-0.04)
pplace(tj, 'key', [HX_ - 11.0, 3.6, HZ_ + 11.5], yaw=172, scale=0.8); ps(tj, 1.6, 'enigma', [HX_ - 11.0, 4.0, HZ_ + 11.5], n=26); fx(tj + 0.1, 'magic')
shot('S22c "Because I was there." (a night long ago: the last Enigmata kid gives a boy with round glasses her silver key)', tj, cam([HX_ - 12.9, 4.3, HZ_ + 21.4], [HX_ - 11.3, 4.0, HZ_ + 9.4]), cam([HX_ - 12.5, 4.2, HZ_ + 19.6], [HX_ - 11.2, 4.0, HZ_ + 9.4]), fov=(47, 43), ease='inout')

# ================================================================ 23. He pulled the old silver key from his chain, the one with the violet stone, and pressed it into Ren's hand.
t = S(23) - 0.05
clear(t); light(t, 'office'); grade(t, 'violet'); flashback(t, False)
tp = W(23, 'silver') + 0.05
place(t, 'sable', *SK, 88, HO); face(t, 'sable', 'neutral'); pose(t, 'sable', tp - t + 0.05, 0.1, rSx=1.65, rSz=-0.82, lSx=0.3)
place(t, 'ren_bandaged', *RK, 272, HO); face(t, 'ren_bandaged', 'confused')
pplace(t, 'plight', [OX - 1.0, OF + 6.0, 115.0])
shot('S23 He pulled the old silver key from his chain (close on his chest: the hand closes round it)', t, cam([OX - 2.4, OF + 4.9, 114.6], [OX + 1.9, OF + 3.5, 118.0]), cam([OX - 1.6, OF + 4.5, 115.4], [OX + 1.9, OF + 3.4, 118.0]), fov=(40, 34), ease='inout')
place(tp, 'sable', OFF[0], OFF[1], 0); place(tp, 'sable_nokey', *SK, 88, HO); face(tp, 'sable_nokey', 'neutral'); pose(tp, 'sable_nokey', 1.4, 0.05, rSx=1.5, rSz=-0.3, lSx=0.3); attach(tp, 'keyc', 'sable_nokey', 'rhand', (0, 0.1, -0.35), (0, 0, 0), upright=True)
fx(tp, 'chainsnap'); fx(tp + 0.05, 'ding'); ps(tp, 1.2, 'enigma', {'actor': 'sable_nokey', 'y': 3.2, 'f': 1.8, 'r': 0.6}, n=30)
t = W(23, 'the', 1) - 0.06
KC = [OX + 0.03, OF + 5.0, 116.9]
hide(t, 'keyc'); PON.discard('keyc'); pplace(t, 'key', KC, yaw=-34, scale=0.8); pmove(t + 0.02, 'key', KC, 1.8, yaw=30, ease='inout')
ps(t, 2.4, 'enigma', [KC[0], KC[1] + 0.4, KC[2]], n=34); fx(t, 'magic')
pose(t, 'sable_nokey', 5.0, 0.01, rSx=1.25, rSz=0.12, lSx=0.3)
shot('S23b ...the one with the violet stone (the key turns in front of the red window)', t, cam([OX - 0.5, OF + 5.5, 112.4], [OX + 0.02, OF + 5.35, 116.9]), cam([OX + 0.2, OF + 5.45, 113.4], [OX + 0.02, OF + 5.4, 116.9]), fov=(40, 34), ease='inout')
t = W(23, 'and') - 0.05
pose(t, 'ren_bandaged', 3.0, 0.2, lSx=1.2, lSz=-0.12); face(t, 'ren_bandaged', 'shock')
pplace(t, 'key', KC, yaw=4, scale=0.8); pmove(W(23, 'pressed') - 0.05, 'key', [OX - 0.55, OF + 4.35, 117.1], 0.45, yaw=-20, ease='inout', pitch=0)
fx(W(23, 'pressed') + 0.3, 'clink'); act(W(23, 'pressed') + 0.35, 'fx', kind='burst', at=[OX - 0.5, OF + 4.8, 116.8], color=VIO, d=0.9, size=0.05, ground=0)
ps(t, 2.6, 'enigma', [OX - 0.2, OF + 5.0, 116.9], n=34)
shot("S23c ...and pressed it into Ren's hand (the two of them against the burning window)", t, cam([OX + 0.2, OF + 5.6, 106.4], [OX + 0.02, OF + 4.7, 118.0]), cam([OX - 0.1, OF + 5.3, 108.6], [OX - 0.05, OF + 4.7, 118.0]), fov=(50, 45), ease='inout')

# ================================================================ 24-26. "There's a door beyond the forest. This opens it. Run, and don't stop."
t = S(24) - 0.05
talk(S(24) - 0.03, 'sable_nokey', E(24) - S(24) + 0.1)
grade(t, 'crimson'); hide(t, 'key'); pplace(t, 'plight', [OX + 0.6, OF + 7.0, 126.4])
place(t, 'sable_nokey', OX + 0.5, 120.8, 176, HO); face(t, 'sable_nokey', 'neutral'); pose(t, 'sable_nokey', 2.0, 0.12, rSx=1.62, rSz=0.12, neckY=0.1)
place(t, 'ren_bandaged', OX - 2.6, 119.4, 200, HO); face(t, 'ren_bandaged', 'scared')
shot('S24 "There\'s a door..." (from the window: he points past us, out into the red morning)', t, cam([OX + 0.4, OF + 5.6, 127.6], [OX + 0.8, OF + 4.7, 119.0]), cam([OX + 0.3, OF + 5.5, 126.8], [OX + 0.9, OF + 4.8, 119.0]), fov=(50, 45), ease='inout')
tfz = W(24, 'beyond') - 0.05
place(tfz, 'sable_nokey', OX + 2.3, 123.4, 176, HO); place(tfz, 'ren_bandaged', OX - 2.5, 122.6, 186, HO); pose(tfz, 'sable_nokey', 1.2, 0.01, rSx=1.62, rSz=0.12)
shot('S24b "...beyond the forest." (what he points at: the black forest behind the glass, under the red sky)', tfz, cam([OX - 0.2, OF + 5.9, 115.4], [OX + 0.1, OF + 5.6, 129.0]), cam([OX - 0.1, OF + 5.9, 119.0], [OX + 0.1, OF + 6.0, 129.0]), fov=(52, 46), ease='in')
t = S(25) - 0.05
light(t, 'office')
talk(S(25) - 0.03, 'sable_nokey', E(25) - S(25) + 0.1)
place(t, 'ren_bandaged', *RK, 272, HO); face(t, 'ren_bandaged', 'shock'); pose(t, 'ren_bandaged', 1.4, 0.01, lSx=1.45, lSz=0.5, neckX=-0.3); place(t, 'sable_nokey', *SK, 88, HO); pose(t, 'sable_nokey', 1.2, 0.01, rSx=0.9, rSz=0.1)
pplace(t, 'key', [OX - 0.95, OF + 4.35, 117.55], yaw=-24, scale=0.8); ps(t, 1.2, 'enigma', [OX - 0.95, OF + 4.7, 117.5], n=40); fx(t + 0.05, 'ding')
shot('S25 "This opens it." (the key in his hand)', t, cam([OX + 2.0, OF + 5.8, 112.0], [OX - 1.6, OF + 4.4, 117.8]), cam([OX + 1.7, OF + 5.6, 112.8], [OX - 1.5, OF + 4.5, 117.8]), fov=(46, 41), ease='drift')
t = S(26) - 0.05
pplace(t, 'plight', [OX - 1.6, OF + 6.8, 114.6]); grade(t, 'auto')
talk(S(26) - 0.03, 'sable_nokey', E(26) - S(26) + 0.1); hide(t, 'key')
place(t, 'ren_bandaged', OX - 1.4, 118.0, 270, HO); place(t, 'sable_nokey', OX + 1.9, 118.1, 90, HO); face(t, 'sable_nokey', 'angry'); pose(t, 'sable_nokey', 1.6, 0.08, rSx=1.42, rSz=0.12, lSx=1.42, lSz=-0.12, leanX=-0.06)
kick(t + 0.05, 0.25, 0.2); fx(t, 'heartbeat')
shot('S26 "Run, and don\'t stop." (both hands on Ren\'s shoulders)', t, cam([OX - 3.6, OF + 5.9, 115.6], A('sable_nokey', 4.8)), cam([OX - 3.0, OF + 5.7, 115.9], A('sable_nokey', 4.85)), fov=(42, 35), ease='snap')

# ================================================================ 27. Then the office door exploded.
t = S(27) - 0.05
clear(t); pplace(t, 'oglow', [OX, OF, 104.12]); act(t, 'grade', name='ember', d=0.2)
place(t, 'sable_nokey', OX - 3.0, 111.4, 330, HO); face(t, 'sable_nokey', 'shock'); pose(t, 'sable_nokey', 1.0, 0.1, leanX=0.12, rSx=0.4, rSz=0.4)
ps(t, 1.4, 'embers', [OX, OF + 4, 105], n=90, box=[2.6, 4, 0.4], vel=[0, 0.5, 2.2]); fx(t, 'rumble'); fx(t, 'riser'); kick(t, 0.5, 0.8)
TX = W(27, 'exploded') - 0.06
Pp(t + 0.1, 'wobble', 'odoor', amp=1.2, d=0.5)
shot('S27 Then the office door (light bursts through every crack)', t, cam([OX + 1.9, OF + 4.7, 116.6], [OX, OF + 4.7, 104.0]), cam([OX + 1.0, OF + 4.7, 113.2], [OX, OF + 4.7, 104.0]), fov=(56, 48), ease='in')
light(TX, 'officeblast'); hide(TX, 'odoor'); hide(TX, 'oglow'); clear(TX)
XR = random.Random(12)
for k, (pid, p0) in enumerate(SHARDS):
    vz = XR.uniform(17, 34); tx = XR.uniform(-1.4, 0.2) if k % 5 < 3 else math.copysign(XR.uniform(7.0, 9.5), p0[0] - OX)        # between the two of them or past them, never through them
    v = [(OX + tx - p0[0]) / (10.4 / vz), XR.uniform(1.0, 8.0), vz]
    actions.extend(tumble(pid, TX, p0, v, spin=(XR.uniform(-420, 420), XR.uniform(-300, 300), XR.uniform(-420, 420)), ground=OF, half=0.3, rest=0.3, friction=0.5, life=1.6, ori=(XR.uniform(-20, 20), 0, 0))); PON.add(pid)
place(TX, 'sable_nokey', OX - 3.9, 114.6, 350, HO); face(TX, 'sable_nokey', 'brace'); anim(TX, 'sable_nokey', 'brace', 1.4)
place(TX, 'ren_bandaged', OX + 2.5, 122.9, 10, HO); face(TX, 'ren_bandaged', 'shock'); anim(TX, 'ren_bandaged', 'brace', 1.4)
fx(TX, 'explode'); fx(TX, 'punch'); fx(TX + 0.15, 'debris'); kick(TX, 2.2, 1.0)
act(TX, 'fx', kind='burst', at=[OX, OF + 4.6, 106.0], color=[1.0, 0.62, 0.3], d=1.1, size=0.7, ground=0.2)
ps(TX, 1.8, 'splinters', [OX, OF + 4.6, 105], n=170, size=[0.2, 0.16]); ps(TX, 8.0, 'papers', [OX, OF + 4, 113], n=34, box=[6, 2.5, 6], vel=[0.2, 0.9, 3.4], start=True)
smoke(TX, [OX, OF + 3.0, 105.6], d=1.6, n=60, size=4.0, radius=3.0, color=[0.5, 0.3, 0.2])
shot('S27b ...exploded (the door flies at us in pieces)', TX, cam([OX - 1.0, OF + 3.6, 127.4], [OX - 0.1, OF + 5.0, 104.0]), cam([OX - 0.9, OF + 3.3, 128.4], [OX - 0.1, OF + 4.8, 104.0]), fov=(58, 64), ease='out', roll=[-5, 2])

# ================================================================ 28. The Destruction Sovereign's light poured into the room, and Mr Sable stood in front of Ren, arms spread wide, just like Ren had stood in front of Milo.
t = S(28) - 0.05
clear(t)
place(t, 'ren_bandaged', OX + 2.4, 122.9, 4, HO); face(t, 'ren_bandaged', 'scared'); pose(t, 'ren_bandaged', 4.0, 0.01, rSx=1.5, rSz=-0.35, neckX=0.1, leanX=0.1)
pplace(t, 'claw', [OX - 7.0, OF + 5.6, 93.2], yaw=25, scale=1.9, pitch=-4, roll=0); pmove(t, 'claw', [OX - 3.8, OF + 5.9, 100.2], W(28, 'and') - 0.06 - t, yaw=25, ease='out', pitch=-7)
smoke(t + 0.5, [OX + 0.6, OF + 3.6, 99.0], d=1.6, n=24, size=3.0, radius=2.4, color=[1.0, 0.66, 0.34])      # the light keeps pouring behind the hand; the arm comes round the left door frame, its end is behind the wall
pplace(W(28, 'and') - 0.04, 'claw', [OX + 1.7, OF + 6.8, 107.2], yaw=20, scale=1.9, pitch=-17); rate(t, 0.01, 0.42); rate(W(28, 'and') + 0.3, 0.3, 0.9)
pplace(t, 'dlight', [OX, OF + 4.6, 104.12]); ps(t, 7.0, 'embers', [OX, OF + 4, 108], n=130, box=[4, 3.5, 5], vel=[0.2, 1.0, 3.0], size=[0.12, 0.04]); fx(t, 'firewind'); fx(t + 3.0, 'firewind'); fx(t + 0.2, 'roar'); kick(t, 0.5, 1.6)
ts = W(28, 'and') - 0.04
shot("S28 The Destruction Sovereign's light poured into the room (a hand of light reaches in through the doorway)", t, cam([OX - 3.0, OF + 2.6, 120.6], [OX + 0.4, OF + 5.8, 104.0]), cam([OX - 2.0, OF + 2.6, 118.0], [OX + 0.5, OF + 6.2, 104.0]), fov=(66, 62), ease='inout')
place(ts, 'sable_nokey', OX - 3.4, 114.6, 340, HO); face(ts, 'sable_nokey', 'angry'); walk(ts, 'sable_nokey', OX, 113.4, 8.0, yaw=0); ta_ = W(28, 'arms') - 0.12
pose(ta_ - 0.3, 'sable_nokey', 9.0, 0.3, rSz=1.5, lSz=-1.5)
fx(ts + 0.15, 'step'); fx(ts + 0.4, 'step'); fx(ta_, 'whoosh'); fx(ta_ + 0.1, 'sting'); act(ta_, 'fx', kind='burst', at=[OX, OF + 5, 111.0], color=[1.0, 0.66, 0.36], d=1.2, size=0.12, ground=0.1)
shot('S28b ...and Mr Sable stood in front of Ren (he steps into the light; from behind Ren)', ts, cam([OX - 1.7, OF + 3.0, 128.2], [OX + 0.4, OF + 5.0, 104.0]), cam([OX - 1.4, OF + 2.8, 127.0], [OX + 0.4, OF + 5.2, 104.0]), fov=(60, 55), ease='inout')
shot('S28c ...arms spread wide (his face, the light tearing at his robe)', ta_, cam([OX - 3.0, OF + 4.2, 105.6], [OX + 0.4, OF + 4.7, 118.0]), cam([OX - 1.4, OF + 4.2, 105.8], [OX + 0.2, OF + 4.8, 118.0]), fov=(62, 56), ease='inout')
t = W(28, 'just') - 0.05
clear(t); lamps(t, 0); light(t, 'day'); grade(t, 'recap'); flashback(t, True); hide(t, 'wall'); show(t, 'rubble'); PON.add('rubble')
pplace(t, 'mon', [0, 0.2, -156], yaw=180); limb(t, 'mon', 'jaw', [-26, 0, 0], d=0.01); limb(t, 'mon', 'armR', [60, 0, 0], d=0.01); limb(t + 0.1, 'mon', 'armR', [108, 0, 0], d=1.2, ease='out')
place(t, 'ren', *REN_STAND, 0); face(t, 'ren', 'angry'); anim(t, 'ren', 'arms_out', S(29) - t, arms=True); attach(t, 'broom', 'ren', **BROOM_ARMOUT)
place(t, 'milo', 4.1, -131.4, 0); face(t, 'milo', 'cry'); pose(t, 'milo', 6.0, 0.01, rSx=0.3, lSx=0.3, neckX=0.12)
fx(t, 'heartbeat')
tr2 = W(28, 'Ren', 1) + 0.18
shot('S28d ...just like Ren had stood in front of Milo (the arena, the same picture: from behind Milo, Ren with his arms spread, the claw above him)', t, cam([2.2, 2.8, -122.4], [2.9, 5.6, -150.0]), cam([2.4, 2.6, -124.0], [2.9, 6.2, -150.0]), fov=(62, 60), ease='inout')
pass

# ================================================================ 29. "Go!"
t = S(29) - 0.2
clear(t); lamps(t, 1); light(t, 'officeblast'); grade(t, 'ember'); flashback(t, False); hide(t, 'rubble'); show(t, 'wall'); hide(t, 'mon')
talk(S(29) - 0.04, 'sable_nokey', E(29) - S(29) + 0.16)
place(t, 'sable_nokey', OX, 113.4, 0, HO); face(t, 'sable_nokey', 'angry'); pose(t, 'sable_nokey', 2.0, 0.01, rSz=1.5, lSz=-1.3, neckY=1.05, twist=0.2)
place(t, 'ren_bandaged', OX - 2.6, 121.4, 330, HO); face(t, 'ren_bandaged', 'cry')
pplace(t, 'claw', [OX + 1.6, OF + 6.9, 107.4], yaw=20, scale=1.6, pitch=-17)
pplace(t, 'dlight', [OX, OF + 4.6, 104.12]); ps(t, 2.0, 'embers', [OX, OF + 4, 108], n=130, box=[4, 3.5, 5], vel=[0.2, 1.0, 3.0], size=[0.12, 0.04]); kick(S(29), 0.9, 0.4); fx(S(29) - 0.05, 'whoosh'); fx(t, 'heartbeat')
shot('S29 "Go!" (over his shoulder, shouting)', t, cam([OX - 5.0, OF + 6.7, 111.0], A('sable_nokey', 4.9)), cam([OX - 4.2, OF + 6.5, 111.4], A('sable_nokey', 4.95)), fov=(44, 36), ease='snap')

# ================================================================ 30. Ren jumped out the window and ran for the trees.
t = S(30) - 0.05
clear(t); light(t, 'redback'); lamps(W(30, 'and') - 0.05, 0); show(t, 'sov2'); grade(t, 'crimson')
limb(t - 0.03, 'win', 'winL', [0, 100, 0], d=0.01); limb(t - 0.03, 'win', 'winR', [0, -100, 0], d=0.01); fx(t, 'door'); fx(t + 0.05, 'whoosh')
place(t, 'ren_bandaged', OX + 0.2, 131.4, 184, 8.4); face(t, 'ren_bandaged', 'scared'); anim(t, 'ren_bandaged', 'jump', 0.7); walk(t, 'ren_bandaged', OX - 0.4, 138.6, 11.0, h=HG, yaw=184)
ps(t, 1.6, 'embers', [OX, OF + 6, 131], n=90, box=[2.6, 3, 1], vel=[0, 0.8, 2.6]); ps(t, 1.4, 'papers', [OX, OF + 6, 132], n=16, box=[2.4, 2, 1], vel=[0, 0.6, 3.0])
tl = W(30, 'and') - 0.05
fx(tl - 0.1, 'thud')
shot('S30 Ren jumped out the window (from the lawn: out of the burning light, over our heads)', t, cam([OX + 5.4, 2.6, 148.6], [OX - 0.2, 11.6, 131.0]), cam([OX + 4.6, 2.4, 149.6], [OX - 0.3, 5.6, 135.0]), fov=(60, 56), ease='inout')
place(tl, 'ren_bandaged', OX - 0.6, 152.0, 180, HG); face(tl, 'ren_bandaged', 'scared'); walk(tl, 'ren_bandaged', OX - 0.2, 178.0, 14.0, yaw=180, h=HG)
for k in range(6):
    fx(tl + 0.05 + 0.22 * k, 'step')
shot('S30b ...and ran for the trees (backwards in front of him across the lawn, the tower burning behind)', tl, cam([OX + 2.0, 3.2, 163.0], [OX - 0.5, 7.0, 150.0]), cam([OX + 1.4, 3.0, 182.0], [OX - 0.3, 7.4, 168.0]), fov=(62, 58), ease='linear', hand=0.12)

# ================================================================ 31. Behind him, the headmaster's office went silent.
t = S(31) - 0.05
clear(t); lamps(t, 1)
pplace(t, 'olight', [OX, OF + 6.4, 128.0], scale=0.01)
for k in range(3):
    ps(t, W(31, 'went') - t, 'embers', [OX, OF + 6, 131], n=60, box=[2.6, 3, 1], vel=[0, 0.8, 2.0])
tz = W(31, 'went') + 0.05
act(t, 'fx', kind='burst', at=[OX, OF + 6.0, 127.0], color=[1.0, 0.6, 0.3], d=tz - t + 0.2, size=0.5, ground=0); fx(t, 'fire'); fx(tz - 0.05, 'silence'); fx(tz, 'womp')
hide(tz, 'olight'); PON.discard('olight'); kick(tz, 0.5, 0.4)
smoke(tz, [OX, OF + 7.0, 131.0], d=2.2, n=26, size=2.0, radius=1.6, color=[0.16, 0.13, 0.14])
shot("S31 Behind him, the headmaster's office went silent (the window blazes, then it goes black)", t, cam([OX + 6.0, 4.0, 158.0], [OX, 14.0, 130.0]), cam([OX + 4.0, 5.0, 151.0], [OX, 14.2, 130.0]), fov=(54, 44), ease='inout')

# ================================================================ 32-33. He didn't look back. He couldn't.
t = S(32) - 0.05
clear(t); lamps(t, 0)
place(t, 'ren_bandaged', OX - 0.2, 168.0, 180, HG); face(t, 'ren_bandaged', 'cry'); walk(t, 'ren_bandaged', OX - 0.2, 168.0 + 13.0 * (S(34) - t), 13.0, yaw=180, h=HG)
z2 = 168.0 + 13.0 * (S(33) - t)
for k in range(int((S(34) - t) / 0.24)):
    fx(t + 0.05 + 0.24 * k, 'step')
fx(t + 0.2, 'heartbeat'); fx(S(33) + 0.1, 'heartbeat')
act(t, 'fx', kind='tears', at={'actor': 'ren_bandaged', 'y': 4.7}, d=S(34) - t) if False else None
shot("S32 He didn't look back. He couldn't (his face, running, tears; closer and closer)", t, cam([OX + 1.4, 4.7, 176.8], A('ren_bandaged', 4.4)), cam([OX + 0.5, 4.7, 168.0 + 13.0 * (S(34) - t) + 5.2], A('ren_bandaged', 4.7)), fov=(50, 33), ease='linear', hand=0.12)

# ================================================================ 34. He ran until the academy was just a glow behind him, until the forest swallowed him whole.
t = S(34) - 0.05
light(t, 'redwood'); lamps(t, 1)
tu2 = W(34, 'until', 1) - 0.06
place(t, 'ren_bandaged', OX + 0.4, 190.0, 180, HG); face(t, 'ren_bandaged', 'scared'); walk(t, 'ren_bandaged', OX + 0.4, 190.0 + 8.6 * (tu2 - t), 8.6, yaw=180, h=HG)
fx(t, 'wind')
shot('S34 He ran until the academy was just a glow behind him (from inside the mouth of the forest, looking back)', t, cam([OX - 1.0, 3.6, 233.0], [OX + 0.2, 7.8, 184.0]), cam([OX - 0.7, 4.0, 226.0], [OX + 0.3, 7.0, 186.0]), fov=(60, 64), ease='inout')
t = tu2
light(t, 'redback')
place(t, 'ren_bandaged', OX - 0.4, 196.0, 180, HG); walk(t, 'ren_bandaged', OX, 224.0, 12.0, yaw=180, h=HG)
for k in range(9):
    fx(t + 0.05 + 0.24 * k, 'step')
fx(t + 0.5, 'rumble'); fx(W(34, 'swallowed') - 0.05, 'sting'); fx(W(34, 'swallowed'), 'creak')
light(W(34, 'swallowed') + 0.1, 'forestnight', 0.9)
shot('S34b ...until the forest swallowed him whole (he runs into the open mouth and is gone)', t, cam([OX + 2.6, 4.6, 184.0], [OX - 0.2, 9.0, 212.0]), cam([OX + 0.6, 6.0, 193.0], [OX - 0.1, 8.6, 212.0]), fov=(60, 50), ease='inout')

# ================================================================ 35-36. Then he stopped. Because the forest was too quiet.
t = S(35) - 0.05
clear(t); hide(t, 'sov2'); light(t, 'forestnight'); grade(t, 'arcane')
CL = (OX + 0.4, CZ + 1.4)
place(t, 'ren_bandaged', OX + 0.6, CZ - 5.6, 180, HG); face(t, 'ren_bandaged', 'scared'); walk(t, 'ren_bandaged', CL[0], CZ - 1.6, 9.0, yaw=180, h=HG); pose(t + 0.42, 'ren_bandaged', 1.4, 0.12, leanX=0.12, rSz=0.5, lSz=-0.5)
fx(t + 0.05, 'step'); fx(t + 0.25, 'step'); fx(t + 0.42, 'rustle')
shot('S35 Then he stopped (low over the leaves: his feet skid to a halt)', t, cam([OX - 3.4, 1.1, CZ + 5.6], [OX + 0.4, 2.6, CZ - 3.0]), cam([OX - 2.6, 1.2, CZ + 4.8], [OX + 0.4, 3.4, CZ - 2.0]), fov=(56, 50), ease='out')
t = S(36) - 0.05
place(t, 'ren_bandaged', *CL, 200, HG); face(t, 'ren_bandaged', 'scared'); pose(t, 'ren_bandaged', 5.0, 0.4, neckY=0.5, rSx=0.35, lSx=0.35); turn(t + 0.35, 'ren_bandaged', 368, 0.9)
act(W(36, 'too') - 0.05, 'eyes', on=False); fx(W(36, 'too') - 0.05, 'silence')
shot('S36 Because the forest was too quiet (high up between the claw trees: he is tiny; the eyes in the dark go out)', t, cam([OX - 7.0, 11.6, CZ + 9.4], [OX + 0.2, 2.6, CZ + 0.8]), cam([OX - 6.2, 13.6, CZ + 8.6], [OX + 0.2, 2.6, CZ + 0.8]), fov=(58, 60), ease='inout')

# ================================================================ 37-38. No birds. No wind.
t = S(37) - 0.05
shot('S37 No birds (a bare branch, a bone charm hanging dead still)', t, cam([OX + 0.4, 4.4, 226.4], [OX + 2.0, 7.2, 231.0]), cam([OX + 0.7, 4.7, 226.8], [OX + 2.0, 7.3, 231.0]), fov=(46, 42), ease='drift')
t = S(38) - 0.05
pose(t, 'ren_bandaged', 4.0, 0.3, neckY=-0.55, rSx=0.35, lSx=0.35)
shot('S38 No wind (his breath, the only thing that moves)', t, cam([OX + 2.0, 4.6, CZ - 5.8], A('ren_bandaged', 4.4)), cam([OX + 1.8, 4.6, CZ - 5.0], A('ren_bandaged', 4.5)), fov=(44, 40), ease='drift')
ps(t - 1.0, 2.4, 'breath', {'head': 'ren_bandaged'})

# ================================================================ 39. Just the sound of a bowstring being pulled tight, somewhere in the dark above him.
t = S(39) - 0.05
face(t, 'ren_bandaged', 'scared'); pose(t, 'ren_bandaged', 6.0, 0.25, neckY=-0.2, rSx=0.3, lSx=0.3)
tbw = W(39, 'being') - 0.1
sq = lambda name, q: perch(name, q, OX, CZ, flip=True)
(sgx, sgy, sgz), (rvx, rvy, rvz), (wfx, wfy, wfz) = sq('stag', 0.62), sq('raven', 0.55), sq('high', 0.2)
HUNT = [('hunter_stag', 'stag', sgx, sgz, sgy - 0.2, 176), ('hunter_raven', 'raven', rvx, rvz, rvy - 0.2, 188), ('hunter_wolf', 'wolf', wfx, wfz, wfy - 0.2, 182)]
face(tbw - 0.3, 'ren_bandaged', 'shock')
shot('S39 Just the sound of a bowstring (his eyes go wide, he does not dare to turn)', t, cam([OX - 1.4, 4.7, CZ - 4.4], A('ren_bandaged', 4.6)), cam([OX - 1.0, 4.7, CZ - 3.6], A('ren_bandaged', 4.65)), fov=(38, 31), ease='inout')
for who, b, x, z, h, yw in HUNT:
    place(tbw, who, x, z, yw, h); pose(tbw, who, 30.0, 0.01, **DRAW); attach(tbw, 'bow_' + b, who, **BOWH)
fx(tbw - 0.35, 'bowdraw')
SHX = HUNT[0]
BX = [OX + 1.0, 9.0, CZ + 9.0]                                            # a bow alone, so close that nobody can see who holds it
pplace(tbw, 'bowr_stag', BX, yaw=0, scale=1.0); Pp(tbw, 'model', 'bowr_stag', model='hunter_bow_drawn'); Pp(tbw + 0.05, 'wobble', 'bowr_stag', amp=0.8, d=0.9); pplace(tbw, 'mlight', [BX[0] + 3.0, BX[1] + 4.0, BX[2] - 2.0], scale=0.01)
shot('S39b ...being pulled tight (so close: a string like a wire, embers in black wood)', tbw, cam([BX[0] + 3.6, BX[1] + 1.2, BX[2] + 1.4], [BX[0], BX[1] + 1.7, BX[2] + 0.7]), cam([BX[0] + 3.0, BX[1] + 1.5, BX[2] + 1.8], [BX[0], BX[1] + 1.5, BX[2] + 1.1]), fov=(46, 40), ease='drift')
ts2 = W(39, 'somewhere') - 0.06
pose(ts2, 'ren_bandaged', 5.0, 0.6, neckX=0.35, neckY=0.15, rSx=0.3, lSx=0.3); hide(ts2, 'bowr_stag'); light(ts2, 'forestdark'); light(S(40) - 0.05, 'forestnight')
shot('S39c ...somewhere in the dark above him (over the hunter\'s shoulder: Ren far below)', ts2, cam([sgx - 4.4, sgy + 7.0, sgz - 2.6], [CL[0] - 0.6, 2.4, CL[1] + 0.6]), cam([sgx - 4.0, sgy + 6.7, sgz - 2.0], [CL[0] - 0.4, 2.6, CL[1] + 0.8]), fov=(56, 48), ease='inout')

# ================================================================ 40. The Destruction Sovereign hadn't only called the Destruction kids.
t = S(40) - 0.05
place(t, 'ren_bandaged', OX + 0.3, CZ + 2.6, 4, HG); face(t, 'ren_bandaged', 'shock'); pose(t, 'ren_bandaged', 8.0, 0.4, neckX=0.35, rSx=0.3, lSx=0.3)
fx(t, 'rumble'); fx(t + 0.2, 'riser')
tk2 = W(40, 'called') - 0.05
place(tk2, 'ren_bandaged', OFF[0], OFF[1], 0)
shot("S40 The Destruction Sovereign hadn't only (Ren lifts his head; embers glow in the branches over him)", t, cam([OX - 2.6, 3.6, CZ - 5.0], A('ren_bandaged', 4.8)), cam([OX - 2.0, 2.6, CZ - 3.8], A('ren_bandaged', 5.0)), fov=(50, 42), ease='inout')
shot('S40b ...called the Destruction kids (up through the claws of the trees: one mask, then the next)', tk2, cam([OX - 2.0, 2.4, CZ + 8.0], [OX - 1.2, 11.0, CZ - 8.0]), cam([OX - 1.4, 2.6, CZ + 6.6], [OX - 1.0, 11.4, CZ - 8.0]), fov=(56, 48), ease='inout')

# ================================================================ 41. It had called the hunters.
t = S(41) - 0.05
place(t, 'ren_bandaged', OX - 1.0, CZ + 2.6, 0, HG); pose(t, 'ren_bandaged', 4.0, 0.01, neckX=0.35, rSx=0.3, lSx=0.3)
pplace(t, 'mlight', [OX + 5, 12, CZ + 8], scale=0.01)
fx(t, 'sting'); fx(W(41, 'hunters') - 0.05, 'heartbeat'); kick(W(41, 'hunters'), 0.6, 0.4)
th2 = E(41) + 0.35
shot('S41 It had called the hunters (three of them in the trees, bows drawn on him)', t, cam([OX + 2.5, 2.0, CZ + 11.4], [OX + 1.9, 7.8, CZ - 9]), cam([OX + 2.3, 2.5, CZ + 9.2], [OX + 1.9, 8.7, CZ - 9]), fov=(70, 67), ease='inout')
fx(th2 - 0.1, 'bowdraw'); fx(th2 + 0.5, 'heartbeat'); fx(th2 + 1.1, 'heartbeat'); edge(th2, END - th2, amp=1.0)
shot('S42 (the stag: closer and closer, the ember arrow pointing straight at us)', th2, cam([sgx + 1.0, sgy + 3.0, sgz + 13.0], [sgx - 0.1, sgy + 5.4, sgz]), cam([sgx + 0.4, sgy + 4.6, sgz + 7.6], [sgx - 0.1, sgy + 5.9, sgz]), fov=(46, 34), ease='in')
