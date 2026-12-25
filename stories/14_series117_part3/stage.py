# Props and small helpers of Part 3 (run by build_story.py before plan.py)
FIRE = [[1, 0.6, 0.2], [1, 0.36, 0.1], [1, 0.86, 0.5]]
BLUE = [[0.4, 0.66, 1], [0.85, 0.94, 1]]
MARK = lambda who: {'actor': who, 'y': 4.0, 'f': 0.6, 'r': 2.2}                    # where the forearm mark is while the arm is up (raise_mark)
rate = lambda t, d, k: act(t, 'vol', d=d, k=k)                                     # strength of the light in the air

lamps = lambda t, k: act(t, 'lamps', k=k, d=0.01)                                  # 0 = all lamps of the map off (full daylight: nobody sees them, the frame is a third faster)

def burn(t, prop, d, to=1.0):
    Pp(t, 'burn', prop, d=round(d, 3), to=to)


def slide(t, prop, limb_, pos, d=0.3, ease='inout'):
    Pp(t, 'limb', prop, limb=limb_, pos=list(pos), d=round(d, 3), ease=ease)


def burnfx(t, d, prop, k=1.0):
    ps(t, d, 'flame', {'burn': prop}, n=round(90 * k)); ps(t, d, 'embers', {'burn': prop}, n=round(60 * k), box=[0.02] * 3, vel=[0.1, 1.3, 0], jit=0.5, life=[0.8, 1.9], size=[0.06, 0.015])
    ps(t, d, 'smoke', {'burn': prop}, n=round(26 * k), box=[0.05, 0.02, 0.05], size=[0.15, 0.9], vel=[0.12, 1.1, 0], op=0.3); ps(t, d, 'ash', {'burn': prop}, n=round(40 * k), box=[0.02] * 3, vel=[0.25, 1.0, 0.1], jit=0.45, life=[1.0, 2.2], size=[0.09, 0.07])


def ignite(t, who, d, k=1.0):
    """a Destruction mark catches fire (the arm is up: raise_mark)"""
    ps(t, d, 'enigma', MARK(who), n=round(70 * k), cols=FIRE, size=[0.2, 0.03], start=True); ps(t, d, 'embers', MARK(who), n=round(46 * k), box=[0.35, 0.5, 0.35], size=[0.12, 0.03], start=True)
    ps(t, d, 'flame', MARK(who), n=round(26 * k), box=[0.3, 0.55, 0.3], size=[0.34, 0.05], start=True)


def edge(t, d, col=(230, 60, 20), dark=(26, 4, 0), amp=0.9):
    act(t, 'edgeglow', d=round(d, 3), amp=amp, color=list(col), dark=list(dark))


VIOLET_EDGE = dict(col=(118, 24, 196), dark=(8, 0, 22))
prop('broom', 'broom')
prop('wall', 'arena_wall', [0, 0.2, -130.0], visible=True)
prop('rubble', 'rubble', [0, 0.2, -158.5], scale=1.3)
prop('mon', 'crawler', [0, 0.2, -181], yaw=180)
prop('gate', 'forbidden_gate', [TW, 0.2, 18.0], visible=True)
prop('chain', 'gate_chain', [TW, 0.2, 18.0], visible=True)
prop('tdoor', 'tower_door', [TW, 0.2, -18.0], yaw=180, visible=True)
prop('bookc', 'oldbook_closed', [TW, 3.6, 24.4], visible=True)
prop('note', 'kai_notebook', scale=0.92)
prop('hshield', 'barrier', scale=0.85)
prop('crys_w', 'sort_crystal', [X0, CRADLE, 30], colors={'main': [236, 242, 255]}, visible=True, glow={'color': [220, 230, 255], 'i': 10, 'r': 16, 'y': 1.6, 'halo': 0})
prop('plight', 'chalk_dot', scale=0.01, glow={'color': [255, 226, 196], 'i': 16, 'r': 14, 'y': 0, 'halo': 0})      # light bounced back into a face
prop('olight', 'chalk_dot', scale=0.01, glow={'color': [255, 130, 60], 'i': 12, 'r': 12, 'y': 0, 'halo': 0})        # a burning mark lighting a face
prop('vlight', 'chalk_dot', scale=0.01, glow={'color': [150, 96, 255], 'i': 26, 'r': 12, 'y': 0, 'halo': 0})        # violet, in the dark passage
prop('mlight', 'chalk_dot', scale=0.01, glow={'color': [150, 184, 255], 'i': 40, 'r': 34, 'y': 0, 'halo': 0})       # the moon on the hunters
prop('dlight', 'chalk_dot', scale=0.01, glow={'color': [255, 140, 60], 'i': 30, 'r': 26, 'y': 0, 'halo': 0})      # the fire in the broken doorway
# ---- the god over the castle (he only shows himself when he speaks)
prop('sov', 'sky_sovereign', [0, -96, 152], scale=5.0)
prop('sov2', 'sky_sovereign', [-6, -104, -46], yaw=180, scale=5.0)          # the same god seen from the lawn: over the castle, looking down at the forest
# ---- the office
prop('odoor', 'office_door', [OX, OF + 0.015, 104.1], visible=True)
prop('oglow', 'office_door_glow', [OX, OF, 104.12], glow={'color': [255, 140, 60], 'i': 30, 'r': 26, 'y': 4.6, 'halo': 0})
prop('win', 'office_window', [OX, OF + 2.29, 129.5], visible=True)
prop('paint', 'old_painting', [OX - 11.25, OF + 10.05, 116.8], yaw=270, visible=True)
prop('cloth', 'dust_cloth', [OX - 11.2, OF + 10.05, 116.8], yaw=270)
prop('claw', 'light_claw', scale=1.6, opacity=0.85)
SHARDS = []
for k_, (m_, q_) in enumerate(door_shards()):
    prop(f'sh{k_}', m_); SHARDS.append((f'sh{k_}', [OX + q_[0], OF + q_[1], 104.4]))
KG_ = {'color': [130, 70, 255], 'i': 5, 'r': 7, 'y': 0.6, 'halo': 1.2}
prop('key', 'silver_key', scale=0.8, glow=KG_)
prop('keyc', 'silver_key_chain', scale=0.7, glow={**KG_, 'y': -0.65})
# ---- long ago
prop('st7', 'stone7', list(SEVENTH), yaw=180, visible=True)
prop('st7d', 'stone7_dead', list(SEVENTH), yaw=180)
prop('st7b', 'stone7_broken', list(SEVENTH), yaw=180)
SIGNS = (('hunt', -14.5, 63, 0.9), ('erudition', 14.5, 63, 0.9), ('preservation', -25, 54, 0.85), ('abundance', 25, 54, 0.85), ('destruction', -33, 43.5, 0.8), ('harmony', 33, 43.5, 0.8), ('enigmata', 0, 73, 1.3))
for q_, x_, y_, s_ in SIGNS:
    prop('sg_' + q_, 'sky_sign_' + q_, [HX_ + x_, y_, HZ_ - 78], yaw=180, scale=s_)
for k_, q_ in enumerate(LIGHTS):
    prop(f'ml{k_}', 'mark_light', list(q_), glow={'color': [92, 24, 255], 'i': 0, 'halo': 3.8, 'y': 0, 'haloOpacity': 1.0})
for k_ in range(4):
    prop(f'beam{k_}', 'sov_beam', scale=0.9)
for k_, (dx, dz, yw, s_) in enumerate(((-0.2, 0, 180, 0.95), (-4.4, 0.1, 192, 0.75), (3.9, -0.2, 168, 0.75))):
    prop(f'ob{k_}', 'oldbook_burn', [HX_ + dx, 2.24, TABLE[2] + dz], yaw=yw, scale=s_)
prop('cards', 'eye_cards', scale=1.25)
prop('doll', 'eni_doll', scale=1.25)
CARDS = dict(bone='lhand', offset=(0, -0.02, 0.12), rot=(-100, 0, 0))
DOLL = dict(bone='lhand', offset=(0.3, 0.1, -0.62), rot=(-66, 0, 0))
# ---- the hunters
for q_ in ('stag', 'wolf', 'raven'):
    prop('bow_' + q_, 'hunter_bow_drawn')
    prop('bowr_' + q_, 'hunter_bow')
BOWH = dict(bone='lhand', offset=(0, 0, 0), rot=(-90, 0, 0))
DRAW = dict(lSx=1.25, lSz=0.05, rSx=1.2, rSz=-0.5, twist=0.3, leanX=0.12, neckX=-0.3)
