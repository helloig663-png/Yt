# The scenes, in order (run by build_story.py). t = seconds of the finished voice; S(i) / E(i) = start / end of sentence i, W(i, word) = a word's time.
HX = 7.9                                                                   # Ren's seat (table 3); Tyler sits at x 11.4, z 3.35
def table_cam(name, t, d0=0.0, d1=0.0, fov=(60, 54), x0=9.0, x1=9.4, y=5.4, z0=-4.7, z1=-3.9, lx=9.85, ly=3.9, **kw):
    shot(name, t, cam([x0, y, z0], [lx, ly, 3.0]), cam([x1, y - 0.2, z1], [lx, ly + 0.15, 3.0]), fov=fov, **kw)


# ================================================================ 0. In this world, food tastes like whatever the cook was feeling.
G1, G2, G3 = 0.0, W(0, 'food') - 0.06, W(0, 'whatever') - 0.05
lamps(0, 1); GP = [60.0, 3.24, 0.5]
for t, f_, pot_, light_, c_ in ((G1, 'laugh', 'gpot_h', 'gold', (1, 0.86, 0.5)), (G2, 'cry', 'gpot_s', 'cold', (0.6, 0.8, 1)), (G3, 'happy', 'gpot_c', 'pink', (1, 0.6, 0.76))):
    clear(t); light(t, 'granday'); grade(t, 'tears' if f_ == 'cry' else 'auto')
    put(t, 'gran', 60.0, 3.35, 0, 0.75, f_, neckX=-0.14, lSx=0.2); stir(t, 1.6, 'gran', (60.0, 0.5), scale=0.8, r=0.22, y=5.0, soup=3.76, period=0.8); pplace(t, pot_, GP, yaw=20, scale=0.4); lit(t, light_, [60, 4.9, -0.7]); steam(t, 1.6, 60, 4.5, 0.5, 0.6, c_, 14, 0.2); fx(t + 0.02, 'simmer')
fx(G1 + 0.05, 'laugh'); ps(G1, 0.8, 'twinkle', [60, 5.4, 0.5], n=30, box=[1.2, 0.8, 0.8]); fx(G2, 'womp'); fx(G2 + 0.05, 'sob'); tears(G2, G3 - G2, 'gran', big=1.4); shake(G2, 'gran', G3 - G2, 'neckX', 0.08, -0.2); fx(G3, 'sparkle'); notes(G3, 1.3, [60, 6.1, 4.3], n=7, spread=2.6, rise=1.6, s=0.62, model='hr')
shot('S01 In this world, (Grandma laughs over a pot: the soup shines gold)', G1, cam([60.6, 6.3, -3.0], [60.0, 4.4, 1.6]), cam([60.4, 6.5, -3.6], [60.0, 4.5, 1.8]), fov=(46, 54), ease='out', **HOM)
shot('S01b food tastes like (she cries: the same pot turns blue)', G2, cam([59.4, 6.2, -3.2], [60.0, 4.5, 1.6]), cam([59.5, 6.2, -3.6], [60.0, 4.5, 1.6]), fov=(52, 54), ease='drift', **HOM)
shot('S01c whatever the cook was feeling (she is in love: pink, hearts everywhere)', G3, cam([60.3, 6.3, -3.6], [60.0, 4.6, 1.6]), cam([60.0, 6.6, -5.0], [60.0, 4.9, 1.8]), fov=(54, 58), ease='inout', **HOM)

# ================================================================ 1. When the pizza guy got dumped, the whole town cried over pepperoni.
t = S(1) - 0.05
clear(t); light(t, 'softday'); grade(t, 'tears')
put(t, 'pizza', 0.2, 5.4, 352, SW, 'sad'); carry(t, 'pizza', 'pbox', 1.1, 1.05, 0.72, ahead=0.35, dy=-0.05); tb_ = W(1, 'dumped') - 0.04; HY = 7.05; pplace(t, 'hw', [0.2, HY, 5.0], yaw=0, scale=1.25)
for k_ in range(3):                                                         # his heart beats twice, then it cracks in two
    Pp(t + 0.24 * k_, 'scale', 'hw', to=1.42, d=0.1); Pp(t + 0.24 * k_ + 0.1, 'scale', 'hw', to=1.25, d=0.12)
hide(tb_, 'hw'); pplace(tb_, 'hbL', [0.2, HY, 5.0], yaw=0, scale=1.25); pplace(tb_, 'hbR', [0.2, HY, 5.0], yaw=0, scale=1.25)
pmove(tb_ + 0.02, 'hbL', [-0.02, HY - 0.02, 5.0], 0.14, ease='out', roll=-13); pmove(tb_ + 0.02, 'hbR', [0.42, HY - 0.02, 5.0], 0.14, ease='out', roll=13); pmove(tb_ + 0.32, 'hbL', [-0.5, HY - 1.0, 5.0], 0.5, ease='in', roll=-58); pmove(tb_ + 0.38, 'hbR', [0.9, HY - 1.2, 5.0], 0.5, ease='in', roll=64)
fx(t, 'heartbeat'); fx(tb_, 'crack'); face(tb_, 'pizza', 'cry'); tears(tb_, S(1) + 1.4 - tb_, 'pizza'); shake(tb_, 'pizza', 0.7, 'neckX', 0.08, -0.2); fx(tb_ + 0.1, 'sob')
shot('S02 When the pizza guy got dumped (his heart breaks over his head)', t, cam([-0.6, 5.2, -2.6], [0.2, 5.3, 5.4]), cam([-0.4, 5.2, -1.4], [0.2, 5.35, 5.4]), fov=(54, 50), ease='inout', **TWN)
t = W(1, 'the', 1) - 0.05
clear(t); SITS = {'briggs': (-5.7, 9.4, 270), 'mom': (-0.6, 9.7, 90), 'stone': (0.6, 7.5, 270), 'gran': (5.9, 7.7, 90), 'tyler': (-11.7, 8.2, 270), 'clown': (11.7, 9.6, 90)}
for w_, (x_, z_, y_) in SITS.items():
    put(t, w_, x_, z_, y_, round(0.15 + SEAT - 0.1 - 1.55 * cast[w_].get('scale', 1), 3), 'cry', rHx=1.5, lHx=1.5, rSx=0.1, lSx=0.1, neckY=0.95 if y_ > 180 else -0.95); shake(t, w_, 1.0, 'neckX', 0.09, -0.1)
tears(t, 1.1, *SITS, up=3.2, big=1.5); 
for p_, (x_, z_) in zip(('piz', 'piz2', 'piz3'), ((-3.0, 9.4), (3.2, 8.0), (9.0, 9.6))):
    pplace(t, p_, [x_, 3.23, z_], yaw=30, scale=0.9)
fx(t, 'sob'); fx(t + 0.3, 'sob')
shot('S02b the whole town cried (every table of the terrace, fountains of tears)', t, cam([-5.8, 6.7, -4.4], [-2.4, 4.0, 8.8]), cam([-5.2, 6.2, -3.0], [-2.4, 4.05, 8.8]), fov=(64, 62), ease='inout', **TWN)
t = W(1, 'over') - 0.05
clear(t, 'briggs', 'mom', 'piz', 'piz2'); tears(t, 1.0, 'briggs', up=2.6); shake(t, 'briggs', 1.0, 'neckX', 0.1, -0.3); fx(t + 0.1, 'drip'); fx(t + 0.4, 'drip'); fx(t + 0.7, 'drip')
shot('S02c over pepperoni (Coach Briggs, crying onto his pizza)', t, cam([-0.8, 6.0, 5.4], [-5.1, 4.9, 9.4]), cam([-1.4, 5.9, 6.0], [-5.2, 4.95, 9.4]), fov=(52, 49), ease='drift', **TWN)

# ================================================================ 2. My grandma's cookies make you giggle for an hour.
t = S(2) - 0.05
clear(t); light(t, 'granday'); grade(t, 'auto'); pplace(t, 'coo', [60.0, 3.24, 0.4], scale=1.0); put(t, 'gran', 62.25, 3.6, 8, 0.1, 'laugh', rSx=0.1, lSx=0.1); put(t, 'ren', 57.75, 3.6, 350, 0.35, 'smile', rSx=1.5, rSz=-0.1); attach(t, 'coo1', 'ren', 'rhand', (0, -0.2, -0.45), (-60, 0, 0), 1.0); fx(t, 'chime')
shot("S03 My grandma's cookies (a mountain of them, her laughing behind it)", t, cam([60.6, 4.8, -3.0], [60.0, 3.9, 1.8]), cam([60.2, 5.4, -5.4], [60.0, 4.1, 2.0]), fov=(50, 64), ease='out', **HOM)
t = W(2, 'make') - 0.04
face(t, 'ren', 'laugh'); hide(t, 'coo1')
for w_ in ('ren', 'gran'):
    anim(t, w_, 'laugh', 1.6)
fx(t, 'laugh'); fx(t + 0.55, 'laugh'); fx(t + 1.0, 'laugh'); fx(t, 'pop'); ps(t, 1.5, 'twinkle', [60, 5.4, 2.6], n=26, box=[2.6, 1.2, 0.8]); kick(t, 0.1, 0.8)
shot('S03b make you giggle for an hour (both of them cannot stop)', t, cam([59.4, 5.6, -5.6], [60.0, 4.3, 3.2]), cam([59.6, 5.5, -5.0], [60.0, 4.4, 3.2]), fov=(64, 62), ease='drift', **HOM)

# ================================================================ 3-4. And my food? It tastes like nothing.
t = S(3) - 0.05
clear(t); light(t, 'homenight'); fx(t, 'silence'); fx(t, 'tick')
RT = dict(rHx=1.5, lHx=1.5, rSx=0.12, rSz=0.02, lSx=0.12, lSz=-0.02)
put(t, 'ren', -3.4, 0.4, 270, SEAT - 1.7, 'neutral', **RT); pplace(t, 'din', [-1.3, 3.22, 0.4], yaw=90); lit(t, 'soft', [-0.4, 5.8, -1.6])
shot('S04 And my food? (a dark kitchen, one plate of white noodles)', t, cam([3.0, 6.2, -4.6], [-1.6, 3.6, 0.6]), cam([2.0, 5.8, -3.8], [-1.8, 3.7, 0.6]), fov=(56, 52), ease='inout', **HOM)
t = S(4) - 0.05
spoon(t, 'ren', d=1.6); shake(t + 0.2, 'ren', 0.7, 'neckX', 0.03, 0.0, 6); fx(t + 0.2, 'slurp'); fx(W(4, 'nothing') - 0.05, 'womp')
shot('S04b It tastes like nothing (he chews; not a thing happens in his face)', t, cam([1.4, 5.0, -0.7], A('ren', 4.7)), cam([0.3, 4.9, -0.2], A('ren', 4.72)), fov=(42, 32), ease='in', **HOM)

# ================================================================ 5. Mom works nights, so I make my own dinner, and every time, it's like chewing warm air.
t = S(5) - 0.05
clear(t); lamps(t, 1); lit(t, 'warm', [-5.4, 6.8, -3.6]); put(t, 'mom', -5.6, -1.6, 292, 0, 'smile'); anim(t, 'mom', 'wave', 1.4); put(t, 'ren', -4.5, 2.1, 20, 0, 'sad'); fx(t + 0.1, 'chime')
shot('S05 Mom works nights (at the door in her blue scrubs, waving)', t, cam([1.0, 5.7, -5.0], [-4.9, 4.4, 0.1]), cam([0.4, 5.5, -4.6], [-4.9, 4.4, 0.1]), fov=(68, 64), ease='drift', **HOM)
t = W(5, 'so') - 0.05
clear(t); put(t, 'ren', -3.4, 3.55, 180, 0.12, 'neutral', neckX=-0.2, lSx=0.1); stir(t, 1.2, 'ren', (-3.4, 5.6), scale=0.72, r=0.26, y=4.45, soup=3.45); lit(t, 'soft', [-1.0, 6.2, 4.2]); steam(t, 1.2, -3.4, 4.3, 5.6, 0.4); fx(t, 'simmer')
shot('S05b so I make my own dinner (alone at the stove, the window black)', t, cam([0.9, 5.8, 5.4], [-3.3, 4.2, 4.5]), cam([0.5, 5.7, 5.5], [-3.3, 4.2, 4.5]), fov=(56, 53), ease='drift', **HOM)
t = W(5, 'and') - 0.05
clear(t); put(t, 'ren', -3.4, 0.4, 270, SEAT - 1.7, 'neutral', **RT); pplace(t, 'din', [-1.3, 3.22, 0.4], yaw=90); lit(t, 'soft', [-0.4, 5.8, -1.6]); fx(t + 0.1, 'tick'); fx(t + 0.5, 'tick')
shot('S05c and every time (two chairs, one plate)', t, cam([4.6, 7.2, -5.6], [0.2, 2.8, 0.6]), cam([5.2, 7.4, -5.9], [0.3, 2.8, 0.6]), fov=(66, 68), ease='drift', **HOM)
t = W(5, "it's") - 0.05
ta_ = W(5, 'warm') - 0.1
face(ta_, 'ren', 'blank'); ps(ta_, 0.7, 'steam', {'actor': 'ren', 'y': 4.4, 'f': 0.9, 'r': 0}, n=16, box=[0.05, 0.05, 0.05], vel=[0.7, 0.25, -0.3], size=[0.16, 0.6], op=0.4); fx(ta_, 'whoosh')
shot("S05d it's like chewing warm air (he opens his mouth: only a little cloud comes out)", t, cam([1.6, 5.1, -1.6], [-2.6, 4.5, 0.4]), cam([1.0, 5.0, -1.2], [-2.5, 4.5, 0.4]), fov=(46, 40), ease='inout', **HOM)

# ================================================================ 6. But nobody could beat Miss Rosa, our lunch lady.
t = S(6) - 0.05
clear(t); light(t, 'lunchday'); fx(t, 'whoosh'); fx(t + 0.05, 'bell'); fx(t + 0.2, 'cheer')
lunch(t, 'happy', ('ren', 'tyler', 'bully1', 'zuri', 'bully2', 'ida', 'finn', 'jonah')); pplace(t, 'vend', VEND[:3], yaw=VEND[3]); cobb_door(t); put(t, 'rosa', -5.2, -18.2, 180, 0.7, 'happy'); pplace(t, 'serve', [-6.6, 3.5, -15.8], yaw=20, scale=0.5); stir(t, 0.95, 'rosa', (-6.6, -15.8), scale=0.72, r=0.3, y=5.35, soup=4.4); pplace(t, 'stray', [-4.2, 3.5, -15.5], yaw=180)
shot('S06 But nobody could beat (doors open on a cafeteria full of sun and laughing kids)', t, cam([21.0, 9.4, 14.4], [-5.0, 2.8, -8.6]), cam([15.4, 8.4, 11.0], [-5.0, 3.2, -10.6]), fov=(66, 58), ease='inout')
t = W(6, 'Miss') - 0.06
clear(t); put(t, 'rosa', -5.2, -18.2, 180, 0.7, 'happy'); pplace(t, 'serve', [-6.6, 3.5, -15.8], yaw=20, scale=0.5); stir(t, 1.6, 'rosa', (-6.6, -15.8), scale=0.72, r=0.3, y=5.35, soup=4.4, hand=1.2); pplace(t, 'stray', [-4.2, 3.5, -15.5], yaw=180); steam(t, 1.2, -6.6, 4.9, -15.8, 0.6); move(t + 0.35, 'rosa', 1.0, 0.15, neckY=-0.15); fx(t + 0.1, 'sparkle')
shot('S06b Miss Rosa, our lunch lady (over the counter: her smile, the ladle, a full bowl)', t, cam([-2.8, 6.6, -9.2], [-4.9, 5.5, -17.6]), cam([-3.4, 6.5, -10.4], [-4.9, 5.5, -17.6]), fov=(54, 49), ease='inout')

# ================================================================ 7. One spoonful of her soup felt like a snow day.
t = S(7) - 0.05
clear(t); lunch(t, 'happy', ('ren', 'tyler')); face(t, 'ren', 'smile'); spoon(t, 'ren'); fx(t + 0.45, 'slurp'); steam(t, 1.3, HX, 3.9, 1.6, 0.3)
face(t + 0.75, 'ren', 'shock')
shot('S07 One spoonful of her soup (spoon to his mouth, his eyes go wide)', t, cam([7.0, 5.2, -1.6], A('ren', 4.7)), cam([7.2, 5.1, -0.9], A('ren', 4.75)), fov=(46, 38), ease='inout')
t = W(7, 'felt') - 0.05
clear(t); lunch(t, 'happy', ('ren', 'tyler', 'omar', 'mei'), 'laugh')
cheer(t, 1.4, 'ren', 'tyler', 'omar', 'mei')
ps(t, 1.4, 'confall', [9.6, 9.0, 1.4], n=130, box=[6, 0.8, 4], cols=[[1, 1, 1], [0.88, 0.95, 1]], size=[0.1, 0.09], vel=[0, -1.8, 0]); fx(t, 'chime'); fx(t + 0.1, 'cheer'); fx(t, 'sparkle')
table_cam('S07b felt like a snow day (it snows over the table, arms in the air)', t, fov=(66, 63), z0=-4.8, z1=-5.4, ease='drift')

# ================================================================ 8. Bullies shared their dessert.
t = S(8) - 0.05
clear(t); lunch(t, 'happy', ('bully1', 'zuri', 'bully2'), 'smile'); BX = 9.5 - 3.4
move(t, 'bully1', 1.6, 0.05, neckY=0.4); PON.add('cup'); act(t, 'show', prop='cup')
for k_ in range(43):                                                            # his hand pushes the cupcake over the table to her
    u_ = max(0, min(1, (k_ / 30 - 0.05) / 0.5)); u_ = u_ * u_ * (3 - 2 * u_); H_ = arm(t + k_ / 30, 'bully1', -1, [7.75 + 0.75 * u_, 3.98, -7.9 + 0.1 * u_]); act(t + k_ / 30, 'place', prop='cup', pos=[round(H_[0] + 0.42, 3), TOP, round(H_[2] + 0.72, 3)], yaw=0, pitch=0, roll=0, scale=0.62, step='prop')
move(t, 'zuri', 1.6, 0.05); face(t + 0.45, 'zuri', 'happy'); fx(t + 0.45, 'ding'); move(t, 'zuri', 1.6, 0.05, neckY=-0.4)
shot('S08 Bullies shared their dessert (the big one gives his cupcake to little Zuri)', t, cam([6.8, 5.6, -0.2], [8.2, 4.1, -9.2]), cam([7.2, 5.4, -1.2], [8.2, 4.2, -9.2]), fov=(63, 59), ease='inout')

# ================================================================ 9. Even Principal Stone hummed.
t = S(9) - 0.05
clear(t); put(t, 'stone', 0.0, -6.4, 178, 0, 'neutral'); carry(t, 'stone', 'stray', 1.06, 1.0, 0.92, rot=(0, 180, 0), ahead=0.17, dy=-0.05); shake(t + 0.2, 'stone', 1.0, 'neckY', 0.16, 0.0, 4)
fx(W(9, 'hummed') - 0.35, 'hum'); notes(t + 0.2, 1.1, [0.6, 6.4, -5.6], n=5, spread=1.4, rise=1.6, s=0.8, yaw=180)
shot('S09 Even Principal Stone hummed (a face like a brick, music notes over his head)', t, cam([1.0, 5.4, 0.4], [0.0, 5.2, -6.4]), cam([0.7, 5.3, -0.6], [0.0, 5.3, -6.4]), fov=(50, 44), ease='drift')

# ================================================================ 10. And Mr. Cobb, the janitor, stood by the door every single day, just to watch us eat.
t = S(10) - 0.05
clear(t); cobb_door(t); fx(t + 0.1, 'clink'); lit(t, 'soft', [17.4, 6.6, 2.4])
shot('S10 And Mr. Cobb, the janitor (from his boots and keys up to his kind face)', t, cam([14.6, 2.4, 0.4], [21.3, 2.4, 4.4]), cam([14.8, 4.6, 0.8], [21.4, 4.4, 4.4]), fov=(50, 48), ease='inout')
t = W(10, 'stood') - 0.05
clear(t); cobb_door(t); lunch(t, 'happy', ('ren', 'tyler', 'bully1', 'zuri', 'bully2', 'ida', 'finn', 'jonah')); fx(t, 'laugh')
shot('S10b stood by the door every single day (over his shoulder: the whole room, eating)', t, cam([23.3, 6.5, 9.0], [14.6, 3.4, -2.5]), cam([23.3, 6.4, 8.6], [14.6, 3.5, -2.7]), fov=(66, 62), ease='drift')
t = W(10, 'just') - 0.05
clear(t); cobb_door(t); lit(t, 'soft', [18.4, 5.8, 2.4]); face(t + 0.5, 'cobb', 'happy'); fx(t, 'chime')
shot('S10c just to watch us eat (his face, smiling at them)', t, cam([16.6, 5.1, 2.2], A('cobb', 4.75)), cam([17.4, 5.0, 2.6], A('cobb', 4.75)), fov=(40, 34), ease='drift')

# ================================================================ 11. Then one Monday, I took a bite, and my eyes started burning.
t = S(11) - 0.05
clear(t); lunch(t, 'sad', ('ren', 'tyler', 'bully1', 'zuri', 'bully2'), 'happy'); fx(t, 'bell'); fx(t + 0.1, 'knock_soft')
shot('S11 Then one Monday (the same room; by the door there is nobody)', t, cam([1.6, 7.4, 8.4], [15.0, 3.4, 1.0]), cam([2.6, 7.0, 7.8], [15.4, 3.4, 1.2]), fov=(62, 58), ease='inout')
t = W(11, 'I') - 0.05
clear(t); lunch(t, 'sad', ('ren', 'tyler'), 'happy'); face(t, 'ren', 'smile'); spoon(t, 'ren'); fx(t + 0.3, 'slurp')
shot('S11b I took a bite', t, cam([9.0, 5.0, -2.4], [8.4, 4.4, 3.2]), cam([8.4, 4.9, -1.4], [8.1, 4.5, 3.3]), fov=(50, 42), ease='inout')
t = W(11, 'and') - 0.05
light(t, 'lunchsad'); grade(t, 'cozy'); grade(t + 0.05, 'tears', 0.6); face(t, 'ren', 'shock'); face(t + 0.45, 'ren', 'sad'); tb_ = W(11, 'burning') - 0.02; face(tb_, 'ren', 'cry'); tears(tb_, 0.6, 'ren'); fx(t, 'riser'); fx(tb_, 'drip'); fx(tb_ + 0.05, 'sob')
shot('S11c and my eyes started burning (closer and closer; the colour drains out of the room)', t, cam([7.6, 5.0, -0.2], A('ren', 4.75)), cam([7.7, 4.95, 0.5], A('ren', 4.8)), fov=(38, 30), ease='in')

# ================================================================ 12. Tyler was crying into his milk.
t = S(12) - 0.05
clear(t); lunch(t, 'sad', ('mei',), 'cry'); seat(t, 'tyler', *SEATS['tyler'], 'cry', neckX=-0.3); MX, MZ = 9.5 + SEATS['tyler'][2], 1.75      # one big carton between his hands, nothing else near it
pplace(t, 'milk2', [MX, TOP, MZ], yaw=180, scale=1.7); place(t, 'tyler', MX, 3.62, 0, round(SEAT - 0.2 - 1.5 * 0.9 + 0.25, 3)); H_ = [arm(t, 'tyler', s_, [MX + s_ * 0.8, 4.0, MZ], d=2.0) for s_ in (1, -1)]
tears(t, 1.5, 'tyler', big=2.0); shake(t, 'tyler', 1.4, 'neckX', 0.08, -0.32); fx(t, 'sob'); fx(t + 0.4, 'drip'); fx(t + 0.7, 'drip'); fx(t + 1.0, 'drip')
shot('S12 Tyler was crying into his milk (drops fall into the open carton)', t, cam([MX + 0.9, 5.6, -1.7], [MX, 3.95, 3.2]), cam([MX + 0.6, 5.5, -1.1], [MX, 3.95, 3.2]), fov=(50, 45), ease='drift')

# ================================================================ 13. Coach Briggs was hugging the vending machine.
t = S(13) - 0.05
clear(t); pplace(t, 'vend', VEND[:3], yaw=VEND[3]); put(t, 'briggs', -19.0, 2.4, 92, 0, 'cry', rSx=1.45, rSz=0.5, lSx=1.45, lSz=-0.5, neckY=1.0); shake(t, 'briggs', 1.8, 'neckX', 0.07, 0.0); tears(t, 1.8, 'briggs', big=1.4); fx(t, 'sob'); fx(t + 0.7, 'sob'); puddles(t, 9)
for k_ in range(6):
    Pp(t + 0.3 * k_, 'wobble', 'vend', amp=1.0, d=0.28)
shot('S13 Coach Briggs was hugging (the big man, arms round the machine)', t, cam([-15.4, 5.4, 10.6], [-20.4, 4.3, 2.2]), cam([-16.0, 5.3, 9.6], [-20.3, 4.4, 2.2]), fov=(56, 52), ease='inout')
t = W(13, 'the') - 0.05
fx(W(13, 'vending'), 'rattle')
shot('S13b the vending machine (his wet cheek against the glass)', t, cam([-18.0, 5.6, 7.6], [-19.8, 5.0, 2.4]), cam([-18.2, 5.5, 6.9], [-19.8, 5.0, 2.4]), fov=(46, 42), ease='drift')

# ================================================================ 14. In ten seconds, the whole cafeteria was sobbing.
t = S(14) - 0.05
clear(t); lunch(t, 'sad', ALLK, 'cry'); puddles(t, 13, grow=1.6); pplace(t, 'vend', VEND[:3], yaw=VEND[3]); put(t, 'rosa', -4.0, -17.8, 180, 0, 'cry')
for w_ in ALLK:
    shake(t, w_, 2.4, 'neckX', 0.08, -0.2, 7)
tears(t, 2.4, *ALLK, up=3.4, big=1.8)
for k_ in range(8):
    fx(t + 0.3 * k_, 'tick' if k_ < 4 else 'sob')
shot('S14 In ten seconds (from the ceiling: one table after the other bursts into tears)', t, cam([17.6, 8.0, 13.0], [3.0, 2.4, -3.0]), cam([15.6, 7.6, 11.2], [2.0, 2.6, -4.0]), fov=(68, 64), ease='inout')
t = W(14, 'cafeteria') - 0.05
shot('S14b the whole cafeteria was sobbing (along the faces of the table)', t, cam([3.0, 5.2, -1.0], [8.4, 4.2, -9.0]), cam([5.6, 5.2, -1.4], [9.4, 4.2, -9.2]), fov=(58, 56), ease='linear')

# ================================================================ 15. The soup was sad.
t = S(15) - 0.05
clear(t); tray(t, 'sad', *SEATS['ren']); fx(t, 'womp'); fx(t + 0.2, 'drip'); fx(t + 0.55, 'drip'); BWL = [HX - 0.29, TOP + 0.48, 1.57]
ps(t, 1.2, 'crowns', [BWL[0], BWL[1], BWL[2]], n=16, box=[0.2, 0.01, 0.2], vel=[0, 0.9, 0], size=[0.05, 0.03]); lit(t, 'cold', [HX - 1.6, 6.0, 0.4])
shot('S15 The soup was sad (straight down into a grey-blue bowl, drooping noodles, tears dropping in)', t, cam([BWL[0] + 0.25, 6.9, BWL[2] - 1.3], [BWL[0], 3.6, BWL[2]]), cam([BWL[0] + 0.12, 5.7, BWL[2] - 0.8], [BWL[0], 3.6, BWL[2]]), fov=(42, 38), ease='inout')

# ================================================================ 16. On Tuesday, it was sadder.
t = S(16) - 0.05
clear(t); lunch(t, 'sad', NEAR, 'cry'); puddles(t, 13)
for w_ in NEAR:
    shake(t, w_, 1.6, 'neckX', 0.12, -0.2, 8)
tears(t, 1.6, 'ren', 'tyler', up=4.6, big=2.2); tears(t, 1.6, 'omar', 'mei', up=4.0, big=1.8); fx(t, 'splash'); fx(t + 0.2, 'sob'); fx(t + 0.8, 'sob')
table_cam('S16 On Tuesday, it was sadder (the tears reach the ceiling)', t, fov=(66, 63), z0=-5.8, z1=-5.0, ease='inout')

# ================================================================ 17. On Wednesday, we came in raincoats.
t = S(17) - 0.05
clear(t); puddles(t, 13)
for k_, (w_, x_, z_, y_) in enumerate((('ren_rain', -1.9, -1.0, 2), ('tyler_rain', 1.95, 1.4, 6), ('zuri_rain', -4.1, 4.2, 356), ('briggs_rain', 0.4, 7.0, 2))):
    put(t, w_, x_, z_, y_, 0, 'cry'); carry(t, w_, f'uh{k_}', 1.06, 1.0, 0.92, rot=(0, 180, 0), ahead=0.3, dy=-0.05); walk(t, w_, x_ + 0.1, z_ - 3.4, 2.1, yaw=y_)
fx(t, 'splash'); fx(t + 0.35, 'splash'); fx(t + 0.75, 'splash'); fx(t + 1.2, 'splash')
shot('S17 On Wednesday, we came in raincoats (they march in, trays in their hands, crying)', t, cam([-0.6, 5.0, -13.0], [-0.8, 3.6, 2.0]), cam([-0.6, 4.6, -12.2], [-0.9, 3.7, 0.0]), fov=(64, 60), ease='inout')

# ================================================================ 18. The tears made puddles all over the floor, and they just stayed there.
t = S(18) - 0.05
clear(t); lunch(t, 'sad', ('ren', 'tyler', 'zuri', 'bully1'), 'cry'); puddles(t, 13, grow=1.4, s=1.15); tears(t, 2.0, 'ren', 'tyler', up=3); fx(t, 'drip'); fx(t + 0.4, 'drip'); fx(t + 0.7, 'splash'); fx(t + 1.2, 'drip')
shot('S18 The tears made puddles all over the floor (low over the tiles, the water spreads towards us)', t, cam([1.4, 6.8, -9.8], [5.4, 0.6, 1.0]), cam([0.9, 6.0, -8.8], [5.2, 0.8, 1.0]), fov=(62, 58), ease='inout')
t = W(18, 'and') - 0.05
clear(t); puddles(t, 13, s=1.15); pplace(t, 'bucket', [22.3, 0.2, 7.2], yaw=60); pplace(t, 'mop', [22.4, 0.45, 7.3], yaw=60); fx(t, 'wind'); fx(t + 0.3, 'drip'); lit(t, 'cold', [17.4, 7.4, 3.0])
shot("S18b and they just stayed there (evening: the empty room, the water, a mop nobody holds)", t, cam([19.4, 6.2, -10.4], [18.8, 0.9, 4.4]), cam([19.2, 5.2, -8.8], [19.2, 1.1, 4.8]), fov=(62, 58), ease='drift')

# ================================================================ 19-22. So we tried to cheer Miss Rosa up. Flowers. A puppy. We even hired a clown.
def rosa_sad(t, d):
    put(t, 'rosa', -4.0, -18.35, 180, 0.2, 'cry', rSx=0.1, lSx=0.1); shake(t, 'rosa', d, 'neckX', 0.08, -0.15); tears(t, d, 'rosa')


t = S(19) - 0.05
clear(t); puddles(t, 13); put(t, 'ren', 0.5, -2.8, 4, 0, 'smile'); walk(t, 'ren', 0.35, -6.4, 2.3, yaw=4); carry(t, 'ren', 'flo', 0.5, 1.0, 0.85, ahead=0.62, dy=-0.75); put(t, 'tyler', -3.75, -2.2, 0, 0, 'smile'); walk(t, 'tyler', -3.75, -5.8, 2.3, yaw=0); carry(t, 'tyler', 'pup', 0.48, 1.05, 0.85, ahead=0.25, dy=-0.55)
for k_ in range(4):
    fx(t + 0.1 + 0.33 * k_, 'splash' if k_ % 2 else 'step')
shot('S19 So we tried to cheer Miss Rosa up (Ren with flowers, Tyler with a puppy, marching through the puddles)', t, cam([-1.7, 4.6, -15.2], [-1.7, 4.0, -3.0]), cam([-1.7, 4.6, -15.4], [-1.7, 4.0, -6.0]), fov=(62, 64), ease='inout')
FC = lambda y=5.9, z=-9.6, x=-3.4: [x, y, z]
t = S(20) - 0.05
clear(t); rosa_sad(t, 1.2); face(t, 'rosa', 'sad'); face(t + 0.55, 'rosa', 'cry'); pplace(t, 'flo', [-2.45, 3.52, -15.7], yaw=180, scale=0.8); pplace(t, 'flo2', [-5.6, 3.52, -15.7], yaw=160, scale=0.8); fx(t, 'sparkle'); fx(t + 0.5, 'sob')
shot('S20 We brought her flowers', t, cam(FC(), [-4.0, 4.7, -17.4]), cam(FC(5.8, -10.4), [-4.0, 4.7, -17.4]), fov=(56, 52), ease='inout')
t = S(21) - 0.05
clear(t); rosa_sad(t, 1.2); pplace(t, 'pup', [-2.45, 3.52, -15.6], yaw=172, scale=0.9); fx(t, 'bark'); fx(t + 0.45, 'sob')
for k_ in range(5):
    Pp(t + 0.18 * k_, 'wobble', 'pup', amp=5, d=0.17)
shot('S21 We brought her a puppy (it sits on the counter, she cries even harder)', t, cam([-3.6, 5.6, -9.0], [-3.3, 4.6, -17.0]), cam([-3.5, 5.5, -9.8], [-3.3, 4.6, -17.0]), fov=(50, 46), ease='inout')
t = S(22) - 0.05
clear(t); rosa_sad(t, 1.5); put(t, 'clown', -7.4, -12.4, 206, 0, 'laugh'); anim(t, 'clown', 'cheer', 1.4); fx(t, 'squeak'); fx(t + 0.3, 'squeak'); fx(t + 0.6, 'laugh'); fx(t + 0.9, 'sob'); notes(t, 1.2, [-7.2, 6.6, -12.0], n=4, spread=1.2, rise=1.2, s=0.6)
shot('S22 We even hired a clown (he dances in front of the hatch; behind him she sobs)', t, cam([-4.8, 6.4, -3.0], [-5.4, 4.4, -14.0]), cam([-4.9, 6.2, -3.8], [-5.4, 4.5, -14.0]), fov=(64, 60), ease='drift')

# ================================================================ 23. The next day, the soup tasted like a clown crying in the rain.
t = S(23) - 0.05
clear(t); lunch(t, 'sad', ('ren', 'tyler', 'mei'), 'sad'); puddles(t, 8); spoon(t, 'ren'); fx(t + 0.5, 'slurp'); face(t + 0.8, 'ren', 'confused')
shot('S23 The next day, the soup tasted (he tries a spoonful, very carefully)', t, cam([8.8, 5.2, -2.2], [8.4, 4.4, 3.2]), cam([8.4, 5.0, -1.4], [8.2, 4.5, 3.2]), fov=(52, 46), ease='inout')
t = W(23, 'like') - 0.05
clear(t); light(t, 'postrain'); put(t, 'clown', -13.2, 2.6, 352, RD, 'cry', rSx=0.3, lSx=0.3); shake(t, 'clown', 1.8, 'neckX', 0.09, -0.2); tears(t, 1.8, 'clown', up=2.6); pplace(t, 'rp', [-11.4, 0.1, -1.0], yaw=30, scale=1.1); act(t, 'fx', kind='rain', at=[-13, 0.1, 5.2], d=round(S(24) - t - 0.06, 3), size=[30, 14], h=17, n=950); fx(t, 'rain'); fx(t + 0.2, 'sob'); fx(t + 0.9, 'squeak')
shot('S23b like a clown crying in the rain (exactly that)', t, cam([-10.6, 5.0, -6.4], [-13.2, 4.3, 3.0]), cam([-11.2, 4.8, -5.2], [-13.2, 4.5, 3.0]), fov=(54, 48), ease='drift', **TWN)

# ================================================================ 24. After three weeks, Principal Stone rolled in a big gray machine.
t = S(24) - 0.05
clear(t); light(t, 'lunchsad'); lamps(t, 1); puddles(t, 13, s=1.35); fx(t, 'womp'); lunch(t, 'sad', ('ren', 'tyler', 'zuri', 'ida', 'finn', 'jonah'), 'cry'); tears(t, 1.0, 'ren', 'ida', 'finn')
shot('S24 After three weeks (more water than floor)', t, cam([-4.4, 8.4, 14.2], [3.4, 1.0, -2.6]), cam([-3.8, 7.8, 13.0], [3.4, 1.0, -2.6]), fov=(66, 62), ease='drift')
t = W(24, 'Principal') - 0.05
clear(t); puddles(t, 13, s=1.35); MZ = -4.0
put(t, 'stone', 25.8, 0.0, 90, 0, 'brace', rSx=1.5, lSx=1.5, leanX=-0.25); walk(t, 'stone', 21.6, 0.0, 2.17, yaw=90); pplace(t, 'mach', [21.8, 0.2, 0.0], yaw=90); pmove(t, 'mach', [17.6, 0.2, 0.0], 1.94, yaw=90, ease='linear', stomp=1.2, freq=5, sway=0.6); fx(t, 'rumble'); fx(t + 0.3, 'rattle'); fx(t + 0.8, 'squeak'); fx(t + 1.2, 'rattle'); kick(t, 0.25, 1.8)
shot('S24b Principal Stone rolled in (he pushes it through the doors, water splashing)', t, cam([18.4, 6.4, -11.4], [22.8, 3.8, 0.0]), cam([17.6, 6.0, -10.8], [20.8, 3.9, 0.0]), fov=(62, 62), ease='inout')
t = W(24, 'a') - 0.05
clear(t); puddles(t, 13, s=1.35); pplace(t, 'mach', [-2.5, 0.2, -6.0], yaw=180); lit(t, 'red', [-3.1, 5.4, -1.8]); fx(t + 0.1, 'thud'); fx(t + 0.45, 'beep'); put(t, 'stone', 2.3, -5.0, 182, 0, 'serious')
shot('S24c a big gray machine (from the floor up to its red eye)', t, cam([-3.9, 1.6, 2.8], [-2.3, 3.0, -6.0]), cam([-3.5, 2.4, 1.6], [-2.2, 4.9, -6.0]), fov=(62, 60), ease='inout')

# ================================================================ 25. "One more sad pot," he sniffled, "and this cooks your lunch."
def machine(t, stone=True):
    puddles(t, 13, s=1.35); pplace(t, 'mach', [-2.5, 0.2, -6.0], yaw=180)


t = S(25) - 0.05
clear(t); machine(t); put(t, 'stone', 2.3, -4.5, 188, 0, 'cry'); talk(t, 'stone', W(25, 'he') - t - 0.05); fx(t + 0.05, 'sob')
shot('S25 "One more sad pot," (his square face, streams of tears under the glasses)', t, cam([-0.1, 5.7, 1.4], A('stone', 4.8)), cam([0.3, 5.6, 0.6], A('stone', 4.85)), fov=(44, 38), ease='drift')
t = W(25, 'he') - 0.05
move(t, 'stone', 1.0, 0.12, lSx=1.95, lSz=0.46, rSx=0.1); attach(t, 'hank', 'stone', 'head', (0, -0.12, -0.86), (0, 0, 0), 0.9); fx(t + 0.1, 'squawk'); shake(t, 'stone', 0.7, 'neckX', 0.1, -0.1, 12)
shot('S25b he sniffled (he blows his nose in a handkerchief)', t, cam([2.5, 5.6, 1.6], A('stone', 4.8)), cam([2.3, 5.5, 1.1], A('stone', 4.8)), fov=(42, 40), ease='drift')
t = W(25, 'and') - 0.05
hide(t, 'hank'); put(t, 'stone', 2.15, -4.9, 180, 0, 'serious', rSx=0.0, rSz=0.04, lSx=0.1); talk(t, 'stone', E(25) - t); fx(t + 0.2, 'thunk'); lit(t, 'red', [-3.1, 5.6, -2.0]); fx(t + 0.5, 'beep')
shot('S25c "and this cooks your lunch." (one hand on the machine; its red light)', t, cam([-0.7000000000000002, 4.9, 5.6], [0.5, 4.4, -6.0]), cam([-0.5, 4.8, 4.6], [0.5, 4.5, -6.0]), fov=(62, 59), ease='inout')

# ================================================================ 26. I tried its soup.
t = S(26) - 0.05
clear(t); machine(t); pplace(t, 'tm', [-2.5, 1.83, -4.3], yaw=0, scale=0.75); put(t, 'ren', -5.6, -2.5, 300, 0, 'scared', rSx=0.5, rSz=-0.2, lSx=0.5, lSz=0.2, neckX=-0.1, neckY=-1.0); ps(t, 0.9, 'smoke', [-2.5, 3.0, -4.3], n=12, box=[0.1, 0.1, 0.1], vel=[0, -0.4, 0], op=0.6); fx(t, 'rattle'); fx(t + 0.3, 'drip'); fx(t + 0.55, 'thud'); lit(t, 'red', [-3.1, 5.6, -2.0])
shot('S26 I tried its soup (grey soup falls into the bowl; Ren does not trust it)', t, cam([-0.5, 5.3, 4.6], [-4.0, 3.9, -4.2]), cam([-1.1, 4.9, 3.8], [-3.9, 3.9, -4.2]), fov=(60, 56), ease='inout')

# ================================================================ 27. It tasted like a parking garage.
t = S(27) - 0.05
clear(t); light(t, 'garage'); put(t, 'ren', 148.4, 0.6, 4, 0, 'neutral'); carry(t, 'ren', 'bm', 0.6, 1.1, 1.2, ahead=0.15, dy=-0.25); pplace(t, 'gp', [145.0, 0.21, -2.6], yaw=30); pplace(t, 'car', [138.6, 0.2, 13.6], yaw=90); fx(t, 'echo'); fx(t + 0.25, 'drip'); fx(t + 0.9, 'drip'); turn(t + 0.6, 'ren', -30, d=0.4); face(t + 0.5, 'ren', 'confused')
shot('S27 It tasted like a parking garage (there he stands, bowl in hand, level P3)', t, cam([149.6, 5.0, -5.4], [148.2, 4.3, 3.0]), cam([151.4, 6.4, -10.4], [147.8, 3.9, 3.0]), fov=(50, 62), ease='out', **HOM)

# ================================================================ 28. So that night, I hid in the kitchen to find out what was breaking her heart.
def kitchen(t, pot_='pot', wet=True):
    clear(t); light(t, 'dawnkitchen'); lamps(t, 1); pplace(t, 'clk', [5.0, 8.0, -34.8], yaw=180, scale=1.1); pplace(t, 'veg', [12.0, 3.32, -24.4], yaw=90)
    puddles(t, 13, kitchen=True) if wet else None
    if pot_:
        pplace(t, pot_, POT, yaw=20, scale=PS)


t = S(28) - 0.05
kitchen(t); put(t, 'ren', 9.8, -18.6, 50, 0, 'scared', leanX=-0.35, rSx=0.7, lSx=0.7); walk(t, 'ren', 3.0, -20.6, 3.6, yaw=74); lit(t, 'dawn', [1.6, 6.6, -23.2]); fx(t, 'hoot'); fx(t + 0.1, 'creak')
for k_ in range(3):
    fx(t + 0.25 + 0.35 * k_, 'step')
shot('S28 So that night, I hid (he tiptoes into the dark kitchen)', t, cam([-7.4, 6.2, -23.6], [6.4, 3.8, -19.4]), cam([-6.4, 5.8, -23.0], [4.4, 3.8, -20.2]), fov=(58, 54), ease='inout')
t = W(28, 'to') - 0.05
kitchen(t); put(t, 'ren', -13.35, -31.36, 217, -1.95, 'scared', rSz=-0.1, lSz=0.1); shake(t, 'ren', 1.4, 'neckY', 0.16, 0.0, 3); lit(t, 'dawn', [-9.0, 6.2, -28.0]); fx(t, 'rustle')
shot('S28b to find out what was breaking her heart (only his eyes over the potato sacks)', t, cam([-9.9, 3.5, -23.4], [-13.6, 2.9, -31.8]), cam([-10.6, 3.3, -25.0], [-13.6, 2.9, -31.8]), fov=(44, 38), ease='drift')

# ================================================================ 29. At five in the morning, Miss Rosa walked in, looked inside the big silver pot, and whispered, "Still empty."
t = S(29) - 0.05
kitchen(t); fx(t, 'tick'); fx(t + 0.45, 'tick'); lit(t, 'dawn', [3.4, 9.0, -31.0])
shot('S29 At five in the morning (the kitchen clock, the first blue light)', t, cam([2.0, 6.8, -28.6], [5.0, 8.0, -34.8]), cam([2.8, 7.2, -30.0], [5.0, 8.0, -34.8]), fov=(46, 40), ease='inout')
t = W(29, 'Miss') - 0.05
kitchen(t); put(t, 'rosa', 16.6, -28.9, 90, 0, 'sad', neckX=-0.2); walk(t, 'rosa', 9.4, -28.9, 5.2, yaw=90); lit(t, 'door', [16.8, 6.6, -30.2]); fx(t, 'door')
for k_ in range(3):
    fx(t + 0.2 + 0.36 * k_, 'step')
shot('S29b Miss Rosa walked in (tired, through the back door)', t, cam([1.6, 5.6, -31.6], [15.0, 4.2, -29.4]), cam([2.4, 5.4, -31.4], [12.0, 4.2, -29.6]), fov=(54, 50), ease='inout')
t = W(29, 'looked') - 0.05
kitchen(t); put(t, 'rosa', 0.0, -23.2, 0, 0.2, 'sad', neckX=-0.1, rSx=0.08, lSx=0.08); move(t + 0.3, 'rosa', 3.0, 0.4, neckX=-0.42, leanX=-0.12); lit(t, 'soft', [2.6, 6.0, -25.0]); fx(t + 0.2, 'clink')
shot('S29c looked inside the big silver pot (over the rim: polished, and not a drop in it)', t, cam([3.6, 7.0, -31.0], [-0.2, 4.0, -24.6]), cam([2.4, 7.2, -30.0], [-0.1, 3.9, -25.2]), fov=(56, 50), ease='inout')
t = W(29, 'and') - 0.05
talk(S(29) + 0, 'rosa', 0.01); talk(W(29, 'Still') - 0.04, 'rosa', E(29) - W(29, 'Still') + 0.08); face(W(29, 'Still') + 0.5, 'rosa', 'cry'); fx(W(29, 'empty') - 0.05, 'echo')
shot('S29d and whispered, "Still empty." (up out of the pot: her face over the edge)', t, cam([0.3, 5.9, -29.0], A('rosa', 4.0)), cam([0.2, 5.8, -28.3], A('rosa', 4.0)), fov=(48, 40), ease='drift')

# ================================================================ 30-31. I knocked over a ladle. She didn't even get mad.
t = S(30) - 0.05
LX, RX = -8.5, -10.75; HIT = S(30) + 0.16                                       # the ladle lies on the steel counter, its scoop sticks out over the edge; he steps back, his elbow hits it
kitchen(t); put(t, 'ren', RX - 0.1, -29.6, 190, 0, 'scared', rSx=0.5, lSx=0.3); walk(t, 'ren', RX, -30.55, 5.0, yaw=190); face(HIT, 'ren', 'shock'); face(HIT + 0.45, 'ren', 'brace'); lit(t, 'dawn', [-7.0, 6.2, -27.6]); PON.add('lad')
def lad_at(q):                                                                  # its scoop hangs over the edge: bumped, it tips round the edge, falls scoop first, rings, topples over
    EY, EZ, sc = 3.37, -32.2, 0.85; di = lambda a: (0, -math.cos(math.radians(a)), -math.sin(math.radians(a)))
    if q < 0.14:
        u = max(0, q / 0.14); a = -88 + 40 * u * u; m_ = 0.72 - 0.4 * u * u; v = di(a); return (LX, EY + 0.05 * u - v[1] * m_, EZ + 0.06 * u - v[2] * m_), a, 0
    (x0, y0, z0), a0, _ = lad_at(0.1399); G, yf, V = 30.0, 1.86, 1.6; tf = (-V + math.sqrt(V * V + 2 * G * (y0 - yf))) / G; b = q - 0.14
    if b < tf: u = b / tf; return (x0 + 0.1 * u, y0 - V * b - G * b * b / 2, z0 + 1.5 * b), a0 + (-6 - a0) * u, 8 * u
    z1 = z0 + 1.5 * tf; b -= tf; T1 = 0.36; e = 1.9 * sc                               # the scoop is on the floor; the handle comes down towards us with one hop
    u = min(1, b / T1); a = -6 + 96 * u ** 1.7; hop = 0.42 * 4 * u * (1 - u); v = di(a); by, bz = 0.24 + hop + 0.06 * u, z1 + e * di(-6)[2] + 0.25 * u
    if b > T1: w = b - T1; a = 90 + 5 * math.sin(w * 45) * math.exp(-w * 12)
    return (x0 + 0.1 - 0.25 * u, by - v[1] * e, bz - v[2] * e), a, 8 + 10 * u
for k_ in range(int((S(31) - t) * 30) + 2):
    p_, pi_, ro_ = lad_at(t + k_ / 30 - HIT); act(t + k_ / 30, 'place', prop='lad', pos=[round(v, 3) for v in p_], yaw=0, pitch=round(pi_, 1), roll=round(ro_, 1), scale=0.85)
act(t, 'show', prop='lad'); fx(HIT, 'clink'); fx(HIT + 0.43, 'clang'); fx(HIT + 0.8, 'clink'); kick(HIT + 0.43, 0.35, 0.3); move(HIT + 0.3, 'ren', 1.0, 0.1, rSx=0.5, lSx=0.5, neckY=-0.5, neckX=-0.3)
shot('S30 I knocked over a ladle (he backs into the counter, his elbow hits it, it drops and jumps across the tiles)', t, cam([-5.3, 4.8, -24.0], [-9.6, 3.1, -31.0]), cam([-5.7, 4.4, -24.8], [-9.4, 2.5, -30.7]), fov=(61, 59), ease='inout')
t = S(31) - 0.05
kitchen(t); put(t, 'rosa', 0.0, -22.0, 40, 0, 'shock', neckX=0.0); face(t + 0.45, 'rosa', 'smile'); turn(t, 'rosa', 66, d=0.3); lit(t, 'soft', [-3.4, 6.2, -25.0]); pplace(t, 'lad', [-8.5, 0.32, -29.9], yaw=0, pitch=90, roll=90, scale=0.85); fx(t + 0.45, 'chime')
shot("S31 She didn't even get mad (a small, wet smile)", t, cam([-6.6, 5.5, -26.4], A('rosa', 4.7)), cam([-5.8, 5.4, -26.0], A('rosa', 4.75)), fov=(44, 38), ease='drift')

# ================================================================ 32-33. "I can't cook, sweetheart," she said. "I never could."
def two(t, fr='sad', fo='smile'):
    kitchen(t); put(t, 'ren', -5.2, -20.9, 292, 0, fr); put(t, 'rosa', -1.6, -21.4, 82, 0, fo, rSx=0.5, rSz=-0.2, lSx=0.5, lSz=0.2); lit(t, 'warm', [-3.4, 6.8, -23.8])


t = S(32) - 0.05
two(t, 'shock'); talk(t, 'rosa', W(32, 'she') - t); fx(t, 'silence')
shot('S32 "I can\'t cook, sweetheart," she said (the two of them by the stove, a puddle between them)', t, cam([-3.6, 5.4, -31.6], [-3.4, 4.0, -21.2]), cam([-3.5, 5.3, -30.6], [-3.4, 4.1, -21.2]), fov=(60, 57), ease='inout')
t = S(33) - 0.05
two(t); face(t, 'rosa', 'sad'); talk(t, 'rosa', E(33) - t); move(t, 'rosa', 1.4, 0.2, neckX=-0.25)
shot('S33 "I never could." (her eyes go down)', t, cam([-6.0, 5.3, -24.0], A('rosa', 4.6)), cam([-5.6, 5.2, -23.6], A('rosa', 4.65)), fov=(44, 38), ease='drift')

# ================================================================ 34-36. "For nineteen years, I opened this door, and the pot was already full. I never found out who did it. And three weeks ago, it stopped."
t = S(34) - 0.05
kitchen(t, 'pot_h', wet=False); grade(t, 'recap'); flashback(t, True); talk(t, 'rosa', 0.01)
put(t, 'rosa', 16.4, -28.9, 90, 0, 'smile'); walk(t, 'rosa', 10.6, -28.9, 4.2, yaw=90); lit(t, 'door', [16.8, 6.6, -30.2]); lit(t, 'gold', [0.6, 7.0, -26.5]); steam(t, 2.4, 0, 4.7, -26.5, 0.9, (1, 0.9, 0.6), 24, 0.4); fx(W(34, 'opened') - 0.1, 'door'); fx(t + 0.2, 'tick')
shot('S34 "For nineteen years, I opened this door" (year after year, the same morning)', t, cam([-5.6, 6.6, -31.4], [13.6, 4.0, -29.4]), cam([-4.6, 6.2, -31.2], [10.0, 4.0, -29.6]), fov=(56, 54), ease='inout')
t = W(34, 'and') - 0.05
kitchen(t, 'pot_h', wet=False); grade(t, 'recap'); put(t, 'rosa', 0.4, -23.1, 2, 0, 'shock', rSx=0.9, lSx=0.9, rSz=0.4, lSz=-0.4); face(W(34, 'full') - 0.1, 'rosa', 'happy'); lit(t, 'warm', [1.4, 5.0, -29.0]); steam(t, 1.4, 0, 4.7, -26.5, 0.8, (1, 0.9, 0.6), 12, 0.16); ps(t, 1.4, 'twinkle', [0, 5.2, -26.5], n=36, box=[1.4, 0.9, 1.0]); fx(t, 'sparkle'); fx(t + 0.1, 'simmer')
shot('S34b "and the pot was already full." (golden soup, steaming, and nobody there)', t, cam([-0.6, 7.6, -31.2], [0.1, 3.9, -25.2]), cam([-0.4, 7.0, -30.2], [0.1, 4.1, -25.0]), fov=(52, 48), ease='inout')
t = S(35) - 0.05
kitchen(t, 'pot_h', wet=False); grade(t, 'recap'); put(t, 'rosa', 3.0, -21.6, 20, 0, 'confused', rSx=1.9, rSz=-0.5); turn(t + 0.3, 'rosa', -50, d=0.5); lit(t, 'gold', [0.6, 6.6, -26.5]); fx(t, 'step'); fx(t + 0.4, 'creak')
shot('S35 "I never found out who did it." (she looks round the empty kitchen)', t, cam([-3.4, 6.4, -30.8], [2.0, 4.2, -22.4]), cam([-2.2, 6.2, -31.0], [2.2, 4.2, -22.4]), fov=(56, 52), ease='drift')
t = S(36) - 0.05
kitchen(t, 'pot', wet=False); grade(t, 'recap'); tstop = W(36, 'it') - 0.05; put(t, 'rosa', 0.0, -23.1, 0, 0, 'happy', rSx=0.7, lSx=0.7); face(t + 0.45, 'rosa', 'neutral'); face(tstop, 'rosa', 'sad'); move(tstop, 'rosa', 2.0, 0.2, neckX=-0.4); lit(t, 'dawn', [1.6, 7.0, -29.4]); fx(tstop, 'womp'); fx(t, 'tick'); fx(tstop + 0.05, 'silence')
shot('S36 "And three weeks ago, it stopped." (the same pot, empty; her smile goes out)', t, cam([1.6, 6.9, -30.6], [0.0, 4.2, -24.8]), cam([0.8, 6.5, -29.4], [0.0, 4.3, -24.4]), fov=(54, 44), ease='in')

# ================================================================ 37. Someone else had been making the happiest food in the world, and nobody had ever said thank you.
t = S(37) - 0.05
kitchen(t, 'pot_h', wet=False); flashback(t, False); grade(t, 'dread'); lamps(t, 0); put(t, 'cobb', 0.0, -23.55, 0, 0.45, 'smile'); stir(t, 2.45, 'cobb', (0, -26.5), y=5.0, soup=3.7); lit(t, 'gold', [0.6, 4.7, -28.6]); steam(t, 2.4, 0, 4.6, -26.5, 1.0, (1, 0.86, 0.5), 16, 0.2); ps(t, 2.4, 'motes', [0, 5.4, -26.0], n=60, box=[2.4, 1.6, 1.6], cols=[[1, 0.8, 0.4]]); fx(t, 'simmer'); fx(t + 1.2, 'simmer')
shot('S37 Someone else had been making the happiest food in the world (from behind: a dark shape at the glowing pot, stirring)', t, cam([1.9, 7.7, -30.0], [-0.05, 2.6, -26.5]), cam([1.2, 7.7, -30.2], [-0.05, 2.6, -26.5]), fov=(37, 35), ease='drift')
t = W(37, 'and') - 0.05
two(t, 'sad', 'sad'); put(t, 'ren', -5.6, -20.8, 160, 0, 'sad'); lit(t, 'soft', [-6.6, 6.4, -17.6]); fx(t, 'heartbeat')
place(t, 'rosa', OFF[0], OFF[1], 0)
shot('S37b and nobody had ever said thank you (it hits him)', t, cam([-7.4, 5.4, -16.9], A('ren', 4.4)), cam([-7.1, 5.3, -17.3], A('ren', 4.35)), fov=(46, 36), ease='drift')

# ================================================================ 38-41. I looked down. My shoes were soaked. All those tears, still on the floor. Nobody had mopped in three weeks.
t = S(38) - 0.05
kitchen(t); put(t, 'ren', -5.2, -20.6, 38, 0, 'sad'); move(t + 0.1, 'ren', 3.0, 0.25, neckX=-0.45); lit(t, 'soft', [-7.4, 6.4, -22.4])
shot('S38 I looked down', t, cam([-8.8, 6.0, -23.8], [-5.2, 4.4, -20.6]), cam([-8.6, 5.2, -23.6], [-5.2, 2.8, -20.6]), fov=(48, 48), ease='inout')
t = S(39) - 0.05
fx(t, 'splash'); fx(t + 0.5, 'drip'); ps(t, 1.0, 'crowns', [-5.2, 0.3, -21.0], n=40, box=[1.0, 0.02, 0.7])
shot('S39 My shoes were soaked (green feet in the middle of a puddle)', t, cam([-9.0, 3.6, -25.0], [-5.2, 1.2, -20.8]), cam([-8.2, 2.6, -24.2], [-5.2, 0.9, -20.8]), fov=(54, 50), ease='inout')
t = S(40) - 0.05
kitchen(t); puddles(t, 13, s=1.45); light(t, 'dawnkitchen'); fx(t, 'wind'); fx(t + 0.5, 'drip')
shot('S40 All those tears, still on the floor (the empty cafeteria at dawn: water, everywhere)', t, cam([-1.6, 9.2, -13.6], [-0.4, 0.6, 2.4]), cam([-1.4, 8.2, -12.4], [-0.4, 0.6, 2.8]), fov=(64, 60), ease='inout')
t = S(41) - 0.05
kitchen(t); puddles(t, 13, s=1.3); pplace(t, 'bucket', [22.0, 0.2, 5.2], yaw=74); pplace(t, 'mop', [22.2, 0.45, 5.3], yaw=100); lit(t, 'warm', [18.0, 5.4, 3.0]); fx(t, 'riser'); fx(W(41, 'mopped') - 0.05, 'ding')
shot("S41 Nobody had mopped in three weeks (a yellow bucket by the door; on it, a name)", t, cam([13.2, 4.6, 0.6], [21.8, 1.6, 5.2]), cam([17.6, 2.7, 4.0], [22.0, 0.55, 5.2]), fov=(54, 44), ease='in')

# ================================================================ 42. "Mr. Cobb," I whispered.
t = S(42) - 0.05
kitchen(t); put(t, 'ren', -5.2, -20.6, 154, 0, 'shock'); talk(t, 'ren', W(42, 'I') - t); lit(t, 'soft', [-7.4, 6.4, -17.4]); fx(t, 'sting'); fx(t, 'magic')
shot('S42 "Mr. Cobb," I whispered', t, cam([-7.6, 5.3, -16.9], A('ren', 4.5)), cam([-7.0, 5.2, -17.5], A('ren', 4.45)), fov=(42, 32), ease='in')

# ================================================================ 43-45. He was in the hospital with a broken leg. Three weeks, and not one visitor. Nobody even noticed he was gone.
t = S(43) - 0.05
clear(t); light(t, 'warddusk'); ward(t); patient(t, 'sad', neckY=-0.5); fx(t, 'beep'); fx(t + 0.7, 'beep')
shot('S43 He was in the hospital with a broken leg (a big bed, a small man, the plaster cast)', t, cam([-6.6, 6.8, -7.8], [1.2, 3.4, 3.6]), cam([-5.6, 6.2, -6.6], [0.8, 3.5, 4.0]), fov=(64, 58), ease='inout', **WRD)
t = S(44) - 0.05
fx(t, 'tick'); fx(t + 0.5, 'tick'); fx(t + 1.0, 'tick'); fx(t + 0.2, 'beep')
shot('S44 Three weeks, and not one visitor (the empty chair in the evening sun, him behind it looking at it)', t, cam([9.0, 5.8, -6.0], [3.9, 2.9, 2.8]), cam([8.2, 5.4, -5.2], [3.5, 3.1, 3.0]), fov=(66, 62), ease='drift', **WRD)
t = S(45) - 0.05
patient(t, 'sad', neckX=-0.3, neckY=0.5); fx(t, 'beep'); lit(t, 'soft', [2.6, 6.4, 1.6])
shot('S45 Nobody even noticed he was gone (his face turned to the window)', t, cam([2.6, 5.7, -1.6], [0.0, 4.9, 4.4]), cam([2.1, 5.5, -0.6], [0.0, 4.95, 4.4]), fov=(46, 40), ease='drift', **WRD)

# ================================================================ 46-47. So I made him soup. I did everything right, and it still tasted like nothing.
def coin(k, t0, path, d, **kw):
    """one slice of carrot along path(u) -> pos, roll"""
    PON.add(f'coin{k}'); act(t0, 'show', prop=f'coin{k}'); n = max(2, round(d * 30))
    for i in range(n + 1):
        p, r = path(i / n); act(t0 + d * i / n, 'place', prop=f'coin{k}', pos=[round(v, 3) for v in p], yaw=0, pitch=0, roll=round(r, 1), scale=1.0)


t = S(46) - 0.05
CX, CT = 12.0, 3.3                                                              # the work table: front edge z -22.8, top 3.3
kitchen(t, 'pot_p'); put(t, 'ren_apron', CX, -21.35, 0, 0.5, 'smile', neckX=-0.3); pplace(t, 'cbo', [CX, CT, -23.75], yaw=0); pplace(t, 'veg', [CX + 2.55, CT, -24.7], yaw=200, scale=0.8); lit(t, 'warm', [10.4, 6.6, -26.4]); CY, CZ, KX = CT + 0.14, -23.7, CX + 0.62
PER, N_ = 0.235, 4; PON.update(('knife', 'carr')); act(t, 'show', prop='knife'); act(t, 'show', prop='carr')
for k_ in range(round(1.1 * 30) + 1):                                           # the knife rocks on its tip; the left hand feeds the carrot
    q = k_ / 30; c_ = (q + 0.1) / PER; u = c_ % 1; up = 0.5 - 0.5 * math.cos(2 * math.pi * u); n_ = min(N_, int(c_)); tipz = CZ - 0.62
    H_ = arm(t + q, 'ren_apron', 1, [KX, 3.72 + 0.42 * up, CZ + 0.98]); T_ = [KX, CY + 0.09, tipz]; L_ = math.dist(H_, T_); act(t + q, 'place', prop='knife', pos=[round(v, 3) for v in H_], yaw=round(math.degrees(math.atan2(-(T_[0] - H_[0]), -(T_[2] - H_[2]))), 2), pitch=round(math.degrees(math.asin((T_[1] - H_[1]) / L_)), 2), roll=0, scale=0.9)
    fed = 0.1 * (n_ + (max(0, u - 0.35) / 0.65 if n_ < N_ else 0)); act(t + q, 'place', prop='carr', pos=[round(KX - 0.06 + 0 * fed, 3), CY + 0.16, CZ], yaw=34, pitch=0, roll=0, scale=1.0); arm(t + q, 'ren_apron', -1, [KX - 1.25 + fed, 4.02, CZ + 0.95])
for k_ in range(N_ + 3):                                                        # slices: three lie there, every cut adds one that falls over
    x0 = KX + 0.12; x1 = KX + 0.32 + 0.24 * ((N_ + 2 - k_) % 4) + 0.03 * k_; z1 = CZ - 0.34 + 0.31 * (k_ % 3)
    if k_ < 3: coin(k_, t, lambda u, a=x1, b=z1: ((a + 0.1, CY + 0.04, b), 0), 0.07); continue
    coin(k_, t + max(0.0, (k_ - 2) * PER - 0.1), lambda u, a=x1, b=z1: ((x0 + (a - x0) * u, CY + 0.15 - 0.11 * u ** 2 + 0.12 * math.sin(math.pi * u), CZ + (b - CZ) * u), 90 - 90 * u), 0.16)
for k_ in range(1, N_ + 1):
    fx(t + k_ * PER - 0.1, 'thunk')
shot('S46 So I made him soup (apron on: the knife goes tock tock tock through a carrot)', t, cam([14.4, 6.7, -28.6], [12.1, 4.15, -22.9]), cam([13.9, 6.4, -27.7], [12.1, 4.2, -22.9]), fov=(50, 48), ease='inout')
t = S(47) - 0.05
kitchen(t, 'pot_p'); put(t, 'ren_apron', -0.6, -23.55, 354, 0.45, 'neutral', neckX=-0.16); stir(t, 1.25, 'ren_apron', (0, -26.5), y=5.0, soup=3.7, r=0.3)
for k_ in range(round(1.25 * 30) + 1):                                          # the left hand drops the slices in, one after the other
    arm(t + k_ / 30, 'ren_apron', -1, [-1.15, 5.15 + 0.05 * math.sin(k_ * 0.7), -25.2])
for k_ in range(7):
    xa, za = -1.0 + 0.09 * (k_ % 3), -25.35 - 0.07 * (k_ % 4); xb, zb = -0.55 + 0.17 * (k_ % 4), -26.1 - 0.12 * (k_ % 3); coin(k_, t + 0.1 + 0.13 * k_, lambda u, a=xa, b=za, c=xb, d=zb: ((a + (c - a) * u, 4.75 + 0.25 * math.sin(math.pi * min(1, u * 1.6)) - (0.85 * u * u), b + (d - b) * u), 260 * u), 0.3); hide(t + 0.1 + 0.13 * k_ + 0.34, f'coin{k_}'); ps(t + 0.1 + 0.13 * k_ + 0.3, 0.16, 'crowns', [xb, 4.0, zb], n=7, box=[0.08, 0.01, 0.08], vel=[0, 1.6, 0], jit=0.7, size=[0.07, 0.04], cols=[[1, 0.97, 0.88]], add=0.0)
put(t, 'rosa', 3.75, -23.3, 14, 0.45, 'smile', neckY=0.1, neckX=-0.12); carry(t, 'rosa', 'rec', 0.68, 1.3, 1.0, ahead=0.1, dy=0.35, rot=(-14, 0, 0)); lit(t, 'warm', [2.0, 7.0, -29.0]); fx(t, 'simmer')
for k_ in (0, 2, 4, 6):
    fx(t + 0.4 + 0.13 * k_, 'plop')
shot('S47 I did everything right (carrots into the pot, the ladle goes round, Miss Rosa reads the recipe)', t, cam([1.7, 7.6, -33.0], [1.35, 4.5, -24.4]), cam([1.5, 7.4, -32.4], [1.35, 4.6, -24.4]), fov=(65, 62), ease='inout')
t = W(47, 'and') - 0.05
kitchen(t, 'pot_p'); put(t, 'ren_apron', -1.0, -23.1, 356, 0, 'neutral'); spoon(t, 'ren_apron'); lit(t, 'warm', [1.0, 6.6, -28.0]); fx(t + 0.15, 'slurp'); face(W(47, 'nothing') - 0.1, 'ren_apron', 'sad'); fx(W(47, 'nothing') - 0.05, 'womp')
shot('S47b and it still tasted like nothing (the spoon, the empty face)', t, cam([0.0, 5.7, -28.4], A('ren_apron', 4.5)), cam([-0.3, 5.5, -27.6], A('ren_apron', 4.4)), fov=(42, 34), ease='in')

# ================================================================ 48-49. "Who are you cooking for?" Miss Rosa asked.
t = S(48) - 0.05
kitchen(t, 'pot_p'); put(t, 'ren_apron', -1.7, -22.4, 334, 0.1, 'sad'); put(t, 'rosa', 2.7, -22.3, 32, 0.1, 'smile', rSx=0.1, lSx=0.1); talk(t, 'rosa', E(48) - t); lit(t, 'warm', [0.4, 6.8, -28.0]); fx(t, 'chime')
shot('S48 "Who are you cooking for?" Miss Rosa asked (she bends to him)', t, cam([-1.6, 5.8, -28.8], A('rosa', 4.7)), cam([-1.1, 5.7, -28.0], A('rosa', 4.75)), fov=(48, 42), ease='drift')

# ================================================================ 50-51. I'd never thought about that. I'd only ever cooked for me.
t = S(50) - 0.05
face(t, 'ren_apron', 'confused'); face(t + 0.55, 'ren_apron', 'shock'); fx(t, 'tick')
shot("S50 I'd never thought about that", t, cam([-3.2, 5.6, -28.4], A('ren_apron', 4.75)), cam([-2.8, 5.5, -27.7], A('ren_apron', 4.8)), fov=(42, 36), ease='drift')
t = S(51) - 0.05
clear(t); light(t, 'homenight'); put(t, 'ren', -3.4, 0.4, 270, SEAT - 1.7, 'neutral', **RT); pplace(t, 'din', [-1.3, 3.22, 0.4], yaw=90); lit(t, 'soft', [-0.4, 5.8, -1.6])
shot("S51 I'd only ever cooked for me (all those evenings: two chairs, one plate)", t, cam([5.4, 7.0, -5.6], [0.0, 3.0, 0.6]), cam([4.6, 6.6, -5.0], [-0.2, 3.1, 0.6]), fov=(62, 58), ease='drift', **HOM)

# ================================================================ 52. So I thought about Mr. Cobb, standing by that door, watching us smile, never saying a word.
t = S(52) - 0.05
kitchen(t, 'pot_p'); grade(t, 'auto'); put(t, 'ren_apron', 0.0, -23.55, 0, 0.45, 'neutral', neckX=-0.12); stir(t, 1.35, 'ren_apron', (0, -26.5), y=5.0, soup=3.7, period=1.9); face(t + 0.35, 'ren_apron', 'sleep'); lit(t, 'warm', [1.0, 6.6, -28.4]); fx(t, 'chime')
shot('S52 So I thought about Mr. Cobb (he shuts his eyes)', t, cam([0.8, 5.9, -29.2], A('ren_apron', 4.75)), cam([0.5, 5.7, -28.2], A('ren_apron', 4.8)), fov=(46, 38), ease='drift')
t = W(52, 'standing') - 0.05
clear(t); light(t, 'lunchday'); grade(t, 'recap'); flashback(t, True); cobb_door(t); lunch(t, 'happy', ('ren', 'tyler', 'zuri', 'bully1'))
shot('S52b standing by that door (every single day)', t, cam([8.6, 5.6, -3.2], [20.6, 4.0, 4.0]), cam([10.2, 5.2, -2.2], [20.8, 4.1, 4.2]), fov=(56, 50), ease='inout')
t = W(52, 'watching') - 0.05
clear(t); cobb_door(t, 'smile'); lit(t, 'soft', [18.4, 5.8, 2.4]); face(t + 0.4, 'cobb', 'happy'); fx(t, 'laugh')
shot('S52c watching us smile', t, cam([16.4, 5.1, 2.2], A('cobb', 4.75)), cam([17.0, 5.0, 2.5], A('cobb', 4.75)), fov=(40, 35), ease='drift')
t = W(52, 'never') - 0.05
clear(t); cobb_door(t, 'smile', mop=False); put(t, 'cobb', 22.0, 0.4, 268, 0, 'smile'); walk(t, 'cobb', 27.6, 0.2, 5.0, yaw=268); hide(t, 'bucket'); fx(t, 'step'); fx(t + 0.4, 'step')
shot('S52d never saying a word (he turns and walks away down the hallway)', t, cam([13.6, 5.0, -0.8], [24.0, 4.2, 0.4]), cam([14.4, 4.8, -0.6], [26.0, 4.2, 0.2]), fov=(50, 46), ease='drift')

# ================================================================ 53. And I stirred again.
t = S(53) - 0.05
kitchen(t, 'pot_p'); flashback(t, False); grade(t, 'auto'); put(t, 'ren_apron', 0.0, -23.55, 0, 0.45, 'sleep', neckX=-0.12); stir(t, 1.3, 'ren_apron', (0, -26.5), y=5.0, soup=3.7, r=0.45, period=0.85); tg_ = W(53, 'stirred') + 0.08
hide(tg_, 'pot_p'); pplace(tg_, 'pot_h', POT, yaw=20, scale=PS); lit(tg_, 'gold', [1.8, 5.0, -29.4]); face(tg_ + 0.1, 'ren_apron', 'happy'); steam(tg_, 0.9, 0, 4.7, -26.5, 0.8, (1, 0.86, 0.5), 10, 0.16); ps(tg_, 0.9, 'twinkle', [0, 5.4, -26.5], n=60, box=[1.6, 1.3, 1.0]); ps(tg_, 0.9, 'motes', [0, 5.6, -26.2], n=70, box=[2.4, 1.8, 1.8], cols=[[1, 0.8, 0.4]]); fx(tg_, 'magic'); fx(tg_, 'sparkle'); fx(tg_ + 0.05, 'chime'); put(t, 'rosa', 4.1, -23.3, 24, 0.45, 'smile'); face(tg_ + 0.15, 'rosa', 'happy')
shot('S53 And I stirred again (one turn of the ladle, and the whole pot turns to gold)', t, cam([-0.6, 7.4, -31.4], [0.1, 4.0, -25.0]), cam([-0.8, 6.8, -31.0], [0.1, 4.4, -24.6]), fov=(48, 56), ease='inout')

# ================================================================ 54. We brought it to his bed, still steaming.
t = S(54) - 0.05
clear(t); light(t, 'warddusk'); ward(t); patient(t, 'shock', neckY=0.5)
put(t, 'ren', -7.8, -3.8, 270, 0, 'smile'); carry(t, 'ren', 'bh', 0.6, 1.1, 1.2, ahead=0.15, dy=-0.25); walk(t, 'ren', -4.2, -1.0, 2.6, yaw=236); put(t, 'rosa', -9.0, -5.0, 262, 0, 'smile'); walk(t, 'rosa', -7.0, -3.4, 1.7, yaw=250); fx(t, 'door'); fx(t + 0.3, 'step'); fx(t + 0.7, 'step'); ps(t, 1.8, 'steam', {'actor': 'ren', 'y': 3.4, 'f': 1.75, 'r': 0}, n=16, box=[0.2, 0.05, 0.2], size=[0.3, 1.1], cols=[[1, 0.94, 0.8]], op=0.4)
shot('S54 We brought it to his bed, still steaming (through the door, the golden bowl in both hands)', t, cam([4.6, 6.0, -6.4], [-6.6, 3.8, -2.8]), cam([3.8, 5.8, -5.8], [-4.9, 3.9, -1.0]), fov=(64, 60), ease='inout', **WRD)

# ================================================================ 55. He took one sip, and he was quiet for a long time.
t = S(55) - 0.05
clear(t); ward(t); patient(t, 'neutral', lSx=1.0, lSz=0.42); attach(t, 'bh', 'cobb_bed', 'torso', (0.12, -0.62, -1.62), (13, 180, 0), 0.95); spoon(t, 'cobb_bed', d=0.9); put(t, 'ren', -4.0, 0.6, 226, 0, 'smile'); fx(t + 0.45, 'slurp'); steam(t, 2.4, 0, 4.4, 3.2, 0.35, (1, 0.9, 0.7)); lit(t, 'soft', [2.0, 6.2, 0.6])
shot('S55 He took one sip', t, cam([2.6, 5.8, -3.0], [-0.4, 4.6, 4.2]), cam([2.2, 5.7, -2.2], [-0.2, 4.7, 4.2]), fov=(50, 44), ease='inout', **WRD)
t = W(55, 'and') - 0.05
face(t, 'cobb_bed', 'shock'); face(t + 0.7, 'cobb_bed', 'sad'); fx(t, 'silence'); fx(t + 0.1, 'beep'); fx(t + 0.8, 'beep')
shot('S55b and he was quiet for a long time (his eyes over the bowl; only the monitor beeps)', t, cam([1.0, 5.7, -1.2], [0.0, 5.3, 4.4]), cam([0.7, 5.6, -0.4], [0.0, 5.4, 4.4]), fov=(44, 38), ease='drift', **WRD)

# ================================================================ 56-57. Then he wiped his eyes. "It tastes like somebody noticed."
t = S(56) - 0.05
face(t, 'cobb_bed', 'cry'); hide(t, 'spo'); move(t + 0.1, 'cobb_bed', 0.9, 0.2, rSx=2.2, rSz=-0.42, neckX=-0.25); fx(t + 0.2, 'rustle')
shot('S56 Then he wiped his eyes', t, cam([-1.6, 5.6, -0.6], [0.0, 5.0, 4.4]), cam([-1.3, 5.5, 0.0], [0.0, 5.0, 4.4]), fov=(44, 40), ease='drift', **WRD)
t = S(57) - 0.05
move(t, 'cobb_bed', 3.0, 0.2, rSx=0.8, rSz=-0.3, neckX=0.0); face(t, 'cobb_bed', 'cry'); talk(t, 'cobb_bed', E(57) - t + 0.05); face(E(57) - 0.1, 'cobb_bed', 'smile'); lit(t, 'gold', [2.2, 6.0, 0.4]); fx(W(57, 'noticed') - 0.05, 'chime'); fx(W(57, 'noticed'), 'hb1')
shot('S57 "It tastes like somebody noticed." (golden light on a crying, smiling face)', t, cam([0.9, 5.6, -0.2], [0.0, 5.45, 4.4]), cam([0.6, 5.5, 0.4], [0.0, 5.5, 4.4]), fov=(42, 37), ease='drift', **WRD)

# ================================================================ 58. The next morning, the whole school was standing in his room.
t = S(58) - 0.05
clear(t); light(t, 'wardday'); ward(t); patient(t, 'sleep', neckX=-0.2, rSx=0.3, lSx=0.3); face(t + 0.5, 'cobb_bed', 'shock'); fx(t, 'chime'); fx(t + 0.55, 'gasp'); move(t + 0.5, 'cobb_bed', 1.2, 0.1, neckX=0.1, rSz=0.9, lSz=-0.9)
shot('S58 The next morning (he opens his eyes)', t, cam([1.6, 5.6, -0.8], [0.0, 4.9, 4.4]), cam([1.2, 5.5, 0.0], [0.0, 4.95, 4.4]), fov=(44, 40), ease='drift', **WRD)
t = W(58, 'whole') - 0.12
ROOM = {'rosa': (-4.0, 3.2, 270, 'happy'), 'ren': (-4.2, -1.0, 250, 'happy'), 'tyler': (-7.4, 1.2, 248, 'laugh'), 'stone': (4.45, 3.42, 90, 'cry'), 'briggs': (7.8, -0.5, 110, 'cry'), 'ida': (4.35, -3.7, 156, 'happy'), 'zuri': (-0.1, -4.0, 180, 'happy'), 'omar': (-4.1, -4.8, 202, 'happy'), 'mei': (7.0, -5.2, 136, 'happy'), 'finn': (-7.5, -2.4, 232, 'happy')}
hide(t, 'iv')
for w_, (x_, z_, y_, f_) in ROOM.items():
    put(t, w_, x_, z_, y_, 0.02 if w_ == 'stone' else 0, f_)
cheer(t, 1.9, 'zuri', 'ida', 'finn', 'tyler')
carry(t, 'stone', 'flo2', 0.5, 1.15, 0.85, ahead=0.4, dy=-0.75); anim(t, 'omar', 'wave', 1.9); anim(t, 'ren', 'wave', 1.9); face(t, 'cobb_bed', 'happy'); move(t, 'cobb_bed', 2.0, 0.05, rSz=2.4, rSx=0.3, lSz=-0.3); pplace(t, 'cards', [0, 8.6, 7.7], scale=0.9); pplace(t, 'ban', [0, 9.6, 7.74]); pplace(t, 'flo', [-3.9, 2.95, 6.3], scale=0.9); ps(t, 1.9, 'confall', [0, 9.8, 1], n=90, box=[7, 0.4, 5]); fx(t, 'cheer'); fx(t + 0.1, 'pop'); fx(t + 0.3, 'hb1')
tears(t, 1.8, 'briggs')
shot('S58b the whole school was standing in his room (cards, a banner, confetti, everybody)', t, cam([0.5, 8.8, -8.6], [0.0, 3.4, 3.0]), cam([0.3, 8.2, -8.0], [0.0, 3.8, 3.4]), fov=(86, 80), ease='inout', **WRD)

# ================================================================ 59. Mr. Cobb is back now.
t = S(59) - 0.05
clear(t); light(t, 'lunchday'); cobb_door(t, 'happy'); fx(t, 'cheer'); fx(t + 0.1, 'clink'); fx(t, 'chime')
shot('S59 Mr. Cobb is back now (at his door, mop in hand, the floor dry and shining)', t, cam([10.4, 5.6, -2.6], [20.2, 4.0, 3.4]), cam([11.2, 5.2, -1.8], [20.5, 4.2, 3.6]), fov=(58, 54), ease='inout')

# ================================================================ 60. He and Miss Rosa make the soup together, every morning at five.
def pair(t, f1='happy', f2='happy'):
    kitchen(t, 'pot_c', wet=False); put(t, 'cobb', -2.15, -23.5, 350, 0.45, f1); put(t, 'rosa', 2.4, -23.2, 4, 0.45, f2, neckY=0.5); lit(t, 'pink', [0.4, 6.6, -28.2]); steam(t, 1.6, 0, 4.7, -26.5, 0.9, (1, 0.7, 0.8), 14, 0.22); stir(t, 1.6, 'cobb', (0, -26.5), y=5.0, soup=3.7, r=0.3)


t = S(60) - 0.05
pair(t); fx(t, 'simmer'); fx(t + 0.3, 'hum'); notes(t + 0.2, 1.3, [-1.6, 6.4, -23.6], n=4, spread=1.0, rise=1.4, s=0.5, yaw=0)
shot('S60 He and Miss Rosa make the soup together (side by side at the pot, he hums)', t, cam([1.6, 6.1, -32.2], [0.0, 4.4, -24.0]), cam([1.2, 6.0, -31.2], [0.0, 4.5, -24.0]), fov=(58, 54), ease='inout')
t = W(60, 'every') - 0.05
face(t, 'rosa', 'smile'); face(t, 'cobb', 'smile'); move(t, 'cobb', 2.0, 0.25, neckY=-0.75); move(t, 'rosa', 2.0, 0.25, neckY=0.75); fx(t + 0.1, 'tick'); fx(t + 0.5, 'heartbeat'); notes(t + 0.3, 0.8, [0, 5.4, -24.4], n=3, spread=0.8, rise=1.6, s=0.5, yaw=0, model='hr')
shot('S60b every morning at five (they look at each other a second too long)', t, cam([0.2, 5.9, -31.6], [0.1, 4.7, -23.6]), cam([0.1, 5.8, -31.0], [0.1, 4.7, -23.6]), fov=(56, 53), ease='drift')

# ================================================================ 61. Yesterday, I took a bite, and my face turned red.
t = S(61) - 0.05
clear(t); light(t, 'lunchday'); lunch(t, 'crush', ('ren', 'tyler', 'omar', 'mei'), 'happy'); face(t, 'ren', 'smile'); spoon(t + 0.5, 'ren'); fx(W(61, 'bite') - 0.05, 'slurp'); steam(t, 1.5, HX, 3.9, 1.6, 0.35, (1, 0.66, 0.8)); fx(t, 'bell')
table_cam('S61 Yesterday, I took a bite (sun, everybody at the table, pink soup)', t, fov=(64, 61), z0=-6.2, z1=-5.4, lx=9.5, ease='inout')
t = W(61, 'and') - 0.05
tr_ = W(61, 'turned') - 0.05
face(t, 'ren', 'shock'); place(tr_, 'ren', OFF[0], OFF[1], 0); seat(tr_, 'ren_red', *SEATS['ren'], 'shock'); fx(t, 'riser'); fx(tr_, 'pop'); fx(tr_ + 0.05, 'ding'); ps(tr_, 0.8, 'steam', {'actor': 'ren_red', 'y': 5.7, 'f': 0.0, 'r': 0}, n=14, box=[0.4, 0.05, 0.3], vel=[0, 1.6, 0], size=[0.25, 0.9], cols=[[1, 0.8, 0.86]], op=0.5); notes(tr_, 0.8, [HX, 6.0, 2.8], n=4, spread=1.0, rise=1.2, s=0.4, yaw=180, model='hr'); face(tr_ + 0.45, 'ren_red', 'smile')
shot('S61b and my face turned red (like a tomato)', t, cam([7.4, 5.1, -0.8], [HX, 4.75, 3.35]), cam([7.6, 5.0, -0.2], [HX, 4.8, 3.35]), fov=(42, 38), ease='drift')

# ================================================================ 62. Tyler started giggling.
t = S(62) - 0.05
clear(t); lunch(t, 'crush', ('ren_red', 'tyler_red', 'mei'), 'laugh'); face(t, 'ren_red', 'smile'); shake(t, 'tyler_red', 1.4, 'neckX', 0.13, 0.12, 10); shake(t, 'mei', 1.4, 'neckX', 0.1, 0.1, 9); fx(t + 0.1, 'laugh'); fx(t + 0.6, 'laugh'); notes(t, 1.2, [11.4, 5.9, 2.8], n=5, spread=1.2, rise=1.3, s=0.4, yaw=180, model='hr')
shot('S62 Tyler started giggling', t, cam([12.5, 5.1, -1.2], A('tyler_red', 4.5)), cam([12.3, 5.0, -0.6], A('tyler_red', 4.5)), fov=(48, 42), ease='drift')

# ================================================================ 63. Coach Briggs wrote a poem.
t = S(63) - 0.05
clear(t); pplace(t, 'vend', VEND[:3], yaw=VEND[3]); put(t, 'briggs', -18.6, 5.35, 346, 0, 'happy', neckX=-0.04); carry(t, 'briggs', 'poem', 0.68, 1.12, 1.0, ahead=0.12, dy=0.25, rot=(-8, 0, 0)); shake(t, 'briggs', 1.5, 'neckY', 0.12, 0.0, 3); fx(t, 'rustle'); fx(t + 0.3, 'hum'); notes(t + 0.1, 1.2, [-18.6, 6.7, 4.5], n=5, spread=1.4, rise=1.2, s=0.55, yaw=205, model='hr')
shot('S63 Coach Briggs wrote a poem (he holds it up with both hands, beaming, the vending machine behind him)', t, cam([-17.2, 5.8, -4.2], [-19.6, 4.6, 5.2]), cam([-17.5, 5.7, -3.4], [-19.6, 4.7, 5.2]), fov=(56, 52), ease='inout')

# ================================================================ 64-65. The soup isn't sad anymore. It tastes like a crush.
t = S(64) - 0.05
clear(t); put(t, 'rosa', -6.25, -18.35, 180, 0.2, 'happy', rSx=0.1, lSx=0.1); put(t, 'cobb', -1.7, -18.35, 180, 0.2, 'happy', rSx=0.1, lSx=0.1); pplace(t, 'gpot_c', [-4.0, 3.5, -15.6], yaw=20, scale=0.4); steam(t, 3.0, -4.0, 4.6, -15.6, 0.6, (1, 0.7, 0.8), 12, 0.22); fx(t, 'sparkle'); fx(t + 0.2, 'laugh')
shot("S64 The soup isn't sad anymore (behind the counter there are two of them now)", t, cam([-2.8, 6.9, -6.6], [-4.0, 4.6, -17.0]), cam([-3.0, 6.8, -7.8], [-4.0, 4.7, -17.0]), fov=(56, 52), ease='inout')
t = S(65) - 0.05
face(t, 'rosa', 'smile'); face(t, 'cobb', 'smile'); move(t, 'rosa', 2.0, 0.25, neckY=0.8); move(t, 'cobb', 2.0, 0.25, neckY=-0.8); tk_ = W(65, 'crush') - 0.05; notes(tk_, 1.0, [-4.0, 5.2, -16.4], n=8, spread=2.2, rise=2.4, s=0.75, yaw=180, model='hr'); fx(tk_, 'pop'); fx(tk_, 'chime'); fx(tk_ - 0.3, 'heartbeat'); lit(t, 'pink', [-4.0, 6.4, -14.6])
shot('S65 It tastes like a crush (a look over the pot; hearts)', t, cam([-3.6, 6.6, -8.6], [-4.0, 4.8, -17.0]), cam([-3.8, 6.6, -9.2], [-4.0, 4.9, -17.0]), fov=(54, 52), ease='drift')

# ================================================================ 66-67. It's disgusting. I had three bowls.
t = S(66) - 0.05
clear(t); seat(t, 'ren_red', *SEATS['ren'], 'confused'); tray(t, 'crush', *SEATS['ren']); move(t, 'ren_red', 1.2, 0.1, neckY=0.35); fx(t, 'womp'); face(t + 0.35, 'ren_red', 'brace')
shot("S66 It's disgusting (tomato red, pulling a face)", t, cam([8.6, 5.1, -1.2], A('ren_red', 4.35)), cam([8.3, 5.0, -0.6], A('ren_red', 4.35)), fov=(42, 36), ease='drift')
t = S(67) - 0.05
clear(t); seat(t, 'ren_red', *SEATS['ren'], 'smug'); seat(t, 'tyler', *SEATS['tyler'], 'laugh'); seat(t, 'omar', *SEATS['omar'], 'happy'); seat(t, 'mei', *SEATS['mei'], 'happy'); pplace(t, 'three', [HX - 0.1, TOP, 1.5], scale=1.25); cobb_door(t, 'happy'); tb_ = W(67, 'bowls') - 0.05
for k_ in range(3):
    fx(W(67, 'three') + 0.14 * k_, 'clink')
face(tb_ + 0.3, 'ren_red', 'happy'); fx(tb_ + 0.35, 'laugh'); fx(tb_ + 0.2, 'chime'); fx(tb_ + 1.0, 'hb1'); steam(t, 3.0, HX, 4.6, 1.5, 0.3, (1, 0.7, 0.8)); notes(tb_ + 0.2, 1.8, [HX, 5.6, 2.6], n=6, spread=1.5, rise=1.8, s=0.5, yaw=180, model='hr'); shake(tb_ + 0.4, 'tyler', 1.8, 'neckX', 0.1, 0.1, 8)
shot('S67 I had three bowls (a tower of empty bowls in front of a very happy red face)', t, cam([7.4, 4.8, -1.8], [7.9, 4.3, 3.0]), cam([8.6, 5.8, -5.6], [9.0, 4.0, 3.0]), fov=(46, 60), ease='inout')
