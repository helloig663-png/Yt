"""Generate the 'suburb' map as a list of Roblox-style parts.

The output (shared/maps/suburb.json) is the single source of truth for the map:
- roblox/src/MapBuilder.lua turns every entry into a real Part in Studio
- preview/engine.js turns every entry into the same block in the preview render

Part schema (Roblox semantics):
  shape  Block | Wedge | Cylinder | Ball   (Cylinder length runs along X; Wedge's tall face is at +Z
                                            and the slope runs down toward -Z, like a Roblox WedgePart)
  size   [x, y, z] studs
  pos    [x, y, z] studs (centre)
  rot    [rx, ry, rz] degrees, CFrame.Angles order (M = Rx * Ry * Rz)
  color  [r, g, b] 0-255
  mat    Roblox material name (Brick, RoofShingles, Concrete, Grass, WoodPlanks, Asphalt, Glass...)
Coordinates: Y up. North = -Z. The street runs along X.
Ground level: grass top = 0, sidewalks/driveways top = 0.2 (actors stand at y = 0.2).
Style target: the reference frames (brick houses with white shingle gable roofs, white trim,
multi-pane windows, stained concrete sidewalks, lawns, warm afternoon light).
"""
import json
import math
import os
import random

random.seed(7)
parts = []


# ---------------------------------------------------------------- tiny matrix helpers
def rx(a):
    c, s = math.cos(a), math.sin(a)
    return [[1, 0, 0], [0, c, -s], [0, s, c]]


def ry(a):
    c, s = math.cos(a), math.sin(a)
    return [[c, 0, s], [0, 1, 0], [-s, 0, c]]


def rz(a):
    c, s = math.cos(a), math.sin(a)
    return [[c, -s, 0], [s, c, 0], [0, 0, 1]]


def mm(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def mv(m, v):
    return [sum(m[i][k] * v[k] for k in range(3)) for i in range(3)]


def euler_xyz(m):
    """matrix -> (rx, ry, rz) degrees with M = Rx*Ry*Rz (CFrame.Angles / three.js 'XYZ')."""
    y = math.asin(max(-1, min(1, m[0][2])))
    if abs(m[0][2]) < 0.9999:
        x = math.atan2(-m[1][2], m[2][2])
        z = math.atan2(-m[0][1], m[0][0])
    else:
        x = math.atan2(m[2][1], m[1][1])
        z = 0
    return [round(math.degrees(v), 4) for v in (x, y, z)]


def P(shape, size, pos, color, mat="SmoothPlastic", rot=(0, 0, 0), name=None, transp=0, shadow=True):
    p = {"shape": shape, "size": [round(v, 3) for v in size], "pos": [round(v, 3) for v in pos],
         "rot": [round(v, 4) for v in rot], "color": list(color), "mat": mat}
    if name:
        p["name"] = name
    if transp:
        p["transp"] = transp
    if not shadow:
        p["noShadow"] = True
    parts.append(p)


class Local:
    """Place parts in a local frame (origin + yaw) - used for houses facing either side of the street."""

    def __init__(self, origin, yaw_deg):
        self.o = origin
        self.R = ry(math.radians(yaw_deg))

    def P(self, shape, size, pos, color, mat="SmoothPlastic", rot=(0, 0, 0), **kw):
        lr = mm(mm(rx(math.radians(rot[0])), ry(math.radians(rot[1]))), rz(math.radians(rot[2])))
        world_rot = euler_xyz(mm(self.R, lr))
        wp = mv(self.R, pos)
        P(shape, size, (self.o[0] + wp[0], self.o[1] + wp[1], self.o[2] + wp[2]), color, mat, world_rot, **kw)


GRASS = (106, 150, 58)
ASPHALT = (70, 72, 78)
CONCRETE = (196, 178, 150)  # warm, slightly sandy like the reference sidewalk
CURB = (170, 166, 158)
WHITE = (238, 236, 230)
GLASS = (70, 86, 96)
TRUNK = (96, 70, 50)
LEAF = [(70, 112, 52), (82, 124, 58), (62, 102, 50)]

# Ground, road, sidewalks -------------------------------------------------
P("Block", (700, 2, 700), (0, -1, 0), GRASS, "Grass", name="Baseplate")
P("Block", (700, 0.2, 16), (0, 0.0, 0), ASPHALT, "Asphalt", name="Road")
for x in range(-340, 341, 14):
    P("Block", (6, 0.22, 0.45), (x, 0.0, 0), (225, 196, 90), "SmoothPlastic", name="LaneDash", shadow=False)
for side in (-1, 1):
    P("Block", (700, 0.4, 5), (0, 0.0, side * 10.5), CONCRETE, "Concrete", name="Sidewalk")
    P("Block", (700, 0.42, 0.5), (0, 0.0, side * 8.25), CURB, "Concrete", name="Curb")
    P("Block", (700, 0.21, 0.35), (0, 0.0, side * 7.55), (226, 226, 220), "SmoothPlastic", name="EdgeLine", shadow=False)
    for x in range(-340, 341, 5):
        P("Block", (0.1, 0.41, 5), (x, 0.0, side * 10.5), (120, 104, 84), "Concrete", name="Joint", shadow=False)
# zebra crossing (reference frame 2)
for i in range(7):
    P("Block", (1.6, 0.22, 14), (-28 + i * 2.6, 0.0, 0), (232, 232, 228), "SmoothPlastic", name="Zebra", shadow=False)

# Houses ------------------------------------------------------------------
BRICKS = [(196, 132, 96), (170, 92, 70), (206, 150, 112), (150, 82, 66)]
SIDING = [(236, 232, 222), (176, 196, 210), (214, 206, 184)]
ROOFS = [(232, 230, 224), (84, 84, 92), (120, 70, 56), (200, 198, 192)]
DOORS = [(38, 90, 160), (150, 40, 40), (40, 96, 70), (236, 236, 230), (60, 60, 66)]


def window(L, x, y, z, w, h, cols=3, rows=2):
    """Multi-pane window on a wall facing -Z (local front)."""
    L.P("Block", (w + 0.7, h + 0.7, 0.35), (x, y, z - 0.05), WHITE, "SmoothPlastic", name="WindowFrame")
    L.P("Block", (w, h, 0.36), (x, y, z - 0.08), GLASS, "Glass", name="Window", transp=0.05)
    for c in range(1, cols):
        L.P("Block", (0.16, h, 0.4), (x - w / 2 + c * w / cols, y, z - 0.1), WHITE, name="Mullion", shadow=False)
    for r in range(1, rows):
        L.P("Block", (w, 0.16, 0.4), (x, y - h / 2 + r * h / rows, z - 0.1), WHITE, name="Mullion", shadow=False)
    L.P("Block", (w + 1.1, 0.3, 0.7), (x, y - h / 2 - 0.45, z - 0.3), WHITE, name="Sill")


def tree(x, z, s=1.0):
    h = 8 * s
    P("Cylinder", (h, 1.3 * s, 1.3 * s), (x, h / 2, z), TRUNK, "Wood", rot=(0, 0, 90), name="Trunk")
    for dx, dy, dz, r in ((0, 3, 0, 9), (2.8, 1.2, 1.2, 6.5), (-2.6, 1.6, -1.2, 6.5), (0.6, 5.2, -0.6, 6), (-1.5, 0.4, 2.4, 5.5)):
        c = random.choice(LEAF)
        P("Ball", (r * s, r * s, r * s), (x + dx * s, h + dy * s, z + dz * s), c, "Grass", name="Leaves")


def house(cx, side, i):
    """Gable-roof brick (or siding) house. side=-1 north lot (faces +Z), +1 south lot (faces -Z)."""
    D, W, H = 18, 28, 11
    cz = side * 36
    L = Local((cx, 0, cz), 0 if side > 0 else 180)  # local front = -Z faces the street
    brick = i % 3 != 2
    wall_col = BRICKS[i % len(BRICKS)] if brick else SIDING[i % len(SIDING)]
    wall_mat = "Brick" if brick else "WoodPlanks"
    roof = ROOFS[i % len(ROOFS)]
    door = DOORS[i % len(DOORS)]
    fz = -D / 2  # local front wall plane
    L.P("Block", (W + 1, 0.8, D + 1), (0, 0.4, 0), (150, 146, 140), "Concrete", name="Foundation")
    L.P("Block", (W, H, D), (0, 0.8 + H / 2, 0), wall_col, wall_mat, name="Walls")
    # gable: two wedges (tall face at ridge), slope toward front/back
    RH = 7.5
    L.P("Wedge", (W, RH, D / 2), (0, 0.8 + H + RH / 2, -D / 4), wall_col, wall_mat, name="Gable")
    L.P("Wedge", (W, RH, D / 2), (0, 0.8 + H + RH / 2, D / 4), wall_col, wall_mat, rot=(0, 180, 0), name="Gable")
    # shingle slabs over the gable, with overhang
    ang = math.degrees(math.atan2(RH, D / 2))
    slope_len = math.hypot(RH, D / 2) + 1.6
    for s in (-1, 1):
        cy = 0.8 + H + RH / 2 + 0.35
        cz2 = s * D / 4 + s * 0.1
        L.P("Block", (W + 2.2, 0.55, slope_len), (0, cy, cz2), roof, "RoofShingles", rot=(s * ang, 0, 0), name="Roof")
    L.P("Block", (W + 2.3, 0.5, 0.9), (0, 0.8 + H + RH + 0.35, 0), roof, "RoofShingles", name="Ridge")
    # white fascia under the eaves
    L.P("Block", (W + 2.2, 0.6, 0.4), (0, 0.8 + H - 0.1, fz - 1.0), WHITE, name="Fascia")
    L.P("Block", (W + 2.2, 0.6, 0.4), (0, 0.8 + H - 0.1, -fz + 1.0), WHITE, name="Fascia")
    # door with frame + glass panels + number
    dx = W * 0.12
    L.P("Block", (4.4, 7.8, 0.3), (dx, 0.8 + 3.9, fz - 0.05), WHITE, name="DoorFrame")
    L.P("Block", (3.4, 7.2, 0.35), (dx, 0.8 + 3.6, fz - 0.1), door, "WoodPlanks", name="Door")
    for k in (-1, 0, 1):
        L.P("Block", (0.6, 1.2, 0.4), (dx + k * 0.85, 0.8 + 5.6, fz - 0.14), GLASS, "Glass", name="DoorGlass", shadow=False)
    L.P("Block", (0.3, 0.3, 0.5), (dx - 1.2, 0.8 + 3.4, fz - 0.25), (220, 190, 90), "Metal", name="Knob")
    L.P("Block", (1.6, 0.8, 0.2), (dx - 3.4, 0.8 + 6.4, fz - 0.05), WHITE, name="HouseNumber")
    L.P("Block", (6.5, 0.8, 3.2), (dx, 0.4, fz - 1.6), (170, 166, 160), "Concrete", name="Step")
    # porch roof over the door
    L.P("Block", (7, 0.4, 3.4), (dx, 0.8 + 8.6, fz - 1.7), roof, "RoofShingles", rot=(-12, 0, 0), name="PorchRoof")
    # windows
    window(L, -W * 0.27, 0.8 + 5.2, fz, 6, 4.2, 4, 2)
    window(L, W * 0.36, 0.8 + 5.2, fz, 4, 4.2, 3, 2)
    # walkway + lawn edging
    walk_len = 36 - D / 2 - 3.2 - 13  # from step to the sidewalk edge (local z)
    L.P("Block", (3.6, 0.4, walk_len), (dx, 0.0, fz - 3.2 - walk_len / 2), (184, 168, 142), "Concrete", name="Walkway")
    # driveway + garage door on the side wing
    L.P("Block", (12, 9, 12), (-W / 2 - 6, 0.8 + 4.5, 2), wall_col, wall_mat, name="Garage")
    L.P("Block", (13, 0.6, 13), (-W / 2 - 6, 0.8 + 9.3, 2), roof, "RoofShingles", name="GarageRoof")
    L.P("Block", (9, 7, 0.3), (-W / 2 - 6, 0.8 + 3.5, 2 - 6.05), WHITE, "SmoothPlastic", name="GarageDoor")
    for r in range(1, 4):
        L.P("Block", (9, 0.12, 0.36), (-W / 2 - 6, 0.8 + r * 1.75, 2 - 6.1), (205, 205, 200), name="GarageLine", shadow=False)
    drive_len = 36 - 4 - 13
    L.P("Block", (10, 0.4, drive_len), (-W / 2 - 6, 0.0, -4 - drive_len / 2), (176, 166, 150), "Concrete", name="Driveway")
    # white picket fence along part of the lot front (reference frame 3)
    if i % 2 == 0:
        fzl = -36 + 15.6
        x0, x1 = dx + 2.6, W / 2 + 4
        L.P("Block", (x1 - x0, 0.3, 0.2), ((x0 + x1) / 2, 2.2, fzl), WHITE, name="FenceRail")
        L.P("Block", (x1 - x0, 0.3, 0.2), ((x0 + x1) / 2, 1.0, fzl), WHITE, name="FenceRail")
        x = x0 + 0.3
        while x < x1:
            L.P("Block", (0.4, 3.0, 0.15), (x, 1.5, fzl - 0.15), WHITE, name="Picket")
            x += 0.9
    # mailbox
    L.P("Block", (0.4, 3.2, 0.4), (-W / 2 - 12.6, 1.6, -36 + 13.8), (90, 70, 56), "Wood", name="MailPost")
    L.P("Block", (1.2, 1.1, 1.8), (-W / 2 - 12.6, 3.6, -36 + 13.8), (40, 40, 44), "Metal", name="Mailbox")
    # yard tree
    t = mv(L.R, (W / 2 + 6, 0, -10))
    tree(cx + t[0], cz + t[2], 1.0 + 0.12 * (i % 3))


for i, cx in enumerate(range(-150, 151, 46)):
    house(cx, -1, i)
    house(cx + 23, 1, i + 1)

# Street lamps on the grass strip beyond the sidewalk ----------------------
for x in range(-150, 151, 34):
    for side in (-1, 1):
        lx = x + (9 if side < 0 else -22)
        P("Cylinder", (12, 0.5, 0.5), (lx, 6, side * 13.6), (54, 56, 60), "Metal", rot=(0, 0, 90), name="LampPole")
        P("Block", (0.4, 0.4, 2.4), (lx, 11.8, side * 12.6), (54, 56, 60), "Metal", name="LampArm")
        P("Block", (1.3, 0.5, 1.3), (lx, 11.5, side * 11.6), (255, 244, 214), "Neon", name="LampHead")

# Moving truck parked outside the new kid's house (south side) -------------
TX, TZ = 59, 4.5
P("Block", (16, 8, 7.4), (TX, 5.0, TZ), (240, 240, 236), "SmoothPlastic", name="TruckCargo")
P("Block", (16.05, 1.4, 7.45), (TX, 3.6, TZ), (235, 120, 40), "SmoothPlastic", name="TruckStripe")
P("Block", (5, 5.6, 7), (TX + 10.6, 3.8, TZ), (235, 120, 40), "SmoothPlastic", name="TruckCab")
P("Block", (0.2, 2.4, 6), (TX + 13.15, 4.6, TZ), GLASS, "Glass", name="Windshield", transp=0.1)
for wx in (TX - 5, TX + 3, TX + 10.6):
    for wz in (TZ - 3.4, TZ + 3.4):
        P("Cylinder", (1.2, 2.6, 2.6), (wx, 1.3, wz), (30, 30, 32), "SmoothPlastic", rot=(0, 90, 0), name="Wheel")
P("Block", (5, 0.3, 6.6), (TX - 10.4, 0.6, TZ), (150, 150, 155), "DiamondPlate", rot=(0, 0, -8), name="Ramp")
BOX = (190, 146, 98)
for bx, bz, by, s in ((48.5, 12.1, 0.2, 2.0), (50.6, 12.3, 0.2, 2.0), (49.5, 12.2, 2.2, 2.0), (52.8, 12.0, 0.2, 1.6)):
    P("Block", (s, s, s), (bx, by + s / 2, bz), BOX, "Cardboard", name="Box")
    P("Block", (s + 0.02, 0.15, 0.4), (bx, by + s + 0.01, bz), (210, 186, 140), "SmoothPlastic", name="Tape", shadow=False)

out = os.path.join(os.path.dirname(__file__), "..", "shared", "maps", "suburb.json")
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w") as f:
    json.dump({"name": "suburb", "parts": parts}, f, separators=(",", ":"))
print(f"wrote {len(parts)} parts -> {os.path.normpath(out)}")
