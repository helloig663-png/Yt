"""THE LOOK KIT: every look upgrade the user asked for (Series 117 Part 2), ready for any new map and story. Use it in EVERY new video.

  from look_kit import Kit, story_looks
  K = Kit('my_town')                      # K.parts is the normal parts list; add your own houses, roads and rooms to it with K.add(...)
  K.tree(12, 8); K.pine(20, 4); K.tree(-9, 6, kind='blossom'); K.hedge(0, 14, 18); K.flowers([-6, 6, 4, 8]); K.fountain(0, 20)
  K.window(4, 5, -10, 3, 4); K.lamp(8, 2); K.torch(-8, 4, -9); K.dust([0, 5, 0], [10, 4, 10])
  K.grass([-60, 60, -40, 60])             # LAST: the grass grows round everything that already stands on the ground. Every bit of ground a camera sees gets it
  K.save()                                # writes shared/maps/my_town.json with everything below switched on

What that switches on, and where it lives:
  instanced foliage     preview/foliage.js     pines, hedges, flowers, lawns (blades, clover, seed heads, wind), fallen petals: thousands of real leaves in one draw call
  fractal trees         preview/trees.js       K.tree(x, z, s, 'green' | 'blossom' | 'autumn' | 'dead' | 'grim'): every fork grows by the same rule, down to the twigs
  alpha masking         preview/trees.js       leaves, twigs, moss, fern fronds, ivy cut out of pictures: K.ferns, K.ivy
  displacement mapping  engine 'dmap', Terrain  part dmap=0.16: the stones really stand out of their mortar; K.terrain: ground with real bumps; bark cut into the trunks
  noise displacement    engine 'displace'      Cobblestone / Slate blocks and Rock props are really uneven (part flat=True leaves one alone)
  PBR + shadow mapping  engine 'pbr'           normal, roughness and occlusion maps, reflecting metal, sun shadows + the two main lamps of a shot
  particle system       preview/particles.js   K.emit(type, at, ...) standing emitters; ps(t, d, type, at) in the story
  emissive lighting     engine emissiveBloom   'Neon' parts, flames, text with 'glow': they bloom and light what is round them
  roughness maps        engine 'rough'         snow (dull powder, glinting grains), ice (skated, polished), skin, hair, cloth weave, gloss paint: nothing has one flat shine
  wet map               preview/wet.js         K.save(wet={'amount': 0.34, 'spots': [[x, z, r, strength, y]], 'dry': [[x0, z0, x1, z1]]}): puddles, slush, runs down walls, mirrors the sky; the light's 'wet' scales it;
                                                people: spec.wet 0..1 (soaked), spec.warm = radius (snow melts round them) or {a: 'warm', actor, r}
  frost and ice glass   engine 'FrostGlass' (winter windows: frost flowers in the roughness map) and 'ClearIce' (icicles)
  glass transmission    engine 'Glass'         every Glass part bends and tints what is behind it; 'LeadGlass' for castle windows
  water shader          preview/water.js       'Water' (pools) and 'WaterFall' (falling sheets). Water and glass vanish when seen THROUGH a glass pane: never film them through a window
  volumetric light      preview/volumetric.js  beams through windows, doors and branches, glow round lamps; {a: 'vol', t, d, k} in the story turns it up or down
  colour grading        engine GRADES          grade(t, name): academy golden recap longago crimson arcane tense violet erased lonely ember auto
  flashbacks            engine flashbackLook   flashback(t, True) .. flashback(t, False): anything that shows the past

  L = story_looks(act, fx)                # act(t, action, **fields) and fx(t, sound) of the story generator
  L.grade(t, 'golden'); L.ps(t, 1.5, 'sparks', [x, y, z]); L.flashback(t, True)

python3 tools/look_kit.py  builds the demo map + story (shared/maps/look_demo.json, preview/.review/look_demo.json) and prints how to render its stills."""
import json
import math
import os
import random
from types import SimpleNamespace

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
GREEN = [(86, 140, 66), (104, 160, 74), (72, 124, 60), (122, 172, 84)]
PINE = [(46, 104, 62), (58, 122, 70), (38, 88, 54), (74, 138, 82)]
PINK = [(250, 184, 206), (255, 212, 226), (255, 236, 243), (246, 170, 196)]
AUTUMN = [(214, 120, 44), (232, 156, 58), (190, 82, 40), (240, 188, 84)]
LEAFY = [(70, 138, 72), (92, 160, 82), (58, 120, 66)]
KINDS = {'green': (GREEN, 'leaf', (58, 98, 48)), 'blossom': (PINK, 'blossom', (206, 130, 160)), 'autumn': (AUTUMN, 'leaf', (120, 66, 34))}
STONE, STONE_D, STONE_L, GOLD = (206, 198, 184), (150, 142, 132), (226, 220, 206), (222, 180, 70)
r3 = lambda v: round(v, 3)


class Kit:
    def __init__(self, name, ground=(700, 700), ground_color=(96, 146, 64), seed=1717):
        self.name, self.parts, self.foliage, self.particles, self.ambient = name, [], [], [], []
        self.R = random.Random(seed)
        self.add('Block', (ground[0], 2, ground[1]), (0, -1, 0), ground_color, 'Grass', name='Baseplate')      # its top is y 0

    # ---- plain parts
    def add(self, shape, size, pos, color, mat='SmoothPlastic', rot=None, name='Part', **kw):
        p = {'shape': shape, 'size': [r3(v) for v in size], 'pos': [r3(v) for v in pos], 'color': [int(c) for c in color], 'mat': mat, 'name': name, **({'rot': [r3(v) for v in rot]} if rot else {}), **kw}
        self.parts.append(p)
        return p

    def vcyl(self, x, y0, z, h, d, color, mat='SmoothPlastic', name='Cyl', **kw):
        """an upright cylinder standing on y0"""
        return self.add('Cylinder', (h, d, d), (x, y0 + h / 2, z), color, mat, rot=(0, 0, 90), name=name, **kw)

    def emit(self, type_, at, far=70, **kw):
        """a standing particle emitter: dust, embers, steam, fog, motes, leaves, moths, twinkle ... (TYPES in preview/particles.js)"""
        self.particles.append({'type': type_, 'at': [r3(v) for v in at], 'far': far, **kw})

    # ---- instanced foliage
    def tree(self, x, z, s=1.0, kind='green', y=0.0, fallen=True):
        """a fractal tree (preview/trees.js): trunk -> limbs -> branches -> twigs, displaced bark, leaves cut out by their alpha. green | blossom | autumn, or without leaves: dead (crooked, claws)
        | grim (tall, the worst wood). s 1 = about 13 studs tall (dead 16, grim 20)"""
        if kind in ('dead', 'grim'):
            return self._fractal(kind, None, None, x, z, s, y, leaves=0, twigs=46, moss=7 if kind == 'grim' else 3, bark=(78, 70, 66))
        colors, look, core = KINDS[kind]
        self._fractal('oak', look, colors, x, z, s, y, leaves=1500 if look == 'leaf' else 1700, size=1.2, bark=(112, 84, 60))
        if fallen and kind != 'green':
            self.foliage.append({'kind': 'fallen', 'at': [x, z], 'r': r3(5.5 * s), 'n': 130, 'colors': colors, 'y': y + 0.05, 'seed': len(self.foliage)})
            self.emit('leaves', [x, y + 8 * s, z], n=9, box=[3 * s, 1.5, 3 * s], vel=[0.4, -0.9, 0.1], cols=[[v / 255 for v in c] for c in colors])

    def _fractal(self, style, look, colors, x, z, s, y, yaw=None, **kw):
        """trees of one look share a group: every one of them is an instance of a few grown shapes"""
        key = (style, look, tuple(kw.items()), tuple(map(tuple, colors)) if colors else None)
        if not hasattr(self, '_groves'):
            self._groves = {}
        if key not in self._groves:
            self._groves[key] = {'kind': 'fractal', 'style': style, 'look': look, 'colors': [list(c) for c in colors] if colors else None, 'trees': [], **{k: list(v) if isinstance(v, tuple) else v for k, v in kw.items()}}
            self.foliage.append(self._groves[key])
        g = self._groves_last = self._groves[key]
        g['trees'].append([r3(x), r3(y), r3(z), round(self.R.uniform(0, 360)) if yaw is None else yaw, r3(s), len(g['trees']) % 4])
        rt = {'oak': 0.95, 'dead': 1.2, 'grim': 1.55}[style] * s
        self.parts.append({'shape': 'Block', 'size': [r3(2 * rt), 0.6, r3(2 * rt)], 'pos': [r3(x), r3(y + 0.1), r3(z)], 'color': [0, 0, 0], 'mat': 'SmoothPlastic', 'name': 'TreeFoot', 'transp': 0.999, 'noShadow': True})      # keeps the grass off the trunk; nobody sees it

    def ferns(self, spots, colors=((62, 104, 62), (50, 88, 56), (76, 118, 66))):
        """fern plants [(x, z, scale), ...]: alpha-cut fronds"""
        self.foliage.append({'kind': 'fern', 'at': [[r3(x), 0.0, r3(z), r3(s)] for x, z, s in spots], 'colors': [list(c) for c in colors]})

    def ivy(self, x, y, z, yaw, w, h, n=None, colors=((58, 104, 50), (74, 124, 56), (48, 88, 46), (92, 136, 62)), seed=1):
        """ivy climbing a wall: (x, y, z) = the foot in the wall's face, yaw = the way the wall looks (0 = -Z), w x h studs"""
        self.foliage.append({'kind': 'ivy', 'wall': [r3(x), r3(y), r3(z), yaw, w, h], 'n': n or round(w * h * 5.5), 'colors': [list(c) for c in colors], 'seed': seed})

    def terrain(self, area, height, y=0.0, color=(74, 62, 48), flat=(), lanes=(), seed=1):
        """ground with real bumps (displacement) over [x0, x1, z0, z1]: up to 'height' above y, level inside the circles flat = [(x, z, r)] and along lanes = [(x0, z0, x1, z1, half width)]"""
        self.add('Terrain', (area[1] - area[0], height, area[3] - area[2]), ((area[0] + area[1]) / 2, y, (area[2] + area[3]) / 2), color, 'Ground', name='Terrain', flat=[list(q) for q in flat], lanes=[list(q) for q in lanes], seed=seed)

    def pine(self, x, z, s=1.0, y=0.0):
        self._pines = getattr(self, '_pines', 0) + 1                                                      # no two trunks the same: neighbours never share a surface
        self.vcyl(x, y - 0.1, z, 4 * s, (0.96 + 0.013 * (self._pines % 7)) * s, (96, 66, 42), 'Wood', name='PineTrunk')
        lumps = []
        for k in range(4):
            h, d, y0 = 3.6 * s, (8.4 - k * 1.9) * s, y + (3 + k * 3.2) * s
            if k < 3:
                self.vcyl(x, y0, z, h, d * 0.62, (34, 70, 46), 'Grass', name='PineCore')
            else:
                self.add('Cone', (h * 1.5, d * 0.6, d * 0.6), (x, y0 + h * 0.75, z), (34, 70, 46), 'Grass', rot=(0, 0, 90), name='PineCore')      # the tip runs to a point
            for u, w in ((-0.3, 1.0), (0.12, 0.78)):
                lumps.append([x, r3(y0 + h / 2 + u * h), z, r3(d / 2 * w), r3(h * 0.4), r3(d / 2 * w)])
        for u, w in ((0.85, 0.58), (1.15, 0.36), (1.42, 0.16)):
            lumps.append([x, r3(y0 + u * h), z, r3(d / 2 * w), r3(h * 0.24), r3(d / 2 * w)])
        self.foliage.append({'kind': 'crown', 'look': 'needle', 'lumps': lumps, 'n': 640, 'size': 1.9, 'colors': PINE, 'seed': len(self.foliage) + 5})

    def hedge(self, x, z, length, h=2.6, d=2.0, y=0.0, along='x'):
        k, ax = max(2, round(length / 2.2)), along == 'x'
        lumps = []
        for j in range(k):
            o, a, b = (j + 0.5) * length / k - length / 2, length / k * 0.72, d * 0.62
            lumps.append([r3(x + (o if ax else 0)), r3(y + h / 2), r3(z + (0 if ax else o)), r3(a if ax else b), r3(h * 0.56), r3(b if ax else a)])
        L, D = length * 0.96, d * 0.8
        self.add('Block', (L if ax else D, h * 0.86, D if ax else L), (x, y + h * 0.43, z), (58, 98, 48), 'Grass', name='Hedge')
        self.foliage.append({'kind': 'crown', 'look': 'leaf', 'lumps': lumps, 'n': min(1500, round(length * 85)), 'size': 0.62, 'colors': GREEN, 'seed': 91 + len(self.foliage), 'floor': y + 0.1})

    def flowers(self, area, n=26, y=0.0, colors=((250, 250, 246), (255, 214, 90), (238, 150, 196), (176, 140, 236), (232, 70, 80))):
        """clumps of real flowers (petal by petal) scattered over [x0, x1, z0, z1]"""
        R, st, bl, lv = self.R, [], [], []
        for _ in range(n):
            x, z, c = R.uniform(*area[:2]), R.uniform(*area[2:]), R.choice(colors)
            for q in range(3):
                dx, dz, h = R.uniform(-0.45, 0.45), R.uniform(-0.45, 0.45), R.uniform(0.8, 1.5)
                st.append([r3(x + dx * 0.4), y, r3(z + dz * 0.4), r3(x + dx), r3(y + h), r3(z + dz), 0.022])
                bl.append([('daisy', 'cosmos', 'tulip', 'rose')[R.randrange(4)], r3(x + dx), r3(y + h), r3(z + dz), r3(dx * 0.8), 1.0, r3(dz * 0.8 - 0.2), r3(R.uniform(0.5, 0.75)), [max(0, min(255, round(v + R.uniform(-9, 7)))) for v in c]])
                L = R.uniform(0.6, 0.95)
                lv.append([r3(x), y + 0.02, r3(z), round(R.uniform(0, 360), 1), round(R.uniform(14, 40), 1), r3(L), r3(L * 0.32), LEAFY[q]])
        self.foliage.append({'kind': 'bouquet', 'stems': st, 'blooms': bl, 'leaves': lv})

    def grass(self, area, density=2.6, h=0.55, y=0.0, color=(92, 146, 56), wild=0.35, round_=None, clear=None, soil=True):
        """a real lawn over [x0, x1, z0, z1], clear of everything already standing on the ground (call it after everything else is placed): dense short tufts, long blades, seed heads,
        clover, wild flowers (wild 0..1), wind. round_ = [x, z, r]: only inside this circle; clear = [x, z, r]: not in here. NEVER leave ground without it where a camera can see it (user)"""
        solid = [q for q in (footprint(p, y) for p in self.parts) if q]
        dark = [round(v * k) for v, k in zip(color, (0.62, 0.66, 0.6))]
        for gx in range(math.floor(area[0]), math.ceil(area[1]), 40):
            for gz in range(math.floor(area[2]), math.ceil(area[3]), 40):
                a = [gx, min(gx + 40, area[1]), gz, min(gz + 40, area[3])]
                if round_ and math.hypot(max(a[0] - round_[0], 0, round_[0] - a[1]), max(a[2] - round_[1], 0, round_[1] - a[3])) > round_[2]:
                    continue
                self.foliage.append({'kind': 'meadow', 'area': a, 'holes': [q for q in solid if q[0] < a[1] and q[1] > a[0] and q[2] < a[3] and q[3] > a[2]], 'density': density, 'h': h, 'y': y, 'color': list(color), 'wild': wild,
                                     'seed': gx * 3 + gz + 900, **({'round': list(round_)} if round_ else {}), **({'clear': list(clear)} if clear else {})})
        if soil:                                                                       # the earth between the blades: darker than the grass, so the lawn looks deep
            if round_:
                self.vcyl(round_[0], y - 0.3, round_[1], 0.31, 2 * round_[2], dark, 'Grass', name='Lawn', flat=True)
            else:
                self.add('Block', (area[1] - area[0], 0.31, area[3] - area[2]), ((area[0] + area[1]) / 2, y - 0.145, (area[2] + area[3]) / 2), dark, 'Grass', name='Lawn', flat=True)

    # ---- water, glass, light
    def fountain(self, x, z, y=0.0):
        """a stone fountain 15 studs wide with the water shader: spilling cup, falling sheet, pool with rings, drops and mist. Rim top y + 2.2 = a seat"""
        self.vcyl(x, y, z, 1.6, 15, STONE_D, 'Cobblestone', name='FountainBasin')
        self.add('Lathe', (15.6, 0.9, 15.6), (x, y + 1.75, z), STONE_L, 'Marble', name='FountainRim', seg=64, profile=[[0.425, -0.5], [0.5, -0.5], [0.5, 0.32], [0.485, 0.5], [0.44, 0.5], [0.425, 0.32]])
        self.vcyl(x, y, z, 1.62, 13.2, (54, 104, 116), 'Marble', name='FountainFloor')
        self.pool(x, z, 13.3, y + 1.75, ring=3.3)
        fp = [[1.72, 5.86], [1.95, 5.84], [2.2, 5.7], [2.5, 5.35], [2.75, 4.8], [2.95, 4.1], [3.1, 3.3], [3.22, 2.6], [3.3, 2.05]]
        self.add('Lathe', (6.6, 3.81, 6.6), (x, y + 3.755, z), (190, 226, 240), 'WaterFall', name='FountainFall', noShadow=True, seg=72, profile=[[round(r / 6.6, 4), round((h - 3.955) / 3.81, 4)] for r, h in fp], water={'c': [x, z], 'y': [y + 1.85, y + 5.66]})
        self.pool(x, z, 3.2, y + 5.52, ring=0.6, rim=1.6)
        self.vcyl(x, y, z, 5.0, 2.2, STONE_L, 'Marble', name='FountainPillar')
        self.vcyl(x, y + 5.0, z, 0.6, 3.4, GOLD, 'Metal', name='FountainCup')
        self.emit('crowns', [x, y + 1.85, z], 60, ring=[3.3, 3.3], round=True, box=[0.25, 0.02, 0.25], n=170, vel=[0, 2.1, 0], jit=0.9, size=[0.08, 0.05])
        self.emit('steam', [x, y + 2.0, z], 60, box=[3.6, 0.1, 3.6], n=26, vel=[0.05, 0.35, 0], size=[0.7, 1.9], op=0.13, add=0.3, cols=[[0.86, 0.94, 1]])

    def pool(self, x, z, d, y0, ring=0, rim=None):
        """a round water surface 0.12 thick; ring = radius where something falls in, rim = radius of the edge foam"""
        self.vcyl(x, y0, z, 0.12, d, (196, 232, 236), 'Water', name='PoolWater', noShadow=True, water={'c': [x, z], **({'ring': ring} if ring else {}), 'rim': rim or r3(d / 2 - 0.03)})

    def pane(self, x, y, z, w, h, yaw=0, color=(206, 232, 240), transp=0.6, d=0.12, **kw):
        """one real glass pane (what is behind it is bent and tinted)"""
        return self.add('Block', (w, h, d), (x, y, z), color, 'Glass', rot=(0, yaw, 0), name='GlassPane', transp=transp, **kw)

    def window(self, x, y, z, w, h, yaw=0, frame=(96, 64, 40), color=(206, 232, 240)):
        """a glass window in a wooden frame with a cross bar, centred at y; the opening behind it must be open to see through it"""
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        at = lambda u, v: (x + c * u, y + v, z - s * u)
        for u, v, a, b in ((0, h / 2 + 0.14, w + 0.56, 0.28), (0, -h / 2 - 0.14, w + 0.56, 0.28), (-w / 2 - 0.14, 0, 0.28, h), (w / 2 + 0.14, 0, 0.28, h)):
            self.add('Block', (a, b, 0.4), at(u, v), frame, 'Wood', rot=(0, yaw, 0), name='WindowFrame')
        self.pane(x, y, z, w, h, yaw, color)
        self.add('Block', (0.12, h - 0.04, 0.2), at(0, 0), frame, 'Wood', rot=(0, yaw, 0), name='WindowBar')
        self.add('Block', (w - 0.04, 0.12, 0.18), at(0, 0), frame, 'Wood', rot=(0, yaw, 0), name='WindowBar')

    def lamp(self, x, z, y=0.0, color=(255, 214, 150), i=14, r=24):
        """a street lamp: iron post, glass lantern, a glowing bulb that really lights the scene"""
        iron = (44, 46, 54)
        self.vcyl(x, y, z, 0.5, 1.2, iron, 'Metal', name='LampFoot')
        self.vcyl(x, y + 0.5, z, 7.2, 0.34, iron, 'Metal', name='LampPost')
        self.vcyl(x, y + 7.7, z, 0.16, 1.3, iron, 'Metal', name='LampPlate')
        self.add('Hex', (1.4, 1.1, 1.1), (x, y + 8.56, z), (255, 240, 214), 'Glass', rot=(0, 0, 90), name='LampGlass', transp=0.6)
        self.add('Ball', (0.5, 0.7, 0.5), (x, y + 8.5, z), color, 'Neon', name='LampBulb', light={'color': list(color), 'i': i, 'r': r})
        self.add('Cone', (0.8, 1.7, 1.7), (x, y + 9.66, z), iron, 'Metal', rot=(0, 0, 90), name='LampRoof')

    def torch(self, x, y, z, i=14, r=18):
        """a burning wall torch: real flames, embers and a flickering light"""
        self.vcyl(x, y - 1.4, z, 1.4, 0.3, (60, 50, 40), 'Metal', name='TorchStick')
        self.vcyl(x, y - 0.25, z, 0.5, 0.8, (70, 60, 50), 'Metal', name='TorchCup')
        self.add('Ball', (0.5, 0.3, 0.5), (x, y + 0.3, z), (255, 170, 60), 'Neon', name='TorchEmbers', light={'color': [255, 170, 90], 'i': i, 'r': r, 'flicker': True})
        self.ambient.append({'kind': 'fire', 'center': [x, y + 0.3, z], 'radius': 0.25, 'height': 1.6, 'n': 18, 'size': 0.75, 'speed': 1.8})
        self.emit('embers', [x, y + 0.8, z], 60, box=[0.12, 0.05, 0.12], n=7)

    def dust(self, at, box, n=80):
        """motes hanging in the sunlight of a room"""
        self.emit('dust', at, box=box, n=n)

    def save(self, path=None, displace=0.2, chunk=70, **more):
        """write the map with every look feature switched on"""
        for f in self.foliage:
            if f['kind'] == 'fallen':
                (x, z), r = f['at'], f['r']
                f['holes'] = [h for h in (footprint(p, f['y'] - 0.05) for p in self.parts) if h and h[0] < x + r and h[1] > x - r and h[2] < z + r and h[3] > z - r]
        m = {'name': self.name, 'parts': self.parts, 'ambient': self.ambient, 'foliage': self.foliage, 'particles': self.particles, 'displace': displace, 'chunk': chunk, 'pbr': True, 'rough': True, 'volumetric': True, **more}
        path = path or os.path.join(ROOT, 'shared', 'maps', self.name + '.json')
        json.dump(m, open(path, 'w'), separators=(',', ':'))
        print('wrote', os.path.relpath(path, ROOT), len(self.parts), 'parts,', len(self.foliage), 'foliage groups,', len(self.particles), 'emitters')
        return m


def footprint(p, ground=0.0):
    """the ground a part covers if it stands on it: [x0, x1, z0, z1]"""
    s, (_, ry, rz) = p['size'], p.get('rot') or (0, 0, 0)
    if p['name'] in ('Baseplate', 'Lawn', 'Terrain') or p.get('transp', 0) >= 1:
        return None
    if p['shape'] in ('Cylinder', 'Cone', 'Hex') and abs(abs(rz) - 90) < 1:
        ex, ey, ez = s[1] / 2, s[0] / 2, s[2] / 2
    else:
        c, q = abs(math.cos(math.radians(ry))), abs(math.sin(math.radians(ry)))
        ex, ey, ez = s[0] / 2 * c + s[2] / 2 * q, s[1] / 2, s[0] / 2 * q + s[2] / 2 * c
    if p['pos'][1] - ey > ground + 0.5 or p['pos'][1] + ey < ground + 0.04:
        return None
    return [round(v, 2) for v in (p['pos'][0] - ex - 0.12, p['pos'][0] + ex + 0.12, p['pos'][2] - ez - 0.12, p['pos'][2] + ez + 0.12)]


GRADES = ('none', 'academy', 'golden', 'recap', 'longago', 'crimson', 'arcane', 'tense', 'violet', 'erased', 'lonely', 'ember', 'autumn', 'dread', 'cozy', 'tears', 'auto')


def story_looks(act, fx=None):
    """the story side: act(t, action, **fields) appends an action, fx(t, name) a sound"""
    def grade(t, name, d=0.01):
        """colour grade from here on (crossfade over d); 'auto' = the light preset's own"""
        assert name in GRADES, name
        act(t, 'grade', name=name, d=d)

    def ps(t, d, type_, at, **kw):
        """a particle emitter for d seconds; at = [x, y, z] | {actor, y, f, r} | {head: actor}"""
        act(t, 'fx', kind='ps', type=type_, at=at, d=r3(d), **kw)

    def flashback(t, on, back='auto'):
        """on=True on the cut into the past, on=False on the cut back to now: sepia (violet stays), glow, mist, grain, ripple and white wash, with the sound"""
        grade(t, 'recap' if on else back)
        act(t, 'flashback', on=on)
        if fx:
            fx(t - 0.34, 'flashback')
    return SimpleNamespace(grade=grade, ps=ps, flashback=flashback)


def demo():
    """a little park with one of everything, filmed by day, at night and as a flashback"""
    K = Kit('look_demo', ground=(260, 260))
    K.add('Block', (10, 0.3, 60), (0, 0.02, -8), (176, 170, 160), 'Cobblestone', name='Path')
    K.fountain(0, 14)
    K.tree(-13, 6); K.tree(14, 9, kind='blossom'); K.tree(-19, 22, 1.1, kind='autumn'); K.pine(17, 26, 1.2); K.pine(-9, 34, 1.3); K.pine(8, 36, 1.4)
    K.hedge(-15, -4, 14); K.hedge(15, -4, 14)
    K.flowers([-10, -6, -3, 6]); K.flowers([6, 10, -3, 6])
    for x in (-6, 6.4):
        K.lamp(x, -3)
    for x in (-26, 26):                                                     # stone wall pieces: noise displacement; a torch on each
        K.add('Block', (12, 9, 2), (x, 4.4, 4), STONE, 'Cobblestone', name='Wall')
        K.torch(x, 6, 2.2)
    K.add('Block', (0.4, 6.6, 8), (-10.5, 3.2, -14), (150, 104, 70), 'Wood', name='KioskSide'); K.window(-7.2, 4.0, -14, 4.6, 4.0, frame=(120, 78, 46))   # look at the park through glass
    K.dust([0, 4, -6], [9, 3, 9], 60)
    K.grass([-60, 60, -40, 60])
    K.save()
    s = json.load(open(os.path.join(ROOT, 'stories', '13_series117_part2', 'story.json')))
    acts = []
    act = lambda t, a, **kw: acts.append({'t': t, 'a': a, **kw})
    L = story_looks(act)
    act(0, 'light', preset='day', d=0.01); L.grade(0, 'academy')
    act(2, 'light', preset='night', d=0.01); L.grade(2, 'arcane')
    act(4, 'light', preset='day', d=0.01); L.flashback(4, True); L.flashback(6, False)
    for t in (0, 2, 4, 6):
        act(t, 'place', actor='ren_marked', pos=[1.6, -9], yaw=0, h=0.0); act(t, 'anim', actor='ren_marked', name='raise_mark', d=1.95, snap=True)
        L.ps(t, 1.9, 'enigma', {'actor': 'ren_marked', 'y': 5.0, 'f': 0.8, 'r': 2.0}, n=60)
    cam = {'pos': [1.5, 6.0, -26], 'look': [0.4, 4.6, 6]}
    shots = [{'id': str(k), 't': 2 * k, 'd': 2, 'ease': 'linear', 'fov': [58, 58], 'from': cam, 'to': cam} for k in range(3)]
    glass = {'pos': [-7.6, 4.3, -21.5], 'look': [-6.6, 4.1, 6]}
    shots.append({'id': '3', 't': 6, 'd': 2, 'ease': 'linear', 'fov': [58, 58], 'from': glass, 'to': glass})
    s.update(id='look_demo', map='look_demo', props={}, actors={'ren_marked': {**s['actors']['ren_marked'], 'start': [1.6, -9, 0]}}, captions=[], captionChunks=[], sfx=[], voiceEnv=None, actions=sorted(acts, key=lambda a: a['t']), shots=shots, duration=8.0)
    s.pop('voiceEnv')
    os.makedirs(os.path.join(ROOT, 'preview', '.review'), exist_ok=True)
    json.dump(s, open(os.path.join(ROOT, 'preview', '.review', 'look_demo.json'), 'w'))
    print('node preview/render.mjs --story preview/.review/look_demo.json --stills 1.5,3.5,5.2,7.5 --stillsDir <dir>     (day, night, flashback, through the glass)')


if __name__ == '__main__':
    demo()
