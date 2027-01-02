# The scenes, in order (run by build_story.py). t = seconds of the finished voice; S(i) / E(i) = start / end of sentence i, W(i, word) = a word's time.
# ================================================================ 0. In this world, flowers grow where kind people walk.
t = 0.0; tk = W(0, 'where') - 0.06
clear(t); light(t, 'kindday'); doors(t); trail(t, 'gran', -11.6, 1.2, 6, 1.2, 4.4, 22, 'happy', per=(5, 8), size=1.02, spread=1.15, gait=0.8, seed=3, lag=0.16); fx(t + 0.02, 'pop'); fx(t + 0.3, 'grow'); fx(t + 0.62, 'pop'); fx(t + 0.95, 'pop'); stars(t, 1.5, [-11, 0.8, 2.0], 20, (2.5, 0.4, 0.8))
shot('S01 In this world, flowers grow (flowers burst out of every footstep)', t, cam([-5.6, 2.5, 9.2], [-12.6, 2.2, 1.2]), cam([1.0, 2.7, 9.4], [-5.9, 2.2, 1.2]), fov=(50, 50), ease='linear', **STR)
t = tk
clear(t); doors(t); petals(t, 1.6, [0, 7, 0], 26, (8, 2, 8))
for w_, x_, z_, f_, k_ in (('jog', 9, -2.6, 'happy', 1), ('mail', 14, 2.6, 'happy', 2), ('dino_pj', 4, 0.4, 'laugh', 4), ('bell', 20, -8.9, 'happy', 5), ('big', 24, 0.2, 'smile', 6), ('teach', 18, 8.9, 'happy', 7)): trail(t, w_, x_, z_, x_ - 9, z_, 3.6, 34, f_, per=(4, 6), spread=1.0, gait=0.8, seed=20 + k_, sun=0.03)
fx(t, 'chime'); fx(t + 0.1, 'sparkle')
shot('S01b where kind people walk (the whole street, a trail behind everybody)', t, cam([-12.0, 6.0, 1.4], [6, 2.6, 0]), cam([-17.0, 15.0, 1.6], [12, 0.0, 0]), fov=(58, 62), ease='out', **STR)

# ================================================================ 1. Help somebody, and a daisy pops up in your footstep.
t = S(1) - 0.05; tk = W(1, 'and') - 0.05; P0, P1 = [-6.25, 2.2, 8.3], [-6.25, 3.1, 8.3]
clear(t); doors(t); put(t, 'finn', -4.9, 8.8, 90, -1.2, 'sad', rHx=1.5, lHx=1.5, lSx=-0.5); put(t, 'omar', -7.7, 8.8, 270, 0, 'smile'); face(t + 0.25, 'finn', 'happy'); d_ = tk - t
for k_ in range(int(d_ * 30)): u_ = min(1, max(0, (k_ / 30 - 0.16) / 0.42)); u_ = u_ * u_ * (3 - 2 * u_); p_ = [P0[i] + (P1[i] - P0[i]) * u_ for i in range(3)]; act(t + k_ / 30, 'place', actor='finn', pos=[-4.9 + 0.1 * u_, 8.8], yaw=90, h=round(-1.2 * (1 - u_), 3), glide=True, step='actor'); AT['finn'] = (-4.9 + 0.1 * u_, 8.8, 90, -1.2 * (1 - u_), 0.8); act(t + k_ / 30, 'anim', actor='finn', name='pose', d=1 / 30, pose={'rHx': round(1.5 * (1 - u_), 3), 'lHx': round(1.5 * (1 - u_), 3)}, ramp=0.01, snap=True, cut=True, step='actor'); arm(t + k_ / 30, 'finn', 1, p_); arm(t + k_ / 30, 'omar', -1, p_)
fx(t + 0.12, 'whoosh'); fx(t + 0.55, 'step')
shot('S02 Help somebody, (a hand for the boy who fell)', t, cam([-5.2, 4.3, -3.4], [-6.3, 2.5, 8.8]), cam([-6.0, 4.1, -2.4], [-6.3, 2.8, 8.8]), fov=(46, 43), ease='drift', **STR)
t = tk; tp_ = W(1, 'pops') - 0.25
clear(t); doors(t); put(t, 'omar', -8.6, 8.9, 90, 0, 'happy'); walk(t, 'omar', -18, 8.9, 3.6); put(t, 'finn', -4.0, 9.4, 90, 0, 'happy', rSx=2.7); blo(t, [Fl.one('daisy', -9.0, 8.35, 1.65, t0=tp_, yaw=150)]); fx(tp_, 'pop'); fx(tp_ + 0.1, 'grow'); fx(tp_ + 0.7, 'ding'); stars(tp_ + 0.5, 1.0, [-9.0, 2.2, 8.2], 18, (0.7, 0.6, 0.5))
shot('S02b and a daisy pops up in your footstep', t, cam([-11.6, 1.7, 3.0], [-9.6, 1.5, 8.9]), cam([-10.0, 3.5, 4.4], [-8.95, 1.6, 8.5]), fov=(46, 40), ease='inout', **STR)

# ================================================================ 2. Share your lunch, and you get a tulip.
t = S(2) - 0.05; tk = W(2, 'and') - 0.05; M_ = [27.8, 3.0, 9.2]
clear(t); doors(t); sit(t, 'mei', -31.75, 10.95, 0, 2.0, 'happy', neckY=-0.5); sit(t, 'zuri', -28.25, 10.95, 0, 2.0, 'happy', neckY=0.5); pplace(t, 'lunch', [-30.0, 2.0, 11.2], yaw=8, scale=0.9); reachfor(t, 0.9, 'mei', 1, [-30.9, 2.9, 9.5], [-30.75, 3.05, 9.3]); reachfor(t, 0.9, 'zuri', -1, [-28.6, 2.6, 9.5], [-29.25, 3.05, 9.3]); PON.add('sw'); psteps(t, 'sw', 0.85, lambda u: ([-30.65 + 0.62 * min(1, u * 1.6), 3.3 + 0.1 * math.sin(u * 3), 9.15], 20, 62, 0), 0.72); fx(t + 0.1, 'rustle'); fx(t + 0.5, 'pop')
shot('S03 Share your lunch, (half of the sandwich)', t, cam([-29.2, 4.6, -2.4], [-30.0, 3.0, 10.6]), cam([-29.6, 4.4, -1.6], [-30.0, 3.0, 10.6]), fov=(48, 46), ease='drift', **STR)
t = tk; tp_ = W(2, 'get') - 0.3
clear(t); doors(t); sit(t, 'mei', -31.75, 10.95, 0, 2.0, 'shock', neckX=-0.35, rSx=1.2, rSz=-0.1, lSx=0.5); sit(t, 'zuri', -28.25, 10.95, 0, 2.0, 'laugh', neckY=0.5, rSx=1.0, lSx=0.6, lSz=0.05); pplace(t, 'lunch', [-30.0, 2.0, 11.2], yaw=8, scale=0.9); hold(t, 'sw', 'zuri', (0, -1.1, -0.2), (0, 0, 0), 0.7); blo(t, [Fl.one('tulip', -30.5, 8.2, 1.6, t0=tp_, yaw=200, color=[232, 46, 62])]); fx(tp_, 'pop'); fx(tp_ + 0.08, 'grow'); fx(tp_ + 0.6, 'ding'); stars(tp_ + 0.4, 0.9, [-30.5, 2.2, 8.0], 18, (0.6, 0.7, 0.5))
shot('S03b and you get a tulip (right at her feet)', t, cam([-28.8, 2.4, 1.0], [-30.2, 2.3, 9.4]), cam([-29.5, 2.8, 2.0], [-30.4, 2.5, 9.4]), fov=(48, 44), ease='in', **STR)

# ================================================================ 3. Save a life, and a sunflower taller than a bus grows right behind you.
t = S(3) - 0.05; tk = W(3, 'and') - 0.05; d_ = tk - t
clear(t); doors(t); put(t, 'dino_pj', 1.6, -1.6, 250, 0, 'scared', rSx=0.5, lSx=0.5); put(t, 'mail', 1.6, 4.2, 0, 0, 'shock', rSx=1.35, lSx=1.35)
for k_ in range(round(d_ * 30)):
    u_ = k_ / 30; g_ = min(1, u_ / 0.26); b_ = min(1, max(0, (u_ - 0.3) / 0.42)); z_ = 4.2 - 3.95 * g_ + 5.0 * b_; act(t + u_, 'place', actor='mail', pos=[1.6, round(z_, 3)], yaw=0, h=0, glide=True, step='actor'); act(t + u_, 'place', actor='dino_pj', pos=[1.6, round(-1.6 + 5.0 * b_, 3)], yaw=250, h=round(0.5 * math.sin(3.14 * b_), 3), glide=True, step='actor')
pplace(t, 'bus', [40, 0.62, -2.0], yaw=90); pmove(t, 'bus', [17.0, 0.62, -2.0], d_ + 0.15); fx(t, 'bus'); fx(t + 0.1, 'squeak'); fx(t + 0.28, 'whoosh'); fx(t + 0.3, 'gasp'); kick(t + 0.35, 0.2, 0.5)
shot('S04 Save a life, (the mailman pulls the little one away from the bus)', t, cam([-8.6, 3.0, -5.2], [3.6, 3.3, 1.0]), cam([-7.8, 2.8, -5.0], [3.0, 3.1, 3.0]), fov=(56, 54), ease='drift', **STR)
t = tk; tb_ = W(3, 'grows') - 0.1; SUN_ = lambda t0: [Fl.one('sunflower', -2.9, 2.4, 3.15, yaw=130, t0=t0)]
clear(t); doors(t); pplace(t, 'bus', [9.5, 0.62, -2.0], yaw=90); blo(t, SUN_(t + 0.08)); put(t, 'mail', -6.3, -0.4, 200, 0, 'shock', neckX=0.35); fx(t + 0.05, 'pop'); fx(t + 0.1, 'grow'); fx(t + 0.5, 'riser'); kick(t + 0.1, 0.08, 1.0); burst(t + 0.1, [-2.9, 0.4, 2.4], 20, 3.0, 2.0, cols=[[0.5, 0.36, 0.24], [0.4, 0.3, 0.2], [0.45, 0.7, 0.3]])
shot('S04b and a sunflower taller than a bus (it shoots up past the roof)', t, cam([-10.6, 1.3, 9.0], [-3.2, 1.6, 2.0]), cam([-11.2, 1.7, 9.8], [-2.6, 8.4, 1.6]), fov=(58, 62), ease='inout', **STR)
t = tb_
clear(t); doors(t); pplace(t, 'bus', [9.5, 0.62, -2.0], yaw=90); blo(t, SUN_(None) + Fl.meadow([-5.2, -1.2, 0.4, 4.4], 18, seed=5, size=0.8, t0=t + 0.05)); put(t, 'mail', -5.6, 1.4, 112, 0, 'confused'); move(t + 0.1, 'mail', 0.9, 0.2, neckY=0.9, neckX=0.25); face(t + 0.4, 'mail', 'happy'); put(t, 'dino_pj', -7.6, 2.9, 130, 0, 'laugh'); cheer(t + 0.1, 1.2, 'dino_pj'); fx(t + 0.1, 'cheer'); fx(t + 0.3, 'sparkle'); petals(t, 1.5, [-4, 9, 2], 20, (4, 1, 3))
shot('S04c grows right behind you', t, cam([-15.0, 4.6, 9.4], [0.4, 6.4, -1.8]), cam([-16.2, 5.4, 8.8], [0.4, 7.0, -1.8]), fov=(66, 68), ease='drift', **STR)

# ================================================================ 4. So everybody can see how kind you are.
t = S(4) - 0.06
clear(t); doors(t); trail(t, 'big', 27.6, -9.0, 20.5, -9.0, 3.4, 18, 'happy', per=(6, 9), spread=1.3, gait=0.9, seed=31, sun=0.05, size=0.88); move(t + 0.3, 'big', 1.8, 0.2, rSx=2.8); put(t, 'gran', 15.8, -11.4, 252, 0, 'happy', rSx=1.3, lSx=1.3); put(t, 'ida', 15.0, -4.4, 290, 0, 'laugh'); cheer(t + 0.2, 1.9, 'ida'); put(t, 'jog', 13.2, -8.6, 270, 0, 'happy', rSx=1.5); fx(t, 'cheer'); fx(t + 0.2, 'pop'); fx(t + 0.6, 'pop'); fx(t + 1.0, 'pop')
shot('S05 So everybody can see how kind you are (his trail, and the neighbours clap)', t, cam([39.6, 2.0, -7.0], [25, 2.4, -9.0]), cam([40.6, 8.4, -5.6], [20, 1.8, -9.0]), fov=(50, 52), ease='inout', **STR)

# ================================================================ 5. Mrs Bell from the bakery leaves a whole garden on her way to work.
t = S(5) - 0.05; tk = W(5, 'leaves') - 0.05
clear(t); doors(t); put(t, 'bell', 17.0, 8.3, 14, 0, 'happy', lSx=0.3); anim(t + 0.05, 'bell', 'wave', 1.0); blo(t, Fl.steps([(21.4, 12.4), (19.4, 10.2), (17.4, 9.4)], per=(6, 8), size=0.8, spread=1.1, seed=3)); fx(t, 'shopbell')
shot('S06 Mrs Bell from the bakery', t, cam([19.8, 4.9, -2.6], [15.6, 5.2, 13.6]), cam([19.0, 4.7, -1.2], [15.8, 5.0, 13.6]), fov=(56, 52), ease='drift', **STR)
t = tk
clear(t); doors(t); trail(t, 'bell', 32.0, -9.2, 22.0, -9.2, 3.4, 26, 'happy', per=(9, 12), spread=1.9, gait=0.9, seed=41, sun=0.06, size=0.95); petals(t, 2.0, [34, 5, -9], 22, (6, 2, 3)); ps(t, 2.2, 'moths', [34, 3.6, -8.6], n=7, orbit=1.2, box=[3, 0.8, 1.6], cols=[[1, 0.8, 0.3], [0.6, 0.8, 1], [1, 0.6, 0.8]], size=[0.28, 0.28])
for k_ in range(6): fx(t + 0.3 * k_, 'pop')
shot('S06b leaves a whole garden on her way to work', t, cam([21.4, 5.4, -4.4], A('bell', 2.6)), cam([13.0, 6.2, -3.2], A('bell', 2.6)), fov=(50, 52), ease='linear', **STR)

# ================================================================ 6. My teacher needs a lawn mower to get home.
t = S(6) - 0.05; V_ = 3.0; X0_ = -20.6; d_ = S(7) - 0.05 - t
clear(t); doors(t); put(t, 'teach', X0_, 4.6, 90, 0, 'laugh', rSx=1.15, lSx=1.15); glide(t, d_, 'teach', lambda u: (X0_ - V_ * d_ * u, 4.6, 90, 0)); gait(t, d_, 'teach', 6.0, 0.5); psteps(t, 'mow', d_, lambda u: ([X0_ - 3.58 - V_ * d_ * u, 0.2 + 0.025 * math.sin(u * 60), 4.65], 90, 0, 0), 1.0)
blo(t, Fl.steps([(4, 4.6), (X0_ - V_ * d_, 4.6)], t - (4 - X0_) / V_, V_, per=(6, 8), size=0.85, spread=1.3, gait=0.9, seed=6, sun=0.03)); F_ = Fl.meadow([-34.5, X0_ - 5.2, 2.8, 6.6], 90, seed=8, size=0.7)
for b_ in F_: b_[8] = round(t + (X0_ - 4.5 - b_[0]) / V_, 3)
blo(t, F_)
for k_ in range(6): tt_ = t + 0.28 * k_; burst(tt_, [X0_ - 4.3 - V_ * 0.28 * k_, 0.7, 4.65], 16, 3.6, 2.2); fx(tt_, 'rustle')
fx(t, 'rattle'); fx(t + 0.8, 'rattle'); fx(t + 0.3, 'laugh')
shot('S07 My teacher needs a lawn mower to get home', t, cam([-33.4, 5.0, 9.6], [-22.4, 2.9, 4.4]), cam([-38.0, 4.8, 9.2], [-27.6, 2.9, 4.4]), fov=(58, 56), ease='linear', **STR)

# ================================================================ 7. And me?
t = S(7) - 0.05
clear(t); doors(t); put(t, 'ren', -15.4, -9.6, 232, 0, 'neutral'); turn(t + 0.05, 'ren', 184, 0.3); face(t + 0.3, 'ren', 'confused'); move(t + 0.3, 'ren', 1.0, 0.12, rSx=0.5, lSx=0.5, rSz=0.55, lSz=-0.55); fx(t, 'silence'); fx(t + 0.32, 'pop')
shot('S08 And me? (not one flower round him)', t, cam([-14.6, 4.9, -1.0], [-15.4, 3.7, -9.6]), cam([-14.8, 4.8, -2.4], [-15.4, 3.9, -9.6]), fov=(44, 40), ease='out', **STR)

# ================================================================ 8-9. Every morning, I find one flower on my doorstep. One.
t = S(8) - 0.05; tk = W(8, 'one') - 0.06
clear(t); light(t, 'kindmorn'); doors(t, ren=280); pplace(t, 'fd', [-15.1, 0.8, -17.2], yaw=205, pitch=-84); put(t, 'ren', -16.6, -19.9, 180, 0.4, 'sleep'); walk(t, 'ren', -16.6, -19.2, 2.2, h=0.4); move(t + 0.15, 'ren', 0.55, 0.15, rSx=2.8, lSx=2.8, rSz=0.05, lSz=-0.05, neckX=0.2); face(t + 0.5, 'ren', 'neutral'); move(t + 0.72, 'ren', 2, 0.15, neckX=-0.4); fx(t, 'creak'); fx(t + 0.2, 'chime')
shot('S09 Every morning, I find (the door opens, he stretches)', t, cam([-12.0, 4.6, -8.8], [-16.0, 3.6, -19.4]), cam([-12.8, 4.4, -10.0], [-16.0, 3.5, -19.4]), fov=(50, 46), ease='drift', **STR)
t = tk
put(t, 'ren', -16.6, -19.3, 181, 0.4, 'confused', neckX=-0.45); fx(t, 'ding'); stars(t, 1.4, [-15.3, 1.2, -17.0], 14, (0.6, 0.4, 0.4)); move(t + 0.7, 'ren', 2, 0.35, leanX=-0.35, rSx=0.9, neckX=-0.4)
shot('S09b one flower on my doorstep (one daisy)', t, cam([-13.4, 3.4, -11.6], [-15.8, 2.2, -18.0]), cam([-14.2, 1.9, -13.4], [-15.3, 1.2, -17.6]), fov=(48, 42), ease='inout', **STR)
t = S(9) - 0.05
clear(t); doors(t, ren=280); put(t, 'ren', -16.6, -18.9, 180, 0.4, 'sad', rSx=1.55, rSz=0.02, neckX=-0.12, neckY=0.3); hold(t, 'fd', 'ren', (0, -0.95, -0.35), (-95, 0, 0), 0.9); fx(t, 'thunk'); lit(t, 'soft', [-15.0, 5.0, -14.6])
shot('S10 One. (he holds it up)', t, cam([-16.9, 5.0, -9.8], [-17.4, 4.4, -18.9]), cam([-16.9, 5.0, -10.6], [-17.4, 4.5, -18.9]), fov=(48, 46), ease='out', **STR)

# ================================================================ 10. At school they count them on Fridays, and I always come last.
t = S(10) - 0.05; tk = W(10, 'and') - 0.05; tl_ = W(10, 'last') - 0.28
def klass(t, chart='ch', ren='sad', **p):
    for w_, x_, z_, f_, q_ in (('zuri', 54, -5.6, 'laugh', dict(rSx=2.7, lSx=2.7)), ('mei', 66, -5.6, 'happy', {}), ('omar', 54, -0.6, 'happy', dict(lSx=2.5)), ('ida', 66, -0.6, 'smile', {}), ('tim', 60, -0.6, 'happy', dict(rSx=2.6))): sit(t, w_, x_, z_, 180, 1.84, f_, **q_)
    pplace(t, chart, CHART, yaw=0); sit(t, 'ren', 60, -5.6, 180, 1.84, ren, **{**dict(neckX=-0.2), **p})
clear(t); light(t, 'kindclass'); klass(t); put(t, 'teach', 56.1, 8.0, 352, 0, 'happy', rSx=0.4, lSx=0.3)
for k_ in range(4): move(t + 0.15 + 0.36 * k_, 'teach', 0.36, 0.1, rSx=1.3, rSz=0.95 - 0.12 * (k_ % 2)); fx(t + 0.2 + 0.36 * k_, 'ding')
fx(t, 'bell')
shot('S11 At school they count them on Fridays (Flower Friday)', t, cam([62.6, 7.4, -9.2], [58.9, 4.9, 6.4]), cam([62.0, 7.0, -7.6], [58.9, 5.2, 7.0]), fov=(64, 58), ease='drift', **INS)
t = tk; d_ = tl_ - t
clear(t); klass(t); fx(t, 'whoosh'); fx(t + d_ * 0.75, 'thunk')
shot('S11b and I always come (down the chart: 41, 38, 35 ... Ren 1)', t, cam([58.6, 7.2, 4.4], [58.5, 7.4, 9.7]), cam([61.4, 4.8, 5.0], [61.75, 4.68, 9.7]), fov=(42, 40), ease='inout', **INS)
t = tl_
clear(t); sit(t, 'ren', 60, -5.6, 180, 1.84, 'sad', neckX=-0.2, neckY=0.3, rSx=1.6, rSz=-0.1); hold(t, 'fd', 'ren', (0, -0.95, -0.35), (-95, 0, 0), 0.8); sit(t, 'zuri', 54, -5.6, 180, 1.84, 'laugh', rSx=2.7, lSx=2.7); sit(t, 'mei', 66, -5.6, 180, 1.84, 'laugh', neckY=0.6); fx(t, 'womp')
shot('S11c last (his one daisy)', t, cam([59.6, 5.2, 3.2], [59.3, 3.5, -5.6]), cam([59.5, 5.0, 2.4], [59.3, 3.6, -5.6]), fov=(44, 41), ease='drift', **INS)

# ================================================================ 11-13. But nobody was worse than Mr Moss. He lived at the end of our street, and behind him, there was nothing. Not even a weed.
t = S(11) - 0.05
clear(t); light(t, 'kindday'); grade(t, 'tense'); doors(t, sign=-5.2); put(t, 'moss', 72.0, 0.0, 92, 0, 'angry', rSx=0.12, lSx=0.1, neckX=-0.1); fx(t, 'rumble'); fx(W(11, 'Mr') - 0.05, 'sting'); move(W(11, 'Mr') - 0.1, 'moss', 2, 0.2, neckX=-0.02); petals(t, 1.8, [66, 6, 0], 8, (3, 1, 3), cols=[[0.42, 0.36, 0.26], [0.3, 0.26, 0.2]])
shot('S12 But nobody was worse than Mr Moss (from his boots up to his eyebrows)', t, cam([62.6, 1.6, 1.6], [72.0, 2.4, 0.0]), cam([65.6, 3.9, 0.9], [72.0, 5.1, 0.0]), fov=(48, 36), ease='inout', **STR)
t = S(12) - 0.05; tk = W(12, 'and') - 0.05
clear(t); doors(t, sign=-5.2); fx(t, 'whoosh'); fx(t + 0.9, 'creak')
shot('S13 He lived at the end of our street, (down the street to the crooked house)', t, cam([-26, 13.0, 3.0], [40, 3, 0]), cam([47, 6.6, 1.4], [80, 6.0, 0]), fov=(60, 54), ease='inout', **STR)
t = tk
clear(t); doors(t, sign=-5.2); put(t, 'moss', 33.0, 2.6, 270, 0, 'angry'); walk(t, 'moss', 42, 2.6, 2.7); trail(t, 'gran', 38.0, -3.4, 28, -3.4, 2.6, 16, 'scared', per=(5, 7), spread=1.0, gait=0.8, seed=51); fx(t, 'step'); fx(t + 0.5, 'step'); fx(t + 1.0, 'step'); fx(t + 0.2, 'wind')
shot('S13b and behind him, there was nothing (her side blooms, his side is bare)', t, cam([20.0, 3.2, 1.0], [33.5, 2.6, 0.5]), cam([24.0, 2.6, 1.0], [38.0, 2.5, 0.6]), fov=(54, 52), ease='linear', **STR)
t = S(13) - 0.05
clear(t); doors(t); put(t, 'moss', 39.3, 1.6, 270, 0, 'angry'); walk(t, 'moss', 50, 1.6, 3.6); fx(t, 'stomp'); fx(t + 0.45, 'stomp'); ps(t + 0.1, 0.9, 'puff', [37.4, 0.3, 1.6], n=10, cols=[[0.7, 0.66, 0.58]], op=0.4); ps(t, 1.4, 'leaves', [34.6, 0.5, 1.4], n=3, box=[1.2, 0.2, 0.6], vel=[2.4, 0.1, 0], cols=[[0.5, 0.38, 0.22]])
shot('S14 Not even a weed (bare road behind the muddy boots)', t, cam([30.0, 2.2, 3.6], [38.0, 1.2, 1.4]), cam([30.8, 1.9, 3.2], [37.0, 0.1, 1.4]), fov=(44, 42), ease='drift', **STR)

# ================================================================ 14-15. "Get off my grass!" he yelled at everyone.
t = S(14) - 0.05
clear(t); doors(t, sign=-5.2); put(t, 'moss', 69.6, 0.2, 92, 0, 'angry', rSx=2.7, lSx=2.6, rSz=0.2, lSz=-0.2, leanX=-0.12); talk(t + 0.04, 'moss', E(14) - t - 0.05)
for k_ in range(6): move(t + 0.25 * k_, 'moss', 0.25, 0.07, rSx=2.7 - 0.35 * (k_ % 2), lSx=2.4 + 0.3 * (k_ % 2), leanX=-0.14 - 0.05 * (k_ % 2), rSz=0.2, lSz=-0.2)
kick(t + 0.02, 0.22, 0.6); kick(W(14, 'grass') - 0.02, 0.26, 0.6); fx(t, 'stomp'); fx(t + 0.05, 'flutter')
shot('S15 "Get off my grass!"', t, cam([62.4, 3.3, 1.0], [69.6, 4.9, 0.1]), cam([63.6, 3.5, 0.9], [69.6, 5.1, 0.1]), fov=(56, 46), ease='out', **STR)
t = S(15) - 0.05; d_ = S(16) - 0.05 - t
clear(t); doors(t, sign=-5.2); put(t, 'moss', 69.6, 0.2, 92, 0, 'angry', rSx=2.6, lSx=2.9)
for k_, (w_, x_, z_, f_) in enumerate((('tim', 58.0, 2.5, 'scared'), ('ren', 58.6, -1.9, 'scared'), ('dino_pj', 53.6, 0.3, 'cry'))): put(t, w_, x_, z_, 90, 0, f_); run(t, d_, w_, (lambda x, z: lambda u: (x - 8.4 * d_ * u, z, 90, 0.1 * abs(math.sin(u * 9 + z))))(x_, z_), 12 + k_, arms=False); move(t, w_, 1.4, 0.05, rSx=2.5, lSx=2.5)
fx(t, 'scream'); fx(t + 0.1, 'step'); fx(t + 0.3, 'step'); fx(t + 0.5, 'step')
shot('S16 he yelled at everyone (they run for it)', t, cam([45.8, 5.6, 1.0], [66.0, 3.2, 0.1]), cam([40.4, 5.0, 1.0], [62.0, 3.1, 0.1]), fov=(54, 52), ease='linear', **STR)

# ================================================================ 16. And every single night, he walked out with a big black sack, and came back before sunrise.
t = S(16) - 0.05; tk = W(16, 'he') - 0.05; tb_ = W(16, 'and', 0 if False else 1) - 0.05
clear(t); light(t, 'kindnight'); grade(t, 'auto'); doors(t, moss=180, sign=-5.2, lit_=True); put(t, 'moss', 77.3, 0.0, 90, 0.43, 'angry', lSx=0.1); slung(t, 'moss'); fx(t, 'creak'); fx(t + 0.2, 'hoot'); walk(t + 0.5, 'moss', 75.9, 0.0, 2.2, h=0.43)
shot('S17 And every single night, (a door opens at the end of the street)', t, cam([56.0, 4.2, 2.0], [78.0, 4.8, -0.3]), cam([58.8, 4.2, 1.6], [78.0, 4.7, -0.2]), fov=(44, 40), ease='drift', **STR)
t = tk
clear(t); doors(t, moss=90); put(t, 'moss', 49.0, -3.2, 90, 0, 'angry', lSx=0.1); slung(t, 'moss'); walk(t, 'moss', 42.0, -3.2, 2.8); lit(t, 'moon', [40, 6, 1]); fx(t, 'step'); fx(t + 0.5, 'step'); fx(t + 1.0, 'step'); fx(t + 1.5, 'step'); petals(t + 0.7, 1.4, [47.6, 3.0, -2.8], 2, (0.2, 0.2, 0.2), (0.1, -1.2, 0), life=[1.3, 1.5])
shot('S17b he walked out with a big black sack, (under the street lamp)', t, cam([37.4, 2.7, -6.3], A('moss', 3.7)), cam([32.4, 2.5, -6.6], A('moss', 3.7)), fov=(52, 52), ease='linear', **STR)
t = tb_
clear(t); light(t, 'kinddawn'); doors(t, moss=90); put(t, 'moss', 53.0, 1.0, 270, 0, 'neutral', leanX=-0.1); slung(t, 'moss'); walk(t, 'moss', 60, 1.0, 2.4); fx(t, 'chime'); fx(t + 0.3, 'step'); fx(t + 0.9, 'step')
shot('S17c and came back before sunrise', t, cam([40.6, 3.0, 4.4], [62.0, 5.0, 0.4]), cam([41.4, 3.4, 4.0], [64.0, 5.2, 0.4]), fov=(46, 44), ease='drift', **STR)

# ================================================================ 17. My friend Tim said he steals cats.
t = S(17) - 0.05; tk = W(17, 'he') - 0.06
clear(t); light(t, 'kindday'); doors(t); put(t, 'tim', -5.55, 8.8, 318, 0, 'scared', neckY=0.3); put(t, 'ren', -2.0, 8.8, 40, 0, 'shock', neckY=-0.3); move(t + 0.05, 'tim', 2, 0.15, rSx=2.35, rSz=-0.15, lSx=0.3, leanX=-0.05); talk(t + 0.05, 'tim', tk - t); fx(t, 'rustle')
shot('S18 My friend Tim said (a secret, with a cat on his shirt)', t, cam([-4.2, 4.9, -2.2], [-3.8, 3.4, 8.8]), cam([-4.1, 4.7, -1.8], [-3.8, 3.5, 8.8]), fov=(50, 48), ease='drift', **STR)
t = tk
clear(t); light(t, 'kindnight'); grade(t, 'ember'); doors(t); put(t, 'moss', 31.4, 0.6, 96, 0, 'smug', rSx=1.2, lSx=1.2, rSz=0.25, lSz=-0.25); pplace(t, 'se', [28.4, 0.2, 0.8], yaw=0, scale=1.2); [psteps(t, c_, 1.0, (lambda x, z, yw, ph: lambda u: ([x, 1.35 + 0.16 * math.sin(u * 14 + ph), z], yw, 0, 0))(x_, z_, yw_, ph_), 0.95) for c_, x_, z_, yw_, ph_ in (('c1', 27.9, 0.25, 70, 0), ('c2', 28.2, 1.3, 105, 2))]; fx(t, 'sting'); fx(t + 0.1, 'rattle'); lit(t, 'moon', [24, 5, 3]); [move(t + 0.2 * k_, 'moss', 0.2, 0.06, leanX=-0.05 - 0.08 * (k_ % 2), rSx=1.2, lSx=1.2, rSz=0.25, lSz=-0.25) for k_ in range(5)]
shot('S18b he steals cats (what Tim imagines)', t, cam([20.6, 3.4, 2.6], [29.6, 3.4, 0.6]), cam([22.0, 3.3, 2.1], [29.6, 3.5, 0.6]), fov=(50, 46), ease='in', **STR)

# ================================================================ 18-21. So the town made a list. Mr Moss had to leave by Sunday. Everybody signed it. I signed it too.
def mob(t):
    for w_, x_, z_, y_, f_ in (('tim', 3.2, -0.1, 100, 'angry'), ('big', 5.4, -2.6, 90, 'angry'), ('gran', 3.8, -6.2, 84, 'serious'), ('mail', 6.8, -5.8, 88, 'serious'), ('teach', 7.0, 0.6, 94, 'serious'), ('jog', 9.6, -2.9, 90, 'angry')): put(t, w_, x_, z_, y_, 0, f_)
t = S(18) - 0.05
clear(t); light(t, 'kindday'); grade(t, 'auto'); doors(t); mob(t); put(t, 'bell', 1.2, -3.2, 92, 0, 'serious', rSx=1.15, lSx=1.15); pplace(t, 'lst', [-0.62, 2.9, -3.2], yaw=90, scale=1.1); pmove(t, 'lst', [-0.62, 3.35, -3.2], 0.2); [cheer(t + 0.05 * k_, 1.2, w_) for k_, w_ in enumerate(('tim', 'big'))]; fx(t, 'thud'); fx(t + 0.1, 'yell')
shot('S19 So the town made a list', t, cam([-8.8, 5.6, -2.4], [3.4, 4.0, -3.0]), cam([-7.0, 5.3, -2.8], [3.4, 4.1, -3.1]), fov=(58, 54), ease='out', **STR)
t = S(19) - 0.05
fx(t, 'whoosh'); fx(W(19, 'Sunday') - 0.04, 'thud'); kick(W(19, 'Sunday') - 0.02, 0.1, 0.3)
shot('S20 Mr Moss had to leave by Sunday (MR MOSS MUST GO)', t, cam([-5.4, 4.5, -3.0], [-0.6, 3.75, -3.2]), cam([-3.9, 4.1, -3.15], [-0.6, 3.95, -3.2]), fov=(44, 41), ease='inout', **STR)
t = S(20) - 0.05; d_ = S(21) - 0.05 - t
clear(t); doors(t); put(t, 'bell', 0.0, -3.2, 180, 0, 'serious', rSx=1.2, lSx=1.2); pplace(t, 'lst', [0.0, 3.3, -1.45], yaw=180, scale=1.1, pitch=20)
for k_, (w_, x_, f_) in enumerate((('mail', 0.0, 'serious'), ('gran', 3.4, 'angry'), ('big', 6.9, 'serious'), ('teach', 10.4, 'serious'))): put(t, w_, x_, 1.5 if k_ == 0 else 1.7, 0 if k_ == 0 else 90 - 0, 0, f_)
for k_ in range(round(d_ * 30)): H_ = arm(t + k_ / 30, 'mail', 1, [0.35 + 0.16 * math.sin(k_ * 0.9), 3.35 + 0.05 * math.sin(k_ * 1.7), -0.2]); act(t + k_ / 30, 'place', prop='pen', pos=[H_[0] - 0.05, H_[1] + 0.05, H_[2] - 0.95], yaw=20, pitch=-35, roll=0, scale=0.8, step='prop')
PON.add('pen'); act(t, 'show', prop='pen'); fx(t, 'scratch'); fx(t + 0.45, 'scratch')
shot('S21 Everybody signed it (a long line)', t, cam([-7.2, 5.5, -2.6], [1.6, 3.5, 0.2]), cam([-6.6, 5.3, -2.2], [2.2, 3.5, 0.3]), fov=(54, 52), ease='drift', **STR)
t = S(21) - 0.05; d_ = S(22) - 0.06 - t
clear(t); doors(t); put(t, 'bell', 0.0, -3.2, 180, 0, 'serious', rSx=1.2, lSx=1.2); pplace(t, 'lst', [0.0, 3.3, -1.45], yaw=180, scale=1.1, pitch=20); put(t, 'ren', 0.2, 1.3, 0, 0, 'sad', neckX=-0.3)
for k_ in range(round(d_ * 30)): H_ = arm(t + k_ / 30, 'ren', 1, [0.5 + 0.12 * math.sin(k_ * 0.8) * (k_ < 16), 3.3, -0.3]); act(t + k_ / 30, 'place', prop='pen', pos=[H_[0] - 0.05, H_[1] + 0.05, H_[2] - 0.95], yaw=20, pitch=-35, roll=0, scale=0.8, step='prop')
PON.add('pen'); act(t, 'show', prop='pen'); fx(t, 'scratch'); fx(t + 0.55, 'thunk'); move(t + 0.55, 'ren', 2, 0.25, neckX=-0.05, neckY=0.35)
shot('S22 I signed it too (he cannot look at it)', t, cam([-4.8, 5.0, -3.0], [0.1, 3.8, 0.0]), cam([-4.3, 4.9, -2.7], [0.1, 3.95, 0.3]), fov=(54, 50), ease='in', **STR)

# ================================================================ 22-23. That night, I couldn't sleep. I looked out of my window, and I saw flowers.
t = S(22) - 0.06
clear(t); light(t, 'kindbed'); grade(t, 'auto'); sit(t, 'ren_slip', -2.3, -1.0, 270, 2.25, 'confused', neckX=-0.15, rSx=0.2, lSx=0.2); face(t, 'ren_slip', 'sad'); shake(t + 0.5, 'ren_slip', 0.6, 'neckY', 0.2, 0, 5); fx(t, 'tick'); fx(t + 0.5, 'tick'); fx(t + 1.0, 'tick')
shot("S23 That night, I couldn't sleep", t, cam([4.7, 6.3, 4.7], [-1.8, 3.1, -1.3]), cam([3.8, 5.8, 3.7], [-1.8, 3.2, -1.2]), fov=(60, 56), ease='drift', **INS)
t = S(23) - 0.02; tk = W(23, 'and') - 0.05
clear(t); put(t, 'ren_slip', -0.95, 4.0, 180, 0, 'confused', rSx=1.0, lSx=1.0, rSz=-0.1, lSz=0.1); walk(t, 'ren_slip', -0.95, 4.8, 3.4); lit(t, 'moon', [-3.0, 7.4, 14.6]); face(tk - 0.25, 'ren_slip', 'shock'); fx(tk - 0.25, 'gasp'); fx(t, 'curtain')
shot('S24 I looked out of my window, (his face behind the glass)', t, cam([0.4, 5.4, 16.0], [-0.6, 5.3, 5.4]), cam([-0.7, 5.0, 12.4], [-0.95, 4.85, 5.2]), fov=(40, 36), ease='in', **INS)
t = tk
clear(t); light(t, 'kindnight'); doors(t); night(t); fx(t, 'magic'); stars(t, 2.0, [-13, 1.2, -9], 40, (7, 0.8, 3))
shot('S24b and I saw flowers (down there, along the sidewalk)', t, cam([-23.0, 11.6, -16.0], [-9.0, 0.6, -8.6]), cam([-21.4, 9.8, -14.6], [-6.0, 0.6, -8.0]), fov=(54, 48), ease='in', **STR)

# ================================================================ 24-26. Not one. Hundreds. Roses, tulips, sunflowers, all the way down the road.
t = S(24) - 0.05
clear(t); doors(t); blo(t, [Fl.one('daisy', -4.0, -8.6, 1.5, yaw=150)]); fx(t, 'silence'); fx(t + 0.1, 'ding'); stars(t, 0.9, [-4, 2, -8.4], 12, (0.6, 0.6, 0.4)); lit(t, 'gold', [-4.6, 4.0, -5.4])
shot('S25 Not one. (one daisy in the moonlight)', t, cam([-6.2, 2.0, -4.6], [-3.95, 1.55, -8.6]), cam([-5.9, 2.0, -5.0], [-3.95, 1.6, -8.6]), fov=(40, 38), ease='drift', **STR)
t = S(25) - 0.05
clear(t); doors(t); blo(t, [Fl.one('daisy', -4.0, -8.6, 1.5, yaw=150)]); night(t); fx(t, 'sparkle'); fx(t + 0.02, 'riser'); stars(t, 1.0, [2, 1.4, -8.6], 50, (10, 1, 2))
shot('S26 Hundreds. (back, and up)', t, cam([-6.6, 2.0, -4.8], [-2.0, 1.6, -8.6]), cam([-15.6, 7.0, -4.4], [14, 1.0, -6.6]), fov=(46, 60), ease='out', **STR)
for w_, k_, sz_, hh_, d0_, nm_ in (('Roses', 'rose', 1.3, 2.0, 3.9, 'a'), ('tulips', 'tulip', 1.25, 1.7, 3.7, 'b'), ('sunflowers', 'sunflower', 1.0, 3.3, 4.6, 'c')):
    t = W(26, w_) - 0.05; clear(t); doors(t); x_ = {'a': -2, 'b': 4, 'c': 20}[nm_]; blo(t, [Fl.one(k_, x_, -8.6, sz_, yaw=160)] + [b for b in Fl.meadow([x_ - 4, x_ + 9, -11.4, -6.9], 70, kinds=[k_, k_, k_, 'daisy', 'forget'], seed=60 + x_, size=0.8) if math.hypot(b[0] - x_, b[2] + 8.6) > 1.5 and not (b[0] < x_ + 0.3 and b[2] > -8.6)]); fx(t, 'pop'); stars(t, 0.8, [x_, hh_, -8.4], 14, (1, 0.7, 0.5)); lit(t, 'gold', [x_ - 1.4, hh_ + 2, -5.0])
    shot(f'S27{nm_} {w_},', t, cam([x_ - 1.9, hh_ + 0.5, -8.6 + d0_], [x_ + 0.1, hh_ - 0.15, -8.6]), cam([x_ - 1.2, hh_ + 0.4, -8.6 + d0_ * 0.86], [x_ + 0.1, hh_ - 0.1, -8.6]), fov=(44, 42), ease='drift', **STR)
t = W(26, 'all') - 0.05
clear(t); doors(t, moss=180, sign=-5.2, lit_=True); night(t); fx(t, 'whoosh'); fx(t + 0.6, 'chime'); petals(t, 1.6, [40, 4, 0], 26, (20, 1.5, 3))
shot('S27d all the way down the road (to the one lit door)', t, cam([6, 4.6, -5.4], [30, 2.0, -1.6]), cam([52, 4.4, 2.0], [79, 4.2, 0]), fov=(60, 50), ease='inout', **STR)

# ================================================================ 27-28. I followed them in my slippers, and they stopped at one door. His.
t = S(27) - 0.05; tk = W(27, 'and') - 0.05
clear(t); doors(t); night(t); put(t, 'ren_slip', 23.0, 1.0, 260, 0, 'neutral'); walk(t, 'ren_slip', 32.0, 3.4, 3.8); [fx(t + 0.3 * k_, 'step') for k_ in range(4)]
shot('S28 I followed them in my slippers, (two grinning sharks)', t, cam([28.4, 3.1, 4.9], A('ren_slip', 0.35)), cam([34.2, 3.3, 7.0], A('ren_slip', 0.4)), fov=(42, 44), ease='linear', **STR)
t = tk
clear(t); doors(t, moss=180, sign=-5.2, lit_=True); night(t); put(t, 'ren_slip', 60.0, 2.6, 274, 0, 'shock', rSx=0.15, lSx=0.15); walk(t, 'ren_slip', 63.4, 2.4, 3.2); fx(W(27, 'stopped'), 'silence'); fx(W(27, 'one') - 0.04, 'thunk')
shot('S28b and they stopped at one door', t, cam([51.4, 5.4, 3.6], [79.0, 4.0, -0.4]), cam([55.0, 5.0, 2.8], [80.0, 4.3, -0.6]), fov=(56, 48), ease='in', **STR)
t = S(28) - 0.05
clear(t); doors(t, moss=180, sign=-3.5, lit_=True); night(t); fx(t, 'thud'); fx(t + 0.05, 'heartbeat'); kick(t, 0.08, 0.3)
shot('S29 His. (GET OFF MY GRASS, and behind it the light)', t, cam([61.4, 3.9, 0.6], [76.0, 4.1, -3.2]), cam([62.4, 3.9, 0.5], [76.0, 4.1, -3.2]), fov=(62, 60), ease='in', **STR)

# ================================================================ 29-32. Mr Moss was sitting on the floor, too sick to stand. The black sack was next to him. And it wasn't full of cats. It was full of flowers.
MX, MZ = 131.9, 1.5
def msit(t, f='tired', **p): sit(t, 'moss_sick', MX, MZ, 36, 0.3, f, **{**dict(neckX=-0.15, rSx=0.15, lSx=0.15, rSz=0.25, lSz=-0.25), **p})
t = S(29) - 0.05; tk = W(29, 'too') - 0.05
clear(t); light(t, 'mossroom'); room(t, door=270); msit(t, 'sad'); put(t, 'ren_slip', 125.9, -3.6, 200, 0, 'shock'); walk(t, 'ren_slip', 126.2, -2.2, 1.6); fx(t, 'creak'); fx(t + 0.3, 'step')
shot('S30 Mr Moss was sitting on the floor, (past Ren, into the room)', t, cam([125.4, 7.2, -7.6], [128.6, 3.2, 0.0]), cam([126.4, 6.8, -6.9], [129.5, 2.9, 0.4]), fov=(64, 60), ease='in', **INS)
t = tk
clear(t); room(t, door=270); msit(t, 'sad'); glide(t + 0.15, 0.95, 'moss_sick', lambda u: (MX, MZ, 36, round(0.3 - 0.2 - 1.5 * 1.12 + 0.75 * math.sin(math.pi * min(1, u * 1.25)) ** 1.2 if u < 0.8 else 0.3 - 0.2 - 1.5 * 1.12, 3))); move(t + 0.1, 'moss_sick', 0.8, 0.15, rSx=-0.5, lSx=-0.5, leanX=-0.3); move(t + 0.95, 'moss_sick', 3, 0.15, neckX=-0.35, leanX=0.05, rSx=0.15, lSx=0.15); fx(t + 0.15, 'creak'); fx(t + 0.9, 'thud'); fx(t + 0.98, 'cough')
shot('S30b too sick to stand (he tries, and drops back)', t, cam([127.4, 4.6, -5.4], [131.6, 3.0, 1.2]), cam([127.9, 4.2, -4.6], [131.6, 2.9, 1.2]), fov=(46, 42), ease='drift', **INS)
t = S(30) - 0.02
clear(t); room(t, door=270); msit(t, 'sad', neckY=0.5); fx(t, 'rumble')
shot('S31 The black sack was next to him', t, cam([125.2, 4.4, -5.6], [129.4, 2.4, 0.8]), cam([126.3, 3.0, -3.7], [128.5, 1.7, 0.4]), fov=(50, 42), ease='inout', **INS)
t = S(31) - 0.02
clear(t); room(t, door=270); msit(t, 'sad'); put(t, 'ren_slip', 127.4, 3.2, 0, 0, 'scared', neckX=-0.4); kneel(t, 'ren_slip', 127.6, 2.55, 346, 0.25, 'scared', neckX=-0.35); reachfor(t, 0.5, 'ren_slip', 1, [128.7, 2.6, 1.4], [128.55, 2.75, 0.95]); reachfor(t, 0.5, 'ren_slip', -1, [127.3, 2.6, 1.2], [127.75, 2.75, 0.85]); reachfor(t + 0.5, 0.6, 'ren_slip', 1, [128.55, 2.75, 0.95], [128.95, 2.85, 1.1]); reachfor(t + 0.5, 0.6, 'ren_slip', -1, [127.75, 2.75, 0.85], [127.3, 2.85, 1.0]); fx(t + 0.1, 'rustle'); fx(t + 0.55, 'squeak'); fx(W(31, 'cats') - 0.02, 'silence')
shot("S32 And it wasn't full of cats (he pulls at the knot)", t, cam([126.2, 4.4, -4.8], [128.0, 2.9, 1.6]), cam([126.6, 4.1, -3.7], [128.0, 2.9, 1.6]), fov=(46, 40), ease='in', **INS)
t = S(32) - 0.02; tm_ = W(32, 'flowers') - 0.1
clear(t); room(t, door=270, sack='so'); msit(t, 'sad'); kneel(t, 'ren_slip', 127.0, 3.2, 340, 0.25, 'shock', neckX=-0.35, rSx=0.9, lSx=0.9, rSz=0.5, lSz=-0.5); lit(t, 'gold', [128.2, 4.4, -0.6]); fx(t, 'magic'); fx(tm_, 'sparkle'); stars(t, 1.6, [128.2, 2.6, 0.3], 40, (1.1, 0.9, 1.0)); petals(t, 1.6, [128.2, 2.6, 0.4], 16, (0.7, 0.2, 0.7), (0, 1.1, 0))
shot('S33 It was full of flowers', t, cam([127.4, 5.6, -3.4], [128.2, 1.9, 0.5]), cam([126.6, 6.4, -5.2], [128.4, 2.3, 0.9]), fov=(40, 52), ease='out', **INS)

# ================================================================ 33-34. Every night, he fixed our bikes, fed the cats, and swept the whole school. And every night, he picked up every flower that grew behind him, so nobody would know.
t = S(33) - 0.05; tc_ = W(33, 'fed') - 0.05; ts_ = W(33, 'and') - 0.03
clear(t); flashback(t, True); light(t, 'kindnight'); doors(t); kneel(t, 'moss_night', -28.6, -11.2, 128, 0.3, 'smile', lSx=0.35, neckX=-0.12); pplace(t, 'bike', [-30.2, 0.35, -8.7], yaw=60, scale=0.92); pplace(t, 'lan2', [-32.4, 0.35, -8.0]); pplace(t, 'oil', [-32.9, 0.35, -11.0], yaw=30, scale=0.9); blo(t, Fl.steps([(0, -8.6), (-25.0, -10.4)], per=(4, 6), seed=12, spread=1.0) + Fl.meadow([-27.4, -24, -12, -7.0], 16, seed=13)); hold(t, 'wr', 'moss_night', (0, -1.0, -0.4), (-80, 0, 0), 0.9)
for k_ in range(round((tc_ - t) * 30)): a_ = math.sin(k_ / 30 * 9); arm(t + k_ / 30, 'moss_night', 1, [-31.7 + 0.22 * a_, 2.0 + 0.26 * math.cos(k_ / 30 * 9), -10.9])
fx(t, 'hoot'); [fx(t + 0.2 + 0.35 * k_, 'clink') for k_ in range(4)]
shot('S34 Every night, he fixed our bikes, (in the lantern light)', t, cam([-34.9, 4.7, -2.6], [-29.4, 2.7, -10.0]), cam([-33.9, 4.3, -3.4], [-29.4, 2.7, -10.0]), fov=(54, 50), ease='drift', **STR)
t = tc_
clear(t); doors(t); kneel(t, 'moss_night', -29.0, 7.8, 100, 0.3, 'happy', neckX=-0.15, lSx=0.3); pplace(t, 'cb', [-31.3, 0.35, 8.4], scale=1.1); psteps(t, 'c3', ts_ - t, lambda u: ([-32.3, 0.35 - 0.03 * abs(math.sin(u * 16)), 8.4], 270, -3 * abs(math.sin(u * 16)), 0), 1.0); pplace(t, 'c2', [-33.6, 0.35, 10.4], yaw=300); pplace(t, 'c1', [-34.1, 0.35, 6.9], yaw=300); pplace(t, 'lan2', [-32.7, 0.35, 5.7], scale=0.9); reachfor(t, ts_ - t, 'moss_night', 1, [-31.0, 2.1, 6.9], [-31.3, 1.8, 7.0]); blo(t, Fl.steps([(2, 8.9), (-26.4, 8.8)], per=(4, 6), seed=9, spread=1.0)); fx(t, 'slurp')
shot('S35 fed the cats,', t, cam([-38.6, 4.0, 0.8], [-30.6, 2.7, 8.2]), cam([-38.0, 3.8, 1.5], [-30.6, 2.7, 8.2]), fov=(52, 50), ease='drift', **STR)
t = ts_; d_ = S(34) - 0.05 - t
clear(t); light(t, 'classnight'); lit(t, 'gold', [62.6, 6.0, 7.0]); put(t, 'moss_night', 58.6, 3.9, 235, 0, 'happy', neckX=-0.12); sweep(t, d_, 'moss_night', 0.8); pplace(t, 'lan', [61.2, 2.8, 0.9]); pplace(t, 'ch', CHART); blo(t, Fl.steps([(69.0, -7.6), (63, -7.4), (57.0, -7.4), (57.0, 2.4)], per=(4, 6), seed=15, size=0.8, spread=0.7), 'in')
shot('S36 and swept the whole school', t, cam([66.2, 6.6, 9.0], [59.4, 3.0, 3.4]), cam([65.6, 6.3, 8.6], [59.4, 2.9, 3.6]), fov=(60, 57), ease='drift', **INS)
t = S(34) - 0.05; tg_ = W(34, 'flower') - 0.05; tw_ = W(34, 'that') - 0.03; tn_ = W(34, 'so') - 0.04; FP = [4.6, 0.2, 1.9]
clear(t); light(t, 'kindnight'); doors(t); AT_ = (7.0, 2.4); kneel(t, 'moss_night', *AT_, 90, 0.2, 'smile', neckX=-0.3, lSx=0.2); pplace(t, 'so', [9.4, 0.2, 6.0], yaw=200); pplace(t, 'lan', [3.0, 0.2, 5.4], scale=0.9); blo(t, Fl.steps([(-6, 2.2), (2.6, 2.0)], per=(3, 5), seed=71, spread=0.8)); G_ = Fl.one('rose', 4.9, 1.5, 1.15, yaw=90, color=[246, 128, 156]); G_[8] = round(tg_ - 0.1, 3); blo(t, [G_])
reachfor(t, tg_ - 0.1 - t, 'moss_night', 1, [5.3, 2.6, 1.2], [5.15, 1.5, 1.4]); hold(tg_ - 0.08, 'fr', 'moss_night', (0, -0.95, -0.35), (-90, 0, 0), 1.1); reachfor(tg_ - 0.1, 0.35, 'moss_night', 1, [5.15, 1.5, 1.4], [5.0, 2.5, 1.0]); reachfor(tg_ + 0.25, tw_ - tg_ - 0.42, 'moss_night', 1, [5.0, 2.5, 1.0]); fx(t, 'rustle'); fx(tg_ - 0.1, 'pop')
shot('S37 And every night, he picked up every flower (one by one)', t, cam([-0.6, 3.0, -3.4], [6.0, 2.3, 2.2]), cam([0.4, 2.9, -2.8], [6.0, 2.4, 2.2]), fov=(50, 46), ease='drift', **STR)
t = tw_
clear(t); doors(t); trail(t, 'moss_night', 16.0, 0.8, 9.0, 0.8, 2.9, 6, 'scared', per=(3, 5), spread=0.7, seed=73, size=0.95); move(t, 'moss_night', 0.14, 0.01, rSx=0.15, rSz=0.0); move(t + 0.15, 'moss_night', 2, 0.2, neckY=0.9, neckX=-0.1); [fx(t + 0.25 * k_, 'pop') for k_ in range(4)]
shot('S37b that grew behind him, (they pop up as fast as he walks)', t, cam([7.6, 3.4, -4.6], A('moss_night', 3.0)), cam([4.4, 3.3, -4.2], A('moss_night', 3.0)), fov=(52, 52), ease='linear', **STR)
t = tn_
clear(t); light(t, 'kinddawn'); doors(t); put(t, 'moss_night', 30.0, 0.8, 270, 0, 'smile'); slung(t, 'moss_night'); walk(t, 'moss_night', 37, 0.8, 2.8); move(t + 0.3, 'moss_night', 0.6, 0.15, neckY=0.8); fx(t, 'chime'); fx(t + 0.3, 'step'); fx(t + 0.8, 'step')
shot('S37c so nobody would know (an empty road, the sun comes up)', t, cam([20.4, 3.2, 4.2], [37.0, 4.0, 0.4]), cam([20.8, 3.6, 4.0], [40.0, 4.2, 0.4]), fov=(50, 48), ease='drift', **STR)

# ================================================================ 35. But tonight, he was too weak to hide them.
t = S(35) - 0.05; tk = W(35, 'weak') - 0.1
clear(t); flashback(t, False); light(t, 'kindnight'); doors(t); trail(t, 'moss_night', 43.0, 0.8, 49, 0.8, 1.5, 26, 'sad', per=(4, 7), spread=1.0, gait=0.8, seed=75, arms=dict(rSx=0.1, lSx=0.1, leanX=-0.18, neckX=-0.3)); purge('actor', 'moss_night', tk); kneel(tk, 'moss_night', 43.0 + 1.5 * (tk - t), 0.8, 270, 0.2, 'sad', neckX=-0.4, leanX=-0.15, rSx=0.45, lSx=0.45); pplace(t, 'ss', [47.0, 0.2, -2.4], yaw=30); fx(t, 'step'); fx(t + 0.6, 'drag'); fx(tk, 'thud'); fx(tk + 0.15, 'cough'); kick(tk, 0.06, 0.3); glide(tk, 0.9, 'moss_night', lambda u: (43.0 + 1.5 * (tk - t), 0.8, 270, round(0.2 - 1.5 * 1.12, 3)))
shot('S38 But tonight, he was too weak to hide them (the flowers stay)', t, cam([53.0, 4.2, 6.0], [44.0, 2.8, 0.0]), cam([54.0, 5.2, 6.4], [43.0, 2.2, -0.2]), fov=(52, 56), ease='drift', **STR)

# ================================================================ 36-40. "Why do you hide them?" I asked. He showed me a map ... "Because some people wake up without one," he said. "And nobody should start the day thinking they're bad."
KX, KZ = 128.0, -1.9
def both(t, fm='sad', fr='sad', rp=None, **p): room(t, door=0, sack='so', at=(127.4, 0.25, 2.3)); msit(t, fm, **p); kneel(t, 'ren_slip', KX, KZ, yaw_to(KX, KZ, MX, MZ), 0.25, fr, **{**dict(neckX=0.02, rSx=0.15, lSx=0.15), **(rp or {})})
t = S(36) - 0.05
clear(t); light(t, 'mossroom'); both(t); talk(t + 0.03, 'ren_slip', E(36) - t); pose(t, 'ren_slip', 1.6, 0.2, rSx=0.8, rSz=0.15); lit(t, 'soft', [131.4, 4.6, -3.0])
shot('S39 "Why do you hide them?" I asked', t, cam([130.9, 3.95, 0.5], [128.0, 3.1, -1.9]), cam([130.6, 3.9, 0.2], [128.0, 3.15, -1.9]), fov=(50, 47), ease='drift', **INS)
t = S(38) - 0.05; tk = W(38, 'map') - 0.25
clear(t); both(t, 'sad'); reachfor(t, 0.6, 'moss_sick', 1, [133.2, 3.4, -1.4], [135.6, 4.6, 0.9]); reachfor(t + 0.6, 1.1, 'moss_sick', 1, [135.6, 4.6, 0.9]); move(t + 0.1, 'moss_sick', 3, 0.2, neckY=-0.9, neckX=0.15); fx(t, 'rustle'); fx(tk, 'chime')
shot('S40 He showed me a map of our town (he points up at the wall)', t, cam([126.4, 5.0, -4.6], [132.0, 3.4, 1.4]), cam([128.0, 5.2, -2.2], [138.9, 5.5, 1.3]), fov=(54, 50), ease='inout', **INS)
t = S(39) - 0.06
clear(t); both(t, 'sad', neckY=0.1, neckX=0.0); talk(W(39, 'Because') - 0.02, 'moss_sick', W(39, 'he') - W(39, 'Because') - 0.15); lit(t, 'key', [129.0, 4.4, -2.6]); face(W(39, 'without') - 0.05, 'moss_sick', 'cry')
shot('S41 "Because some people wake up without one," he said', t, cam([128.2, 3.9, -3.6], [131.9, 3.15, 1.4]), cam([128.9, 3.7, -2.5], [131.9, 3.2, 1.4]), fov=(44, 38), ease='in', **INS)
t = S(40) - 0.06; tk = W(40, 'thinking') - 0.08
clear(t); both(t, 'sad', neckY=0.1, neckX=0.05, rSx=0.6); talk(t + 0.05, 'moss_sick', E(40) - t); lit(t, 'key', [129.0, 4.4, -2.6]); tears(t + 0.3, 2.0, 'moss_sick')
shot('S42 "And nobody should start the day (past the boy)', t, cam([128.2, 5.0, -7.2], [130.2, 2.9, 0.6]), cam([128.4, 4.8, -6.8], [130.4, 2.9, 0.7]), fov=(52, 48), ease='drift', **INS)
t = tk
face(t, 'ren_slip', 'cry'); lit(t, 'soft', [131.0, 4.6, -0.6]); fx(t + 0.3, 'heartbeat'); hide(t, 'lt_key')
shot("S42b thinking they're bad\" (it is about him)", t, cam([130.8, 3.8, 0.8], [128.0, 3.2, -1.9]), cam([130.4, 3.75, 0.5], [128.0, 3.25, -1.9]), fov=(42, 38), ease='in', **INS)

# ================================================================ 41-45. Sixty-three houses had a little red cross. And the first one was mine. My one flower, every morning. It was never mine. It was his.
t = S(41) - 0.05
clear(t); room(t, sack=None); fx(t, 'magic'); lit(t, 'soft', [135.6, 6.6, 1.2])
shot('S43 Sixty-three houses had a little red cross (along the rows)', t, cam([135.6, 6.2, 0.2], [138.9, 6.1, 0.1]), cam([135.1, 5.5, 2.0], [138.9, 5.4, 1.9]), fov=(40, 46), ease='inout', **INS)
t = S(42) - 0.05
fx(W(42, 'mine') - 0.08, 'thud'); fx(W(42, 'mine') - 0.05, 'heartbeat'); kick(W(42, 'mine') - 0.05, 0.05, 0.3)
shot('S44 And the first one was mine (circled: 1)', t, cam([135.8, 6.1, 0.7], [138.9, 6.1, 0.6]), cam([137.0, 6.14, 0.47], [138.9, 6.12, 0.45]), fov=(42, 36), ease='in', **INS)
t = S(43) - 0.05; DP_ = [-15.1, 0.8, -17.2]
clear(t); flashback(t, True); light(t, 'kinddawn'); doors(t); kneel(t, 'moss_night', -16.8, -15.6, 350, 0.2, 'smile', lSx=0.2, neckX=-0.3); reachfor(t, 0.75, 'moss_night', 1, [-14.6, 3.0, -16.9], [-15.0, 1.35, -17.2]); hold(t, 'fd', 'moss_night', (0, -0.95, -0.35), (-90, 0, 0), 1.0); hide(t + 0.75, 'fd'); pplace(t + 0.76, 'fd2', DP_, yaw=205, pitch=-84); reachfor(t + 0.77, 1.1, 'moss_night', 1, [-15.0, 1.35, -17.2], [-14.6, 3.0, -16.9]); fx(t, 'chime'); fx(t + 0.75, 'pop'); stars(t + 0.8, 1.0, [-15.1, 1.2, -17.0], 14, (0.6, 0.4, 0.4))
shot('S45 My one flower, every morning (who laid it there)', t, cam([-6.8, 5.0, -15.4], [-16.2, 2.6, -16.3]), cam([-7.8, 4.4, -15.7], [-16.0, 2.3, -16.5]), fov=(50, 47), ease='in', **STR)
t = S(44) - 0.05
clear(t); flashback(t, False); light(t, 'mossroom'); both(t, 'sad', 'shock', rp=dict(neckX=-0.1)); lit(t, 'soft', [131.0, 4.6, -0.6]); face(W(44, 'mine') - 0.1, 'ren_slip', 'cry'); tears(W(44, 'mine') - 0.1, 1.0, 'ren_slip'); fx(t, 'silence')
shot('S46 It was never mine', t, cam([130.8, 3.7, 1.0], [128.0, 3.3, -1.9]), cam([130.4, 3.65, 0.5], [128.0, 3.35, -1.9]), fov=(40, 36), ease='in', **INS)
t = S(45) - 0.05
clear(t); both(t, 'smile', neckX=-0.05); hold(t, 'fd3', 'moss_sick', (0, -0.95, -0.35), (-90, 0, 0), 0.8); pose(t, 'moss_sick', 3, 0.01, rSx=1.5, rSz=-0.05); lit(t, 'key', [129.0, 4.4, -2.6]); fx(t, 'heartbeat')
shot('S46b It was his (a tired little smile)', t, cam([128.2, 4.4, -6.2], [132.4, 2.9, 0.6]), cam([128.4, 4.3, -5.8], [132.4, 2.95, 0.6]), fov=(48, 46), ease='drift', **INS)

# ================================================================ 46-50. I didn't say anything. I just took the sack. I ran to sixty-three doors in my slippers, and I left one flower at each. I never looked back. I didn't have time.
t = S(46) - 0.05
clear(t); both(t, 'sad', 'sad'); reachfor(t + 0.15, 0.6, 'ren_slip', 1, world('ren_slip', (1.4, 2.0, -1.5)), world('ren_slip', (-0.2, 5.0, -2.5))); face(t + 0.5, 'ren_slip', 'serious'); lit(t, 'soft', [131.0, 4.6, -0.6]); fx(t, 'silence')
shot("S47 I didn't say anything", t, cam([129.0, 5.4, -7.4], [129.7, 2.8, 0.0]), cam([129.2, 5.2, -7.0], [129.7, 2.9, 0.0]), fov=(58, 54), ease='drift', **INS)
t = S(47) - 0.05; d_ = S(48) - 0.05 - t
clear(t); room(t, door=270, sack=None); msit(t, 'shock', neckY=0.6); put(t, 'ren_slip', 127.2, 1.6, 355, 0, 'serious'); slung(t, 'ren_slip', 0.85); run(t + 0.15, d_ - 0.15, 'ren_slip', lambda u: (127.2 - 0.9 * u, 1.6 - 6.0 * u * u, 2, 0), 11, arms=False); fx(t, 'whoosh'); fx(t + 0.3, 'step'); fx(t + 0.5, 'step')
shot('S48 I just took the sack (over the shoulder, and out)', t, cam([126.0, 3.4, -7.4], [128.6, 3.4, 1.4]), cam([126.4, 3.6, -9.8], [127.4, 3.6, 0.0]), fov=(56, 54), ease='in', **INS)
t = S(48) - 0.05; tk = W(48, 'in') - 0.1; tf_ = W(48, 'and') - 0.05; d_ = tk - t
clear(t); light(t, 'kindnight'); doors(t); put(t, 'ren_slip', 20.0, 0.6, 90, 0, 'serious'); slung(t, 'ren_slip', 0.85); run(t, d_, 'ren_slip', lambda u: (20 - 9.0 * d_ * u, 0.6, 90, 0.14 * abs(math.sin(u * d_ * 12))), 12, arms=False); lit(t, 'moon', [6, 7, 2]); [fx(t + 0.26 * k_, 'step') for k_ in range(int(d_ / 0.26))]
shot('S49 I ran to sixty-three doors', t, cam([12.6, 3.9, -3.4], A('ren_slip', 4.3)), cam([12.4 - 9.0 * d_, 3.9, -3.2], A('ren_slip', 4.3)), fov=(50, 48), ease='linear', **STR)
t = tk; d_ = tf_ - t
clear(t); doors(t); put(t, 'ren_slip', 16.0, -9.4, 0, 0, 'serious'); slung(t, 'ren_slip', 0.85); run(t, d_, 'ren_slip', lambda u: (16.0, -7.0 - 5.4 * u, 0, 0.1 * abs(math.sin(u * d_ * 12))), 12, arms=False); [fx(t + 0.24 * k_, 'step') for k_ in range(3)]
shot('S49b in my slippers, (up the garden path)', t, cam([18.4, 3.4, -13.6], A('ren_slip', 0.5)), cam([18.2, 3.6, -17.6], A('ren_slip', 0.5)), fov=(42, 44), ease='linear', **STR)
SEQ = [(16, 'ft', 'tulip'), (48, 'fr', 'rose'), (-48, 'fc', 'cosmos')]; T3 = [tf_, tf_ + (S(49) - 0.05 - tf_) / 3, tf_ + 2 * (S(49) - 0.05 - tf_) / 3]
for k_, (x_, p_, n_) in enumerate(SEQ):
    t = T3[k_]; clear(t); doors(t); kneel(t, 'ren_slip', x_ - 0.5, -15.4, 346, 0.2, 'serious', lSx=0.2, neckX=-0.3); pplace(t, p_, [x_ + 0.9, 0.8, -17.5], yaw=262, pitch=-70); reachfor(t, 0.3, 'ren_slip', 1, [x_ + 0.7, 1.5, -16.6], [x_ + 0.9, 2.6, -16.2]); pplace(t, 'se' if k_ == 2 else 'so', [x_ - 3.3 + 0.3, 0.2, -12.4], yaw=30, scale=0.8) if False else None; fx(t, 'pop'); fx(t + 0.02, 'whoosh'); stars(t, 0.5, [x_ + 0.8, 1.2, -17.0], 10, (0.5, 0.4, 0.4)); lit(t, 'gold', [x_ + 2.0, 4.4, -13.6])
    shot(f'S50{"abc"[k_]} {("and I left", "one flower", "at each")[k_]} (door after door)', t, cam([x_ + 6.4, 2.9, -18.0], [x_ - 0.6, 2.3, -16.2]), cam([x_ + 5.9, 2.8, -18.2], [x_ - 0.6, 2.2, -16.3]), fov=(50, 47), ease='out', **STR)
t = S(49) - 0.05; d_ = S(50) - 0.05 - t
clear(t); doors(t); put(t, 'ren_slip', -8.0, -2.0, 90, 0, 'serious'); slung(t, 'ren_slip', 0.85); run(t, d_, 'ren_slip', lambda u: (-8 - 9 * d_ * u, -2.0, 90, 0.14 * abs(math.sin(u * d_ * 12))), 12, arms=False); lit(t, 'moon', [-18, 6, 1]); [fx(t + 0.26 * k_, 'step') for k_ in range(3)]; fx(t, 'whoosh')
shot('S51 I never looked back (eyes on the next door)', t, cam([-13.4, 4.2, -1.0], A('ren_slip', 4.75)), cam([-13.0 - 9 * d_, 4.2, -1.1], A('ren_slip', 4.75)), fov=(40, 36), ease='linear', **STR)
t = S(50) - 0.05
clear(t); light(t, 'kinddawn'); doors(t); put(t, 'ren_slip', 47.4, -15.6, 186, 0, 'sad', neckX=-0.15); pplace(t, 'fp', [49.3, 0.8, -17.0], yaw=200, pitch=-84); pplace(t, 'se', [49.9, 0.2, -13.9], yaw=20, scale=0.72); shake(t, 'ren_slip', 0.8, 'leanX', 0.05, -0.05, 6); fx(t, 'breath') if False else None; petals(t + 0.2, 0.6, [49.0, 2.2, -15.2], 2, (0.2, 0.1, 0.2), (0, -1, 0)); fx(t, 'thunk')
shot("S52 I didn't have time (the last door, the sack is empty)", t, cam([47.2, 5.0, -5.8], [48.7, 3.2, -16.0]), cam([47.3, 4.9, -6.8], [48.7, 3.2, -16.0]), fov=(48, 45), ease='drift', **STR)

# ================================================================ 51-52. When the sun came up, I heard people shouting. The whole town was outside in pajamas, staring at the street.
t = S(51) - 0.05; tk = W(51, 'I') - 0.05; RX = 64.6
clear(t); doors(t); fx(t, 'chime'); fx(t + 0.1, 'riser')
shot('S53 When the sun came up, (over the last roof)', t, cam([40, 7.0, -2.0], [80, 12.0, 4.0]), cam([42, 7.6, -2.0], [80, 16.0, 5.0]), fov=(56, 54), ease='drift', **STR)
t = tk
clear(t); doors(t); put(t, 'ren_slip', RX, 0.2, 270, 0, 'neutral'); face(t + 0.35, 'ren_slip', 'confused'); move(t + 0.35, 'ren_slip', 2, 0.12, neckY=-0.5); fx(t + 0.3, 'yell'); fx(t + 0.5, 'cheer'); fx(t + 0.9, 'yell')
shot('S53b I heard people shouting (behind him)', t, cam([70.0, 2.3, 1.6], [RX, 5.3, 0.2]), cam([69.2, 2.5, 1.3], [RX, 5.2, 0.2]), fov=(46, 42), ease='drift', **STR)
t = S(52) - 0.06; tk = W(52, 'staring') - 0.05
PJ = (('bell_pj', 6.0, -6.3, 110, 'shock', dict(rSx=2.4, lSx=2.4)), ('teach_pj', 9.6, 2.0, 80, 'shock', dict(rSx=1.0)), ('tim_pj', 4.6, 2.0, 76, 'shock', dict(rSx=2.3)), ('gran_pj', 11.0, -7.6, 110, 'happy', dict(rSx=1.4, lSx=1.4)), ('mail_pj', 13.0, -3.4, 92, 'shock', {}), ('big_pj', 17.6, 1.2, 84, 'shock', dict(rSx=2.5, lSx=2.5)), ('jog_pj', 17.4, -5.2, 100, 'happy', dict(rSx=1.2)), ('otto_pj', 22.0, -2.2, 90, 'confused', {}), ('dino_pj', 5.4, -2.0, 92, 'laugh', {}))
def pyjamas(t): [put(t, w_, x_, z_, y_, 0, f_, **p_) for w_, x_, z_, y_, f_, p_ in PJ]
clear(t); doors(t); pyjamas(t); cheer(t, 1.6, 'dino_pj'); fx(t, 'gasp'); fx(t + 0.3, 'yell')
for k_, w_ in enumerate(('mail_pj', 'otto_pj', 'big_pj')): move(t + 0.2 * k_, w_, 2.4, 0.2, neckY=0.3 * (-1) ** k_)
shot('S54 The whole town was outside in pajamas,', t, cam([-3.6, 4.9, -2.0], [12.0, 5.2, -2.0]), cam([-1.8, 5.1, -2.0], [12.0, 5.1, -2.0]), fov=(58, 56), ease='drift', **STR)
t = tk
[move(t, w_, 1.4, 0.15, neckX=-0.5) for w_, *_ in PJ]; petals(t, 1.2, [7, 5.4, -3], 14, (2, 1, 3)); fx(t, 'whoosh')
shot('S54b staring at the street (every nose points down)', t, cam([0.4, 5.4, -6.6], [8.0, 4.3, -6.0]), cam([-0.8, 5.4, -0.6], [8.4, 4.1, 0.8]), fov=(50, 48), ease='inout', **STR)

# ================================================================ 53-56. So I finally turned around. There were flowers everywhere. Thousands. And they were all growing out of my footsteps.
t = S(53) - 0.06
clear(t); doors(t); put(t, 'ren_slip', RX, 0.2, 270, 0, 'confused', rSx=0.15, lSx=0.15); turn(W(53, 'turned') - 0.15, 'ren_slip', 90, 0.45); face(W(53, 'around') - 0.1, 'ren_slip', 'shock'); fx(t, 'silence'); fx(W(53, 'turned') - 0.1, 'whoosh')
shot('S55 So I finally turned around', t, cam([58.4, 4.4, 1.2], [RX, 4.3, 0.1]), cam([59.8, 4.4, 0.9], [RX, 4.5, 0.1]), fov=(44, 38), ease='in', **STR)
t = S(54) - 0.02
clear(t); doors(t); town(t); put(t, 'ren_slip', RX, 0.2, 90, 0, 'shock', rSx=0.35, lSx=0.35, rSz=0.15, lSz=-0.15); [put(t, w_, x_ + 2, z_, 90, 0, 'happy') for w_, x_, z_, *_ in PJ]; fx(t, 'magic'); fx(t + 0.02, 'cheer'); fx(t + 0.1, 'sparkle'); petals(t, 2.0, [56, 7, 0], 60, (14, 3, 8)); stars(t, 1.8, [52, 1.6, 0], 50, (12, 0.8, 5))
shot('S56 There were flowers everywhere (up over his head: the whole street)', t, cam([68.4, 5.4, 1.6], [56, 4.0, -0.3]), cam([75.6, 15.5, 1.0], [34, 0.0, 0]), fov=(50, 62), ease='inout', **STR)
t = S(55) - 0.05
fx(t, 'chime'); fx(t + 0.02, 'riser')
shot('S57 Thousands', t, cam([-38.0, 21.0, 7.0], [30.0, 0.0, -1.0]), cam([-41.0, 25.0, 7.0], [30.0, 0.0, -1.0]), fov=(54, 56), ease='drift', **STR)
t = S(56) - 0.04
clear(t); doors(t); town(t, keep=lambda b: not (48 < b[0] < 62 and b[2] > 2.6)); trail(t, 'ren_slip', 58.0, 1.4, 51.0, 1.4, 2.6, 0, 'shock', per=(4, 6), spread=0.7, seed=91, size=1.05, lag=0.16); move(t, 'ren_slip', 2, 0.05, neckX=-0.5, neckY=0.3); [fx(t + 0.2 + 0.28 * k_, 'pop') for k_ in range(5)]; fx(t, 'grow'); stars(t, 1.7, [56.6, 0.9, 1.4], 30, (1.6, 0.5, 0.8))
shot('S58 And they were all growing out of my footsteps (shark slippers, pop, pop, pop)', t, cam([54.6, 1.9, 11.6], [57.1, 0.95, 1.4]), cam([50.2, 2.0, 11.6], [52.5, 0.95, 1.4]), fov=(32, 33), ease='linear', **STR)

# ================================================================ 57. One trail from every door, and every trail went to the same house.
t = S(57) - 0.05; tk = W(57, 'and') - 0.06
clear(t); doors(t); town(t); fx(t, 'whoosh'); fx(t + 0.3, 'chime')
shot('S59 One trail from every door, (out of one garden after the other)', t, cam([18.6, 5.4, -7.2], [16.2, 1.0, -16.6]), cam([0.0, 19.0, 4.0], [24.0, 0.0, -8.0]), fov=(50, 64), ease='inout', **STR)
t = tk
doors(t, moss=180, lit_=False); fx(t, 'whoosh'); petals(t, 1.8, [40, 5, 0], 40, (22, 2, 5))
shot('S59b and every trail went to the same house', t, cam([-4.0, 10.5, 2.4], [44, 1.0, 0]), cam([51.0, 5.6, 1.4], [79.6, 4.4, 0]), fov=(60, 50), ease='inout', **STR)

# ================================================================ 58-62. So everybody followed it, and saw the map. Tim was on it. My teacher was on it. Even Mrs Bell was on it. She tore up the list.
t = S(58) - 0.05; tk = W(58, 'and') - 0.05
clear(t); doors(t, moss=180); town(t)
for w_, x_, z_, f_ in (('bell_pj', 61.0, -2.6, 'confused'), ('tim_pj', 64.0, 0.4, 'confused'), ('teach_pj', 60.6, 3.0, 'confused'), ('big_pj', 56.6, -0.6, 'neutral'), ('gran_pj', 58.4, -6.2, 'confused'), ('mail_pj', 53.4, 3.4, 'neutral'), ('dino_pj', 66.4, 0.3, 'happy'), ('otto_pj', 53.6, -2.6, 'confused')): put(t, w_, x_, z_, 270, 0, f_); walk(t, w_, x_ + 8, z_, 3.0)
[fx(t + 0.18 * k_, 'step') for k_ in range(6)]
shot('S60 So everybody followed it, (in slippers, to his gate)', t, cam([72.6, 5.8, 2.6], [58.0, 3.2, -0.4]), cam([75.4, 5.8, 2.4], [60.0, 3.2, -0.4]), fov=(54, 54), ease='linear', **STR)
t = tk
def atmap(t): room(t, door=270, sack=None); put(t, 'bell_pj', 133.0, 0.45, 270, 0, 'shock'); put(t, 'teach_pj', 129.4, -3.5, 272, 0, 'shock'); put(t, 'tim_pj', 133.1, 4.6, 270, 0, 'shock'); put(t, 'gran_pj', 126.4, 0.3, 270, 0, 'shock'); put(t, 'mail_pj', 129.2, 2.9, 270, 0, 'shock')
clear(t); light(t, 'mossroom'); atmap(t); [put(t, w_, x_, z_, 270, 0, 'shock') for w_, x_, z_ in (('bell_pj', 133.4, -2.1), ('tim_pj', 133.2, 4.1))]; [place(t, w_, OFF[0], OFF[1], 0) for w_ in ('teach_pj', 'gran_pj', 'mail_pj')]; fx(t, 'silence'); lit(t, 'soft', [135.0, 7.2, 1.2])
shot('S60b and saw the map', t, cam([126.6, 5.9, 1.3], [138.9, 5.3, 1.1]), cam([128.6, 5.8, 1.2], [138.9, 5.5, 1.1]), fov=(52, 48), ease='in', **INS)
for i_, w_, x_, z_, yy_, nm_ in ((59, 'tim_pj', 133.1, 4.6, 4.05, 'S61 Tim was on it'), (60, 'teach_pj', 129.4, -3.5, 4.85, 'S62 My teacher was on it'), (61, 'bell_pj', 133.0, 0.45, 4.6, 'S63 Even Mrs Bell was on it')):
    t = S(i_) - 0.05; clear(t); atmap(t); lit(t, 'soft' if i_ != 60 else 'key', [x_ + 3.5, 6.0, z_ - 1.0 if i_ != 60 else z_ + 1.2]); tm_ = W(i_, 'on') - 0.1; face(tm_, w_, 'sad' if i_ != 61 else 'cry'); move(t, w_, 3, 0.12, neckX=0.12); move(tm_, w_, 3, 0.2, neckX=-0.2); fx(tm_, 'heartbeat' if i_ != 61 else 'thud'); i_ == 61 and tears(tm_ + 0.1, 0.9, w_)
    sx_ = -1.0 if i_ == 59 else 1.0
    shot(nm_, t, cam([x_ + 5.0, yy_ + 0.5, z_ + sx_], [x_, yy_ - 0.1, z_]), cam([x_ + 4.2, yy_ + 0.4, z_ + sx_ * 0.7], [x_, yy_, z_]), fov=(42, 38), ease='in', **INS)
t = S(62) - 0.05; tr_ = W(62, 'tore') + 0.02
clear(t); atmap(t); [put(t, w_, x_, z_, y_, 0, 'shock') for w_, x_, z_, y_ in (('teach_pj', 128.2, -2.6, 282), ('tim_pj', 128.6, 4.4, 262), ('gran_pj', 124.8, -0.4, 270), ('mail_pj', 124.8, 4.0, 270))]; put(t, 'bell_pj', 130.8, 1.0, 270, 0, 'angry', neckX=-0.1); L0_ = [132.35, 3.5, 1.0]; hide(t, 'mp')
for k_ in range(round((S(63) - 0.05 - t) * 30)):
    tt_ = t + k_ / 30; u_ = max(0, min(1, (tt_ - tr_) / 0.35)); u_ = u_ * u_ * (3 - 2 * u_); g_ = 0.62 + 1.1 * u_; arm(tt_, 'bell_pj', 1, [132.0, 3.6 - 0.3 * u_, 1.0 + g_]); arm(tt_, 'bell_pj', -1, [132.0, 3.6 + 0.3 * u_, 1.0 - g_])
    if u_ <= 0: act(tt_, 'place', prop='lsh', pos=L0_, yaw=270, pitch=0, roll=0, scale=0.95, step='prop')
    else: act(tt_, 'place', prop='ll', pos=[132.35, 3.5 - 0.3 * u_, 1.0 + 1.1 * u_], yaw=270, pitch=0, roll=16 * u_, scale=0.95, step='prop'); act(tt_, 'place', prop='lr', pos=[132.35, 3.5 + 0.3 * u_, 1.0 - 1.1 * u_], yaw=270, pitch=0, roll=-16 * u_, scale=0.95, step='prop')
PON.update(('lsh', 'll', 'lr')); act(t, 'show', prop='lsh'); hide(tr_, 'lsh'); show(tr_, 'll') if 'show' in globals() else None; act(tr_, 'show', prop='ll'); act(tr_, 'show', prop='lr'); fx(tr_, 'rip'); kick(tr_, 0.12, 0.3); lit(t, 'soft', [135.0, 6.0, 0.0])
shot('S64 She tore up the list', t, cam([138.4, 5.0, 0.4], [131.4, 3.9, 1.0]), cam([138.2, 4.8, 0.6], [131.4, 3.9, 1.0]), fov=(56, 54), ease='out', **INS)

# ================================================================ 63. That morning, sixty-three people stood at his door, with soup, and blankets, and one flower each.
YARD = lambda x, z: abs(z) > 2.2
def athome(t, f='sad', who_=True):
    """everybody in front of his house with something in the hands"""
    doors(t, moss=180); town(t); blo(t, Fl.meadow([67, 79, -9, 10], 130, seed=20, size=0.8, keep=YARD))
    for w_, x_, z_, y_, g_, p_ in (('ren_slip', 75.2, -5.6, 226, 'happy', dict(rSx=0.3)), ('bell_pj', 73.2, 6.3, 246, 'happy', dict(rSx=1.35, lSx=1.35, rSz=-0.42, lSz=0.42)), ('tim_pj', 72.9, -1.3, 268, 'happy', dict(rSx=1.3)), ('teach_pj', 69.0, -4.9, 270, 'happy', dict(rSx=1.2)), ('big_pj', 69.8, 1.1, 270, 'smile', dict(rSx=1.35, lSx=1.35, rSz=-0.3, lSz=0.3)), ('gran_pj', 71.4, -8.2, 262, 'happy', dict(rSx=1.2)), ('dino_pj', 74.4, 2.7, 262, 'laugh', dict(rSx=2.3)), ('otto_pj', 69.2, 6.3, 258, 'smile', dict(rSx=1.2)), ('jog_pj', 65.4, 0.0, 270, 'happy', dict(rSx=1.2)), ('mail_pj', 60.9, -2.8, 270, 'smile', dict(rSx=1.2)), ('omar', 61.8, 2.0, 270, 'happy', {}), ('ida', 59.0, 0.2, 270, 'happy', {}), ('zuri', 58.4, -4.6, 270, 'happy', {}), ('finn', 58.6, 4.4, 270, 'smile', {}), ('mei', 56.0, -2.0, 270, 'smile', {}), ('jonah', 55.8, 2.2, 270, 'smile', {})): put(t, w_, x_, z_, y_, 0, g_, **p_)
    for p_, w_ in (('ft', 'teach_pj'), ('fd', 'tim_pj'), ('fr', 'gran_pj'), ('fp', 'dino_pj'), ('fc', 'mail_pj'), ('fd2', 'jog_pj'), ('ft2', 'otto_pj')): hold(t, p_, w_)
    attach(t, 'bl', 'big_pj', 'torso', (0, 0.67, -1.5), (0, 0, 0), 0.85); attach(t, 'bowl', 'bell_pj', 'torso', (0, 0.69, -1.5), (0, 0, 0), 1.6)      # lying on both hands
    if who_: put(t, 'moss_well', 76.7, 0.0, 91, 0.5, f); attach(t, 'band', 'moss_well', 'head', (0, 0, 0), (0, 0, 0), 1.0)
t = S(63) - 0.05; tw_ = W(63, 'with') - 0.06; tb_ = W(63, 'blankets') - 0.14; to_ = W(63, 'one') - 0.1
clear(t); light(t, 'kindmorn'); grade(t, 'auto'); athome(t, 'shock'); fx(t, 'chime'); fx(t + 0.6, 'knock_soft'); petals(t, 2.2, [70, 7, 0], 24, (6, 1.5, 6))
shot('S65 That morning, sixty-three people stood at his door, (the whole town)', t, cam([78.2, 9.6, 8.4], [64.0, 2.4, -0.6]), cam([78.0, 12.0, 3.4], [62.0, 1.0, 0.0]), fov=(58, 62), ease='drift', **STR)
t = tw_
clear(t); athome(t, who_=False); place(t, 'ren_slip', OFF[0], OFF[1], 0); fx(t, 'pop'); ps(t, 1.4, 'steam', [74.9, 3.6, 5.8], n=14, size=[0.2, 0.8]); shot('S66 with soup,', t, cam([77.4, 7.5, 7.9], [73.5, 3.7, 6.4]), cam([77.1, 7.3, 7.8], [73.5, 3.8, 6.4]), fov=(64, 62), ease='drift', **STR)
t = tb_
place(t, 'dino_pj', OFF[0], OFF[1], 0); hide(t, 'fp'); place(t, 'tim_pj', OFF[0], OFF[1], 0); hide(t, 'fd'); fx(t, 'pop'); shot('S66b and blankets,', t, cam([76.2, 7.2, 0.5], [70.0, 3.7, 1.0]), cam([75.7, 7.0, 0.5], [70.0, 3.8, 1.0]), fov=(54, 51), ease='drift', **STR)
t = to_
clear(t); doors(t, moss=180); town(t); blo(t, Fl.meadow([64, 79, -9, 10], 90, seed=20, size=0.8, keep=YARD))
for k_, (w_, p_, z_, x_) in enumerate((('gran_pj', 'fr', 3.4, 69.6), ('tim_pj', 'fd', -0.4, 69.9), ('teach_pj', 'ft', -4.4, 69.4), ('mail_pj', 'fc', -8.8, 69.8))): put(t, w_, x_, z_, 270, 0, 'happy', rSx=1.35, rSz=-0.08); hold(t, p_, w_); move(t + 0.12 * k_, w_, 2, 0.15, rSx=1.62, rSz=-0.08)
fx(t, 'pop'); fx(t + 0.2, 'ding'); shot('S66c and one flower each', t, cam([76.2, 4.8, 2.4], [70.0, 3.8, 2.0]), cam([76.2, 4.8, -3.6], [70.0, 3.8, -4.0]), fov=(60, 60), ease='inout', **STR)

# ================================================================ 64-66. Mr Moss looked at all of us, and wiped his eyes. "Get off my grass," he said. And then he laughed.
t = S(64) - 0.05; tk = W(64, 'and') - 0.06
clear(t); athome(t, 'sad'); move(t, 'moss_well', 0.5, 0.2, neckY=0.5, rSx=0.1); move(t + 0.5, 'moss_well', 0.9, 0.3, neckY=-0.5, rSx=0.1); fx(t, 'silence'); lit(t, 'soft', [72.6, 6.4, 1.6])
shot('S67 Mr Moss looked at all of us, (over their heads)', t, cam([70.4, 7.6, 0.7], [77.0, 4.7, 0.0]), cam([71.0, 7.2, 0.6], [77.0, 4.8, 0.0]), fov=(50, 46), ease='in', **STR)
t = tk; d_ = S(65) - 0.06 - t
face(t, 'moss_well', 'cry'); tears(t, d_, 'moss_well')
for k_ in range(round(d_ * 30)): u_ = min(1, k_ / 9); q_ = 0.1 * math.sin(max(0, k_ - 9) * 0.55); arm(t + k_ / 30, 'moss_well', 1, world('moss_well', (1.5 - 1.8 * u_ + q_, 1.6 + 3.5 * u_, -0.5 - 1.75 * u_)))
fx(t + 0.3, 'sob'); move(t, 'moss_well', 3, 0.15, neckX=-0.15, neckY=0)
shot('S67b and wiped his eyes', t, cam([70.6, 5.6, 1.2], [76.7, 5.3, -0.1]), cam([71.2, 5.6, 1.0], [76.7, 5.35, -0.1]), fov=(44, 41), ease='drift', **STR)
t = S(65) - 0.06
clear(t); athome(t, 'sad'); talk(W(65, 'Get') - 0.02, 'moss_well', W(65, 'he') - W(65, 'Get') - 0.25); tears(t, 1.7, 'moss_well', big=0.7); move(t, 'moss_well', 3, 0.1, neckX=-0.05); shake(t, 'moss_well', 1.7, 'neckY', 0.04, 0, 8); face(W(65, 'he') - 0.15, 'moss_well', 'smile')
shot('S68 "Get off my grass," he said', t, cam([70.8, 5.3, 1.5], [76.7, 5.3, 0.0]), cam([72.0, 5.3, 1.1], [76.7, 5.4, 0.0]), fov=(40, 36), ease='in', **STR)
t = S(66) - 0.05
clear(t); athome(t, 'laugh'); face(t, 'moss_well', 'laugh'); anim(t, 'moss_well', 'laugh', 1.2); W_ = Fl.meadow([66.8, 79.0, -17, 17], 420, seed=101, size=1.15, sun=0.04, keep=lambda x, z: abs(z) > 2.0)
for b_ in W_: b_[7] = round(t + 0.05 + 0.055 * math.hypot(b_[0] - 77, b_[2]), 3)
blo(t, W_); [face(t, w_, 'laugh') for w_ in ('bell_pj', 'tim_pj', 'teach_pj', 'gran_pj', 'ren_slip', 'big_pj')]; cheer(t + 0.1, 1.0, 'omar', 'zuri', 'ida', 'ren_slip'); burst(t + 0.1, [74, 2.0, -5], 60, 8.0, 3.6); burst(t + 0.15, [74, 2.0, 6], 60, 8.0, 3.6); fx(t, 'laugh'); fx(t + 0.1, 'cheer'); fx(t + 0.1, 'grow'); fx(t + 0.2, 'sparkle'); kick(t, 0.06, 0.4)
shot('S69 And then he laughed (and his whole bare garden blooms)', t, cam([68.6, 7.2, 3.6], [77.4, 4.2, -0.4]), cam([60.8, 9.6, 5.4], [77.6, 3.4, -0.4]), fov=(46, 62), ease='out', **STR)

# ================================================================ 67-68. He's healthy again now. But he never goes out alone anymore, because that sack is big enough for two.
t = S(67) - 0.05; d_ = S(68) - 0.05 - t
clear(t); light(t, 'kindday'); doors(t); blo(t, Fl.meadow([66.8, 79.0, -17, 17], 330, seed=101, size=1.1, sun=0.04, keep=lambda x, z: abs(z) > 2.0)); put(t, 'moss_well', 72.4, 1.4, 92, 0, 'happy'); attach(t, 'band', 'moss_well', 'head', (0, 0, 0), (0, 0, 0), 1.0); put(t, 'dino_pj', 70.4, -3.3, 92, 0, 'laugh')
for w_, a_ in (('moss_well', 0.0), ('dino_pj', 0.06)):
    X_, Z_ = (72.4, 1.4) if w_ == 'moss_well' else (70.4, -3.3); glide(t, d_, w_, (lambda X, Z, a: lambda u: (X, Z, 92, round(0.75 * abs(math.sin((u * d_ + a) * 7.5)), 3)))(X_, Z_, a_)); [move(t + 0.21 * k_, w_, 0.21, 0.1, rSz=(0.5 if k_ % 2 else 1.5), lSz=-(0.5 if k_ % 2 else 1.5), rSx=0.2, lSx=0.2) for k_ in range(5)]
[fx(t + 0.42 * k_, 'step') for k_ in range(3)]; fx(t, 'chime')
shot("S70 He's healthy again now (jumping jacks with the little one)", t, cam([61.0, 4.8, -0.5], [71.6, 3.6, -0.8]), cam([61.8, 4.6, -0.5], [71.6, 3.7, -0.8]), fov=(68, 66), ease='drift', **STR)
t = S(68) - 0.05; tk = W(68, 'because') - 0.05
def pair(t, d, x, z, dx, v, yaw, s=1.1, f='happy', band=True):
    """the two of them with the sack between them, one fist each on its neck"""
    sg = 1 if yaw == 90 else -1; A_, B_ = z + sg * 3.7, z - sg * 3.45       # Moss on the right of the picture when they come, Ren on the left
    put(t, 'moss_night', x, A_, yaw, 0, f); put(t, 'ren', x, B_, yaw, 0, f); glide(t, d, 'moss_night', lambda u: (x + dx * v * d * u, A_, yaw, 0)); glide(t, d, 'ren', lambda u: (x + dx * v * d * u, B_, yaw, 0)); gait(t, d, 'moss_night', 5.6, 0.45); gait(t, d, 'ren', 5.9, 0.5); AM, AR = AT['moss_night'], AT['ren']
    for k in range(round(d * 30)):
        u = k / 30; X = x + dx * v * u; AT['moss_night'], AT['ren'] = (X,) + AM[1:], (X,) + AR[1:]; yn = 3.02 + 0.05 * math.sin(u * 11)
        arm(t + u, 'moss_night', _side('moss_night', z), [X, yn, z + 0.25 * sg]); arm(t + u, 'ren', _side('ren', z), [X, yn, z - 0.25 * sg]); act(t + u, 'place', prop='ss', pos=[round(X, 3), round(yn - 2.25 * s, 3), z], yaw=yaw, pitch=0, roll=round(3 * math.sin(u * 5.6), 2), scale=s, step='prop')
    PON.add('ss'); act(t, 'show', prop='ss'); band and attach(t, 'band', 'moss_night', 'head', (0, 0, 0), (0, 0, 0), 1.0)
_side = lambda who, z: 1 if rgt(AT[who][2])[1] * (z - AT[who][1]) > 0 else -1
clear(t); light(t, 'kindnight'); doors(t); d_ = tk - t; pair(t, d_, 22.0, 0.0, -1, 2.6, 90); blo(t, Fl.steps([(60, 3.4), (22 - 2.6 * d_, 3.4)], t - 38 / 2.6, 2.6, per=(7, 10), spread=1.9, seed=111, sun=0.02) + Fl.steps([(60, -3.1), (22 - 2.6 * d_, -3.1)], t - 38 / 2.6, 2.6, per=(7, 10), spread=1.9, seed=112, sun=0.02)); lit(t, 'gold', [14, 6, 0]); [fx(t + 0.4 * k_, 'step') for k_ in range(4)]; fx(t, 'hoot')
shot('S71 But he never goes out alone anymore,', t, cam([7.4, 7.2, 1.0], [20.6, 2.9, 0.2]), cam([3.4, 7.8, 0.8], [16.8, 2.7, 0.2]), fov=(58, 58), ease='linear', **STR)
t = tk; d_ = S(69) - 0.06 - t
clear(t); doors(t); pair(t, d_, 2.0, 0.0, -1, 2.4, 90); blo(t, Fl.steps([(24, 3.4), (2 - 2.4 * d_, 3.4)], t - 22 / 2.4, 2.4, per=(6, 9), spread=1.2, seed=113, sun=0.02) + Fl.steps([(24, -3.1), (2 - 2.4 * d_, -3.1)], t - 22 / 2.4, 2.4, per=(6, 9), spread=1.2, seed=114, sun=0.02)); [fx(t + 0.3 * k_, 'pop') for k_ in range(6)]; stars(t, d_, [1, 1.2, 0], 26, (4, 0.6, 3))
shot('S71b because that sack is big enough for two (from behind: two trails)', t, cam([15.4, 3.4, 0.3], [1.0, 3.0, 0.1]), cam([12.0, 5.2, 0.3], [-4.6, 2.8, 0.1]), fov=(56, 56), ease='linear', **STR)

# ================================================================ 69. And on Fridays, when they count the flowers, I don't know my number.
t = S(69) - 0.06; tk = W(69, 'I') - 0.05
clear(t); light(t, 'kindclass'); klass(t, 'ch2', 'smile', neckX=0.0); put(t, 'teach', 54.7, 8.0, 330, 0, 'confused', rSx=1.3, rSz=0.95); [face(t, w_, 'shock') for w_ in ('zuri', 'mei', 'omar', 'ida')]; face(t, 'tim', 'laugh'); fx(t, 'bell'); fx(t + 0.8, 'ding'); fx(t + 1.0, 'ding'); fx(t + 1.2, 'ding')
shot('S72 And on Fridays, when they count the flowers, (Ren: ?)', t, cam([60.4, 6.5, -1.6], [60.1, 6.1, 9.7]), cam([59.2, 4.9, 3.6], [58.95, 4.72, 9.7]), fov=(56, 46), ease='inout', **INS)
t = tk
clear(t); klass(t, 'ch2', 'happy', neckX=0.02); move(t + 0.25, 'ren', 1.2, 0.15, rSx=0.7, lSx=0.7, rSz=0.5, lSz=-0.5); face(t + 0.5, 'ren', 'laugh') if False else None; place(t, 'tim', OFF[0], OFF[1], 0); fx(t + 0.25, 'pop')
shot("S72b I don't know my number (and he does not mind)", t, cam([61.6, 5.4, 1.2], [60.0, 3.7, -5.6]), cam([61.2, 5.1, 0.2], [60.0, 3.8, -5.6]), fov=(44, 40), ease='drift', **INS)

# ================================================================ 70-71. Because kind people don't look back. They're already on their way to the next door.
t = S(70) - 0.05; d_ = S(71) - 0.05 - t
clear(t); light(t, 'kindmorn'); doors(t); pair(t, d_, 42.0, 0.0, 1, 2.8, 270); blo(t, Fl.steps([(4, -3.4), (42 + 2.8 * d_, -3.4)], t - 38 / 2.8, 2.8, per=(8, 11), spread=1.9, seed=121, sun=0.03) + Fl.steps([(4, 3.1), (42 + 2.8 * d_, 3.1)], t - 38 / 2.8, 2.8, per=(8, 11), spread=1.9, seed=122, sun=0.03)); [fx(t + 0.3 * k_, 'pop') for k_ in range(6)]; petals(t, d_, [44, 5, 0], 20, (6, 1.5, 4))
shot("S73 Because kind people don't look back (everything blooms behind them)", t, cam([56.4, 7.0, 0.8], [43.0, 2.9, -0.2]), cam([60.8, 8.0, 0.6], [47.4, 2.6, -0.2]), fov=(58, 59), ease='linear', **STR)
t = S(71) - 0.05; d_ = END - t
clear(t); light(t, 'kinddawn'); doors(t); pair(t, d_, 30.0, 0.0, 1, 2.7, 270); blo(t, Fl.steps([(8, -3.4), (30 + 2.7 * d_, -3.4)], t - 22 / 2.7, 2.7, per=(7, 10), spread=1.3, seed=123, sun=0.0) + Fl.steps([(8, 3.1), (30 + 2.7 * d_, 3.1)], t - 22 / 2.7, 2.7, per=(7, 10), spread=1.3, seed=124, sun=0.0)); blo(t, [Fl.one('daisy', 23.2, 0.3, 1.5, yaw=60, t0=E(71) + 0.35)]); petals(t, d_, [32, 6, 0], 26, (9, 2, 5)); [fx(t + 0.3 * k_, 'pop') for k_ in range(7)]; fx(E(71) + 0.35, 'pop'); fx(E(71) + 0.45, 'grow'); fx(E(71) + 0.9, 'ding'); stars(E(71) + 0.8, 1.2, [23.2, 2.0, 0.3], 18, (0.6, 0.6, 0.6))
shot("S74 They're already on their way to the next door (into the sunrise; one last daisy)", t, cam([16.6, 4.6, 0.6], [33.0, 3.2, -0.1]), cam([18.6, 2.1, 1.0], [30.0, 2.5, -0.1]), fov=(56, 54), ease='inout', **STR)
