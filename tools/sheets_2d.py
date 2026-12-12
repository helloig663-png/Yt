"""Draw 2D stand-in sheets (cast, faces, props) for story 05 with Pillow.
Supersampled 2x for smooth edges."""
import math, random, sys, os
from PIL import Image, ImageDraw, ImageFont

SS = 2
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def font(sz, bold=True): return ImageFont.truetype(FB if bold else FR, int(sz * SS))

YEL = (245, 205, 48); BLU = (13, 105, 172); GRN = (164, 189, 71)
INK = (25, 25, 30); WHITE = (255, 255, 255)
OUTL = (40, 40, 48)

def rr(d, box, r, fill, outline=OUTL, w=2):
    d.rounded_rectangle([int(v) for v in box], radius=int(r), fill=fill, outline=outline, width=int(w * SS))

# ---------------------------------------------------------------- faces
def face(d, cx, cy, s, style, emo):
    """Draw a face centred at (cx, cy); s = head width in px."""
    if style == "none": return
    lw = max(2, int(s * 0.045))
    ex = s * 0.2; ey = cy - s * 0.08
    er = s * (0.075 if style != "sparkle" else 0.1)
    if style == "toothy": er = s * 0.07
    col = INK
    rnd = random.Random(hash((style, emo)) & 0xffff)
    def wob(pts):
        if style != "scribble": return pts
        return [(x + rnd.uniform(-1.5, 1.5) * SS, y + rnd.uniform(-1.5, 1.5) * SS) for x, y in pts]
    def line(pts, w=lw): d.line(wob(pts), fill=col, width=int(w), joint="curve")
    def arc_pts(x, y, rx, ry, a0, a1, n=24):
        return [(x + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
                 y + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    def eye(x, kind):
        if kind == "dot":
            d.ellipse([x - er * .8, ey - er * 1.1, x + er * .8, ey + er * 1.1], fill=col)
            if style == "sparkle":
                d.ellipse([x - er * .45, ey - er * .8, x, ey - er * .3], fill=WHITE)
                d.ellipse([x + er * .1, ey + er * .2, x + er * .35, ey + er * .45], fill=WHITE)
        elif kind == "wide":
            d.ellipse([x - er * 1.3, ey - er * 1.5, x + er * 1.3, ey + er * 1.5], fill=WHITE, outline=col, width=lw)
            d.ellipse([x - er * .45, ey - er * .45, x + er * .45, ey + er * .45], fill=col)
        elif kind == "happy": line(arc_pts(x, ey + er * .6, er * 1.1, er * 1.1, 200, 340))
        elif kind == "closed": line([(x - er * 1.1, ey + er * .3), (x + er * 1.1, ey + er * .3)])
        elif kind == "half":
            d.ellipse([x - er * .8, ey - er * .6, x + er * .8, ey + er * 1.0], fill=col)
            line([(x - er * 1.2, ey - er * .1), (x + er * 1.2, ey - er * .1)], lw * 1.2)
    E = {"smile": "dot", "happy": "happy", "laugh": "happy", "neutral": "dot", "sad": "dot",
         "shock": "wide", "scared": "wide", "angry": "dot", "smug": "half", "sleep": "closed"}[emo]
    eye(cx - ex, E); eye(cx + ex, E)
    my = cy + s * 0.2; mw = s * 0.26
    if style == "toothy": mw = s * 0.36
    if emo in ("angry",):
        line([(cx - ex - er * 1.5, ey - er * 2.4), (cx - ex + er * 1.2, ey - er * 1.3)])
        line([(cx + ex + er * 1.5, ey - er * 2.4), (cx + ex - er * 1.2, ey - er * 1.3)])
    if emo in ("sad", "scared"):
        line([(cx - ex - er * 1.3, ey - er * 1.6), (cx - ex + er * 1.0, ey - er * 2.3)])
        line([(cx + ex + er * 1.3, ey - er * 1.6), (cx + ex - er * 1.0, ey - er * 2.3)])
    if style == "sparkle":  # freckles
        for sx in (-1, 1):
            for k in range(3):
                fx = cx + sx * (ex + er * (k - 1) * 0.9); fy = ey + er * 2.1 + (k % 2) * er * .4
                d.ellipse([fx - lw * .35, fy - lw * .35, fx + lw * .35, fy + lw * .35], fill=(150, 85, 50))
    # mouth
    def teeth_mouth(pts_top, pts_bot):
        poly = pts_top + pts_bot[::-1]
        d.polygon(wob(poly), fill=(90, 15, 30), outline=col)
        if style == "toothy":
            n = 9; x0 = pts_top[0][0]; x1 = pts_top[-1][0]
            for i in range(n):
                tx = x0 + (x1 - x0) * (i + .5) / n; tw = (x1 - x0) / n * .5
                ty = min(p[1] for p in pts_top); by = max(p[1] for p in pts_bot)
                d.polygon([(tx - tw, ty), (tx + tw, ty), (tx, ty + (by - ty) * .45)], fill=WHITE, outline=col)
                d.polygon([(tx - tw, by), (tx + tw, by), (tx, by - (by - ty) * .4)], fill=WHITE, outline=col)
    if emo == "smile":
        if style == "toothy": teeth_mouth(arc_pts(cx, my - s * .05, mw, s * .03, 180, 360)[::-1][::-1], arc_pts(cx, my - s * .05, mw, s * .16, 0, 180)[::-1])
        else: line(arc_pts(cx, my - s * .06, mw, s * .12, 15, 165))
    elif emo in ("happy", "laugh"):
        h = s * (.13 if emo == "happy" else .22)
        top = [(cx - mw, my - s * .05), (cx + mw, my - s * .05)]
        bot = arc_pts(cx, my - s * .05, mw, h, 0, 180)
        teeth_mouth(top, bot[::-1][::-1][::-1][::-1])
        if emo == "laugh" and style != "toothy":
            d.ellipse([cx - mw * .4, my + h * .4, cx + mw * .4, my + h * .85], fill=(225, 90, 110))
    elif emo == "neutral": line([(cx - mw * .7, my), (cx + mw * .7, my)])
    elif emo == "sad":
        line(arc_pts(cx, my + s * .08, mw * .8, s * .08, 200, 340))
        tx = cx + ex + er * .2
        d.polygon([(tx, ey + er * 1.4), (tx - er * .6, ey + er * 2.6), (tx + er * .6, ey + er * 2.6)], fill=(90, 170, 240))
        d.ellipse([tx - er * .6, ey + er * 2.2, tx + er * .6, ey + er * 3.2], fill=(90, 170, 240))
    elif emo == "shock":
        if style == "toothy": teeth_mouth(arc_pts(cx, my, mw * .7, s * .12, 180, 360), arc_pts(cx, my, mw * .7, s * .14, 180, 0))
        else: d.ellipse([cx - mw * .45, my - s * .08, cx + mw * .45, my + s * .12], fill=(90, 15, 30), outline=col, width=lw)
    elif emo == "scared":
        pts = [(cx - mw + i * mw * 2 / 8, my + (s * .03 if i % 2 else -s * .03)) for i in range(9)]
        line(pts)
        d.ellipse([cx + s * .32, cy - s * .32, cx + s * .4, cy - s * .2], fill=(120, 190, 255))
    elif emo == "angry": line(arc_pts(cx, my + s * .1, mw * .8, s * .1, 200, 340))
    elif emo == "smug": line([(cx - mw * .6, my + s * .02), (cx + mw * .3, my), (cx + mw * .8, my - s * .07)])
    elif emo == "sleep":
        d.ellipse([cx - s * .05, my - s * .03, cx + s * .05, my + s * .06], outline=col, width=lw)
        f = font(s * .1 / SS * 1.6)
        d.text((cx + s * .28, cy - s * .45), "z", fill=(70, 120, 220), font=f)
        d.text((cx + s * .38, cy - s * .58), "Z", fill=(70, 120, 220), font=f)

# ---------------------------------------------------------------- characters
def hair(d, hx0, hy0, hw, hh, kind):
    if kind == "messy":
        c = (60, 38, 25)
        d.chord([hx0 - hw * .06, hy0 - hh * .35, hx0 + hw * 1.06, hy0 + hh * .55], 180, 360, fill=c, outline=OUTL, width=2 * SS)
        for i in range(6):
            x = hx0 + hw * (i + .5) / 6
            d.polygon([(x - hw * .1, hy0 - hh * .05), (x + hw * .12, hy0 - hh * .05), (x + hw * .04, hy0 - hh * (.35 + .12 * (i % 2)))], fill=c)
        d.polygon([(hx0 + hw * .55, hy0 - hh * .3), (hx0 + hw * .7, hy0 - hh * .3), (hx0 + hw * .78, hy0 - hh * .62)], fill=c)  # tuft
        d.polygon([(hx0 - hw * .06, hy0 + hh * .1), (hx0 + hw * .1, hy0 + hh * .02), (hx0 - hw * .02, hy0 + hh * .45)], fill=c)
        d.polygon([(hx0 + hw * 1.06, hy0 + hh * .1), (hx0 + hw * .9, hy0 + hh * .02), (hx0 + hw * 1.02, hy0 + hh * .45)], fill=c)

def stripes(d, box, c1, c2, n):
    x0, y0, x1, y1 = box
    for i in range(n):
        d.rectangle([x0, y0 + (y1 - y0) * i / n, x1, y0 + (y1 - y0) * (i + 1) / n], fill=c1 if i % 2 == 0 else c2)

def stars(d, box, col, n, seed=3):
    r = random.Random(seed); x0, y0, x1, y1 = box
    for _ in range(n):
        x = r.uniform(x0 + 6, x1 - 6); y = r.uniform(y0 + 6, y1 - 6); s = (x1 - x0) * 0.06
        pts = [(x + s * math.cos(math.radians(-90 + 36 * k)) * (1 if k % 2 == 0 else .45),
                y + s * math.sin(math.radians(-90 + 36 * k)) * (1 if k % 2 == 0 else .45)) for k in range(10)]
        d.polygon(pts, fill=col)

def r6(d, cx, gy, S, ch, emo="smile"):
    """R6 front view. S = px per stud. gy = ground y."""
    skin = ch.get("skin", YEL)
    leg_h = 2 * S; tor_h = 2 * S; head_h = 1.2 * S; head_w = 1.25 * S
    tx0 = cx - S; tx1 = cx + S; ty1 = gy - leg_h; ty0 = ty1 - tor_h
    w = 2
    # legs
    lc = ch.get("legs", GRN)
    for sx in (-1, 0):
        box = [cx + sx * S, ty1, cx + (sx + 1) * S, gy]
        rr(d, box, S * .05, lc, w=w)
        if ch.get("shoes"):
            d.rectangle([box[0] + 2 * SS, gy - S * .28, box[2] - 2 * SS, gy - 2 * SS], fill=ch["shoes"])
        if ch.get("socks"):
            d.rectangle([box[0] + 2 * SS, gy - S * .35, box[2] - 2 * SS, gy - 2 * SS], fill=ch["socks"])
        if ch.get("pj_stars"): stars(d, box, (250, 215, 70), 3, seed=int(box[0]))
    # arms
    for side in (-1, 1):
        ax0 = cx - 2 * S if side < 0 else cx + S
        box = [ax0, ty0, ax0 + S, ty1]
        rr(d, box, S * .1, ch.get("arms", skin), w=w)
        sl = ch.get("sleeve")
        if sl:
            sb = [box[0] + 2 * SS, ty0 + 2 * SS, box[2] - 2 * SS, ty0 + (tor_h * (.45 if sl == "tee" else 1))]
            if ch.get("tee_stripes"): stripes(d, sb, (240, 130, 40), WHITE, 4)
            elif ch.get("pj"):
                d.rectangle(sb, fill=(30, 45, 95)); stars(d, sb, (250, 215, 70), 2, seed=int(ax0))
        if ch.get("fade_hand") and side > 0:
            fb = [box[0] + 2 * SS, ty1 - S * .55, box[2] - 2 * SS, ty1 - 2 * SS]
            d.rectangle(fb, fill=(170, 170, 170))
            r = random.Random(4)
            for _ in range(14):
                x = r.uniform(fb[0], fb[2] + S * .5); y = r.uniform(fb[1] - S * .3, fb[3] + S * .2)
                d.ellipse([x, y, x + S * .06, y + S * .06], fill=(150, 150, 150))
    # torso
    rr(d, [tx0, ty0, tx1, ty1], S * .05, ch.get("torso", BLU), w=w)
    if ch.get("tee_stripes"): stripes(d, [tx0 + 2 * SS, ty0 + 2 * SS, tx1 - 2 * SS, ty1 - 2 * SS], (240, 130, 40), WHITE, 8)
    if ch.get("pj"):
        d.rectangle([tx0 + 2 * SS, ty0 + 2 * SS, tx1 - 2 * SS, ty1 - 2 * SS], fill=(30, 45, 95))
        stars(d, [tx0, ty0, tx1, ty1], (250, 215, 70), 7)
        for k in range(4): d.ellipse([cx - S * .05, ty0 + S * (.3 + k * .45), cx + S * .05, ty0 + S * (.4 + k * .45)], fill=WHITE)
    if ch.get("overalls"):
        den = (60, 95, 160)
        d.rectangle([tx0 + 2 * SS, ty0 + tor_h * .55, tx1 - 2 * SS, ty1 - 2 * SS], fill=den)
        d.rectangle([cx - S * .5, ty0 + tor_h * .25, cx + S * .5, ty0 + tor_h * .6], fill=den)
        for sx in (-1, 1):
            d.line([(cx + sx * S * .42, ty0 + tor_h * .27), (cx + sx * S * .75, ty0 + 2 * SS)], fill=den, width=int(S * .16))
            d.ellipse([cx + sx * S * .42 - S * .07, ty0 + tor_h * .27 - S * .07, cx + sx * S * .42 + S * .07, ty0 + tor_h * .27 + S * .07], fill=(230, 200, 80))
        stars(d, [cx - S * .35, ty0 + tor_h * .3, cx + S * .35, ty0 + tor_h * .58], (250, 210, 60), 1, seed=1)
        d.line([(tx0 + 2 * SS, ty0 + tor_h * .55), (tx1 - 2 * SS, ty0 + tor_h * .55)], fill=(40, 70, 130), width=2 * SS)
    if ch.get("backpack_straps"):
        for sx in (-1, 1):
            d.line([(cx + sx * S * .55, ty0 + 2 * SS), (cx + sx * S * .55, ty1 - S * .4)], fill=(200, 40, 40), width=int(S * .18))
    # head
    hx0 = cx - head_w / 2; hy0 = ty0 - head_h + S * .05
    rr(d, [hx0, hy0, hx0 + head_w, hy0 + head_h], S * .3, skin, w=w)
    face(d, cx, hy0 + head_h * .52, head_w, ch.get("face", "classic"), emo)
    hair(d, hx0, hy0, head_w, head_h, ch.get("hair"))
    if ch.get("crayon_ear"):
        d.polygon([(hx0 + head_w - S * .02, hy0 + head_h * .15), (hx0 + head_w + S * .12, hy0 + head_h * .1),
                   (hx0 + head_w + S * .18, hy0 + head_h * .55), (hx0 + head_w + S * .04, hy0 + head_h * .6)], fill=(220, 40, 40), outline=OUTL)
    return hy0

def scribbles(d, cx, gy, S, emo="smile"):
    """Stick figure ~0.7 studs. Here S is px per *figure-height unit* (whole figure = 5 units)."""
    lw = int(S * .22); r = random.Random(7)
    def wl(p0, p1):
        pts = [(p0[0] + (p1[0] - p0[0]) * t / 6 + r.uniform(-1, 1) * SS, p0[1] + (p1[1] - p0[1]) * t / 6 + r.uniform(-1, 1) * SS) for t in range(7)]
        d.line(pts, fill=INK, width=lw, joint="curve")
    hip = (cx, gy - S * 1.8); neck = (cx, gy - S * 3.2)
    # paper backing glow
    wl((cx - S * .7, gy), hip); wl((cx + S * .7, gy), hip)
    wl(hip, neck)
    wl((cx - S * 1.2, gy - S * 3.4), (cx, gy - S * 2.9)); wl((cx + S * 1.2, gy - S * 3.5), (cx, gy - S * 2.9))
    hr = S * .95; hc = (cx, neck[1] - hr * .9)
    d.ellipse([hc[0] - hr, hc[1] - hr, hc[0] + hr, hc[1] + hr], fill=(252, 250, 242), outline=INK, width=lw)
    for k in (-1, 0, 1):
        wl((hc[0] + k * hr * .35, hc[1] - hr * .95), (hc[0] + k * hr * .6, hc[1] - hr * 1.5))
    face(d, hc[0], hc[1] + hr * .1, hr * 1.7, "scribble", emo)

def giant(d, cx, gy, S, emo="smile", erased=0):
    """Brick-built crayon giant ~22 studs; S = px per stud."""
    PUR = (125, 80, 175); PD = (85, 50, 130)
    r = random.Random(11)
    def block(box, fill=PUR):
        d.rectangle(box, fill=fill, outline=INK, width=max(2, int(S * .25)))
        x0, y0, x1, y1 = box
        for _ in range(int((x1 - x0) * (y1 - y0) / (S * S * 3)) + 2):  # crayon strokes
            x = r.uniform(x0 + 3, x1 - 3); y = r.uniform(y0 + 3, y1 - 3); L = S * 1.2
            d.line([(x, y), (min(x1 - 2, x + L), max(y0 + 2, y - L * .6))], fill=PD, width=max(1, int(S * .12)))
    leg_h = 5 * S; tor_h = 7.5 * S; tor_w = 8 * S; head = 7 * S
    ty1 = gy - leg_h; ty0 = ty1 - tor_h
    block([cx - tor_w * .45, ty1, cx - tor_w * .1, gy]); block([cx + tor_w * .1, ty1, cx + tor_w * .45, gy])
    arm_w = 2.2 * S; arm_h = 10.5 * S
    block([cx - tor_w / 2 - arm_w, ty0 + S * .5, cx - tor_w / 2, ty0 + arm_h])
    for k in range(3):  # claws left
        fx = cx - tor_w / 2 - arm_w + arm_w * (k + .5) / 3
        d.polygon([(fx - S * .35, ty0 + arm_h), (fx + S * .35, ty0 + arm_h), (fx, ty0 + arm_h + S * 1.1)], fill=WHITE, outline=INK)
    if erased < 2:
        block([cx + tor_w / 2, ty0 + S * .5, cx + tor_w / 2 + arm_w, ty0 + arm_h])
        if erased == 1:
            d.rectangle([cx + tor_w / 2 + 2, ty0 + arm_h - S * 2.5, cx + tor_w / 2 + arm_w - 2, ty0 + arm_h], fill=(175, 175, 175))
            for _ in range(20):
                x = r.uniform(cx + tor_w / 2, cx + tor_w / 2 + arm_w + S * 2); y = r.uniform(ty0 + arm_h - S * 3, ty0 + arm_h + S)
                d.ellipse([x, y, x + S * .3, y + S * .3], fill=(160, 160, 160))
        else:
            for k in range(3):
                fx = cx + tor_w / 2 + arm_w * (k + .5) / 3
                d.polygon([(fx - S * .35, ty0 + arm_h), (fx + S * .35, ty0 + arm_h), (fx, ty0 + arm_h + S * 1.1)], fill=WHITE, outline=INK)
    elif erased == 2:
        for _ in range(25):
            x = r.uniform(cx + tor_w / 2, cx + tor_w / 2 + arm_w * 2); y = r.uniform(ty0, ty0 + arm_h)
            d.ellipse([x, y, x + S * .3, y + S * .3], fill=(170, 170, 170))
    block([cx - tor_w / 2, ty0, cx + tor_w / 2, ty1])
    hy1 = ty0 + S * .3; hy0 = hy1 - head
    block([cx - head * .6, hy0, cx + head * .6, hy1])
    for k in range(5):  # spikes
        x = cx - head * .5 + head * k / 4
        d.polygon([(x - S * .8, hy0), (x + S * .8, hy0), (x + S * .2, hy0 - S * 1.8)], fill=PD, outline=INK)
    face(d, cx, hy0 + head * .5, head * 1.2, "toothy", emo)

def backpack(d, cx, cy, u, view="front"):
    RED=(205,45,45); RD=(160,30,35); NAVY=(35,50,105); ND=(25,35,80); STRAP=(45,45,55)
    w=2*SS
    if view=="front":
        # top handle
        # side pockets + bottle (behind body)
        for sx in (-1,1):
            d.rounded_rectangle([cx+sx*9.5*u-2.2*u, cy-1*u, cx+sx*9.5*u+2.2*u, cy+10*u], radius=u, fill=RD, outline=OUTL, width=w)
        d.rounded_rectangle([cx+9.5*u-1.4*u, cy-6*u, cx+9.5*u+1.4*u, cy+1*u], radius=int(.6*u), fill=(120,200,235), outline=OUTL, width=w)
        d.rectangle([cx+9.5*u-1*u, cy-7.2*u, cx+9.5*u+1*u, cy-6*u], fill=(40,140,80), outline=OUTL, width=w)
        # body
        d.rounded_rectangle([cx-9*u, cy-11*u, cx+9*u, cy+11*u], radius=int(4.5*u), fill=RED, outline=OUTL, width=3*SS)
        # top handle: loop sits on the bag, ends sewn into tabs
        d.arc([cx-3*u, cy-14.2*u, cx+3*u, cy-8.2*u], 180, 360, fill=STRAP, width=int(1.1*u))
        for sx in (-1,1):
            d.line([(cx+sx*3*u-sx*.55*u, cy-11.2*u),(cx+sx*3*u-sx*.55*u, cy-10*u)], fill=STRAP, width=int(1.1*u))
            d.rounded_rectangle([cx+sx*3*u-1.2*u-sx*.55*u, cy-11.3*u, cx+sx*3*u+1.2*u-sx*.55*u, cy-9.6*u], radius=int(.3*u), fill=STRAP, outline=OUTL, width=w)
        # top zipper arc
        d.arc([cx-7.5*u, cy-10*u, cx+7.5*u, cy+4*u], 195, 345, fill=(240,200,60), width=int(.35*u))
        d.rectangle([cx+5.3*u, cy-7.6*u, cx+6.1*u, cy-5.8*u], fill=(240,200,60), outline=OUTL)
        # front pocket
        d.rounded_rectangle([cx-6.5*u, cy+0.5*u, cx+6.5*u, cy+9.5*u], radius=int(2.2*u), fill=NAVY, outline=OUTL, width=w)
        d.line([(cx-5.5*u, cy+2*u),(cx+5.5*u, cy+2*u)], fill=(240,200,60), width=int(.3*u))
        d.rectangle([cx+4*u, cy+2*u, cx+4.7*u, cy+3.6*u], fill=(240,200,60), outline=OUTL)
        # smiley patch
        pr=2*u; px, py = cx, cy+5.6*u
        d.ellipse([px-pr,py-pr,px+pr,py+pr], fill=YEL, outline=OUTL, width=w)
        d.ellipse([px-.9*u,py-.9*u,px-.4*u,py-.2*u], fill=INK); d.ellipse([px+.4*u,py-.9*u,px+.9*u,py-.2*u], fill=INK)
        d.arc([px-1.1*u,py-1*u,px+1.1*u,py+1.1*u], 20, 160, fill=INK, width=int(.25*u))
        # creek stain: darker wet band + mud at bottom
        r=random.Random(3)
        for i in range(14):
            x=r.uniform(cx-6.5*u, cx+5.5*u); y=r.uniform(cy+9.7*u, cy+10.3*u)
            d.ellipse([x,y,x+r.uniform(.6,1.2)*u,y+r.uniform(.3,.5)*u], fill=(115,80,50))
        for x in (cx-5*u, cx+1.5*u, cx+6*u):  # drips
            d.line([(x, cy+10.6*u),(x, cy+12.5*u)], fill=(110,160,200), width=int(.35*u))
            d.ellipse([x-.45*u, cy+12.3*u, x+.45*u, cy+13.3*u], fill=(110,160,200))
        # leaf stuck on
        d.ellipse([cx-7.5*u, cy-3*u, cx-5*u, cy-1.8*u], fill=(90,150,60), outline=OUTL)

# ---------------------------------------------------------------- sheets
REN = {"skin": YEL, "face": "classic"}
LEO = {"skin": (160, 105, 70), "face": "sparkle", "hair": "messy", "tee_stripes": True, "sleeve": "tee",
       "overalls": True, "legs": (60, 95, 160), "shoes": WHITE, "crayon_ear": True}
LEO_PJ = {"skin": (160, 105, 70), "face": "sparkle", "hair": "messy", "pj": True, "sleeve": "long",
          "legs": (30, 45, 95), "socks": (210, 40, 40), "pj_stars": True}

def label(d, cx, y, text, sub=None, size=26):
    f = font(size); w = d.textlength(text, font=f)
    d.text((cx - w / 2, y), text, fill=INK, font=f)
    if sub:
        f2 = font(size * .62, False); w2 = d.textlength(sub, font=f2)
        d.text((cx - w2 / 2, y + size * 1.35 * SS), sub, fill=(90, 90, 100), font=f2)

def bg(W, H, top=(222, 236, 250), bot=(250, 250, 252)):
    img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=tuple(int(top[i] * (1 - t) + bot[i] * t) for i in range(3)))
    return img, d

def title(d, W, text):
    f = font(40); w = d.textlength(text, font=f)
    d.text(((W - w) / 2, 26 * SS), text, fill=INK, font=f)

def save(img, name):
    img = img.resize((img.width // SS, img.height // SS), Image.LANCZOS)
    p = os.path.join(OUT, name); img.save(p, quality=92); print(p)

def cast_sheet():
    tw, th = 420 * SS, 760 * SS
    W, H = tw * 5, th + 120 * SS
    img, d = bg(W, H); title(d, W, "Cast  -  In This World, Drawings Come to Life at Midnight")
    ground = 110 * SS + th - 140 * SS
    def tile(i):
        x0 = i * tw
        d.rounded_rectangle([x0 + 14 * SS, 100 * SS, x0 + tw - 14 * SS, H - 20 * SS], radius=18 * SS, fill=(255, 255, 255), outline=(200, 205, 215), width=2 * SS)
        d.rectangle([x0 + 16 * SS, ground, x0 + tw - 16 * SS, ground + 6 * SS], fill=(190, 195, 200))
        return x0 + tw / 2
    S = 95 * SS
    c = tile(0); r6(d, c, ground, S, REN); label(d, c, ground + 30 * SS, "REN", "MC, narrator - classic noob")
    c = tile(1); r6(d, c, ground, S * .8, LEO, "happy"); label(d, c, ground + 30 * SS, "LEO (day)", "little brother, 7 - scale 0.8")
    c = tile(2); r6(d, c, ground, S * .8, LEO_PJ, "sad"); label(d, c, ground + 30 * SS, "LEO (night)", "pajamas - giant scene")
    c = tile(3); scribbles(d, c, ground, 70 * SS); label(d, c, ground + 30 * SS, "SCRIBBLES", "palm-sized drawing (shown 7x)")
    c = tile(4); giant(d, c, ground, 23 * SS, "smile"); label(d, c, ground + 30 * SS, "THE GIANT", "~22 studs - crayon purple")
    # scale bar on giant tile: tiny Ren for size
    r6(d, 4 * tw + tw * .82, ground, 23 * SS, REN)
    save(img, "cast.jpg")

def face_chart():
    emos = ["smile", "happy", "laugh", "neutral", "sad", "shock", "scared", "angry", "smug", "sleep"]
    rows = [("Ren", "classic", YEL), ("Leo", "sparkle", (160, 105, 70)), ("Scribbles", "scribble", (252, 250, 242)), ("Giant", "toothy", (125, 80, 175))]
    cw, chh, lx = 170 * SS, 215 * SS, 200 * SS
    W = lx + cw * len(emos) + 30 * SS; H = 120 * SS + chh * len(rows) + 40 * SS
    img, d = bg(W, H, (245, 245, 250), (245, 245, 250)); title(d, W, "Face chart")
    for j, e in enumerate(emos): label(d, lx + cw * (j + .5), 85 * SS, e.upper(), size=18)
    for i, (n, st, sk) in enumerate(rows):
        y0 = 125 * SS + chh * i
        d.text((24 * SS, y0 + chh * .38), n, fill=INK, font=font(26))
        for j, e in enumerate(emos):
            cx = lx + cw * (j + .5); cy = y0 + chh * .45; s = 130 * SS
            if st == "toothy":
                d.rectangle([cx - s * .55, cy - s * .55, cx + s * .55, cy + s * .55], fill=sk, outline=INK, width=4 * SS)
            elif st == "scribble":
                d.ellipse([cx - s * .5, cy - s * .5, cx + s * .5, cy + s * .5], fill=sk, outline=INK, width=6 * SS)
            else:
                rr(d, [cx - s * .5, cy - s * .48, cx + s * .5, cy + s * .48], s * .28, sk, w=2)
                if st == "sparkle": hair(d, cx - s * .5, cy - s * .48, s, s * .96, "messy")
            face(d, cx, cy + (s * .06 if st == "sparkle" else 0), s * (1.05 if st == "toothy" else .95), st, e)
    save(img, "faces.jpg")

def props_sheet():
    tw, th = 400 * SS, 470 * SS; cols = 4
    items = ["eraser", "paperbox", "crayons", "drawing", "scribsheet", "backpack", "clock", "fade"]
    W = tw * cols; H = 100 * SS + th * 2 + 20 * SS
    img, d = bg(W, H); title(d, W, "Props and effects")
    for k, it in enumerate(items):
        x0 = (k % cols) * tw; y0 = 95 * SS + (k // cols) * th
        d.rounded_rectangle([x0 + 14 * SS, y0, x0 + tw - 14 * SS, y0 + th - 16 * SS], radius=18 * SS, fill=WHITE, outline=(200, 205, 215), width=2 * SS)
        cx = x0 + tw / 2; cy = y0 + th * .42; u = 10 * SS
        if it == "eraser":
            d.polygon([(cx - 14 * u, cy + 2 * u), (cx + 10 * u, cy + 2 * u), (cx + 14 * u, cy - 4 * u), (cx - 10 * u, cy - 4 * u)], fill=(255, 175, 185), outline=OUTL)
            d.polygon([(cx - 14 * u, cy + 2 * u), (cx + 10 * u, cy + 2 * u), (cx + 10 * u, cy + 8 * u), (cx - 14 * u, cy + 8 * u)], fill=(240, 145, 160), outline=OUTL)
            d.polygon([(cx + 10 * u, cy + 2 * u), (cx + 14 * u, cy - 4 * u), (cx + 14 * u, cy + 2 * u), (cx + 10 * u, cy + 8 * u)], fill=(220, 125, 140), outline=OUTL)
            d.polygon([(cx - 4 * u, cy + 2 * u), (cx + 4 * u, cy + 2 * u), (cx + 4 * u, cy + 8 * u), (cx - 4 * u, cy + 8 * u)], fill=(40, 90, 190), outline=OUTL)
            d.polygon([(cx - 1 * u, cy - 4 * u), (cx + 7 * u, cy - 4 * u), (cx + 4 * u, cy + 2 * u), (cx - 4 * u, cy + 2 * u)], fill=(60, 115, 215), outline=OUTL)
            d.text((cx - 3.2 * u, cy + 3.3 * u), "ERASE", fill=WHITE, font=font(13))
            lab = ("GIANT ERASER", "Mom's desk - 2 studs long")
        elif it == "paperbox":
            d.rectangle([cx - 12 * u, cy - 6 * u, cx + 12 * u, cy + 10 * u], fill=(150, 100, 60), outline=OUTL, width=3 * SS)
            for k2 in range(3): d.line([(cx - 12 * u, cy - 1 * u + k2 * 4 * u), (cx + 12 * u, cy - 1 * u + k2 * 4 * u)], fill=(115, 75, 45), width=2 * SS)
            d.polygon([(cx - 13 * u, cy - 6 * u), (cx + 13 * u, cy - 6 * u), (cx + 11 * u, cy - 11 * u), (cx - 11 * u, cy - 11 * u)], fill=(175, 120, 75), outline=OUTL)
            d.rectangle([cx - 8 * u, cy - 4.8 * u, cx + 8 * u, cy - 1.6 * u], fill=(245, 235, 200), outline=OUTL)
            d.text((cx - 6.6 * u, cy - 4.6 * u), "PAPER BOX", fill=(150, 30, 30), font=font(17))
            d.arc([cx - 2 * u, cy + 0 * u, cx + 2 * u, cy + 4 * u], 180, 360, fill=(120, 120, 130), width=4 * SS)
            d.rectangle([cx - 2.6 * u, cy + 2 * u, cx + 2.6 * u, cy + 6 * u], fill=(225, 185, 60), outline=OUTL)
            lab = ("PAPER BOX", "locked at 11 - open in story")
        elif it == "crayons":
            d.rectangle([cx - 10 * u, cy - 2 * u, cx + 10 * u, cy + 10 * u], fill=(240, 200, 40), outline=OUTL, width=3 * SS)
            d.polygon([(cx - 10 * u, cy - 2 * u), (cx - 3 * u, cy + 4 * u), (cx + 3 * u, cy - 2 * u), (cx + 10 * u, cy + 4 * u), (cx + 10 * u, cy - 2 * u)], fill=(40, 140, 60))
            for k2, c in enumerate([YEL, BLU, GRN]):
                x = cx - 6 * u + k2 * 6 * u
                d.rectangle([x - 1.4 * u, cy - 9 * u, x + 1.4 * u, cy + 1 * u], fill=c, outline=OUTL)
                d.polygon([(x - 1.4 * u, cy - 9 * u), (x + 1.4 * u, cy - 9 * u), (x, cy - 12 * u)], fill=c, outline=OUTL)
            d.text((cx - 6 * u, cy + 5 * u), "CRAYONS", fill=(30, 90, 40), font=font(15))
            lab = ("CRAYON BOX", "only yellow, blue, green left")
        elif it in ("drawing", "scribsheet"):
            pg = [cx - 11 * u, cy - 14 * u, cx + 11 * u, cy + 13 * u]
            d.rectangle(pg, fill=(252, 250, 242), outline=(170, 170, 160), width=2 * SS)
            for k2 in range(10): d.line([(pg[0], pg[1] + 2.6 * u * (k2 + 1)), (pg[2], pg[1] + 2.6 * u * (k2 + 1))], fill=(205, 220, 240), width=1 * SS)
            if it == "drawing":
                giant(d, cx, cy + 7 * u, 0.85 * u, "smile")
                d.text((cx - 6 * u, cy + 8.5 * u), "FOR REN", fill=(210, 40, 40), font=font(22))
                lab = ('"FOR REN" DRAWING', "rips open at midnight")
            else:
                r = random.Random(5)
                d.ellipse([cx - 3 * u, cy - 9 * u, cx + 3 * u, cy - 3 * u], outline=(200, 200, 195), width=3 * SS)
                for p0, p1 in [((cx, cy - 3 * u), (cx, cy + 3 * u)), ((cx, cy + 3 * u), (cx - 3 * u, cy + 9 * u)), ((cx, cy + 3 * u), (cx + 3 * u, cy + 9 * u)), ((cx - 4 * u, cy - 2 * u), (cx + 4 * u, cy - 2 * u))]:
                    d.line([p0, p1], fill=(200, 200, 195), width=3 * SS)
                lab = ("SCRIBBLES' PAGE", "blank outline after he peels off")
        elif it == "backpack":
            backpack(d, cx, cy, u)
            lab = ("REN'S BACKPACK", "creek-stained, muddy bottom")
        elif it == "clock":
            for k2, (t, hh, mm) in enumerate([("11:58", 11, 58), ("12:00", 12, 0)]):
                ccx = cx + (k2 - .5) * 16 * u; rad = 7 * u
                d.ellipse([ccx - rad, cy - rad, ccx + rad, cy + rad], fill=WHITE, outline=OUTL, width=4 * SS)
                for n in range(12):
                    a = math.radians(n * 30 - 90)
                    d.line([(ccx + rad * .8 * math.cos(a), cy + rad * .8 * math.sin(a)), (ccx + rad * .92 * math.cos(a), cy + rad * .92 * math.sin(a))], fill=INK, width=2 * SS)
                ah = math.radians((hh % 12 + mm / 60) * 30 - 90); am = math.radians(mm * 6 - 90)
                d.line([(ccx, cy), (ccx + rad * .5 * math.cos(ah), cy + rad * .5 * math.sin(ah))], fill=INK, width=4 * SS)
                d.line([(ccx, cy), (ccx + rad * .78 * math.cos(am), cy + rad * .78 * math.sin(am))], fill=(200, 30, 30), width=3 * SS)
                label(d, ccx, cy + rad + 1 * u, t, size=20)
            lab = ("WALL CLOCK", "11:58 -> 12:00 inserts")
        elif it == "fade":
            for k2 in range(3):
                hx = cx + (k2 - 1) * 9 * u; hw = 6 * u; top = cy - 8 * u
                d.rounded_rectangle([hx - hw / 2, top, hx + hw / 2, top + 14 * u], radius=u, fill=YEL, outline=OUTL, width=2 * SS)
                if k2 == 1:
                    d.rectangle([hx - hw / 2 + 2, top + 8 * u, hx + hw / 2 - 2, top + 14 * u - 2], fill=(170, 170, 170))
                    r = random.Random(9)
                    for _ in range(16):
                        x = r.uniform(hx - hw, hx + hw); y = r.uniform(top + 9 * u, top + 18 * u)
                        d.ellipse([x, y, x + .7 * u, y + .7 * u], fill=(150, 150, 150))
                if k2 == 2:
                    for s2 in range(6):
                        y = top + 8.5 * u + s2 * u
                        d.line([(hx - hw / 2 + 3, y), (hx + hw / 2 - 3, y - .6 * u)], fill=(225, 180, 20), width=int(.5 * u))
                label(d, hx, top + 15 * u, ["normal", "erased", "re-coloured"][k2], size=14)
            lab = ("REN'S HAND FADE", "fade -> grey dust -> crayon fix")
        label(d, cx, y0 + th - 100 * SS, lab[0], lab[1], size=22)
    save(img, "props.jpg")

def giant_stages():
    W, H = 1500 * SS, 900 * SS
    img, d = bg(W, H, (28, 34, 70), (60, 70, 110));
    f = font(40); t = "The Giant - faces and erase stages"; d.text(((W - d.textlength(t, font=f)) / 2, 26 * SS), t, fill=WHITE, font=f)
    for k, (emo, er, lab) in enumerate([("smile", 0, "climbs out (scary grin)"), ("angry", 1, "roars - fingers erased"), ("sad", 2, "arm gone - kneels"), ("happy", 3, "bodyguard (ending)")]):
        cx = W * (k + .5) / 4; gy = H - 130 * SS
        giant(d, cx, gy, 26 * SS, emo, er)
        f2 = font(20); d.text((cx - d.textlength(lab, font=f2) / 2, gy + 30 * SS), lab, fill=WHITE, font=f2)
    save(img, "giant_stages.jpg")

def backpack_sheet():
    W, H = 900*SS, 640*SS
    img, d = bg(W, H); title(d, W, "Ren's backpack")
    backpack(d, W*.3, H*.5, 15*SS)
    # on Ren (back view)
    gy = H-70*SS; cx = W*.74; S=70*SS
    r6(d, cx, gy, S, dict(REN, face="none"), "smile")
    d.rounded_rectangle([cx-S*.85, gy-4*S+S*.1, cx+S*.85, gy-2*S+S*.25], radius=int(S*.35), fill=(205,45,45), outline=OUTL, width=3*SS)
    d.rounded_rectangle([cx-S*.6, gy-3.05*S, cx+S*.6, gy-2.05*S], radius=int(S*.2), fill=(35,50,105), outline=OUTL, width=2*SS)
    label(d, W*.3, H-60*SS, "front", size=20); label(d, cx, H-50*SS, "worn (from behind)", size=20)
    save(img, "backpack.jpg")

if __name__ == "__main__":
    backpack_sheet()
    cast_sheet(); face_chart(); props_sheet(); giant_stages()
