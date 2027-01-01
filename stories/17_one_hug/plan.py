# The scenes, in order (run by build_story.py). t = seconds of the finished voice; S(i) / E(i) = start / end of sentence i, W(i, word) = a word's time.
# ================================================================ 0. In this world, one hug keeps you warm for a whole year.
t = 0.0; th = W(0, 'one') - 0.06
clear(t); light(t, 'snowday'); doors(t); flurry(t, 3.4)
put(t, 'omar', 0.0, 1.0, 20, 0, 'scared', 1.2, rSx=0.9, lSx=0.9, rSz=-0.45, lSz=0.45, neckX=-0.1); heart(t, 'out', 'omar'); shiver(t, 1.0, 'omar'); breath(t, 1.0, 'omar'); fx(t + 0.02, 'wind')
shot('S01 In this world, (a shivering boy in the snow, the heart on his chest is grey)', t, cam([-2.9, 4.0, -4.6], [0.05, 3.5, 1.0]), cam([-2.3, 3.9, -3.5], [0.05, 3.5, 1.0]), fov=(50, 44), ease='out', **STR)
t = th
backhug(t, 'lady', 'omar', 0.0, 1.0, 20, ha=0.6); heart(t, 'full', 'omar'); warm(t, 'omar', 5.4, 0.7); lit(t, 'warm', [-2.6, 4.4, -2.0]); fx(t, 'pop'); fx(t + 0.04, 'sparkle'); ps(t, 1.4, 'twinkle', [0, 3.6, 1.6], n=40, box=[1.8, 1.8, 1.4]); kick(t, 0.1, 0.3)
shot('S01b one hug (she hugs him: his heart lights up, the snow melts round their feet)', t, cam([-2.2, 4.2, -3.9], [0.15, 3.9, 1.4]), cam([-3.6, 4.6, -6.4], [0.2, 3.7, 1.4]), fov=(46, 48), ease='out', **STR)
t = W(0, 'warm') - 0.05
hug(t, 'lady', 'omar', 0.0, 2.25, 20, 4, nb=-0.5, na=0.45); CROWD = (('ida', -6.5, 0.4, 268, 'happy'), ('zuri', 3.2, -2.8, 82, 'laugh'), ('finn', -10.4, -2.6, 92, 'happy'), ('mom', 8.8, 10.0, 90, 'smile'), ('gent', 6.6, 1.6, 84, 'smile'))
for w_, x_, z_, y_, f_ in CROWD: put(t, w_, x_, z_, y_, 0, f_); walk(t, w_, x_ + (6 if y_ < 180 else -6) * -1, z_, 2.6, yaw=y_); heart(t, 'full', w_)
shot('S01c keeps you warm for a whole year (the whole street in T-shirts, deep snow)', t, cam([-10.6, 5.2, 7.4], [0.0, 3.2, 0.2]), cam([-15.6, 8.6, 9.4], [0.0, 3.0, -1.0]), fov=(56, 62), ease='inout', **STR)

# ================================================================ 1-2. Nobody owns a coat. People go sledding in T-shirts.
t = S(1) - 0.05
clear(t); light(t, 'snowday'); doors(t); flurry(t, 1.5)
for w_, x_, f_ in (('mei', -5.6, 'happy'), ('jonah', -3.2, 'laugh'), ('lady', -0.6, 'smile'), ('finn', 2.0, 'happy')): put(t, w_, x_, -9.9, 180, 0, f_); heart(t, 'full', w_)
anim(t + 0.1, 'jonah', 'wave', 1.4); fx(t, 'chime')
shot('S02 Nobody owns a coat (waiting for the bus in shorts, snow on everything else)', t, cam([-5.6, 3.3, -3.0], [-2.6, 3.0, -9.9]), cam([-0.6, 3.1, -2.6], [-1.0, 3.0, -9.9]), fov=(60, 58), ease='drift', **STR)
t = S(2) - 0.05; d_ = S(3) - t
clear(t); light(t, 'snowday'); sledge(t, d_ + 0.3, 'jonah', 's1', 71.6, 21.0, 2.0); sledge(t, d_ + 0.3, 'mei', 's2', 67.2, 25.0, 8.0); put(t, 'finn', 75.6, 19.0, 20, HILL(19) - 0.2, 'laugh'); cheer(t, d_, 'finn'); fx(t, 'whoosh'); fx(t + 0.2, 'laugh'); fx(t + 0.9, 'whoosh')
shot('S03 People go sledding in T-shirts (straight at the camera, snow spraying)', t, cam([71.2, 9.6, 6.4], A('jonah', 3.0)), cam([74.2, 5.4, -12.0], A('jonah', 2.6)), fov=(60, 50), ease='in', **WLD)

# ================================================================ 3. My teacher swims in January, because her husband hugs like a bear.
t = S(3) - 0.05
clear(t); light(t, 'snowday'); put(t, 'teach', 0.2, -0.8, 350, -2.75, 'laugh', rSz=0.2, lSz=-0.2, rSx=0.4, lSx=0.4); heart(t, 'full', 'teach')
for k_ in range(6): move(t + 0.28 * k_, 'teach', 0.28, 0.14, rSx=(2.6 if k_ % 2 else 0.7), lSx=(0.7 if k_ % 2 else 2.6))
glide(t, 1.9, 'teach', lambda u: (0.2 + 0.5 * math.sin(u * 5), -0.8 - 0.3 * math.sin(u * 3), 350 + 10 * math.sin(u * 5), -2.75 + 0.07 * math.sin(u * 14))); fx(t, 'splash'); fx(t + 0.7, 'splash')
for k_ in range(5): act(t + 0.28 * k_, 'fx', kind='ps', type='crowns', at=[0.2 + (1.4 if k_ % 2 else -1.0), 0.1, -2.0], d=0.5, n=26, box=[0.5, 0.02, 0.4], size=[0.13, 0.08])
shot('S04 My teacher swims in January (a hole in the frozen lake)', t, cam([3.2, 3.0, -8.2], [0.2, 2.1, -0.6]), cam([2.0, 2.9, -6.6], [0.2, 2.2, -0.6]), fov=(56, 52), ease='drift', **WLD)
t = W(3, 'because') - 0.05
clear(t); hug(t, 'bear', 'teach', -5.6, 3.6, 290, 4, high=1.5, low=0.3, fa='happy', fb='laugh', hb=1.0, na=0.5, nb=-0.5); move(t, 'teach', 3, 0.05, rSx=0.2, lSx=0.2, rHx=-0.3, lHx=0.25); warm(t, 'bear', 6.0, 0.9); fx(t + 0.1, 'squish'); fx(W(3, 'hugs') - 0.04, 'laugh'); shake(W(3, 'hugs'), 'bear', 1.0, 'twist', 0.14, 0, 7); lit(t, 'warm', [-5.4, 5.2, -2.4]); ps(t, 1.8, 'twinkle', [-6.2, 4.4, 3.4], n=26, box=[2, 1.6, 1.4])
shot('S04b because her husband hugs like a bear (her feet leave the ice, which melts)', t, cam([-6.4, 5.4, -8.2], [-4.9, 4.3, 3.3]), cam([-4.4, 5.2, -7.4], [-4.9, 4.4, 3.3]), fov=(48, 44), ease='drift', **WLD)

# ================================================================ 4. A handshake only gets you to about Tuesday.
t = S(4) - 0.05; tt_ = W(4, 'about') - 0.05
clear(t); light(t, 'snowday'); doors(t); flurry(t, 2.6); X0_, Z0_ = -9.0, -9.9
put(t, 'gent', X0_ - 1.45, Z0_, 270, 0, 'smile'); put(t, 'lady', X0_ + 1.45, Z0_, 90, 0, 'smile')
for k_ in range(int((tt_ - t) * 30)):
    y_ = 2.75 + 0.16 * math.sin(k_ / 30 * 11); arm(t + k_ / 30, 'gent', 1, [X0_ - 0.5, y_, Z0_ + 0.12]); arm(t + k_ / 30, 'lady', 1, [X0_ + 0.5, y_, Z0_ - 0.12])
heart(t, 'low', 'gent', 'lady'); fx(t + 0.05, 'clink'); fx(t + 0.4, 'squeak')
shot('S05 A handshake only gets you (very correct, hardly warm)', t, cam([-8.0, 4.8, 0.2], [-9.0, 3.4, -9.9]), cam([-8.6, 4.6, -1.0], [-9.0, 3.5, -9.9]), fov=(48, 45), ease='drift', **STR)
t = tt_
clear(t); doors(t); put(t, 'gent', -9.0, -9.9, 180, 0, 'shock', rSx=0.9, lSx=0.9, rSz=-0.4, lSz=0.4); heart(t, 'low', 'gent'); heart(t + 0.35, 'out', 'gent'); face(t + 0.35, 'gent', 'scared'); shiver(t + 0.35, 1.0, 'gent'); breath(t, 1.3, 'gent'); fx(t + 0.33, 'womp')
shot('S05b to about Tuesday (his little ember goes out)', t, cam([-7.9, 4.3, -5.3], [-9.0, 3.9, -9.9]), cam([-8.4, 4.1, -6.5], [-9.0, 3.9, -9.9]), fov=(44, 38), ease='in', **STR)

# ================================================================ 5-6. And me? I hadn't been hugged in three hundred and sixty-four days.
t = S(5) - 0.05
clear(t); light(t, 'coldmorning'); put(t, 'ren', 58.4, 0.6, 300, 0, 'neutral'); heart(t, 'low', 'ren'); pplace(t, 'day', [53.12, 6.9, 1.4], yaw=270); move(t + 0.1, 'ren', 0.5, 0.15, neckY=-0.5); fx(t, 'silence')
shot('S06 And me? (he turns to us)', t, cam([64.0, 4.9, -2.9], A('ren', 4.3)), cam([63.0, 4.8, -2.3], A('ren', 4.4)), fov=(40, 34), ease='out', **INS)
t = S(6) - 0.05
turn(t, 'ren', 66, 0.4); fx(t, 'tick'); fx(t + 0.5, 'tick'); fx(t + 1.0, 'tick'); fx(W(6, 'sixtyfour') - 0.05, 'thud'); kick(W(6, 'sixtyfour') - 0.03, 0.08, 0.3); Pp(W(6, 'sixtyfour') - 0.05, 'scale', 'day', to=1.16, d=0.1); Pp(W(6, 'sixtyfour') + 0.1, 'scale', 'day', to=1.0, d=0.2)
shot("S06b I hadn't been hugged in 364 days (the counter on his wall)", t, cam([62.2, 6.0, -2.6], [54.6, 5.8, 1.0]), cam([57.6, 6.8, 0.4], [53.1, 6.8, 1.35]), fov=(56, 46), ease='inout', **INS)

# ================================================================ 7-8. I was eleven. I was too cool for hugs.
t = S(7) - 0.05
clear(t); light(t, 'snowday'); flurry(t, 2.6); put(t, 'ren', 0.0, -6.0, 8, 0, 'smug', rSx=0.3, lSx=-0.15); heart(t, 'low', 'ren'); fx(t, 'chime')
hug(t, 'mei', 'finn', 4.6, 2.0, 100, 5, high=2.0, low=0.7, nb=0.2, na=-0.2); hug(t, 'jonah', 'ida', -4.6, 2.6, 260, 5, high=2.0, low=0.7, nb=-0.2, na=0.2); heart(t, 'full', 'mei', 'finn', 'jonah', 'ida')
shot('S07 I was eleven. (arms crossed in front of the school; behind him everybody hugs)', t, cam([0.4, 4.9, -18.4], [0.0, 3.9, -4.0]), cam([0.3, 4.7, -16.4], [0.0, 3.9, -4.0]), fov=(54, 50), ease='drift', **SCO)
t = S(8) - 0.05
move(t, 'ren', 2, 0.14, neckX=0.12, neckY=0.35); fx(W(8, 'cool') - 0.04, 'pop')
shot('S08 I was too cool for hugs (chin up)', t, cam([-2.3, 3.7, -10.6], A('ren', 4.3)), cam([-1.5, 3.9, -9.9], A('ren', 4.4)), fov=(40, 35), ease='in', **SCO)

# ================================================================ 9. Whenever Mom opened her arms, I gave her a high five.
t = S(9) - 0.05; tg = W(9, 'I') - 0.05; th = W(9, 'high') - 0.03; FV = [-0.1, 5.1, -23.3]
clear(t); light(t, 'snowday'); doors(t); flurry(t, 3.2); put(t, 'mom', 1.5, -23.3, 90, 0, 'happy', rSx=0.5, lSx=0.5); move(t + 0.15, 'mom', 1.6, 0.22, rSx=0.5, lSx=0.5, rSz=1.05, lSz=-1.05); heart(t, 'full', 'mom'); put(t, 'ren', -1.7, -23.3, 270, 0, 'smug'); heart(t, 'low', 'ren'); fx(t + 0.1, 'sparkle')
shot('S09 Whenever Mom opened her arms (ready for the hug)', t, cam([-1.6, 5.2, -13.8], [1.0, 4.1, -23.3]), cam([-1.0, 5.0, -14.4], [1.3, 4.2, -23.3]), fov=(42, 38), ease='drift', **STR)
t = tg
for k_ in range(int((E(9) + 0.25 - t) * 30)):
    tk = t + k_ / 30; u_ = min(1, max(0, (tk - (th - 0.28)) / 0.28)); back = min(1, max(0, (tk - th - 0.18) / 0.4)); q_ = u_ * (1 - back)
    arm(tk, 'ren', 1, [-0.62 - 0.9 * (1 - q_), 3.2 + 1.85 * q_, -22.9 + 0.0 * q_]); (q_ > 0 or tk > th - 0.3) and arm(tk, 'mom', -1, [0.42 + 0.9 * (1 - q_), 3.2 + 1.85 * q_, -22.9])
fx(th, 'pop'); fx(th + 0.02, 'thunk'); kick(th, 0.12, 0.2); ps(th, 0.4, 'sparks', [-0.1, 5.1, -22.9], n=18); face(th + 0.35, 'mom', 'sad')
shot('S09b I gave her a high five (smack; her smile goes out)', t, cam([0.0, 5.2, -11.2], [0.0, 4.2, -23.3]), cam([0.0, 5.0, -12.0], [0.0, 4.2, -23.3]), fov=(46, 42), ease='inout', **STR)

# ================================================================ 10-12. Then one morning, my toes went cold. My hug was running out. And a blizzard was coming.
t = S(10) - 0.05; tc = W(10, 'my') - 0.05; BX = 57.55
clear(t); light(t, 'coldmorning'); sit(t, 'ren', BX, 1.4, 270, 2.3, 'sleep', neckX=-0.2); move(t + 0.45, 'ren', 0.6, 0.2, rSx=2.7, lSx=2.7, rSz=0.3, lSz=-0.3, neckX=0.2); face(t + 0.5, 'ren', 'smile'); heart(t, 'low', 'ren'); pplace(t, 'day', [53.12, 6.9, 1.4], yaw=270); fx(t, 'chime')
shot('S10 Then one morning, (sun through the icicles, he stretches)', t, cam([64.4, 6.9, -3.6], [57.0, 4.2, 2.2]), cam([63.4, 6.2, -2.8], [57.0, 4.0, 2.0]), fov=(60, 56), ease='drift', **INS)
t = tc
clear(t); sit(t, 'ren_toes', BX, 1.4, 270, 2.3, 'scared', neckX=-0.42, rSx=0.3, lSx=0.3); shiver(t + 0.3, 1.1, 'ren_toes')
for k_ in range(10): move(t + 0.12 * k_, 'ren_toes', 0.12, 0.05, rHx=1.5 + (0.14 if k_ % 2 else 0), lHx=1.5 + (0 if k_ % 2 else 0.14))
fx(t, 'crack'); fx(t + 0.35, 'crack'); ps(t, 1.4, 'twinkle', [60.4, 2.2, 1.4], n=22, box=[0.5, 0.6, 1.0], cols=[[0.7, 0.9, 1], [1, 1, 1]])
shot('S10b my toes went cold (frost climbs over his feet)', t, cam([63.6, 5.4, -2.4], [59.3, 2.5, 1.4]), cam([62.4, 4.7, -1.4], [59.5, 2.4, 1.4]), fov=(46, 40), ease='in', **INS)
t = S(11) - 0.05
heart(t, 'low', 'ren_toes'); beat(t + 0.15, 'h_ren_toes_low', 3, 0.72, gap=0.36); fx(t + 0.1, 'heartbeat'); fx(t + 0.8, 'heartbeat')
shot('S11 My hug was running out (a last ember on his chest)', t, cam([62.2, 4.9, 0.0], [57.6, 4.35, 1.4]), cam([61.3, 4.7, 0.5], [57.6, 4.25, 1.4]), fov=(42, 36), ease='in', **INS)
t = S(12) - 0.05
clear(t); light(t, 'warmhall'); hall(t); pplace(t, 'tv', [-4.4, 0.2, -2.0], yaw=275, scale=0.9); put(t, 'ren_toes', -1.0, -4.9, 62, 0, 'shock', rSx=0.5, lSx=0.5); heart(t, 'low', 'ren_toes'); fx(t, 'beep'); fx(t + 0.1, 'rumble'); fx(t + 0.5, 'wind'); Pp(t, 'scale', 'tv', to=0.9, d=0.01)
shot('S12 And a blizzard was coming (the weather on TV)', t, cam([2.6, 4.7, 1.4], [-3.9, 3.1, -2.6]), cam([0.6, 4.1, -0.2], [-4.3, 2.8, -2.2]), fov=(56, 48), ease='in', **INS)

# ================================================================ 13. I could've just asked Mom.
t = S(13) - 0.05
clear(t); hall(t); put(t, 'mom', 0.2, -4.6, 180, 0, 'happy', rSx=0.4, lSx=0.4, rSz=0.95, lSz=-0.95); heart(t, 'full', 'mom'); put(t, 'ren_toes', -1.9, -1.0, 150, 0, 'confused', neckX=0.05); heart(t, 'low', 'ren_toes'); walk(t + 0.55, 'ren_toes', -3.9, 2.2, 4.2); fx(t, 'chime'); fx(t + 0.7, 'step'); fx(t + 1.0, 'step')
shot("S13 I could've just asked Mom (her arms are wide open; he walks past)", t, cam([0.6, 6.2, 6.5], [-0.7, 3.9, -3.6]), cam([0.3, 6.0, 6.0], [-0.8, 3.9, -3.6]), fov=(64, 62), ease='drift', **INS)

# ================================================================ 14. But then I saw Mr. Finch, the old man across the street.
t = S(14) - 0.05; FX, FZ = 1.2, 18.6
clear(t); light(t, 'snowday'); doors(t); flurry(t, 3.0); put(t, 'ren_toes', 0.9, -25.2, 180, 0, 'shock'); put(t, 'finch', FX, FZ, 10, 0, 'smile'); heart(t, 'full', 'finch'); dig(t, W(14, 'the') - t, puff=False); fx(t, 'rustle')
shot('S14 But then I saw Mr. Finch (past his own head, across the white street)', t, cam([1.9, 5.6, -29.0], [0.6, 4.2, 10.0]), cam([2.2, 5.4, -22.0], [1.0, 3.7, 18.0]), fov=(52, 30), ease='inout', **STR)
t = W(14, 'the') - 0.05
clear(t, 'finch', 'h_finch_full'); doors(t); dig(t, S(15) - t, puff=False); face(t, 'finch', 'smile')
shot('S14b the old man across the street (his small green house)', t, cam([-9.6, 6.6, 3.6], [1.6, 4.9, 24.0]), cam([-7.4, 5.9, 5.0], [1.4, 4.6, 23.0]), fov=(58, 54), ease='drift', **STR)

# ================================================================ 15-16. Nobody ever visits him. Nobody had hugged him in forty years.
t = S(15) - 0.05
clear(t); doors(t); light(t, 'stormcoming'); flurry(t, 1.6); put(t, 'finch', 1.9, 27.4, 8, 0, 'smile'); heart(t, 'full', 'finch'); anim(t + 0.15, 'finch', 'wave', 1.1); put(t, 'gent', 0.2, 10.2, 90, 0, 'neutral'); walk(t, 'gent', -5.4, 10.2, 3.4); fx(t, 'wind')
shot('S15 Nobody ever visits him (he waves; the neighbour walks on)', t, cam([1.2, 5.2, -2.4], [0.8, 4.2, 24.0]), cam([1.3, 5.1, -1.2], [0.8, 4.2, 24.0]), fov=(34, 32), ease='drift', **STR)
t = S(16) - 0.05
clear(t, 'finch', 'h_finch_full'); doors(t); put(t, 'finch', 1.9, 24.6, 8, 0, 'neutral', rSx=0.1, lSx=0.1); heart(t, 'full', 'finch'); face(W(16, 'forty') - 0.05, 'finch', 'smile'); beat(W(16, 'forty'), 'h_finch_full', 2, 1.3); fx(W(16, 'forty'), 'heartbeat'); lit(t, 'soft', [1.2, 4.4, 20.8])
shot('S16 Nobody had hugged him in forty years (and yet his heart is full of gold)', t, cam([0.0, 4.9, 17.0], A('finch', 4.9)), cam([1.0, 4.5, 19.2], [1.85, 4.3, 24.6]), fov=(48, 40), ease='in', **STR)

# ================================================================ 17. And there he was, shoveling snow in a tank top, whistling.
t = S(17) - 0.05; tw = W(17, 'whistling') - 0.05
clear(t); light(t, 'snowday'); doors(t); flurry(t, 3.0); put(t, 'finch', FX, FZ, 10, 0, 'happy'); heart(t, 'full', 'finch'); dig(t, tw - t + 0.05)
shot('S17 And there he was, shoveling snow in a tank top (snow flies over his shoulder)', t, cam([-3.4, 3.4, 10.4], [0.5, 3.8, 18.6]), cam([-1.0, 4.2, 9.8], [0.3, 3.9, 18.6]), fov=(56, 52), ease='drift', **STR)
t = tw
dig(t, S(18) - t, puff=False); notes(t, 1.0, [FX - 1.5, 4.6, FZ - 1.4], n=6, spread=1.2, rise=1.5, yaw=0, s=0.55); fx(t, 'squeak'); fx(t + 0.25, 'chime')
shot('S17b whistling (little notes over the beard)', t, cam([-1.2, 5.0, 10.8], [0.7, 5.0, 18.6]), cam([-0.9, 5.0, 11.4], [0.7, 5.05, 18.6]), fov=(44, 41), ease='drift', **STR)

# ================================================================ 18-20. There had to be a trick. If he could stay warm without hugs, so could I. So I spied on him.
t = S(18) - 0.05
clear(t); doors(t); light(t, 'snowday'); put(t, 'ren_toes', 0.6, -11.2, 176, 0, 'confused', rSx=2.95, rSz=-0.3, neckX=-0.05); heart(t, 'low', 'ren_toes'); breath(t, 1.5, 'ren_toes'); fx(W(18, 'trick') - 0.05, 'ding')
cu('S18 There had to be a trick (thinking hard)', t, 'ren_toes', 0.6, -11.2, 176, 6.2, 5.0, 4.4, 1.0, fov=(42, 36), **STR)
t = S(19) - 0.05
face(t, 'ren_toes', 'smug'); pose(t, 'ren_toes', 3, 0.15, rSx=0.2, rSz=0, neckX=0.05); walk(W(19, 'so') - 0.1, 'ren_toes', -2.6, -4.2, 5.0); fx(W(19, 'so'), 'step'); fx(W(19, 'so') + 0.3, 'step'); fx(W(19, 'so') + 0.6, 'step')
shot('S19 If he could stay warm without hugs, so could I (off he marches)', t, cam([-4.0, 3.2, -2.0], A('ren_toes', 4.2)), cam([-6.0, 3.0, 0.8], A('ren_toes', 4.0)), fov=(48, 48), ease='inout', **STR)
t = S(20) - 0.05
clear(t); doors(t); kneel(t, 'ren_toes', -5.6, 5.3, 196, 0.3, 'neutral', rSx=1.62, lSx=1.62, rSz=-0.56, lSz=0.56); heart(t, 'low', 'ren_toes'); attach(t, 'bin', 'ren_toes', 'head', (0, 0.06, -0.92), (0, 0, 0), 0.9); fx(t, 'rustle')
shot('S20 So I spied on him (behind the snowbank, binoculars)', t, cam([-4.0, 3.4, 11.6], [-5.5, 2.7, 5.3]), cam([-4.5, 3.2, 10.6], [-5.5, 2.8, 5.3]), fov=(50, 45), ease='drift', **STR)

# ================================================================ 21-24. Maybe it was hot peppers. Nope. He was eating ice cream. On his porch.
PX_, PZ_ = -5.4, 25.5
t = S(21) - 0.05; sm = lambda t_, d_: [ps(t_, d_, 'steam', {'actor': 'finch', 'y': 4.9, 'f': 0.1, 'r': r_}, n=14, box=[0.1, 0.05, 0.1], vel=[1.4 * r_, 0.8, 0], size=[0.25, 0.9]) for r_ in (-0.8, 0.8)]
clear(t); doors(t); light(t, 'stormcoming'); sit(t, 'finch', PX_, PZ_, 0, 1.9, 'brace', rSx=1.35, rSz=-0.3, lSx=0.3); heart(t, 'full', 'finch'); attach(t, 'chi', 'finch', 'rhand', (0, -0.25, -0.35), (-60, 0, 0), 0.9); pplace(t, 'chs', [-8.4, 2.57, 25.5], yaw=20, scale=0.8); sm(t, 1.4); lit(t, 'warm', [-5.4, 4.6, 21.4]); fx(t, 'simmer'); fx(t + 0.3, 'whoosh')
ps(t, 1.4, 'embers', [-5.4, 4.9, 24.2], n=40, box=[0.5, 0.1, 0.3]); act(t, 'grade', name='ember', d=0.01)
shot('S21 Maybe it was hot peppers (he imagines smoke from the ears)', t, cam([-3.0, 4.9, 18.6], [-5.6, 4.0, 25.5]), cam([-4.0, 4.8, 19.6], [-5.6, 4.2, 25.5]), fov=(50, 45), ease='drift', **STR)
t = S(22) - 0.05
clear(t); doors(t); grade(t, 'auto'); kneel(t, 'ren_toes', -5.6, 5.3, 180, 0.3, 'neutral', rSx=0.7, lSx=0.7); shake(t, 'ren_toes', 0.5, 'neckY', 0.3, 0, 7); fx(t, 'beep')
shot('S22 Nope. (he shakes his head)', t, cam([-4.9, 3.8, 12.0], [-5.6, 3.4, 5.3]), cam([-5.0, 3.8, 11.5], [-5.6, 3.4, 5.3]), fov=(40, 37), ease='out', **STR)
t = S(23) - 0.05
clear(t); doors(t); flurry(t, 2.6, 700); sit(t, 'finch', PX_, PZ_, 0, 1.9, 'happy', lSx=0.3, rSx=1.35, rSz=-0.25); heart(t, 'full', 'finch'); attach(t, 'cone', 'finch', 'rhand', (0, -0.18, -0.34), (-78, 0, 0), 0.8); pplace(t, 'tub', [-8.4, 2.57, 25.5], yaw=20, scale=0.8); fx(t, 'slurp'); move(t + 0.25, 'finch', 2.0, 0.2, rSx=1.72, rSz=-0.42, neckX=-0.12)
shot('S23 He was eating ice cream (two scoops)', t, cam([-3.3, 5.1, 18.0], [-5.0, 4.1, 25.3]), cam([-3.7, 5.0, 18.8], [-5.0, 4.2, 25.3]), fov=(44, 41), ease='drift', **STR)
t = S(24) - 0.05
fx(t, 'wind')
shot('S24 On his porch. (in the middle of the snow)', t, cam([0.4, 6.0, 15.0], [-5.6, 3.6, 25.5]), cam([2.0, 7.4, 11.0], [-5.0, 4.4, 26.0]), fov=(50, 58), ease='out', **STR)

# ================================================================ 25. Maybe he was a robot.
t = S(25) - 0.05
clear(t); doors(t); light(t, 'stormcoming'); sit(t, 'finch_robot', PX_, PZ_, 0, 1.9, 'neutral', rSx=1.2, lSx=0.3)
for k_ in range(4): move(t + 0.3 * k_, 'finch_robot', 0.3, 0.03, neckY=0.5 * (-1) ** k_, rSx=1.2 + 0.5 * (k_ % 2)); fx(t + 0.3 * k_, 'beep')
shot('S25 Maybe he was a robot (antennas, blinking lights)', t, cam([-3.2, 5.2, 17.6], [-5.4, 4.2, 25.3]), cam([-3.9, 5.1, 18.6], [-5.4, 4.3, 25.3]), fov=(48, 44), ease='drift', **STR)

# ================================================================ 26-27. I threw a snowball at him. He laughed, and hit me right in the face from sixty feet away.
t = S(26) - 0.05; tb = W(26, 'snowball') - 0.1; RT_ = (-0.9, -9.6)
clear(t); light(t, 'snowday'); doors(t); put(t, 'ren_toes', *RT_, 184, 0, 'angry', lSx=0.5); heart(t, 'low', 'ren_toes'); put(t, 'finch', 1.2, 19.0, 2, 0, 'smile'); heart(t, 'full', 'finch'); attach(t, 'sb', 'ren_toes', 'rhand', (0, -0.35, -0.1), (0, 0, 0), 0.7); pplace(t, 'pile', [-3.0, 0.2, -10.6], scale=0.8)
move(t, 'ren_toes', tb - t, 0.1, rSx=3.3, twist=-0.35); move(tb, 'ren_toes', 0.5, 0.07, rSx=1.3, twist=0.3); hide(tb + 0.05, 'sb'); throw(tb + 0.05, 0.62, 'sb2', [-2.2, 5.4, -8.6], [1.2, 4.2, 18.2], 2.6, 0.7); fx(tb, 'whoosh')
shot('S26 I threw a snowball at him (a good throw, over the whole street)', t, cam([-5.4, 5.8, -18.6], [0.2, 4.0, 2.0]), cam([-4.6, 5.6, -17.2], [0.4, 4.2, 6.0]), fov=(54, 46), ease='inout', **STR)
t = S(27) - 0.05; tr = W(27, 'hit') - 0.3; tf = W(27, 'face') - 0.05
clear(t); doors(t); put(t, 'finch', 1.2, 19.0, 2, 0, 'laugh'); heart(t, 'full', 'finch'); snowpuff(t, [1.2, 4.4, 18.0], 50, 1.5); fx(t, 'thud'); fx(t + 0.08, 'laugh'); anim(t + 0.1, 'finch', 'laugh', max(0.3, tr - t - 0.2))
shot('S27 He laughed, (it bursts on his chest)', t, cam([-0.9, 4.7, 11.6], A('finch', 4.5)), cam([-0.5, 4.7, 12.6], A('finch', 4.6)), fov=(44, 40), ease='drift', **STR)
t = tr
clear(t); doors(t); put(t, 'finch', 1.2, 19.0, 2, 0, 'happy'); heart(t, 'full', 'finch'); put(t, 'ren_toes', *RT_, 184, 0, 'smug'); heart(t, 'low', 'ren_toes'); move(t, 'finch', 0.2, 0.06, rSx=3.3, twist=-0.4); move(t + 0.2, 'finch', 1.0, 0.06, rSx=1.3, twist=0.3); throw(t + 0.24, max(0.4, tf - t - 0.24), 'sb2', [2.8, 6.2, 17.6], [-0.9, 4.6, -8.8], 2.2, 0.8); fx(t + 0.2, 'whoosh')
shot('S27b and hit me right in the (one snowball, sixty feet)', t, cam([4.4, 6.4, 24.6], [0.6, 4.6, 4.0]), cam([2.0, 6.6, 12.0], [-0.6, 4.5, -8.0]), fov=(54, 46), ease='in', **STR)
t = tf
clear(t); doors(t); put(t, 'ren_toes', *RT_, 184, 0, 'brace'); heart(t, 'low', 'ren_toes'); snowpuff(t, [-0.9, 4.7, -8.9], 70, 1.7); attach(t, 'sb', 'ren_toes', 'head', (0, 0.05, -0.62), (0, 0, 0), 0.95); act(t, 'anim', actor='ren_toes', name='pose', d=3, pose={'leanX': 0.3, 'neckX': 0.3, 'rSz': 0.9, 'lSz': -0.9}, ramp=0.08); fx(t, 'squish'); fx(t + 0.02, 'thud'); kick(t, 0.3, 0.35)
pmt = W(27, 'from') + 0.1; hide(pmt, 'sb'); pplace(pmt, 'sb2', [-1.0, 4.4, -8.75], scale=0.95); steps(pmt, 'sb2', 0.45, lambda u: ([-1.0, 4.4 - 4.2 * u * u, -8.6 + 0.3 * u], 0, 90 * u, 0), 0.9); hide(pmt + 0.47, 'sb2'); snowpuff(pmt + 0.45, [-1.0, 0.3, -8.4], 20, 1.0); face(pmt, 'ren_toes', 'shock'); fx(pmt + 0.45, 'plop')
shot('S27c face from sixty feet away (splat; it slides off)', t, cam([0.9, 4.5, -3.4], A('ren_toes', 4.4)), cam([0.5, 4.5, -4.2], A('ren_toes', 4.4)), fov=(46, 42), ease='out', **STR)

# ================================================================ 28. So that night, I climbed over his fence and looked through his window.
t = S(28) - 0.05; tl = W(28, 'looked') - 0.1; d_ = tl - t
clear(t); light(t, 'blizzard'); grade(t, 'auto'); doors(t); flurry(t, d_ + 0.1, 900); put(t, 'ren_cold', 8.4, 12.6, 180, 0, 'scared'); heart(t, 'low', 'ren_cold')
glide(t, d_, 'ren_cold', lambda u: (8.4, 12.6 + 5.2 * max(0, (u - 0.3) / 0.7), 180, 0 if u < 0.3 else 2.95 * math.sin(math.pi * min(1, (u - 0.3) / 0.62)) ** 0.8 if u < 0.92 else 0)); move(t, 'ren_cold', d_ * 0.3, 0.08, rSx=2.2, lSx=2.2); move(t + d_ * 0.3, 'ren_cold', d_ * 0.6, 0.1, rSx=0.7, lSx=0.7, rHx=1.2, lHx=-0.4, leanX=-0.25); fx(t, 'wind'); fx(t + d_ * 0.3, 'rattle'); fx(t + d_ * 0.92, 'thud'); snowpuff(t + d_ * 0.92, [8.4, 0.4, 17.8], 30, 1.2); lit(t, 'cold', [5.0, 7.0, 12.0])
shot('S28 So that night, I climbed over his fence (moonlight, first gusts)', t, cam([5.2, 4.4, 5.4], [8.0, 3.4, 14.6]), cam([6.0, 4.9, 6.2], [8.2, 3.3, 16.0]), fov=(56, 54), ease='drift', **STR)
t = tl
clear(t); light(t, 'finchnight'); finchroom(t); put(t, 'ren_cold', 119.8, -12.6, 180, 0, 'scared'); walk(t, 'ren_cold', 119.8, -10.9, 2.4); move(t + 0.5, 'ren_cold', 2, 0.2, rSx=1.2, lSx=1.2, neckX=0.05); ps(t, 2.0, 'dust', [120, 6, -17], n=420, box=[9, 6, 5], vel=[3, -2, 0], life=[1.6, 2.6], size=[0.13, 0.13], cols=[[1, 1, 1]], op=0.9, add=0); fx(t, 'step'); fx(t + 0.3, 'step'); fx(t + 0.5, 'wind')
shot('S28b and looked through his window (one lamp inside)', t, cam([121.4, 7.6, -22.4], [119.8, 5.0, 0.0]), cam([120.6, 7.2, -19.0], [119.9, 5.4, 2.0]), fov=(52, 46), ease='inout', **INS)

# ================================================================ 29-31. No fire. No heater. Just one tiny red mitten, hanging in a golden frame, like it was worth a million dollars.
t = S(29) - 0.05
clear(t); finchroom(t); fx(t, 'thunk'); lit(t, 'key', [123.6, 5.4, -2.0])
shot('S29 No fire. (snow came down the chimney)', t, cam([118.0, 5.4, -3.6], [128.4, 3.0, 0.0]), cam([119.6, 5.0, -3.0], [128.4, 2.8, 0.0]), fov=(52, 47), ease='out', **INS)
t = S(30) - 0.05
fx(t, 'thunk')
shot('S30 No heater. (minus forty)', t, cam([124.4, 5.3, -3.4], [128.9, 5.0, -5.6]), cam([125.0, 5.2, -3.7], [128.9, 5.0, -5.6]), fov=(50, 46), ease='out', **INS)
t = S(31) - 0.05; tg = W(31, 'hanging') - 0.05; tm = W(31, 'like') - 0.05
fx(t, 'silence'); fx(t + 0.1, 'magic')
shot('S31 Just one tiny red mitten, (small and far away in the dark room)', t, cam([118.0, 6.0, -6.0], [120.0, 6.0, 8.0]), cam([119.0, 6.1, -1.4], [120.0, 6.1, 8.0]), fov=(44, 40), ease='inout', **INS)
t = tg
ps(t, 2.0, 'dust', [120, 6.4, 5.8], n=40, box=[1.6, 1.8, 0.8]); fx(t, 'sparkle')
shot('S31b hanging in a golden frame, (wool, one white snowflake)', t, cam([121.3, 5.6, 4.0], [120.0, 6.1, 7.9]), cam([120.7, 5.8, 4.4], [120.0, 6.15, 7.9]), fov=(44, 40), ease='drift', **INS)
t = tm
ps(t, 2.2, 'twinkle', [120, 6.3, 7.0], n=34, box=[1.5, 1.8, 0.2]); fx(t, 'chime'); fx(W(31, 'million'), 'ding')
shot('S31c like it was worth a million dollars (the gold glitters)', t, cam([117.6, 5.7, 3.6], [120.0, 6.3, 7.9]), cam([118.8, 6.9, 3.0], [120.0, 6.3, 7.9]), fov=(50, 46), ease='drift', **INS)

# ================================================================ 32-34. And I knew that mitten. We had the other one. It hung on a nail by our front door, and Mom never let anybody touch it.
t = S(32) - 0.05
clear(t); finchroom(t); put(t, 'ren_cold', 120.4, -10.3, 180, 0, 'scared', rSx=1.35, lSx=1.35, rSz=0.12, lSz=-0.12); face(W(32, 'knew') - 0.05, 'ren_cold', 'shock'); lit(t, 'key', [120.2, 6.2, -9.0]); outside(t, 1.6, 120, -20); fx(W(32, 'knew') - 0.05, 'gasp')
shot('S32 And I knew that mitten (his face behind the frosty glass)', t, cam([120.9, 4.0, -3.6], [120.35, 4.55, -10.3]), cam([120.7, 4.1, -5.0], [120.35, 4.6, -10.3]), fov=(46, 40), ease='in', **INS)
t = S(33) - 0.05
clear(t); light(t, 'warmhall'); hall(t); fx(t, 'sting')
shot('S33 We had the other one (the same wool, the same snowflake)', t, cam([2.6, 5.2, -3.0], [4.1, 4.75, -6.95]), cam([3.2, 5.0, -4.0], [4.1, 4.75, -6.95]), fov=(48, 42), ease='in', **INS)
t = S(34) - 0.05; tm = W(34, 'and') - 0.05
hide(t, 'mne') if 'mne' in PON else None
shot('S34 It hung on a nail by our front door, (the whole hall)', t, cam([3.0, 4.9, -3.9], [3.4, 4.7, -6.95]), cam([0.9, 5.7, 3.6], [1.5, 4.3, -6.95]), fov=(46, 60), ease='out', **INS)
t = tm; tt_ = W(34, 'touch') - 0.1
clear(t); hall(t); flashback(t, True); put(t, 'ren', 1.9, -4.9, 322, 0, 'smile'); put(t, 'mom', 4.2, -2.6, 52, 0, 'sad')
for k_ in range(int((S(35) - t) * 30)):
    tk = t + k_ / 30; u_ = min(1, max(0, (tk - t - 0.25) / 0.5)); b_ = min(1, max(0, (tk - tt_) / 0.35)); arm(tk, 'ren', 1, [2.6 + 0.7 * u_ * (1 - b_), 3.2 + 1.0 * u_ * (1 - b_), -5.7 - 0.35 * u_ * (1 - b_)])
move(t + 0.6, 'mom', 3, 0.2, neckX=-0.1, rSx=1.0, rSz=0.1); shake(tt_, 'mom', 0.7, 'neckY', 0.16, 0, 6); face(tt_ + 0.1, 'ren', 'sad'); fx(tt_, 'thunk')
shot('S34b and Mom never let anybody touch it (an old day: his hand stops)', t, cam([-1.0, 5.6, 2.8], [3.0, 4.1, -4.4]), cam([-0.6, 5.5, 2.2], [3.1, 4.2, -4.6]), fov=(50, 46), ease='drift', **INS)

# ================================================================ 35-36. I ran home. Halfway across the street, my hug ran out.
t = S(35) - 0.05; te = W(36, 'my') - 0.05; d_ = te - t
clear(t); flashback(t, False); light(t, 'blizzard'); doors(t); storm(t, E(41) - t); gust(t, E(41) - t, 0, 4, 2); put(t, 'ren_cold', 0.2, 12.4, 0, 0, 'scared'); heart(t, 'low', 'ren_cold'); run(t, d_, 'ren_cold', lambda u: (0.2 + 0.5 * math.sin(u * 3), 12.4 - 10.4 * u, 0, 0.12 * abs(math.sin(u * d_ * 11)))); fx(t, 'wind')
for k_ in range(int(d_ / 0.28)): fx(t + 0.28 * k_, 'step')
shot('S35 I ran home. Halfway across the street, (into the storm)', t, cam([-3.2, 3.6, 4.4], A('ren_cold', 4.0)), cam([-3.0, 3.4, -5.6], A('ren_cold', 4.0)), fov=(54, 50), ease='linear', **STR)
t = te
clear(t); doors(t); put(t, 'ren_cold', 0.3, 1.9, 0, 0, 'shock', rSx=0.3, lSx=0.3); heart(t, 'low', 'ren_cold'); to_ = W(36, 'out') - 0.02; beat(t, 'h_ren_cold_low', 2, 0.6, gap=0.22); heart(to_, 'out', 'ren_cold'); fx(t, 'heartbeat'); fx(to_, 'womp'); fx(to_ + 0.02, 'crack')
shot('S36 my hug ran out (the last ember dies)', t, cam([-1.3, 4.1, -3.0], [0.3, 3.9, 1.9]), cam([-0.6, 4.0, -1.5], [0.3, 3.85, 1.9]), fov=(44, 36), ease='in', **STR)

# ================================================================ 37-41. It doesn't hurt. It just goes quiet. First my fingers. Then my legs. I fell down in the snow, ten steps from my own door ...
t = S(37) - 0.05
fx(t, 'silence'); face(t, 'ren_cold', 'blank'); breath(t, 2.2, 'ren_cold')
shot("S37 It doesn't hurt. It just goes quiet. (very small in all that white)", t, cam([-1.0, 5.0, -5.6], [0.3, 3.4, 1.9]), cam([-5.0, 15.0, -9.0], [0.2, 0.6, 1.2]), fov=(46, 54), ease='inout', **STR)
t = S(39) - 0.05
clear(t); doors(t); put(t, 'ren_frozen', 0.3, 1.2, 0, 0, 'sad', rSx=1.25, lSx=1.25, rSz=-0.3, lSz=0.3, neckX=-0.3); heart(t, 'out', 'ren_frozen'); fx(t + 0.05, 'crack'); fx(t + 0.3, 'crack'); ps(t, 0.9, 'twinkle', [0.3, 3.0, -0.6], n=26, box=[1.6, 0.4, 0.3], cols=[[0.7, 0.9, 1], [1, 1, 1]])
shot('S39 First my fingers. (ice over both hands)', t, cam([-2.4, 5.0, -7.0], [0.3, 3.5, 0.4]), cam([-2.0, 4.8, -6.2], [0.3, 3.4, 0.2]), fov=(46, 42), ease='drift', **STR)
t = S(40) - 0.05
gait(t, 0.9, 'ren_frozen', 3.4, 0.16); fx(t, 'crack'); fx(t + 0.4, 'stuck')
shot('S40 Then my legs. (they stop listening)', t, cam([3.6, 1.7, -6.0], [0.3, 1.9, 1.1]), cam([3.2, 1.6, -5.2], [0.3, 1.8, 1.1]), fov=(48, 45), ease='drift', **STR)
t = S(41) - 0.05; tn = W(41, 'ten') - 0.05; tc = W(41, 'and') - 0.05
clear(t); doors(t); put(t, 'ren_frozen', 0.2, -11.6, 0, 0, 'scared'); heart(t, 'out', 'ren_frozen'); act(t + 0.25, 'anim', actor='ren_frozen', name='trip', d=6.0); fx(t + 0.5, 'thud'); snowpuff(t + 0.5, [0.2, 0.5, -14.4], 60, 2.0); kick(t + 0.5, 0.2, 0.3)
shot('S41 I fell down in the snow, (flat on his face)', t, cam([-8.4, 4.8, -8.4], [0.2, 1.8, -13.4]), cam([-7.8, 3.6, -8.8], [0.2, 1.4, -13.8]), fov=(54, 50), ease='out', **STR)
t = tn
shot('S41b ten steps from my own door, (warm light, so close)', t, cam([1.1, 2.3, -6.6], [0.1, 2.6, -24.0]), cam([0.8, 1.9, -8.2], [0.0, 3.0, -28.0]), fov=(56, 50), ease='in', **STR)
t = tc
clear(t); doors(t); put(t, 'ren_frozen', 0.2, -11.6, 0, 0, 'shock'); act(t, 'anim', actor='ren_frozen', name='pose', d=4, pose={'rootX': -1.48, 'bob': 0.5, 'rSx': 2.9, 'lSx': 0.4, 'neckX': 0.75}, ramp=0.01, snap=True); fx(t, 'silence'); lit(t, 'key', [1.8, 3.4, -20.4]); breath(t, 1.6, 'ren_frozen', 6)
shot("S41c and I couldn't even shout (his mouth opens, nothing comes)", t, cam([0.9, 1.5, -20.6], [0.25, 0.95, -16.0]), cam([0.7, 1.3, -19.6], [0.25, 0.95, -16.0]), fov=(44, 38), ease='in', **STR)

# ================================================================ 42-44. Then somebody picked me up. He was as warm as a sidewalk in July. He wrapped both arms around me, and he didn't let go.
t = S(42) - 0.05; tp = W(42, 'picked') - 0.05
clear(t); light(t, 'blizzard'); doors(t); storm(t, E(44) - t + 0.1); gust(t, E(44) - t, 0, 4, -12); put(t, 'ren_frozen', 0.2, -11.6, 0, 0, 'sleep'); act(t, 'anim', actor='ren_frozen', name='pose', d=3, pose={'rootX': -1.48, 'bob': 0.5, 'rSx': 2.4, 'lSx': 0.6, 'neckX': 0.1}, ramp=0.01, snap=True)
put(t, 'finch', 0.5, -3.6, 0, 0, 'sad'); heart(t, 'full', 'finch'); glide(t, tp - t, 'finch', lambda u: (0.5, -4.2 - 4.9 * u, 0, 0)); gait(t, tp - t, 'finch', 9, 0.5); lit(t, 'glow', [1.6, 2.6, -11.6]); fx(t, 'stomp'); fx(t + 0.3, 'stomp')
shot('S42 Then somebody (two big boots; the snow melts round them)', t, cam([-4.6, 1.5, -17.2], [0.5, 2.0, -8.6]), cam([-4.2, 1.6, -16.6], [0.5, 2.3, -9.2]), fov=(54, 52), ease='drift', **STR)
t = tp
clear(t); doors(t); cradle(t, 'finch', -0.2, -13.0, 196, 'sad', d=6); glide(t, 0.6, 'ren_frozen', lambda u, a=AT['ren_frozen']: (a[0], a[1], a[2], a[3] - 1.9 * (1 - u) ** 2)); heart(t, 'full', 'finch'); lit(t, 'glow', [0.8, 4.4, -10.4]); fx(t, 'rustle'); fx(t + 0.2, 'magic')
shot('S42b picked me up (out of the snow, into the light)', t, cam([2.6, 3.4, -2.4], [-0.2, 4.0, -12.6]), cam([1.8, 4.9, -2.6], [-0.2, 4.2, -12.6]), fov=(48, 46), ease='out', **STR)
t = S(43) - 0.05
face(t, 'finch', 'smile'); lit(t, 'warm', [-1.8, 5.0, -10.2]); ps(t, 2.2, 'steam', [-0.2, 1.0, -12.2], n=26, box=[2.6, 0.1, 2.0], size=[0.6, 2.0], op=0.3); fx(t, 'simmer')
shot('S43 He was as warm as a sidewalk in July (dark wet ground, steam, snowflakes vanish)', t, cam([-5.6, 8.4, -3.4], [-0.2, 2.8, -12.4]), cam([-3.0, 6.2, -3.0], [-0.2, 4.0, -12.6]), fov=(52, 47), ease='inout', **STR)
t = S(44) - 0.05; tn = W(44, 'and') - 0.05
clear(t); doors(t); kneel(t, 'finch', -0.3, -13.0, 196, 0.42, 'sad', rSx=1.2, lSx=1.2, rSz=-0.42, lSz=0.42, neckY=0.1, neckX=-0.2); a_ = math.radians(196); sit(t, 'ren_frozen', -0.3 - math.sin(a_) * 1.72, -13.0 - math.cos(a_) * 1.72, 262, 0.42, 'sleep', rSx=0.35, lSx=0.35, neckX=-0.12, neckY=0.75); heart(t, 'full', 'finch'); lit(t, 'glow', [0.4, 4.4, -8.8]); fx(t, 'rustle')
shot('S44 He wrapped both arms around me, (on his knees in the storm)', t, cam([4.4, 5.0, -3.8], [-0.1, 3.0, -12.2]), cam([3.4, 4.6, -4.2], [-0.1, 3.1, -12.2]), fov=(48, 45), ease='drift', **STR)
t = tn
fx(t, 'heartbeat'); fx(t + 0.5, 'heartbeat')
shot("S44b and he didn't let go (round them, snow everywhere)", t, cam([3.0, 4.2, -4.6], [-0.1, 3.3, -12.2]), cam([-1.6, 4.1, -4.2], [-0.1, 3.4, -12.2]), fov=(42, 40), ease='drift', **STR)

# ================================================================ 45-46. "I've got you, kid," said Mr. Finch. "I've done this before."
t = S(45) - 0.05
storm(t, E(46) - t + 0.4); face(t, 'finch', 'smile'); move(t, 'finch', 4, 0.2, neckY=0.3, neckX=-0.15); talk(S(45), 'finch', W(45, 'said') - S(45) - 0.06); lit(t, 'glow', [1.2, 4.9, -8.6])
shot('S45 "I\'ve got you, kid," (his face over the boy\'s)', t, cam([2.2, 4.8, -5.4], [-0.1, 3.9, -12.6]), cam([1.6, 4.6, -6.2], [-0.1, 4.0, -12.6]), fov=(40, 36), ease='in', **STR)
t = S(46) - 0.05
talk(S(46), 'finch', E(46) - S(46)); face(t, 'finch', 'sad'); move(t, 'finch', 3, 0.25, neckX=0.05, neckY=0.2)
shot('S46 "I\'ve done this before." (he looks far away)', t, cam([-2.4, 4.6, -6.0], [-0.2, 4.1, -12.8]), cam([-1.8, 4.5, -6.8], [-0.2, 4.2, -12.8]), fov=(40, 35), ease='in', **STR)

# ================================================================ 47-50. He carried me home, and Mom opened the door. She looked at me. She looked at him. Then she reached for the nail.
t = S(47) - 0.05; to_ = W(47, 'and') - 0.05; d_ = to_ - t
clear(t); doors(t); storm(t, d_ + 0.05); cradle_walk(t, d_ + 0.2, 'finch', 0.0, -13.6, 0.0, -13.6 - 2.6 * (d_ + 0.2)); heart(t, 'full', 'finch'); lit(t, 'glow', [0.0, 3.8, -19.0]); [fx(t + 0.45 * k_, 'stomp') for k_ in range(int(d_ / 0.45) + 1)]
shot('S47 He carried me home, (a dark wet trail behind him, the red door ahead)', t, cam([-2.0, 5.6, -5.4], [0.0, 4.3, -18.0]), cam([-1.6, 5.3, -7.0], [0.0, 4.4, -20.0]), fov=(54, 50), ease='drift', **STR)
t = to_; td = W(47, 'opened') - 0.1
clear(t); light(t, 'warmhall'); hall(t); steps(td, 'dh', 0.35, lambda u: (list(DOOR_H), -88 * u * (2 - u), 0, 0)); outside(t, E(50) - t); gust(t, E(50) - t, 0, 4, -22, 8); cradle(t, 'finch', -0.1, -11.2, 180, 'smile', 'ren_cold'); heart(t, 'full', 'finch'); put(t, 'mom', 3.0, -3.4, 48, 0, 'neutral', lSx=1.1); face(td + 0.15, 'mom', 'shock'); move(td + 0.1, 'mom', 2, 0.15, rSx=0.9, lSx=0.9, leanX=0.08); fx(td, 'creak'); fx(td + 0.1, 'wind'); lit(t, 'glow', [-0.1, 4.6, -8.6])
shot('S47b and Mom opened the door (the storm, and the old man with her boy)', t, cam([0.9, 6.0, 6.5], [0.3, 4.2, -8.0]), cam([0.5, 5.7, 4.0], [0.2, 4.3, -9.0]), fov=(58, 52), ease='inout', **INS)
t = S(48) - 0.05
clear(t); hall(t, 88); put(t, 'mom', 1.8, -3.4, 90, 0, 'sad', rSx=0.9, lSx=0.9, rSz=-0.1, lSz=0.1, neckX=-0.1); put(t, 'ren_cold', -1.3, -3.6, 270, 0, 'sad', neckX=0.05); heart(t, 'low', 'ren_cold'); put(t, 'finch', -0.6, -5.7, 190, 0, 'smile'); heart(t, 'full', 'finch'); tears(t + 0.2, 1.0, 'mom'); fx(t, 'heartbeat')
shot('S48 She looked at me. (frost on his shoulders)', t, cam([-3.0, 5.1, 1.6], [1.6, 4.2, -3.4]), cam([-2.7, 5.0, 1.2], [1.7, 4.3, -3.4]), fov=(44, 39), ease='in', **INS)
t = S(49) - 0.05
turn(t, 'mom', 52, 0.25); face(t, 'finch', 'sad'); face(t + 0.6, 'finch', 'smile'); fx(t, 'heartbeat')
shot('S49 She looked at him. (snow in his beard, his heart full)', t, cam([1.7, 5.2, 0.2], A('finch', 4.8)), cam([1.2, 5.1, -0.6], A('finch', 4.9)), fov=(40, 35), ease='in', **INS)
t = S(50) - 0.05; tr = W(50, 'reached') - 0.05; tn = W(50, 'nail') + 0.05
clear(t, 'ren_cold', 'h_ren_cold_low', 'finch', 'h_finch_full'); hall(t, 88); put(t, 'mom', 2.3, -4.55, 340, 0, 'sad')
for k_ in range(int((S(51) - t) * 30)):
    tk = t + k_ / 30; u_ = min(1, max(0, (tk - tr) / max(0.3, tn - tr))); u_ = u_ * u_ * (3 - 2 * u_); arm(tk, 'mom', 1, [3.6 + 0.4 * u_, 2.6 + 2.35 * u_, -5.3 - 0.95 * u_])
hide(tn, 'mn'); pplace(tn, 'mne', NAIL, yaw=180); attach(tn, 'mit', 'mom', 'rhand', (0, -1.15, -0.3), (0, 0, 0), 1.35); fx(tn, 'clink'); fx(tn + 0.02, 'magic')
shot('S50 Then she reached for the nail (after all these years)', t, cam([-1.0, 5.6, -7.3], [3.2, 4.5, -5.4]), cam([-0.6, 5.5, -7.2], [3.5, 4.6, -5.6]), fov=(60, 54), ease='in', **INS)

# ================================================================ 51. Forty years ago, in the worst blizzard ever, a little girl got lost, and her hug ran out.
t = S(51) - 0.05; tg = W(51, 'a') - 0.05; th = W(51, 'and') - 0.05; OX, OZ = OLDPINE
clear(t); flashback(t, True); light(t, 'oldstorm'); grade(t, 'auto'); storm(t, S(53) - t); gust(t, S(53) - t, 0, 4, 298); fx(t, 'wind'); fx(t + 0.6, 'wind')
put(t, 'girl', -2.0, 286.0, 176, 0, 'scared', rSx=0.7, lSx=0.7, rSz=-0.3, lSz=0.3); gait(t, tg - t, 'girl', 6, 0.5); glide(t, tg - t, 'girl', lambda u: (-2.0, 286.0 + 5.0 * u, 176 + 8 * math.sin(u * 6), 0)); heart(t, 'low', 'girl')
shot('S51 Forty years ago, in the worst blizzard ever, (black pines; something very small between them)', t, cam([1.2, 9.4, 272.0], [-1.4, 2.6, 291.0]), cam([0.6, 6.4, 276.0], [-1.6, 2.4, 291.0]), fov=(52, 46), ease='inout', **WLD)
t = tg
clear(t); put(t, 'girl', -1.2, 297.2, 20, 0, 'scared', rSx=0.9, lSx=0.9, rSz=-0.4, lSz=0.4); heart(t, 'low', 'girl'); shake(t, 'girl', th - t, 'neckY', 0.5, 0, 2.4); breath(t, 1.6, 'girl'); attach(t, 'mit2', 'girl', 'rhand', (0, -0.95, -0.02), (0, 0, 0), 1.25); attach(t, 'mit', 'girl', 'lhand', (0, -0.95, -0.02), (0, 0, 0), 1.25)
shot('S51b a little girl got lost, (a yellow star, two red mittens)', t, cam([-3.7, 2.9, 291.6], A('girl', 3.0)), cam([-3.1, 2.8, 292.6], A('girl', 3.1)), fov=(44, 38), ease='in', **WLD)
t = th; to_ = W(51, 'ran') - 0.05
heart(to_, 'out', 'girl'); fx(to_, 'womp'); face(to_, 'girl', 'sleep'); act(to_ + 0.1, 'anim', actor='girl', name='pose', d=4, pose={'rHx': -1.5, 'lHx': -1.5, 'bob': -1.02, 'leanX': -0.3, 'neckX': -0.35, 'rSx': 0.3, 'lSx': 0.3}, ramp=0.3); snowpuff(to_ + 0.35, [-1.2, 0.4, 296.9], 24, 1.0); fx(to_ + 0.35, 'thud')
shot('S51c and her hug ran out (she sinks into the snow)', t, cam([-4.2, 2.8, 291.4], [-1.2, 1.9, 297.2]), cam([-4.8, 3.6, 290.4], [-1.2, 1.4, 297.2]), fov=(46, 50), ease='out', **WLD)

# ================================================================ 52-54. A stranger found her, and he held her until the sun came up. She hugged him back so hard that she left a mitten in his hand. She never learned his name.
t = S(52) - 0.05; th = W(52, 'and') - 0.05; tu = W(52, 'until') - 0.05
clear(t); kneel(t, 'girl', -1.2, 297.2, 20, 0.3, 'sleep', rSx=0.3, lSx=0.3, neckX=-0.35); heart(t, 'out', 'girl'); put(t, 'fyoung', 1.6, 304.6, 20, 0, 'shock'); glide(t, th - t, 'fyoung', lambda u: (1.7 - 1.8 * u, 304.6 - 4.4 * u, 20, 0)); gait(t, th - t, 'fyoung', 8, 0.6); heart(t, 'full', 'fyoung'); lit(t, 'glow', [0.4, 4.2, 299.6]); [fx(t + 0.35 * k_, 'stomp') for k_ in range(3)]
shot('S52 A stranger found her, (out of the white, a big man in a tank top)', t, cam([-5.0, 2.6, 291.6], [-0.2, 3.0, 300.4]), cam([-4.6, 2.9, 292.2], [-0.4, 3.0, 300.0]), fov=(54, 50), ease='drift', **WLD)


def lap(t, fg='sleep', ff='scared', **k):
    sit(t, 'fyoung', 0.9, 302.9, 20, 0.5, ff, **{**dict(rSx=1.25, rSz=-0.4, lSx=1.1, lSz=0.3, neckX=-0.2, neckY=0.5), **k}); sit(t, 'girl', 0.4, 301.45, 112, 1.64, fg, rSx=0.45, lSx=0.45, neckY=-0.6, neckX=-0.1)


t = th
clear(t); lap(t); heart(t, 'full', 'fyoung'); lit(t, 'glow', [-2.4, 3.8, 299.0]); fx(t, 'heartbeat'); fx(t + 0.6, 'heartbeat')
shot('S52b and he held her (under the biggest pine, both arms round her)', t, cam([-6.8, 4.4, 296.4], [0.5, 2.9, 302.0]), cam([-6.0, 4.1, 297.0], [0.5, 2.9, 302.0]), fov=(46, 43), ease='drift', **WLD)
t = tu
clear(t); light(t, 'oldsunrise'); lap(t, 'smile', 'sleep', neckX=0.0); face(W(52, 'sun'), 'fyoung', 'smile'); heart(t, 'full', 'fyoung', 'girl'); fx(t, 'chime'); ps(t, 1.6, 'twinkle', [0, 4, 299], n=30, box=[4, 2, 2])
shot('S52c until the sun came up (gold between the trees)', t, cam([-7.6, 3.2, 294.6], [0.6, 3.1, 302.2]), cam([-8.6, 4.8, 292.4], [0.8, 4.2, 303.0]), fov=(44, 54), ease='out', **WLD)
t = S(53) - 0.05; tm = W(53, 'she', 1) - 0.05
clear(t); kneel(t, 'fyoung', 1.0, 301.6, 40, 0.2, 'happy', rSx=1.35, rSz=-0.4, lSx=1.3, lSz=0.4, neckY=-0.8, neckX=-0.1); put(t, 'girl', -0.1, 300.29, 220, 0, 'happy', rSx=1.3, lSx=1.3, rSz=-0.3, lSz=0.3, neckY=0.8); heart(t, 'full', 'fyoung'); shake(t, 'girl', 1.4, 'twist', 0.08, 0, 8); beat(t + 0.2, 'h_fyoung_full', 3, 1.35); fx(t, 'squish'); fx(t + 0.3, 'sparkle'); ps(t, 1.6, 'twinkle', [0.4, 3.4, 301], n=34, box=[1.6, 1.4, 1.4])
shot('S53 She hugged him back so hard (with everything she has)', t, cam([6.9, 4.2, 294.9], [0.4, 3.1, 301.0]), cam([5.9, 3.9, 295.7], [0.4, 3.1, 301.0]), fov=(46, 42), ease='drift', **WLD)
t = tm
clear(t); kneel(t, 'fyoung', 1.0, 301.6, 20, 0.2, 'smile', rSx=1.35, rSz=-0.25, neckX=-0.35, neckY=-0.25); heart(t, 'full', 'fyoung'); attach(t, 'mit2', 'fyoung', 'rhand', (0, -0.62, -0.55), (-80, 0, 0), 1.15); put(t, 'girl', -4.4, 292.0, 40, 0, 'happy'); walk(t, 'girl', -8.5, 286.0, 4.0); fx(W(53, 'mitten') - 0.05, 'magic'); ps(t, 2.0, 'twinkle', [0.7, 3.2, 299.6], n=18, box=[0.8, 0.8, 0.6])
shot('S53b that she left a mitten in his hand (one small red mitten)', t, cam([4.6, 5.2, 293.0], [1.0, 3.6, 300.8]), cam([3.8, 4.7, 294.4], [1.1, 3.6, 300.6]), fov=(44, 38), ease='in', **WLD)
t = S(54) - 0.05
clear(t); put(t, 'fyoung', 1.0, 301.6, 20, 0, 'smile', rSx=0.3); heart(t, 'full', 'fyoung'); attach(t, 'mit2', 'fyoung', 'rhand', (0, -1.25, -0.2), (0, 0, 0), 1.3); put(t, 'girl', -2.2, 293.6, 20, 0, 'happy'); walk(t, 'girl', -4.6, 287.4, 4.0); anim(t, 'fyoung', 'wave', 0.01); move(t, 'fyoung', 2, 0.2, lSz=-2.4); fx(t, 'step'); fx(t + 0.3, 'step')
shot('S54 She never learned his name (she runs to the voices; he stays behind)', t, cam([-2.6, 5.6, 308.6], [-1.0, 2.9, 294.0]), cam([-2.8, 6.4, 310.0], [-1.2, 2.9, 294.0]), fov=(50, 52), ease='drift', **WLD)

# ================================================================ 55-56. She'd been looking for him her whole life. He lived across the street.
t = S(55) - 0.05; tw = W(55, 'her') - 0.05
clear(t); flashback(t, True); light(t, 'snowday'); doors(t); flurry(t, 1.4); put(t, 'mom', -0.6, -2.0, 276, 0, 'sad', rSx=1.45, rSz=-0.1); attach(t, 'mit', 'mom', 'rhand', (0, -0.62, -0.55), (-80, 0, 0), 1.3); put(t, 'gent', 2.6, -2.2, 92, 0, 'neutral'); shake(t + 0.1, 'gent', 1.0, 'neckY', 0.3, 0, 5); fx(t, 'rustle')
shot("S55 She'd been looking for him (is it yours? He shakes his head)", t, cam([0.8, 5.0, 9.4], [1.0, 3.8, -2.0]), cam([1.0, 4.9, 8.6], [1.0, 3.8, -2.0]), fov=(46, 43), ease='drift', **STR)
t = tw
clear(t); doors(t); flurry(t, 1.4); light(t, 'stormcoming'); put(t, 'mom', 0.8, -26.2, 180, 0, 'sad', rSx=1.3, rSz=-0.3, neckX=-0.3); attach(t, 'mit', 'mom', 'rhand', (0, -0.62, -0.55), (-80, 0, 0), 1.3)
cu('S55b her whole life (alone at her own door, the mitten in her hand)', t, 'mom', 0.8, -26.2, 180, 8.6, 7.4, 3.9, -0.9, fov=(46, 41), **STR)
t = S(56) - 0.05
clear(t); doors(t); flashback(t, False); light(t, 'snowday'); flurry(t, 1.8); put(t, 'mom', 0.8, -26.2, 180, 0, 'sad', rSx=0.3); put(t, 'finch', 1.9, 27.0, 8, 0, 'smile'); heart(t, 'full', 'finch'); anim(t, 'finch', 'wave', 1.6); fx(t, 'whoosh'); fx(W(56, 'street') - 0.03, 'sting')
shot('S56 He lived across the street (from her door straight over to his)', t, cam([3.4, 7.4, -31.6 + 3.4], [0.6, 4.2, 4.0]), cam([2.6, 6.0, 8.0], [1.7, 4.5, 27.0]), fov=(58, 42), ease='inout', **STR)

# ================================================================ 57-61. "You got tall," said Mr. Finch. Mom didn't say anything. She just hugged him. It took eleven minutes. I counted.
t = S(57) - 0.05; HXX, HZZ = 0.1, -3.2
clear(t); light(t, 'warmhall'); hall(t, 0, False); put(t, 'finch', -1.1, -4.4, 232, 0, 'smile', neckY=-0.6); heart(t, 'full', 'finch'); put(t, 'mom', 1.5, -2.2, 52, 0, 'cry', lSx=0.3, rSx=0.9, neckY=-0.7); attach(t, 'mit', 'mom', 'rhand', (0, -0.95, -0.35), (-40, 0, 0), 1.35); talk(S(57), 'finch', W(57, 'said') - S(57) - 0.05); tears(t + 0.3, 1.2, 'mom')
shot('S57 "You got tall," (his eyes are wet too)', t, cam([0.0, 5.4, 3.4], A('finch', 4.6)), cam([-0.2, 5.3, 2.6], A('finch', 4.7)), fov=(40, 36), ease='in', **INS)
t = S(58) - 0.05
face(t, 'finch', 'smile'); tears(t, 1.3, 'mom', big=1.3); shake(t, 'mom', 1.2, 'neckX', 0.07, -0.1); fx(t, 'sob')
shot("S58 Mom didn't say anything (tears, the mitten against her)", t, cam([1.0, 5.2, -6.8], A('mom', 4.4)), cam([1.2, 5.1, -6.4], A('mom', 4.45)), fov=(44, 39), ease='in', **INS)
t = S(59) - 0.05
clear(t); hall(t, 0, False); hug(t, 'finch', 'mom', -0.9, -4.0, 244, 9, fa='happy', fb='happy', na=-0.5, nb=0.55); heart(t, 'full', 'finch'); lit(t, 'warm', [0.6, 5.2, 1.6]); fx(t, 'squish'); fx(t + 0.05, 'magic'); ps(t, 3.4, 'twinkle', [0.0, 4.4, -3.6], n=34, box=[2.0, 1.8, 1.4])
shot('S59 She just hugged him (forty years late)', t, cam([-1.8, 5.8, 6.4], [-0.2, 4.2, -3.7]), cam([-1.4, 5.6, 5.4], [-0.2, 4.3, -3.7]), fov=(42, 39), ease='drift', **INS)
t = S(60) - 0.05
put(t, 'ren', -3.6, 1.2, 190, 0, 'smile'); watch(t, 2, 'ren', [-4.2, 4.4, 3.0]); heart(t, 'low', 'ren'); fx(t, 'tick'); fx(t + 0.35, 'tick'); fx(t + 0.7, 'tick')
shot('S60 It took eleven minutes (they still stand there)', t, cam([-1.2, 7.0, 6.6], [-1.8, 3.9, -1.0]), cam([-1.6, 6.7, 6.2], [-1.9, 3.9, -1.0]), fov=(64, 61), ease='drift', **INS)
t = S(61) - 0.05
clear(t); hall(t, 0, False); put(t, 'ren', -2.6, 0.6, 190, 0, 'happy'); watch(t, 2, 'ren', [-3.5, 4.3, 2.4]); heart(t, 'low', 'ren'); fx(t, 'ding')
cu('S61 I counted. (the stopwatch says so)', t, 'ren', -2.6, 0.6, 190, 6.0, 5.6, 4.1, 0.35, fov=(48, 45), **INS)

# ================================================================ 62-65. And that's when I finally got the trick. A normal hug lasts one year. But a hug that saves somebody never runs out ...
t = S(62) - 0.05
clear(t); hall(t, 0, False); put(t, 'ren', 0.0, 0.6, 180, 0, 'confused'); face(W(62, 'got') - 0.05, 'ren', 'shock'); face(W(62, 'trick') + 0.15, 'ren', 'happy'); heart(t, 'low', 'ren'); fx(W(62, 'trick') - 0.05, 'ding'); fx(t, 'riser')
cu("S62 And that's when I finally got the trick (it clicks)", t, 'ren', 0.0, 0.6, 180, 5.4, 4.0, 4.4, 0.6, fov=(44, 34), **INS)
t = S(63) - 0.05; GY = 4.6
clear(t); hall(t, 0, False); pplace(t, 'big', [0.0, GY, -2.6], yaw=180, scale=2.3); tl_, to_ = W(63, 'lasts') - 0.05, W(63, 'year') - 0.05; hide(tl_, 'big'); pplace(tl_, 'bigl', [0.0, GY, -2.6], yaw=180, scale=2.3); hide(to_, 'bigl'); pplace(to_, 'bigo', [0.0, GY, -2.6], yaw=180, scale=2.3); fx(t, 'heartbeat'); fx(tl_, 'tick'); fx(to_, 'womp')
shot('S63 A normal hug lasts one year (full, low, gone)', t, cam([0.9, 4.9, 2.4], [0.0, 4.55, -2.6]), cam([0.5, 4.8, 1.9], [0.0, 4.55, -2.6]), fov=(44, 41), ease='drift', **INS)
t = S(64) - 0.05
clear(t); light(t, 'snowday'); doors(t); flurry(t, 2.6); put(t, 'finch', 1.9, 21.6, 6, 0, 'smile'); heart(t, 'full', 'finch'); beat(W(64, 'never') - 0.05, 'h_finch_full', 3, 1.5, gap=0.34); lit(W(64, 'never') - 0.05, 'soft', [1.6, 4.0, 17.2]); fx(W(64, 'never') - 0.05, 'heartbeat'); fx(W(64, 'never'), 'sparkle'); ps(W(64, 'never') - 0.05, 1.4, 'twinkle', [1.8, 4.2, 20.4], n=44, box=[1.4, 1.4, 0.5])
shot('S64 But a hug that saves somebody never runs out (his heart, brighter than ever)', t, cam([0.6, 5.0, 14.4], A('finch', 4.9)), cam([1.3, 4.1, 17.6], [1.85, 4.1, 21.6]), fov=(46, 36), ease='in', **STR)
t = S(65) - 0.05; tw = W(65, 'wearing') - 0.15
clear(t); doors(t); flurry(t, 1.7); put(t, 'finch', 4.0, 2.0, 90, 0, 'smile'); heart(t, 'full', 'finch'); glide(t, tw - t + 0.1, 'finch', lambda u: (5.0 - 3.4 * u * (tw - t) / 1.5, 2.0, 90, 0.05 * abs(math.sin(u * 9)))); gait(t, tw - t + 0.1, 'finch', 6, 0.5); [fx(t + 0.5 * k_, 'step') for k_ in range(3)]
shot('S65 For forty years, that old man (the snow gives way wherever he walks)', t, cam([-3.6, 6.4, -4.4], [2.6, 2.6, 2.0]), cam([-4.2, 5.8, -3.8], [1.4, 2.8, 2.0]), fov=(54, 52), ease='drift', **STR)
t = tw
clear(t); doors(t); flurry(t, 1.8); flashback(t, True); kneel(t, 'finch', 1.0, 1.6, 40, 0.2, 'happy', rSx=1.35, rSz=-0.4, lSx=1.3, lSz=0.4, neckY=-0.8, neckX=-0.1); put(t, 'girl', -0.1, 0.29, 220, 0, 'happy', rSx=1.3, lSx=1.3, rSz=-0.3, lSz=0.3, neckY=0.8); heart(t, 'full', 'finch'); fx(t, 'magic'); ps(t, 1.6, 'twinkle', [0.4, 3.4, 1.0], n=40, box=[1.6, 1.4, 1.4])
shot("S65b had been wearing my mom's hug (for a moment the little girl is back)", t, cam([8.2, 5.0, -8.2], [0.5, 3.3, 1.0]), cam([7.2, 4.7, -7.2], [0.5, 3.3, 1.0]), fov=(44, 41), ease='drift', **STR)

# ================================================================ 66-67. That was four winters ago. I haven't been cold since.
t = S(66) - 0.05
clear(t); flashback(t, False); light(t, 'snowday'); doors(t); flurry(t, 1.6, 900); fx(t, 'chime')
put(t, 'finch', 1.4, 23.6, 20, 0, 'laugh'); heart(t, 'full', 'finch'); put(t, 'ren', -2.2, 22.2, 330, 0, 'laugh'); heart(t, 'full', 'ren'); warm(t, 'ren', 4.6, 0.01); put(t, 'mom', -6.2, 23.4, 300, 0, 'happy'); heart(t, 'full', 'mom')
shot('S66 That was four winters ago (three people in front of the green house)', t, cam([-3.6, 5.6, 6.8], [-1.9, 4.2, 23.0]), cam([-3.0, 5.4, 8.4], [-1.9, 4.1, 23.0]), fov=(54, 51), ease='drift', **STR)
t = S(67) - 0.05
clear(t); doors(t); flurry(t, 1.6, 900); sit(t, 'finch', PX_, PZ_, 0, 1.9, 'happy', rSx=1.55, rSz=-0.3); heart(t, 'full', 'finch'); attach(t, 'cone', 'finch', 'rhand', (0, -0.18, -0.34), (-78, 0, 0), 0.8); put(t, 'ren', -0.9, 24.0, 8, 0, 'happy', rSx=1.55, rSz=-0.3); heart(t, 'full', 'ren'); warm(t, 'ren', 4.6, 0.01); attach(t, 'cone2', 'ren', 'rhand', (0, -0.18, -0.34), (-78, 0, 0), 0.8); fx(t + 0.2, 'slurp')
shot("S67 I haven't been cold since (ice cream on the porch, two of them now)", t, cam([-2.4, 5.3, 14.0], [-3.1, 4.0, 25.0]), cam([-2.7, 5.2, 15.0], [-3.1, 4.0, 25.0]), fov=(56, 53), ease='drift', **STR)

# ================================================================ 68-70. But every single morning, right in front of my whole school, Mom still opens her arms ...
t = S(68) - 0.05; tr = W(68, 'right') - 0.05; tm = W(68, 'Mom') - 0.05
clear(t); light(t, 'snowday'); flurry(t, 7.5); put(t, 'ren', 2.0, -9.0, 92, 0, 'smile'); walk(t, 'ren', 0.6, -9.0, 1.2, yaw=92); heart(t, 'full', 'ren'); warm(t, 'ren', 4.2, 0.01); put(t, 'mom', -2.6, -9.0, 272, 0, 'happy'); heart(t, 'full', 'mom'); fx(t, 'bell')
SC_ = (('ida', -6.8, 2.2, 340, 'happy'), ('omar', 5.6, 1.6, 20, 'laugh'), ('zuri', 3.4, 5.0, 10, 'smile'), ('finn', -3.4, 4.6, 352, 'laugh'), ('mei', 8.6, 3.8, 30, 'happy'), ('jonah', -9.6, 5.0, 336, 'laugh'), ('teach', 0.4, 8.4, 0, 'happy'))
for w_, x_, z_, y_, f_ in SC_: put(t, w_, x_, z_, y_, 0.0, f_); heart(t, 'full', w_)
shot('S68 But every single morning, (the yellow bus, the bell)', t, cam([-10.0, 8.0, -31.0], [0.0, 4.6, -4.0]), cam([-6.0, 6.8, -27.0], [-0.4, 4.4, -4.0]), fov=(52, 50), ease='inout', **SCO)
t = tr
fx(t, 'laugh')
shot('S68b right in front of my whole school, (everybody looks)', t, cam([-3.6, 4.2, -5.0], [0.6, 3.4, 4.6]), cam([0.0, 4.2, -5.4], [1.0, 3.4, 4.6]), fov=(62, 60), ease='drift', **SCO)
t = tm
move(t, 'mom', 2.2, 0.25, rSx=0.45, lSx=0.45, rSz=1.05, lSz=-1.05, neckY=0.6); fx(t + 0.1, 'sparkle')
shot('S68c Mom still opens her arms (wide)', t, cam([-0.6, 5.2, -19.4], [-1.2, 4.1, -9.0]), cam([-1.0, 5.0, -18.2], [-1.6, 4.2, -9.0]), fov=(42, 38), ease='drift', **SCO)
t = S(69) - 0.05
clear(t, 'mom', 'h_mom_full', *[w_ for w_, *_ in SC_], *[f'h_{w_}_full' for w_, *_ in SC_]); put(t, 'ren', 0.6, -9.0, 92, 0, 'smug', neckY=-0.9); heart(t, 'full', 'ren'); warm(t, 'ren', 4.2, 0.01); face(t + 0.7, 'ren', 'smile'); beat(t + 0.2, 'h_ren_full', 2, 1.25); fx(t + 0.2, 'heartbeat')
shot("S69 I don't even need it anymore (gold on his own chest)", t, cam([-2.4, 4.9, -15.6], [0.5, 4.0, -9.0]), cam([-1.8, 4.8, -14.8], [0.5, 4.1, -9.0]), fov=(42, 37), ease='in', **SCO)
t = S(70) - 0.05; th = W(70, 'high') - 0.12
clear(t, *[w_ for w_, *_ in SC_], *[f'h_{w_}_full' for w_, *_ in SC_]); put(t, 'mom', -2.4, -9.0, 272, 0, 'happy', rSx=0.45, lSx=0.45, rSz=1.05, lSz=-1.05); heart(t, 'full', 'mom'); put(t, 'ren', 0.6, -9.0, 92, 0, 'smug'); heart(t, 'full', 'ren'); warm(t, 'ren', 4.2, 0.01); move(t + 0.1, 'ren', th - t - 0.1, 0.18, rSx=2.7); face(th - 0.1, 'ren', 'happy')
shot("S70 And I haven't given her a (his hand goes up ...)", t, cam([-0.9, 5.4, -20.4], [-0.9, 4.2, -9.0]), cam([-0.9, 5.2, -19.2], [-0.9, 4.2, -9.0]), fov=(48, 45), ease='drift', **SCO)
t = th
clear(t, *[w_ for w_, *_ in SC_], *[f'h_{w_}_full' for w_, *_ in SC_]); hug(t, 'mom', 'ren', -1.6, -9.0, 272, 8, ha=0.3, fa='happy', fb='happy', na=0.5, nb=-0.5); warm(t, 'ren', 7.0, 1.6); lit(t, 'glow', [-0.9, 4.8, -12.6]); fx(t, 'squish'); fx(t + 0.05, 'magic'); fx(t + 0.3, 'sparkle'); notes(t + 0.3, 3.2, [-0.9, 5.6, -9.0], n=9, spread=3.0, rise=3.0, s=0.7, yaw=0, model='hr'); ps(t, 4.0, 'twinkle', [-0.9, 4.0, -9.0], n=50, box=[2.6, 2.0, 1.4])
for w_ in ('omar', 'ida', 'finn', 'jonah'): cheer(t + 0.5, 3.0, w_)
fx(t + 0.5, 'cheer')
shot('S70b high five since (... and he hugs her, in front of everybody)', t, cam([-1.2, 5.2, -17.2], [-0.9, 4.1, -9.0]), cam([1.6, 6.8, -23.5], [-0.6, 4.3, -7.0]), fov=(44, 52), ease='out', **SCO)
