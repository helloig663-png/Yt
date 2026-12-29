# Props and small helpers (run by build_story.py before plan.py)
rate = lambda t, d, k: act(t, 'vol', d=d, k=k)
lamps = lambda t, k: act(t, 'lamps', k=k, d=0.01)
HPX, HPZ = 19.0, -8.6                                                  # the pole of the close-ups
FX_, FZ_, FW_ = [HPX + 0.52, 5.2, HPZ], [HPX, 5.2, HPZ + 0.52], [HPX - 0.52, 5.0, HPZ]          # its sides: +X, the street, -X
TEN = ['nana', 'gramps', 'dino', 'star', 'bath', 'mask', 'gamer', 'barber', 'teach', 'mail']
WHITE1, VIOL = [1, 1, 1], [[0.5, 0.3, 1.0], [0.85, 0.75, 1.0]]


def put(t, who, x, z, yaw, h=0.0, f=None, d=None, **joints):
    """place somebody, give them a face and a pose that lasts until they are moved again (or d seconds)"""
    place(t, who, x, z, yaw, h)
    if f:
        face(t, who, f)
    if joints:
        pose(t, who, d or 6.0, 0.01, **joints)


def glide(t0, d, who, path, n=None):
    """moves somebody along path(u) -> (x, z, yaw, h), one step per frame"""
    n = n or max(2, round(d * 30))
    for k in range(n + 1):
        x, z, yw, h = path(k / n); act(t0 + d * k / n, 'place', actor=who, pos=[round(x, 3), round(z, 3)], yaw=yw, h=round(h, 3), glide=True)


def limbs(t, prop_, name, d=0.01, ease='inout', **kw):
    Pp(t, 'limb', prop_, limb=name, d=round(d, 3), ease=ease, **kw)


def curtains(t, k, d=0.01, ease='inout'):
    for n in ('curtL', 'curtR'):
        limbs(t, 'win', n, d, ease, scale=[k, 1, 1]); limbs(t, 'winb', n, d, ease, scale=[k, 1, 1])


def bedroom_door(t, deg, d=0.01, ease='out'):
    """0 = shut; the bolt does not swing with it: it is gone while the door stands open"""
    limb(t, 'rdoor', 'door', [0, deg, 0], d=d, ease=ease); limbs(t, 'rdoor', 'bolt', 0.01, scale=[1, 1, 1] if deg == 0 else [0.001] * 3); limbs(t, 'rdoor', 'knob', 0.01, scale=[1, 1, 1] if deg == 0 else [0.001] * 3)


def street(t, which):
    """which posters hang in the street: 'town' | 'ren' | None"""
    for n in ('town', 'ren'):
        (show if n == which else hide)(t, 'sp_' + n)


def lit(t, k, pos):
    pplace(t, f'lt_{k}', pos)


def dive(p0, p1):
    return lambda u: [a + (b - a) * u for a, b in zip(p0, p1)]


def lands(prop_, t, *a, **kw):
    """thrown, falls, and stays where it lies (tumble would fade it away)"""
    actions.extend([q for q in tumble(prop_, t, *a, fade_at_rest=99, **kw) if not (q['a'] == 'hide' or (q['a'] == 'fade' and q['to'] == 0))])


def fall(t, who, x, z, yaw, h, f, drop_=5.5, d=0.22):
    """drops into the picture and lands"""
    place(t, who, x, z, yaw, h + drop_); face(t, who, 'shock'); glide(t + 0.02, d, who, lambda u: (x, z, yaw, h + drop_ * (1 - u * u))); face(t + d + 0.12, who, f)
    pose(t, who, d, 0.01, rSz=2.6, lSz=-2.6, rHx=0.5, lHx=-0.4); fx(t + d - 0.03, 'thud')


_pplace15 = pplace


def pplace(t, prop_, pos, yaw=0, scale=None, show=True, pitch=0, roll=0):
    """always says how it stands: nothing keeps the tilt of an earlier fall"""
    _pplace15(t, prop_, pos, yaw=yaw, scale=scale, show=show, pitch=pitch, roll=roll)


# ---- the posters
prop('sp_town', 'street_posters_town', [0, 0, 0]); prop('sp_ren', 'street_posters_ren', [0, 0, 0])
for w_ in ('ren', 'goldie_past', *TEN):
    prop('po_' + w_, 'poster_' + w_)
prop('po_open', 'poster_dino_open'); prop('po2_ren', 'poster_ren'); prop('pw_ren', 'poster_ren_whole'); prop('pw2_ren', 'poster_ren_whole'); prop('pw_barlow', 'poster_barlow_whole'); prop('pb_ren', 'poster_ren_whole_bare')
prop('strip', 'poster_strip'); prop('strip2', 'poster_strip')
for k_ in range(6):
    prop(f'tp{k_}', 'tape_strip')
prop('roll', 'tape_roll')
prop('letter0', 'letter'); prop('letter1', 'letter'); prop('letter2', 'letter'); prop('letter3', 'letter')
# ---- the hat
prop('hat', 'big_hat'); prop('hatv', 'big_hat_void', glow={'color': [120, 70, 255], 'i': 3, 'r': 8, 'y': -0.7, 'halo': 0}); prop('hatb', 'big_hat_boots')
HATHOLD = dict(bone='torso', offset=(0, -1.5, -1.5), rot=(10, 0, 0), scale=0.92)
HP = dict(rSx=0.62, rSz=-0.36, lSx=0.62, lSz=0.36)
# ---- his room
prop('win', 'ren_window', list(WIN), visible=True); prop('winb', 'ren_window_broken', list(WIN)); prop('rdoor', 'ren_door', list(DOOR), visible=True)
CKG = {'color': [255, 70, 36], 'i': 1.0, 'r': 6, 'y': 0.9, 'halo': 0}
prop('ck859', 'clock_859', list(CLOCK), yaw=170, visible=True, glow=CKG); prop('ck900', 'clock_900', list(CLOCK), yaw=170, glow=CKG)
SHARDS = []
for k_, (m_, q_) in enumerate(win_shards()):
    prop(f'g{k_}', m_); SHARDS.append((f'g{k_}', [WIN[0] + q_[0], WIN[1] + q_[1], WIN[2] + q_[2]]))
prop('frame', 'goldie_frame', [FRAME[0], FRAME[1], FRAME[2]], yaw=200, scale=0.62, visible=True)
prop('lunch', 'lunchbox_red', scale=1.0)
# ---- light the picture needs and no lamp gives (invisible)
for n_, c_, i_, r_ in (('hall', (255, 176, 96), 22, 15), ('moon', (170, 194, 255), 4, 9), ('moon2', (170, 194, 255), 9, 13), ('warm', (255, 200, 140), 8, 12), ('warm2', (255, 190, 120), 4, 9), ('street', (255, 196, 130), 9, 13), ('room', (255, 190, 120), 26, 20), ('paper', (226, 224, 255), 4.5, 8),
                       ('big', (255, 190, 130), 170, 44), ('deep', (130, 96, 255), 26, 26), ('ten', (255, 200, 150), 150, 36)):
    prop('lt_' + n_, 'chalk_dot', scale=0.01, glow={'color': list(c_), 'i': i_, 'r': r_, 'y': 0, 'halo': 0})
# held things of the ten
for w_, (m_, b_, o_, r_, s_) in {'dino': ('teddy', 'lhand', (0.1, -0.2, -0.42), (-50, 0, 0), 1.0), 'bath': ('rubber_duck', 'rhand', (0, -0.12, -0.5), (-70, 0, 0), 1.0), 'gamer': ('controller', 'torso', (0, -0.1, -1.7), (30, 0, 0), 1.0), 'barber': ('comb', 'rhand', (0, -0.1, -0.56), (-80, 0, 0), 1.0),
                                'star': ('toothbrush', 'rhand', (0, 0.1, -0.56), (-80, 0, 0), 1.0), 'gramps': ('night_candle', 'lhand', (0, -0.1, -0.55), (-70, 0, 0), 0.9)}.items():
    prop('hd_' + w_, m_)
    HELD = globals().setdefault('HELD', {}); HELD[w_] = dict(bone=b_, offset=o_, rot=r_, scale=s_)
ARMS = {'dino': dict(lSx=0.9, lSz=0.25), 'bath': dict(rSx=1.2), 'gamer': dict(rSx=1.1, rSz=-0.3, lSx=1.1, lSz=0.3), 'barber': dict(rSx=1.3), 'star': dict(rSx=1.35, rSz=-0.2), 'gramps': dict(lSx=1.2)}
CROWD = (('star', -6.1, -34.0, 176, UP, 'laugh'), ('dino', -2.4, -35.6, 178, UP, 'happy'), ('nana', -5.65, -37.0, 172, UP, 'smile'), ('bath', -2.6, -38.4, 180, UP, 'happy'), ('barber', -5.6, -39.9, 170, UP, 'neutral'), ('mask', -2.3, -40.9, 176, UP, 'neutral'),
         ('mail', -5.7, -42.3, 176, UP, 'shock'), ('teach', 0.3, -43.4, 180, UP, 'happy'), ('gamer', -10.3, -38.7, 152, UP + 2.4, 'neutral'), ('gramps', -10.4, -42.0, 152, UP + 2.4, 'shock'))
