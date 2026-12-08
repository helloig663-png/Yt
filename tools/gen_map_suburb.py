"""Generate the 'suburb' map as a list of Roblox-style parts.

The output (shared/maps/suburb.json) is the single source of truth for the map:
- roblox/src/MapBuilder.lua turns every entry into a real Part in Studio
- preview/engine.js turns every entry into the same block in the preview render

Part schema (Roblox semantics):
  shape  Block | Cylinder | Ball      (Cylinder length runs along the part's X axis, like Roblox)
  size   [x, y, z] studs
  pos    [x, y, z] studs (centre)
  rot    [rx, ry, rz] degrees, CFrame.Angles order
  color  [r, g, b] 0-255
  mat    Roblox material name
Coordinates: Y up. North = -Z. The street runs along X.
Ground level: grass top = 0, sidewalks/driveways top = 0.2 (actors stand at y = 0.2).
"""
import json
import os
import random

random.seed(7)
parts = []


def P(shape, size, pos, color, mat="SmoothPlastic", rot=(0, 0, 0), name=None, transp=0, shadow=True):
    p = {"shape": shape, "size": [round(v, 3) for v in size], "pos": [round(v, 3) for v in pos],
         "rot": list(rot), "color": list(color), "mat": mat}
    if name:
        p["name"] = name
    if transp:
        p["transp"] = transp
    if not shadow:
        p["noShadow"] = True
    parts.append(p)


GRASS = (98, 160, 72)
ASPHALT = (62, 64, 70)
CONCRETE = (196, 196, 192)
CURB = (160, 160, 158)
WHITE = (242, 242, 238)
GLASS = (150, 200, 230)
TRUNK = (110, 76, 50)
LEAF = [(62, 130, 60), (75, 145, 64), (54, 118, 58)]

# Ground, road, sidewalks -------------------------------------------------
P("Block", (700, 2, 700), (0, -1, 0), GRASS, "Grass", name="Baseplate")
P("Block", (700, 0.2, 16), (0, 0.0, 0), ASPHALT, "Asphalt", name="Road")
for x in range(-340, 341, 14):
    P("Block", (6, 0.22, 0.45), (x, 0.0, 0), (235, 200, 60), "SmoothPlastic", name="LaneDash", shadow=False)
for side in (-1, 1):
    P("Block", (700, 0.4, 5), (0, 0.0, side * 10.5), CONCRETE, "Concrete", name="Sidewalk")
    P("Block", (700, 0.42, 0.5), (0, 0.0, side * 8.25), CURB, "Concrete", name="Curb")
    # sidewalk joint lines
    for x in range(-340, 341, 6):
        P("Block", (0.12, 0.41, 5), (x, 0.0, side * 10.5), (176, 176, 172), "Concrete", name="Joint", shadow=False)


# Houses ------------------------------------------------------------------
HOUSE_COLORS = [(236, 226, 200), (170, 196, 214), (186, 206, 170), (230, 176, 150), (240, 240, 236),
                (204, 190, 220), (222, 204, 150), (180, 180, 186)]
TRIM = [(70, 60, 56), (250, 250, 250), (90, 96, 110), (120, 80, 60)]
ROOF = [(70, 74, 84), (110, 64, 52), (60, 60, 64), (140, 140, 146)]


def window(x, y, z, w, h, facing):
    """Window on a wall whose outward normal is facing (+1 = +Z, -1 = -Z)."""
    P("Block", (w + 0.6, h + 0.6, 0.3), (x, y, z + facing * 0.05), WHITE, "SmoothPlastic", name="WindowFrame")
    P("Block", (w, h, 0.32), (x, y, z + facing * 0.08), GLASS, "Glass", name="Window", transp=0.15)
    P("Block", (0.25, h, 0.36), (x, y, z + facing * 0.1), WHITE, "SmoothPlastic", name="Mullion", shadow=False)


def tree(x, z, s=1.0):
    h = 7 * s
    P("Cylinder", (h, 1.4 * s, 1.4 * s), (x, h / 2, z), TRUNK, "Wood", rot=(0, 0, 90), name="Trunk")
    c = random.choice(LEAF)
    P("Ball", (9 * s, 9 * s, 9 * s), (x, h + 2.5 * s, z), c, "Grass", name="Leaves")
    P("Ball", (6 * s, 6 * s, 6 * s), (x + 2.6 * s, h + 1 * s, z + 1 * s), c, "Grass", name="Leaves")
    P("Ball", (6 * s, 6 * s, 6 * s), (x - 2.4 * s, h + 1.4 * s, z - 1.2 * s), c, "Grass", name="Leaves")


def house(cx, side, i):
    """side = -1 north (faces +Z, street), +1 south (faces -Z)."""
    facing = -side
    col = HOUSE_COLORS[i % len(HOUSE_COLORS)]
    trim = TRIM[i % len(TRIM)]
    roof = ROOF[i % len(ROOF)]
    W, H, D = 26, 11, 18
    cz = side * 34
    front = cz + facing * D / 2
    # foundation + walls
    P("Block", (W + 1, 0.8, D + 1), (cx, 0.4, cz), (150, 150, 150), "Concrete", name="Foundation")
    P("Block", (W, H, D), (cx, 0.8 + H / 2, cz), col, "SmoothPlastic", name="Walls")
    # second storey box on half the house (modern look)
    P("Block", (W * 0.55, 8, D * 0.85), (cx - W * 0.2, 0.8 + H + 4, cz - facing * 0.8), col, "SmoothPlastic", name="Upper")
    P("Block", (W * 0.55 + 1.4, 0.8, D * 0.85 + 1.4), (cx - W * 0.2, 0.8 + H + 8.4, cz - facing * 0.8), roof, "Slate", name="Roof")
    P("Block", (W + 1.6, 0.8, D + 1.6), (cx, 0.8 + H + 0.4, cz), roof, "Slate", name="Roof")
    # trim band
    P("Block", (W + 0.3, 0.5, D + 0.3), (cx, 0.8 + H - 0.25, cz), trim, "SmoothPlastic", name="Trim")
    # door + steps
    dx = cx + W * 0.18
    P("Block", (3.4, 7, 0.4), (dx, 0.8 + 3.5, front + facing * 0.1), trim, "Wood", name="Door")
    P("Block", (0.4, 0.4, 0.5), (dx + 1.1, 0.8 + 3.4, front + facing * 0.35), (220, 190, 80), "Metal", name="Knob")
    P("Block", (6, 0.8, 3), (dx, 0.4, front + facing * 1.5), (170, 170, 168), "Concrete", name="Step")
    # windows
    window(cx - W * 0.28, 0.8 + 5.2, front, 5, 4, facing)
    window(cx + W * 0.38, 0.8 + 5.2, front, 3.5, 4, facing)
    window(cx - W * 0.2, 0.8 + H + 4.2, cz - facing * 0.8 + facing * D * 0.425, 6, 3.6, facing)
    # chimney
    P("Block", (2.4, 5, 2.4), (cx + W * 0.36, 0.8 + H + 3, cz + facing * 3), (150, 90, 74), "Brick", name="Chimney")
    # walkway to sidewalk
    walk_len = abs((side * 13) - (front + facing * 3))
    P("Block", (4, 0.4, walk_len), (dx, 0.0, (side * 13 + front + facing * 3) / 2), CONCRETE, "Concrete", name="Walkway")
    # driveway
    P("Block", (9, 0.4, abs(side * 13 - front)), (cx - W * 0.28, 0.0, (side * 13 + front) / 2), (170, 170, 170), "Concrete", name="Driveway")
    # hedge along front edge of lot, leaving gaps for walkway/driveway
    hz = side * 15.2
    for hx0, hx1 in ((cx - 16, cx - W * 0.28 - 5), (cx - W * 0.28 + 5, dx - 2.5), (dx + 2.5, cx + 16)):
        if hx1 - hx0 > 1:
            P("Block", (hx1 - hx0, 2.2, 1.8), ((hx0 + hx1) / 2, 1.1, hz), (64, 124, 56), "Grass", name="Hedge")
    # mailbox
    P("Block", (0.4, 3.2, 0.4), (cx - W * 0.28 - 5.6, 1.6, side * 13.6), (90, 70, 56), "Wood", name="MailPost")
    P("Block", (1.2, 1.1, 1.8), (cx - W * 0.28 - 5.6, 3.6, side * 13.6), (40, 70, 140), "Metal", name="Mailbox")
    # yard tree
    tree(cx + W * 0.5 + 2.5, side * 22, 1.0 + 0.15 * (i % 3))


for i, cx in enumerate(range(-150, 151, 30)):
    house(cx, -1, i)
    house(cx + 15, 1, i + 3)

# Street trees + lampposts on the grass strip beyond the sidewalk ----------
for x in range(-150, 151, 30):
    for side in (-1, 1):
        lx = x + (8 if side < 0 else -7)
        P("Cylinder", (12, 0.6, 0.6), (lx, 6, side * 13.4), (60, 62, 68), "Metal", rot=(0, 0, 90), name="LampPole")
        P("Block", (0.5, 0.5, 2.4), (lx, 11.8, side * 12.4), (60, 62, 68), "Metal", name="LampArm")
        P("Block", (1.4, 0.6, 1.4), (lx, 11.5, side * 11.4), (255, 244, 210), "Neon", name="LampHead")

# Moving truck parked outside the new kid's house (south side, x ~ 45) ----
TX, TZ = 59, 4.5
P("Block", (16, 8, 7.4), (TX, 5.0, TZ), (245, 245, 245), "SmoothPlastic", name="TruckCargo")
P("Block", (16.05, 1.4, 7.45), (TX, 3.6, TZ), (240, 130, 40), "SmoothPlastic", name="TruckStripe")
P("Block", (5, 5.6, 7), (TX + 10.6, 3.8, TZ), (240, 130, 40), "SmoothPlastic", name="TruckCab")
P("Block", (0.2, 2.4, 6), (TX + 13.15, 4.6, TZ), GLASS, "Glass", name="Windshield", transp=0.2)
P("Block", (2, 3, 0.2), (TX + 10.8, 4.6, TZ + 3.55), GLASS, "Glass", name="SideWindow", transp=0.2)
P("Block", (2, 3, 0.2), (TX + 10.8, 4.6, TZ - 3.55), GLASS, "Glass", name="SideWindow", transp=0.2)
for wx in (TX - 5, TX + 3, TX + 10.6):
    for wz in (TZ - 3.4, TZ + 3.4):
        P("Cylinder", (1.2, 2.6, 2.6), (wx, 1.3, wz), (30, 30, 32), "SmoothPlastic", rot=(0, 90, 0), name="Wheel")
P("Block", (5, 0.3, 6.6), (TX - 10.4, 0.6, TZ), (150, 150, 155), "DiamondPlate", rot=(0, 0, -8), name="Ramp")
# stacked boxes on the sidewalk
BOX = (196, 152, 100)
for bx, bz, by, s in ((48.5, 12.1, 0.2, 2.0), (50.6, 12.3, 0.2, 2.0), (49.5, 12.2, 2.2, 2.0), (52.8, 12.0, 0.2, 1.6)):
    P("Block", (s, s, s), (bx, by + s / 2, bz), BOX, "Cardboard", name="Box")
    P("Block", (s + 0.02, 0.15, 0.4), (bx, by + s + 0.01, bz), (214, 190, 140), "SmoothPlastic", name="Tape", shadow=False)

out = os.path.join(os.path.dirname(__file__), "..", "shared", "maps", "suburb.json")
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w") as f:
    json.dump({"name": "suburb", "parts": parts}, f, separators=(",", ":"))
print(f"wrote {len(parts)} parts -> {os.path.normpath(out)}")
