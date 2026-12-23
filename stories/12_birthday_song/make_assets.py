"""Story 12 pictures for props and signs -> assets/ (PIL, handwriting fonts from shared/fonts, all OFL). Run from the repo root."""
import math
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

A = 'stories/12_birthday_song/assets/'
F = lambda n, s: ImageFont.truetype(f'shared/fonts/{n}.ttf', s)
R = random.Random(12)


def growth():
    """Ren's height chart: 8, 9, 10, 11 ... and then the same mark, again and again"""
    w, h = 360, 1500
    im = Image.new('RGB', (w, h), (232, 196, 138))
    d = ImageDraw.Draw(im)
    for k in range(40):
        x = R.randint(0, w)
        d.line([(x, 0), (x + R.randint(-14, 14), h)], fill=(220, 182, 122), width=R.randint(2, 7))
    for k in range(51):
        d.line([(0, 20 + k * 29), (70 if k % 5 == 0 else 36, 20 + k * 29)], fill=(90, 60, 36), width=5)
    for n, y in ((8, 1180), (9, 960), (10, 740)):
        d.line([(90, y), (250, y)], fill=(40, 90, 170), width=9), ink(im, (300, y - 4), str(n), F('gochi-hand', 96), (40, 90, 170))
    for k in range(26):                                                                    # seventy years of being eleven
        d.line([(84 + R.randint(-8, 8), 508 + R.randint(-13, 13)), (262 + R.randint(-8, 8), 508 + R.randint(-13, 13))], fill=(206, 40, 50), width=5)
    for k, (x, y) in enumerate(((300, 506), (150, 440), (240, 420), (320, 400), (130, 372), (214, 350), (296, 330), (150, 296), (240, 274), (320, 250), (130, 222), (216, 200), (300, 176), (150, 150), (236, 124), (316, 100), (140, 74), (226, 50))):
        ink(im, (x, y), '11', F('gochi-hand', 82 if k == 0 else 58), (206, 40, 50), R.randint(-12, 12))
    im.save(A + 'growth.png')


def paper(w, h, c, age=1.0, seed=1):
    """old paper: soft blotches, brown edges, fold lines"""
    r = random.Random(seed)
    im = Image.new('RGB', (w, h), c)
    n = Image.new('L', (w // 16, h // 16))
    n.putdata([r.randint(90, 165) for _ in range((w // 16) * (h // 16))])
    n = n.resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(14))
    im = Image.blend(im, ImageChops.multiply(im, Image.merge('RGB', (n.point(lambda v: min(255, int(v * 1.75))), n.point(lambda v: min(255, int(v * 1.62))), n.point(lambda v: min(255, int(v * 1.36)))))), 0.5 * age)
    e = Image.new('L', (w, h), 255)
    d = ImageDraw.Draw(e)
    d.rectangle([w * .03, h * .025, w * .97, h * .975], fill=0)
    e = e.filter(ImageFilter.GaussianBlur(w * .035)).point(lambda v: int(v * .55 * age))
    im.paste((132, 84, 34), (0, 0), e)
    return im


def ink(im, xy, text, font, fill, rot=0, anchor='mm'):
    """text at any angle"""
    l = Image.new('L', im.size, 0)
    ImageDraw.Draw(l).text(xy, text, font=font, fill=255, anchor=anchor)
    if rot:
        l = l.rotate(rot, center=xy, resample=Image.BICUBIC)
    im.paste(fill, (0, 0), l)


def promise(signed=True):
    w, h = 1000, 1300
    im = paper(w, h, (240, 214, 142), 1.0 if signed else 0.25, 4)
    d = ImageDraw.Draw(im)
    for y in (h // 3, 2 * h // 3):                                                        # fold lines
        d.line([(20, y), (w - 20, y)], fill=(196, 160, 92), width=5), d.line([(20, y + 5), (w - 20, y + 5)], fill=(252, 236, 186), width=4)
    d.line([(w // 2, 20), (w // 2, h - 20)], fill=(200, 166, 98), width=4)
    ink(im, (500, 150), 'We promise to', F('gochi-hand', 150), (44, 34, 60), 1)
    ink(im, (500, 300), 'NEVER sing', F('gochi-hand', 172), (188, 30, 36), -1)
    ink(im, (500, 445), 'to Ren.', F('gochi-hand', 160), (44, 34, 60), 1)
    d.line([(300, 372), (706, 366)], fill=(188, 30, 36), width=9), d.line([(330, 386), (690, 382)], fill=(188, 30, 36), width=6)
    if signed:
        ink(im, (300, 610), 'OTIS', F('gochi-hand', 190), (30, 70, 170), 7)
        d.line([(120, 716), (482, 678)], fill=(30, 70, 170), width=8)
        for (x, y, t, f, s, c, a) in ((690, 600, 'Mrs. Duffy', 'dancing-script', 92, (40, 40, 48), 3), (720, 716, 'Mom', 'pacifico', 82, (150, 30, 70), -3), (260, 812, 'The Millers', 'indie-flower', 84, (30, 90, 70), 2),
                                      (712, 826, 'Mr. Webb', 'homemade-apple', 62, (40, 40, 48), 2), (280, 930, 'J. Harper', 'caveat', 104, (50, 50, 110), -2), (720, 940, 'The Novaks', 'caveat', 102, (90, 50, 30), 3),
                                      (262, 1046, 'Rosa + Sal', 'indie-flower', 80, (120, 40, 100), 3), (726, 1050, 'Walt', 'pacifico', 72, (40, 40, 48), -4), (300, 1160, 'The Lopezes', 'dancing-script', 84, (30, 60, 120), 1), (730, 1164, 'Ada Finch', 'homemade-apple', 58, (60, 40, 40), 0)):
            ink(im, (x, y), t, F(f, s), c, a)
    else:
        for k in range(6):
            d.line([(110, 680 + k * 100), (890, 680 + k * 100)], fill=(190, 160, 110), width=4)
    im.save(A + ('promise.png' if signed else 'promise_blank.png'))


def calendar():
    w, h = 900, 900
    im = Image.new('RGB', (w, h), (252, 250, 244))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, 170], fill=(214, 60, 70))
    d.text((w // 2, 88), 'JUNE', font=F('oswald', 130), fill=(255, 255, 255), anchor='mm')
    for k, t in enumerate('SMTWTFS'):
        d.text((78 + k * 124, 214), t, font=F('oswald', 50), fill=(214, 60, 70), anchor='mm')
    for k in range(30):
        c, r = (k + 1) % 7, (k + 1) // 7
        x, y = 78 + c * 124, 306 + r * 122
        d.rectangle([x - 58, y - 58, x + 58, y + 58], outline=(214, 208, 196), width=3)
        d.text((x, y), str(k + 1), font=F('oswald', 56), fill=(60, 60, 70), anchor='mm')
        if k + 1 == 10:
            for q in range(3):
                d.ellipse([x - 66 + q * 3, y - 60 - q * 3, x + 66 + q * 4, y + 58 + q * 2], outline=(220, 20, 40), width=8)
        elif k + 1 < 10:
            d.line([(x - 40, y - 40), (x + 40, y + 40)], fill=(90, 90, 100), width=6), d.line([(x + 40, y - 40), (x - 40, y + 40)], fill=(90, 90, 100), width=6)
    ink(im, (640, 800), 'SHHH!', F('gochi-hand', 150), (220, 20, 40), 7)
    d.line([(470, 806), (300, 700), (250, 560), (330, 480), (404, 480)], fill=(220, 20, 40), width=7), d.polygon([(420, 470), (384, 462), (394, 500)], fill=(220, 20, 40))
    im.save(A + 'calendar.png')
    pic = Image.new('RGB', (900, 620), (120, 190, 235))                                       # the picture above it: a robin on a garden fence
    d = ImageDraw.Draw(pic)
    for x, y, s in ((150, 110, 70), (230, 90, 90), (320, 120, 66), (640, 170, 60), (710, 150, 80), (780, 176, 56)):
        d.ellipse([x - s, y - s * .6, x + s, y + s * .6], fill=(255, 255, 255))
    d.rectangle([0, 400, 900, 620], fill=(112, 176, 84))
    r = random.Random(3)
    for _ in range(170):
        x, y, c = r.randint(0, 900), r.randint(410, 620), r.choice([(240, 90, 120), (255, 214, 80), (255, 255, 255), (170, 110, 220)])
        d.line([(x, y), (x, y + 22)], fill=(60, 120, 50), width=4)
        for a in range(5):
            q = a * 1.257
            d.ellipse([x + math.cos(q) * 9 - 7, y + math.sin(q) * 9 - 7, x + math.cos(q) * 9 + 7, y + math.sin(q) * 9 + 7], fill=c)
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(255, 190, 40))
    for x in range(30, 900, 120):
        d.polygon([(x, 560), (x, 330), (x + 35, 290), (x + 70, 330), (x + 70, 560)], fill=(250, 248, 240), outline=(206, 200, 188))
    d.rectangle([0, 380, 900, 410], fill=(244, 240, 230)), d.rectangle([0, 480, 900, 510], fill=(244, 240, 230))
    d.polygon([(330, 250), (170, 300), (190, 330), (350, 290)], fill=(96, 70, 50))
    d.ellipse([310, 150, 530, 330], fill=(110, 82, 60)), d.ellipse([380, 180, 532, 326], fill=(232, 96, 50)), d.ellipse([420, 90, 540, 210], fill=(110, 82, 60)), d.ellipse([470, 130, 545, 215], fill=(232, 96, 50))
    d.polygon([(532, 138), (590, 156), (532, 172)], fill=(240, 180, 60)), d.ellipse([488, 124, 508, 144], fill=(20, 16, 16)), d.ellipse([494, 127, 501, 134], fill=(255, 255, 255))
    d.line([(410, 325), (405, 372)], fill=(80, 60, 40), width=8), d.line([(450, 325), (455, 372)], fill=(80, 60, 40), width=8)
    pic.save(A + 'calendar_pic.png')


def label(name, w, h, bg, items, border=None):
    im = Image.new('RGB', (w, h), bg)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle([w * .03, h * .03, w * .97, h * .97], outline=border, width=max(4, w // 60))
    for x, y, t, f, s, c in items:
        d.text((x * w, y * h), t, font=F(f, s), fill=c, anchor='mm')
    im.save(A + name)
    return im


def cherry(d, x, y, s):
    d.line([(x - s * .5, y), (x, y - s * 1.6)], fill=(80, 140, 60), width=int(s * .16)), d.line([(x + s * .5, y), (x, y - s * 1.6)], fill=(80, 140, 60), width=int(s * .16))
    for q in (-.55, .55):
        d.ellipse([x + q * s - s * .5, y - s * .3, x + q * s + s * .5, y + s * .7], fill=(206, 24, 48)), d.ellipse([x + q * s - s * .25, y - s * .12, x + q * s - s * .02, y + s * .12], fill=(255, 170, 180))


def syrup():
    im = label('syrup.png', 700, 760, (252, 244, 224), [(.5, .17, "MOM'S BEST", 'pacifico', 82, (150, 26, 44)), (.5, .38, 'COUGH', 'oswald', 168, (150, 26, 44)), (.5, .59, 'SYRUP', 'oswald', 168, (150, 26, 44))], (150, 26, 44))
    cherry(ImageDraw.Draw(im), 350, 634, 46)
    im.save(A + 'syrup.png')


def bill():
    w, h = 1200, 520
    im = Image.new('RGB', (w, h), (196, 216, 178))
    d = ImageDraw.Draw(im)
    for k in range(0, 60):                                                                # engraved waves
        d.line([(x, 40 + k * 8 + math.sin(x * .02 + k * .5) * 7) for x in range(40, w - 40, 8)], fill=(176, 200, 156), width=2)
    d.rectangle([24, 24, w - 24, h - 24], outline=(56, 104, 66), width=12), d.rectangle([48, 48, w - 48, h - 48], outline=(56, 104, 66), width=4)
    d.ellipse([430, 70, 770, 450], fill=(214, 230, 198), outline=(56, 104, 66), width=9)
    d.rounded_rectangle([525, 150, 675, 290], 40, fill=(120, 156, 118), outline=(40, 84, 50), width=6)            # a blocky portrait
    d.ellipse([560, 195, 582, 225], fill=(30, 60, 38)), d.ellipse([618, 195, 640, 225], fill=(30, 60, 38)), d.arc([570, 215, 630, 262], 20, 160, fill=(30, 60, 38), width=6)
    d.rectangle([470, 295, 730, 400], fill=(92, 134, 94), outline=(40, 84, 50), width=6)
    for x, y in ((140, 130), (w - 140, 130), (140, h - 130), (w - 140, h - 130)):
        d.text((x, y), '5', font=F('oswald', 150), fill=(46, 94, 56), anchor='mm')
    d.text((300, 260), 'FIVE', font=F('oswald', 88), fill=(46, 94, 56), anchor='mm'), d.text((900, 260), 'ROBUCKS'[:0] + 'DOLLARS', font=F('oswald', 72), fill=(46, 94, 56), anchor='mm')
    im.save(A + 'bill5.png')


def glow_room(name, seed, wall):
    """what you see through a window at dusk: a lamp-lit room"""
    im = Image.new('RGB', (420, 460), wall)
    d = ImageDraw.Draw(im)
    r = random.Random(seed)
    for x in range(0, 420, 34):
        d.line([(x, 0), (x, 330)], fill=tuple(int(c * .95) for c in wall), width=12)
    d.rectangle([0, 330, 420, 460], fill=(150, 96, 58)), d.rectangle([0, 322, 420, 336], fill=(250, 240, 220))
    d.rectangle([40, 60, 170, 160], fill=(110, 70, 44)), d.rectangle([52, 72, 158, 148], fill=r.choice([(120, 176, 200), (200, 150, 110), (140, 180, 120)]))
    d.rounded_rectangle([20, 270, 220, 390], 26, fill=r.choice([(180, 70, 70), (70, 120, 150), (110, 140, 80)])), d.rounded_rectangle([6, 310, 46, 400], 16, fill=(90, 50, 46))
    d.rectangle([318, 190, 326, 380], fill=(70, 50, 40)), d.polygon([(280, 196), (364, 196), (344, 130), (300, 130)], fill=(255, 236, 170))
    g = Image.new('L', im.size, 0)
    ImageDraw.Draw(g).ellipse([190, 40, 454, 300], fill=170)
    im.paste((255, 226, 150), (0, 0), g.filter(ImageFilter.GaussianBlur(50)))
    im.save(A + name)


def truck():
    w, h = 1300, 420
    im = Image.new('RGB', (w, h), (255, 250, 240))
    d = ImageDraw.Draw(im)
    for k in range(30):
        x, y = R.randint(20, w - 20), R.choice([R.randint(12, 60), R.randint(h - 60, h - 12)])
        q = R.random() * 3.14
        d.line([(x, y), (x + math.cos(q) * 34, y + math.sin(q) * 34)], fill=R.choice([(250, 90, 130), (90, 180, 250), (255, 200, 60), (120, 210, 130)]), width=11)
    d.text((w // 2, h // 2), 'Mr. Drippy', font=F('pacifico', 220), fill=(236, 70, 120), anchor='mm', stroke_width=5, stroke_fill=(120, 24, 60))
    im.save(A + 'truck.png')
    w, h = 420, 640
    im = Image.new('RGB', (w, h), (70, 190, 200))
    d = ImageDraw.Draw(im)
    d.text((w // 2, 54), 'MENU', font=F('oswald', 76), fill=(255, 255, 255), anchor='mm')
    for k, (c, n, p) in enumerate((((255, 150, 180), 'BERRY', '1.00'), ((250, 236, 200), 'VANILLA', '1.00'), ((120, 76, 50), 'CHOCO', '1.50'), ((150, 220, 160), 'MINT', '1.50'))):
        y = 170 + k * 130
        d.polygon([(44, y + 4), (104, y + 4), (74, y + 58)], fill=(220, 164, 90)), d.ellipse([36, y - 44, 112, y + 24], fill=c)
        d.text((134, y), n, font=F('oswald', 50), fill=(255, 255, 255), anchor='lm'), d.text((406, y), p, font=F('oswald', 40), fill=(255, 236, 130), anchor='rm')
    im.save(A + 'menu.png')


def board():
    """the bus station's departures board"""
    w, h = 1500, 620
    im = Image.new('RGB', (w, h), (18, 20, 26))
    d = ImageDraw.Draw(im)
    d.text((40, 58), 'DEPARTURES', font=F('oswald', 84), fill=(255, 206, 60), anchor='lm'), d.text((w - 40, 58), '4:52', font=F('oswald', 84), fill=(255, 255, 255), anchor='rm')
    for k, (t, to, g, st, c) in enumerate((('5:00', 'SUNNY BAY', '1', 'BOARDING', (110, 230, 120)), ('5:20', 'PINE HILL', '3', 'ON TIME', (230, 230, 236)), ('5:45', 'NORTH CITY', '2', 'ON TIME', (230, 230, 236)), ('6:10', 'OLD HARBOR', '4', 'LATE', (255, 100, 90)))):
        y = 172 + k * 118
        d.rectangle([24, y - 50, w - 24, y + 50], fill=(30, 33, 42))
        for x, s, col, an in ((48, t, (255, 206, 60), 'lm'), (260, to, (255, 255, 255), 'lm'), (890, g, (255, 206, 60), 'mm'), (w - 48, st, c, 'rm')):
            d.text((x, y), s, font=F('oswald', 74), fill=col, anchor=an)
        d.line([(24, y), (w - 24, y)], fill=(18, 20, 26), width=3)
    im.save(A + 'departures.png')


def posters():
    im = Image.new('RGB', (1600, 640), (36, 84, 66))                                        # Miss Bell's blackboard: chalk birthday
    d = ImageDraw.Draw(im)
    for _ in range(26):
        x, y = R.randint(0, 1600), R.randint(0, 640)
        d.ellipse([x - 90, y - 20, x + 90, y + 20], fill=(40, 90, 72))
    im = im.filter(ImageFilter.GaussianBlur(9))
    ink(im, (800, 120), 'Happy 29th', F('gochi-hand', 150), (255, 246, 230), 2), ink(im, (800, 262), 'Miss Bell!', F('gochi-hand', 150), (255, 180, 205), -1), ink(im, (800, 400), '(again)', F('gochi-hand', 104), (255, 230, 130), 1)
    d = ImageDraw.Draw(im)
    ink(im, (240, 190), '2 + 2 = 4', F('gochi-hand', 80), (200, 226, 214), -3), ink(im, (1340, 150), 'no singing', F('gochi-hand', 84), (255, 200, 200), 4), ink(im, (1340, 240), 'please!', F('gochi-hand', 84), (255, 200, 200), 4)
    for x, c in ((420, (255, 180, 205)), (560, (170, 220, 255)), (1040, (255, 230, 130)), (1180, (190, 240, 180))):
        d.ellipse([x - 40, 470, x + 40, 566], outline=c, width=7), d.line([(x, 566), (x - 10, 600), (x + 8, 632)], fill=c, width=5)
    im.save(A + 'chalk.png')
    im = Image.new('RGB', (600, 800), (250, 90, 150))                                      # her 1985 poster
    d = ImageDraw.Draw(im)
    for k in range(9):
        d.line([(0, 470 + k * k * 4.4), (600, 470 + k * k * 4.4)], fill=(80, 240, 240), width=4)
    for k in range(-8, 9):
        d.line([(300 + k * 22, 470), (300 + k * 130, 800)], fill=(80, 240, 240), width=4)
    d.pieslice([140, 200, 460, 520], 180, 360, fill=(255, 220, 80))
    for k in range(4):
        d.rectangle([120, 290 + k * 34, 480, 298 + k * 36], fill=(250, 90, 150))
    d.text((300, 110), '1985', font=F('oswald', 190), fill=(255, 255, 255), anchor='mm', stroke_width=6, stroke_fill=(90, 30, 140))
    d.text((300, 720), 'FOREVER!', font=F('pacifico', 88), fill=(255, 236, 90), anchor='mm', stroke_width=5, stroke_fill=(90, 30, 140))
    im.save(A + 'poster85.png')
    im = Image.new('RGB', (600, 780), (40, 60, 130))                                       # Ren's old rocket poster
    d = ImageDraw.Draw(im)
    for _ in range(60):
        x, y, s = R.randint(0, 600), R.randint(0, 780), R.choice([2, 3, 5])
        d.ellipse([x - s, y - s, x + s, y + s], fill=(255, 250, 220))
    d.ellipse([360, 60, 560, 260], fill=(250, 226, 160)), d.ellipse([410, 110, 450, 150], fill=(226, 196, 130)), d.ellipse([480, 170, 520, 206], fill=(226, 196, 130))
    d.polygon([(300, 210), (370, 360), (370, 560), (230, 560), (230, 360)], fill=(240, 240, 236)), d.polygon([(300, 210), (370, 360), (230, 360)], fill=(220, 60, 60)), d.ellipse([268, 390, 332, 454], fill=(110, 190, 230), outline=(60, 60, 80), width=8)
    d.polygon([(230, 460), (170, 590), (230, 560)], fill=(220, 60, 60)), d.polygon([(370, 460), (430, 590), (370, 560)], fill=(220, 60, 60)), d.polygon([(250, 562), (350, 562), (300, 690)], fill=(255, 180, 50)), d.polygon([(272, 562), (328, 562), (300, 640)], fill=(255, 240, 150))
    d.text((300, 740), 'TO THE MOON', font=F('oswald', 72), fill=(255, 226, 120), anchor='mm')
    im.save(A + 'poster_moon.png')
    label('street_sign.png', 900, 240, (30, 110, 80), [(.5, .48, 'HUSH LANE', 'oswald', 150, (255, 255, 255))], (255, 255, 255))
    label('doctor.png', 700, 460, (246, 240, 226), [(.5, .3, 'DR. OTIS', 'oswald', 110, (60, 40, 30)), (.5, .66, 'M.D.', 'oswald', 110, (150, 104, 40))], (150, 104, 40))


if __name__ == '__main__':
    promise(), promise(False), calendar(), syrup(), bill(), truck(), board(), posters(), growth()
    for k, c in enumerate(((250, 214, 150), (236, 196, 160), (222, 206, 150))):
        glow_room(f'room{k + 1}.png', k, c)
    print('assets done')
