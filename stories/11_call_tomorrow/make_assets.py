"""Story 11 pictures: phone screens, the tablet's doorbell-camera app, bus sign, posters. Run from the repo root.
The doorbell video frames and the family photo are rendered from the 3D scene (photos_from_renders.py), then framed here if present."""
import glob
import math
import os
import random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

D = 'stories/11_call_tomorrow/assets'
FD = [os.path.dirname(p) for p in glob.glob('/usr/share/fonts/**/Inter-Bold.otf', recursive=True)][0]
f = lambda s, w='SemiBold': ImageFont.truetype(f'{FD}/Inter-{w}.otf', s)
W, H = 512, 1066
WHITE, GREY = (255, 255, 255), (170, 176, 190)


def grad(w, h, a, b, c=None):
    im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im)
    for y in range(h):
        k = y / h
        p, q, k2 = (a, b, k) if c is None else ((a, b, k * 2) if k < 0.5 else (b, c, k * 2 - 1))
        d.line([(0, y), (w, y)], fill=tuple(int(p[i] + (q[i] - p[i]) * k2) for i in range(3)))
    return im


def finish(im, name, r=64):
    """rounded glass corners on the black bezel + the camera hole"""
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([4, 4, im.width - 5, im.height - 5], r, fill=255)
    out = Image.new('RGB', im.size, (6, 6, 8)); out.paste(im, (0, 0), m)
    if im.height > im.width:
        ImageDraw.Draw(out).rounded_rectangle([im.width / 2 - 58, 20, im.width / 2 + 58, 50], 15, fill=(0, 0, 0))
    out.save(f'{D}/{name}.png')


def status(d, t, col=WHITE, w=W):
    d.text((52, 22), t, font=f(27), fill=col)
    for k in range(4):
        d.rounded_rectangle([w - 138 + k * 9, 44 - 6 - k * 5, w - 132 + k * 9, 46], 2, fill=col)
    d.rounded_rectangle([w - 90, 26, w - 46, 46], 6, outline=col, width=3); d.rectangle([w - 85, 31, w - 60, 41], fill=col); d.rectangle([w - 44, 32, w - 41, 40], fill=col)


def handset(d, x, y, s, rot=0, col=WHITE):
    im = Image.new('RGBA', (int(s * 3), int(s * 3)), (0, 0, 0, 0)); g = ImageDraw.Draw(im); c = s * 1.5
    g.arc([c - s, c - s * 0.55, c + s, c + s * 1.45], 200, 340, fill=col, width=int(s * 0.42))
    for q in (-1, 1):
        g.rounded_rectangle([c + q * s * 0.78 - s * 0.32, c - s * 0.2, c + q * s * 0.78 + s * 0.32, c + s * 0.36], s * 0.12, fill=col)
    im = im.rotate(rot, resample=Image.BICUBIC); d._image.paste(im, (int(x - c), int(y - c)), im)


def button(d, x, y, r, col, rot, label=None):
    d.ellipse([x - r, y - r, x + r, y + r], fill=col); handset(d, x, y, r * 0.62, rot)
    if label:
        d.text((x, y + r + 28), label, font=f(25, 'Medium'), fill=WHITE, anchor='mm')


def eerie():
    im = grad(W, H, (16, 10, 44), (66, 18, 78), (10, 8, 26))
    glow = Image.new('RGB', (W, H)); g = ImageDraw.Draw(glow)
    for k in range(6):
        r = 230 - k * 26
        g.ellipse([W / 2 - r, 520 - r, W / 2 + r, 520 + r], outline=(150 - k * 6, 70, 190), width=4)
    from PIL import ImageChops
    return ImageChops.add(im, glow.filter(ImageFilter.GaussianBlur(3)))


def call_tomorrow(clock, name):
    im = eerie(); d = ImageDraw.Draw(im); status(d, clock)
    d.text((W / 2, 140), 'Unknown Caller:', font=f(46, 'Medium'), fill=(226, 214, 246), anchor='mm')
    d.text((W / 2, 222), 'Tomorrow', font=f(86, 'Black'), fill=WHITE, anchor='mm')
    d.text((W / 2, 292), 'incoming call…', font=f(28, 'Medium'), fill=(190, 170, 220), anchor='mm')
    d.ellipse([W / 2 - 118, 402, W / 2 + 118, 638], fill=(36, 18, 62), outline=(196, 130, 240), width=6)
    d.text((W / 2, 520), '?', font=f(170, 'Black'), fill=(214, 170, 255), anchor='mm')
    button(d, 128, 880, 66, (236, 60, 66), 135, 'Decline'); button(d, W - 128, 880, 66, (52, 199, 89), -45, 'Answer')
    finish(im, name)


def on_call(title, sub, name, eer=True, ended=False):
    im = eerie() if eer else grad(W, H, (50, 70, 110), (28, 36, 64)); d = ImageDraw.Draw(im); status(d, '12:00' if eer else '9:03')
    d.text((W / 2, 150), title, font=f(62, 'Bold'), fill=WHITE, anchor='mm')
    d.text((W / 2, 222), sub, font=f(36, 'Medium'), fill=(255, 110, 110) if ended else (200, 210, 235), anchor='mm')
    if not ended:
        R = random.Random(4)
        for k in range(31):
            h = 14 + abs(math.sin(k * 0.55)) * 96 * R.uniform(0.5, 1)
            d.rounded_rectangle([56 + k * 13, 430 - h, 63 + k * 13, 430 + h], 3, fill=(240, 90, 110) if eer else (140, 220, 170))
    for k, lab in enumerate(('mute', 'keypad', 'speaker')):
        x = 116 + k * 140
        on = lab == 'speaker'
        d.ellipse([x - 50, 660, x + 50, 760], fill=WHITE if on else (90, 84, 120)); c = (40, 30, 70) if on else WHITE
        if lab == 'mute':
            d.rounded_rectangle([x - 11, 684, x + 11, 722], 11, fill=c); d.arc([x - 20, 698, x + 20, 734], 0, 180, fill=c, width=5); d.line([x, 734, x, 744], fill=c, width=5); d.line([x - 26, 684, x + 26, 738], fill=c, width=5)
        elif lab == 'keypad':
            for i in range(9):
                d.ellipse([x - 24 + i % 3 * 19, 686 + i // 3 * 19, x - 14 + i % 3 * 19, 696 + i // 3 * 19], fill=c)
        else:
            d.polygon([(x - 28, 700), (x - 14, 700), (x + 2, 686), (x + 2, 734), (x - 14, 720), (x - 28, 720)], fill=c)
            for q in (12, 22):
                d.arc([x - q + 4, 710 - q, x + q + 4, 710 + q], -50, 50, fill=c, width=5)
        d.text((x, 786), lab, font=f(24, 'Medium'), fill=WHITE, anchor='mm')
    button(d, W / 2, 920, 62, (110, 110, 120) if ended else (236, 60, 66), 135)
    finish(im, name)


def wrap(d, text, font, w):
    out, cur = [], ''
    for q in text.split():
        if d.textlength((cur + ' ' + q).strip(), font=font) > w:
            out.append(cur); cur = q
        else:
            cur = (cur + ' ' + q).strip()
    return out + [cur]


def chat(clock, msgs, name, foot=None):
    im = Image.new('RGB', (W, H), (246, 247, 251)); d = ImageDraw.Draw(im); status(d, clock, (20, 20, 26))
    d.rectangle([0, 60, W, 196], fill=(255, 255, 255)); d.line([0, 196, W, 196], fill=(216, 218, 226), width=2)
    d.line([(48, 116), (32, 132), (48, 148)], fill=(40, 120, 246), width=6)
    d.ellipse([W / 2 - 36, 72, W / 2 + 36, 144], fill=(196, 160, 224)); d.text((W / 2, 108), 'M', font=f(42, 'Bold'), fill=WHITE, anchor='mm')
    d.text((W / 2, 170), 'Mom', font=f(29, 'Bold'), fill=(20, 20, 26), anchor='mm')
    y = 236
    for who, text, t in msgs:
        fn = f(40, 'Medium'); ls = wrap(d, text, fn, 340); w = max(d.textlength(q, font=fn) for q in ls) + 52; h = len(ls) * 50 + 34
        if t:
            d.text((W / 2, y + 10), t, font=f(22, 'Medium'), fill=(140, 144, 156), anchor='mm'); y += 40
        x = 26 if who == 'mom' else W - 26 - w
        d.rounded_rectangle([x, y, x + w, y + h], 34, fill=(226, 228, 236) if who == 'mom' else (40, 124, 250))
        for i, q in enumerate(ls):
            d.text((x + 26, y + 15 + i * 50), q, font=fn, fill=(20, 20, 26) if who == 'mom' else WHITE)
        y += h + 14
        if who == 'mom' and 'Pancakes' in text:      # her heart
            for dx in (0, 24):
                d.ellipse([x + w - 46 + dx, y - 34, x + w - 18 + dx, y - 6], fill=(240, 70, 100))
            d.polygon([(x + w - 45, y - 14), (x + w + 5, y - 14), (x + w - 20, y + 14)], fill=(240, 70, 100)); y += 20
    if foot:
        d.text((W - 34, y + 12), foot, font=f(24, 'Medium'), fill=(140, 144, 156), anchor='rm')
    d.rounded_rectangle([26, 972, W - 26, 1034], 31, fill=WHITE, outline=(206, 210, 220), width=3)
    d.text((56, 1003), 'Message', font=f(28, 'Regular'), fill=(166, 170, 180), anchor='lm')
    finish(im, name)


def lock(name, clock='11:59'):
    im = grad(W, H, (28, 60, 130), (110, 90, 170), (240, 150, 130)); d = ImageDraw.Draw(im); status(d, '')
    d.text((W / 2, 292), clock, font=f(150, 'Bold'), fill=WHITE, anchor='mm')
    d.rounded_rectangle([34, 440, W - 34, 570], 32, fill=(236, 238, 246)); d.rounded_rectangle([56, 466, 134, 544], 20, fill=(240, 90, 150))
    d.rectangle([76, 500, 114, 530], fill=WHITE); d.rectangle([92, 482, 98, 500], fill=(255, 230, 120))
    d.text((156, 472), 'Calendar', font=f(24, 'Medium'), fill=(110, 114, 126)); d.text((156, 504), 'My 12th birthday!', font=f(33, 'Bold'), fill=(20, 20, 26))
    d.rounded_rectangle([W / 2 - 80, 1030, W / 2 + 80, 1038], 4, fill=WHITE)
    finish(im, name)


# ---- the tablet's doorbell app (landscape); the video frames are 3D renders
TW, TH = 1024, 700


def doorbell(frame, clock, name, note=None):
    im = Image.new('RGB', (TW, TH), (14, 16, 22)); src = f'{D}/cam_{frame}.jpg'
    vid = Image.open(src).convert('RGB') if os.path.exists(src) else grad(960, 540, (30, 40, 60), (12, 16, 26))
    vid = vid.resize((TW, int(TW * vid.height / vid.width))); vy = 62 + (TH - 62 - vid.height) // 2
    im.paste(vid, (0, max(62, vy))); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, TW, 62], fill=(22, 26, 36)); d.text((28, 31), 'Front Door', font=f(33, 'Bold'), fill=WHITE, anchor='lm')
    d.rounded_rectangle([TW - 146, 13, TW - 24, 49], 10, fill=(226, 44, 52)); d.ellipse([TW - 132, 25, TW - 120, 37], fill=WHITE); d.text((TW - 72, 31), 'LIVE', font=f(25, 'Bold'), fill=WHITE, anchor='mm')
    d.text((28, TH - 34), clock, font=f(32, 'Bold'), fill=WHITE, anchor='lm', stroke_width=3, stroke_fill=(0, 0, 0))
    if note:
        d.rounded_rectangle([TW / 2 - 300, 86, TW / 2 + 300, 178], 26, fill=(246, 247, 251)); d.ellipse([TW / 2 - 280, 100, TW / 2 - 216, 164], fill=(40, 124, 250))
        d.ellipse([TW / 2 - 262, 118, TW / 2 - 234, 146], fill=WHITE); d.text((TW / 2 - 196, 118), 'Doorbell', font=f(24, 'Medium'), fill=(110, 114, 126), anchor='lm')
        d.text((TW / 2 - 196, 150), note, font=f(32, 'Bold'), fill=(20, 20, 26), anchor='lm')
    finish(im, name, 34)


def feed(clock, name, tag='LIVE', col=(226, 44, 52)):
    """the doorbell app's frame over the live 3D picture (transparent, 1080 x 1920): header, LIVE badge, clock, corner marks"""
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(300):
        d.line([(0, y), (1080, y)], fill=(8, 10, 16, int(210 * (1 - y / 300) ** 1.2)))
    d.text((64, 150), 'Front Door', font=f(62, 'Bold'), fill=WHITE, anchor='lm'); d.text((66, 212), clock, font=f(44, 'SemiBold'), fill=(214, 224, 240), anchor='lm')
    w = d.textlength(tag, font=f(42, 'Bold')) + 92
    d.rounded_rectangle([1016 - w, 116, 1016, 184], 18, fill=col); d.ellipse([1016 - w + 24, 138, 1016 - w + 48, 162], fill=WHITE); d.text((1016 - w + 62, 150), tag, font=f(42, 'Bold'), fill=WHITE, anchor='lm')
    for x, y, sx, sy in ((50, 300, 1, 1), (1030, 300, -1, 1), (50, 1860, 1, -1), (1030, 1860, -1, -1)):
        d.line([(x, y), (x + 80 * sx, y)], fill=(255, 255, 255, 200), width=7); d.line([(x, y), (x, y + 80 * sy)], fill=(255, 255, 255, 200), width=7)
    im.save(f'{D}/{name}.png')


def can_label():
    im = grad(1024, 256, (28, 90, 180), (16, 56, 130)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1024, 26], fill=(250, 210, 70)); d.rectangle([0, 230, 1024, 256], fill=(250, 210, 70))
    d.text((390, 128), 'TUNA', font=f(150, 'Black'), fill=WHITE, anchor='mm')
    d.ellipse([660, 70, 880, 186], fill=(200, 216, 232)); d.polygon([(860, 128), (950, 70), (950, 186)], fill=(200, 216, 232)); d.ellipse([700, 108, 720, 128], fill=(20, 30, 50))
    im.save(f'{D}/tuna.png')


def poster(name, bg, big, small, art):
    im = grad(480, 660, *bg); d = ImageDraw.Draw(im); art(d)
    d.text((240, 560), big, font=f(66, 'Black'), fill=WHITE, anchor='mm', stroke_width=5, stroke_fill=(20, 16, 34)); d.text((240, 620), small, font=f(28, 'Bold'), fill=WHITE, anchor='mm')
    im.save(f'{D}/{name}.png')


def art_space(d):
    R = random.Random(2)
    for _ in range(90):
        x, y, r = R.randint(0, 480), R.randint(0, 480), R.choice((1, 2, 3)); d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE)
    d.ellipse([130, 130, 350, 350], fill=(250, 170, 70)); d.ellipse([170, 160, 240, 230], fill=(255, 206, 130)); d.arc([50, 170, 430, 310], -20, 200, fill=(250, 226, 170), width=16)


def art_race(d):
    for k in range(9):
        d.polygon([(240, 260), (k * 60 - 20, 520), (k * 60 + 10, 520)], fill=(255, 220, 90))
    d.rounded_rectangle([90, 300, 390, 400], 40, fill=(226, 40, 50)); d.polygon([(150, 304), (200, 236), (300, 236), (340, 304)], fill=(40, 50, 70))
    for x in (150, 330):
        d.ellipse([x - 42, 362, x + 42, 446], fill=(18, 18, 22)); d.ellipse([x - 20, 384, x + 20, 424], fill=(200, 204, 212))


def art_game(d):
    for i in range(6):
        for j in range(6):
            if (i * 7 + j * 5) % 3 == 0:
                d.rectangle([60 + i * 60, 90 + j * 60, 114 + i * 60, 144 + j * 60], fill=[(90, 230, 160), (250, 90, 160), (90, 180, 255)][(i + j) % 3])


def monitor():
    im = grad(1024, 576, (30, 120, 210), (120, 200, 240)); d = ImageDraw.Draw(im)
    d.rectangle([0, 420, 1024, 576], fill=(80, 170, 80))
    for x, y, w in ((80, 330, 190), (380, 250, 170), (690, 320, 220)):
        d.rectangle([x, y, x + w, y + 34], fill=(120, 80, 50)); d.rectangle([x, y - 12, x + w, y + 4], fill=(90, 200, 90))
    for x, y in ((130, 270), (180, 270), (450, 190), (760, 260), (820, 260)):
        d.ellipse([x, y, x + 34, y + 34], fill=(255, 210, 60), outline=(200, 140, 20), width=4)
    d.rectangle([420, 356, 470, 420], fill=(240, 200, 60)); d.rectangle([424, 320, 466, 358], fill=(255, 224, 130)); d.rectangle([432, 332, 440, 342], fill=(20, 20, 20)); d.rectangle([452, 332, 460, 342], fill=(20, 20, 20))
    d.text((28, 22), 'SCORE 4200', font=f(44, 'Black'), fill=WHITE, stroke_width=4, stroke_fill=(20, 40, 80)); d.text((996, 22), 'LEVEL 12', font=f(44, 'Black'), fill=WHITE, anchor='ra', stroke_width=4, stroke_fill=(20, 40, 80))
    im.save(f'{D}/monitor.png')


def pancake_top():
    R = random.Random(9); im = Image.new('RGB', (512, 512), (224, 164, 86)); d = ImageDraw.Draw(im)
    for r, c in ((250, (214, 146, 66)), (225, (190, 112, 44)), (205, (176, 98, 36))):
        d.ellipse([256 - r, 256 - r, 256 + r, 256 + r], fill=c)
    for _ in range(500):
        a, q = R.random() * 6.28, R.random() ** 0.5 * 215; s = R.uniform(3, 16); x, y = 256 + math.cos(a) * q, 256 + math.sin(a) * q
        k = R.uniform(-18, 22); d.ellipse([x - s, y - s, x + s, y + s], fill=(int(178 + k), int(100 + k), int(38 + k * 0.6)))
    im.filter(ImageFilter.GaussianBlur(5)).save(f'{D}/pancake.png')


if __name__ == '__main__':
    call_tomorrow('12:00', 'ph_call'); call_tomorrow('9:21', 'ph_call_night')
    on_call('Tomorrow', '00:04', 'ph_talk'); on_call('Tomorrow', 'Call ended', 'ph_ended', ended=True)
    on_call('Mom', '00:06', 'ph_mom', eer=False)
    lock('ph_lock')
    chat('3:42', [('me', "Sleeping over at Milo's tonight!", 'Today 3:42 PM')], 'ph_sent', foot='Delivered')
    chat('9:02', [('me', "Sleeping over at Milo's tonight!", 'Today 3:42 PM'), ('mom', 'So glad you changed your mind, sweetie! Pancakes for dinner!', '9:02 PM')], 'ph_text')
    doorbell('empty', '9:00 PM', 'tab_beep', 'Someone is at your front door'); doorbell('walk', '9:00 PM', 'tab_walk'); doorbell('key', '9:01 PM', 'tab_key'); doorbell('smile', '9:01 PM', 'tab_smile')
    feed('9:00 PM', 'feed_live'); feed('9:01 PM', 'feed_live2'); feed('9:01 PM', 'feed_replay', 'REPLAY', (60, 110, 200))
    can_label(); monitor(); pancake_top()
    poster('poster_space', ((20, 14, 60), (90, 30, 120)), 'STAR RUN', 'THE LAST PLANET', art_space); poster('poster_race', ((250, 140, 50), (180, 40, 60)), 'TURBO', 'GRAND PRIX', art_race)
    poster('poster_game', ((24, 26, 50), (50, 40, 110)), 'BLOCKS', 'HIGH SCORE CLUB', art_game)
