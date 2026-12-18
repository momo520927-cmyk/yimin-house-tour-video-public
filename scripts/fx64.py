# -*- coding: utf-8 -*-
# 「字會動 64 式」幾個效果的 PIL 版（直接疊在影片幀上）：01 爆出、03 蓋章、20 拉霸、21 跳錶、50 斜砸下來、56 爆炸框
import math, random
from PIL import Image, ImageDraw, ImageFont

NOTO = r"C:\Windows\Fonts\NotoSansTC-VF.ttf"
ACCENT, MAIN, DARK, YEL = (255, 77, 46), (244, 245, 247), (20, 22, 27), (255, 212, 0)
_FC = {}
def font(size, weight=900):
    k = (size, weight)
    if k not in _FC:
        f = ImageFont.truetype(NOTO, size); f.set_variation_by_axes([weight]); _FC[k] = f
    return _FC[k]
def ease_out(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def ease_in(x): x = min(1, max(0, x)); return x ** 3
def back(x, o=1.15):  # 0→o→1 過衝回彈
    x = min(1, max(0, x))
    return o * ease_out(x / 0.7) if x < 0.7 else o - (o - 1) * ease_out((x - 0.7) / 0.3)
_TC = {}
def txt(word, size, fill=MAIN, stroke=DARK, sw=None):
    k = (word, size, fill, stroke, sw)
    if k not in _TC:
        f = font(size); sw_ = int(size * 0.09) if sw is None else sw
        l, t, r, b = f.getbbox(word, stroke_width=sw_)
        im = Image.new("RGBA", (r - l + 8, b - t + 8), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((4 - l, 4 - t), word, font=f, fill=fill, stroke_width=sw_, stroke_fill=stroke)
        _TC[k] = im
    return _TC[k]
def put(fr, im, cx, cy, s=1.0, rot=0.0, alpha=1.0):
    if s <= 0.01 or alpha <= 0.01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1: im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * alpha)))
    fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

# 01 爆出：0.4 秒放大帶回彈＋14 條強調色短線向外射出，停到 1.9 秒，0.3 秒縮小淡出（每詞 2.2 秒）
def burst(fr, word, a, cx, cy, size=200):
    if a < 0 or a > 2.2: return
    im = txt(word, size)
    if a < 0.4: s, al = back(a / 0.4), 1
    elif a < 1.9: s, al = 1, 1
    else: q = (a - 1.9) / 0.3; s, al = 1 - 0.4 * q, 1 - q
    if a < 0.5:
        q = a / 0.5; d = ImageDraw.Draw(fr); R = max(im.width, im.height) * 0.55
        for k in range(14):
            ang = 2 * math.pi * k / 14 + 0.2
            r0, L = R * (0.6 + 1.1 * ease_out(q)), R * 0.45 * (1 - q)
            x0, y0 = cx + r0 * math.cos(ang), cy + r0 * math.sin(ang) * 0.8
            x1, y1 = cx + (r0 + L) * math.cos(ang), cy + (r0 + L) * math.sin(ang) * 0.8
            d.line([(x0, y0), (x1, y1)], fill=ACCENT + (int(255 * (1 - q)),), width=12)
    put(fr, im, cx, cy, s, 0, al)

# 56 爆炸框：16 角尖刺框彈出、慢慢轉＋脈動，詞稍晚彈出、逆時針歪 5°
def star(fr, word, a, cx, cy, R=280, size=170):
    if a < 0: return
    s = back(a / 0.35) * (1 + 0.03 * math.sin(a * 6))
    pts = []
    for k in range(32):
        r = R if k % 2 == 0 else R * 0.72; ang = math.pi * k / 16 + math.radians(a * 20)
        pts.append((R * 1.1 + r * math.cos(ang), R * 1.1 + r * math.sin(ang)))
    st = Image.new("RGBA", (int(R * 2.2), int(R * 2.2)), (0, 0, 0, 0)); d = ImageDraw.Draw(st)
    d.polygon(pts, fill=ACCENT + (255,), outline=MAIN + (255,), width=10)
    put(fr, st, cx, cy, s)
    if a >= 0.15: put(fr, txt(word, size, fill=YEL, stroke=DARK, sw=18), cx, cy, back((a - 0.15) / 0.3), 5)

# 50 斜砸下來：綜藝字卡（亮色＋很粗深色外框），0.16 秒從右上以 240% 砸到中央，歪 7°，閃白＋震動 0.4 秒
def slam(fr, word, a, cx, cy, size=170):
    """回傳畫面震動位移 (dx, dy)，呼叫端自己平移整個畫面"""
    if a < 0: return 0, 0
    im = txt(word, size, fill=YEL, stroke=DARK, sw=22)
    if a < 0.16:
        q = ease_in(a / 0.16); put(fr, im, cx + 700 * (1 - q), cy - 700 * (1 - q), 2.4 - 1.4 * q, 7 * q)
        return 0, 0
    put(fr, im, cx, cy, 1, 7)
    b = a - 0.16
    if b < 0.12: fr.alpha_composite(Image.new("RGBA", fr.size, (255, 255, 255, int(200 * (1 - b / 0.12)))))
    if b < 0.4:
        k = 1 - b / 0.4; return int(24 * k * math.sin(b * 90)), int(16 * k * math.cos(b * 75))
    return 0, 0

# 03 蓋章：粗外框小圓角，-9°/5°/-4° 歪斜，0.14 秒從 260% 加速縮到 100%
def stamp_img(line1, line2, color):
    f1, f2 = font(78), font(48, 700)
    w = int(max(f1.getlength(line1), f2.getlength(line2))) + 80; h = 190
    im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, w + 10, h + 10], 22, fill=(255, 255, 255, 225), outline=color + (255,), width=12)
    d.text(((w + 20) / 2, 34), line1, font=f1, fill=color, anchor="ma"); d.text(((w + 20) / 2, 128), line2, font=f2, fill=DARK, anchor="ma")
    return im
def stamp(fr, im, a, cx, cy, rot):
    if a < 0: return
    put(fr, im, cx, cy, 2.6 - 1.6 * ease_in(a / 0.14), rot)

# 21 跳錶：每位數一格深色方塊，0~9 數字帶往上滾，越右邊轉越多圈、越晚停，約 2.5 秒停好
def odometer(fr, value, a, cx, cy, label="", unit="", cell=(130, 180)):
    if a < 0: return
    cw, ch = cell; f = font(140); fl = font(56, 800)
    digits = [c for c in value]; n = len(digits)
    tot = sum(cw * (0.45 if c == "." else 1) + 10 for c in digits)
    lw = fl.getlength(label) + 20 if label else 0; uw = fl.getlength(unit) + 20 if unit else 0
    W_ = int(lw + tot + uw + 20); im = Image.new("RGBA", (W_, ch + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x = 10
    if label: d.text((x, ch / 2 + 10), label, font=fl, fill=MAIN, anchor="lm", stroke_width=6, stroke_fill=DARK); x += lw
    k = 0
    for c in digits:
        if c == ".":
            d.text((x + cw * 0.22, ch + 6), ".", font=f, fill=YEL, anchor="ms", stroke_width=6, stroke_fill=DARK); x += cw * 0.45 + 10; continue
        stop = 1.2 + 0.32 * k; final = (2 + k) * 10 + int(c); pos = final * ease_out(min(1, a / stop))
        cellim = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)); cd = ImageDraw.Draw(cellim)
        cd.rounded_rectangle([0, 0, cw - 1, ch - 1], 18, fill=(28, 30, 38, 240))
        base, frac = int(pos) % 10, pos - int(pos)
        for j, dig in ((0, base), (1, (base + 1) % 10)):
            cd.text((cw / 2, ch / 2 + (j - frac) * ch), str(dig), font=f, fill=YEL if a >= stop else MAIN, anchor="mm")
        im.alpha_composite(cellim, (int(x), 10)); x += cw + 10; k += 1
    if unit: d.text((x + 6, ch / 2 + 10), unit, font=fl, fill=MAIN, anchor="lm", stroke_width=6, stroke_fill=DARK)
    put(fr, im, cx, cy)

# 20 拉霸：每字一格深色滾輪，一起快速滾動隨機字並減速；第一格 1 秒停，之後每格晚 0.5 秒；停完強調色閃 0.6 秒
def slot(fr, word, a, cx, cy, pools, cell=(150, 210), first=1.0, step=0.5):
    if a < 0: return 0
    cw, ch = cell; f = font(150); n = len(word)
    im = Image.new("RGBA", (n * (cw + 12) + 12, ch + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], 26, fill=(255, 205, 40, 255), outline=DARK + (255,), width=8)
    last = first + step * (n - 1)
    for k, c in enumerate(word):
        stop = first + step * k; x0 = 12 + k * (cw + 12)
        cellim = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)); cd = ImageDraw.Draw(cellim)
        cd.rounded_rectangle([0, 0, cw - 1, ch - 1], 16, fill=(24, 26, 34, 255))
        if a < stop:
            speed = 22 * (1 - 0.75 * (a / stop))  # 越轉越慢
            ph = a * speed; idx = int(ph); fr_ = ph - idx
            rnd = random.Random(k * 1000 + idx)
            for j in (0, 1):
                ch_ = pools[k][(rnd.randrange(99) + j * 7) % len(pools[k])]
                cd.text((cw / 2, ch / 2 + (fr_ - j) * ch), ch_, font=f, fill=(200, 200, 210), anchor="mm")
        else:
            b = a - stop; bump = -18 * math.sin(min(1, b / 0.18) * math.pi) if b < 0.18 else 0
            col = ACCENT if (a > last and int((a - last) / 0.1) % 2 == 0 and a - last < 0.6) else YEL
            cd.text((cw / 2, ch / 2 + bump), c, font=f, fill=col, anchor="mm")
        im.alpha_composite(cellim, (x0, 12))
    put(fr, im, cx, cy)
    return last

# 49 彈出字卡：綜藝字卡（亮色＋粗外框），0.7 秒彈簧回彈＋左右搖晃後停住，歪 3°
def popcard(fr, word, a, cx, cy, size=170, tilt=3):
    if a < 0: return
    im = txt(word, size, fill=YEL, stroke=DARK, sw=22)
    q = min(1, a / 0.7); s = back(q, 1.25); rot = tilt + 10 * math.sin(a * 18) * max(0, 1 - a / 0.7)
    put(fr, im, cx, cy, s, rot)

# 31 空心填滿：先空心描邊，強調色從底部往上填滿 1.6 秒
def fillup(fr, word, a, cx, cy, size=200, col=(255, 140, 40)):
    if a < 0: return
    f = font(size); l, t, r, b = f.getbbox(word); w, h = r - l + 40, b - t + 40
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(out).text((20 - l, 20 - t), word, font=f, fill=(0, 0, 0, 0), stroke_width=8, stroke_fill=MAIN)
    full = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(full).text((20 - l, 20 - t), word, font=f, fill=col, stroke_width=8, stroke_fill=MAIN)
    q = 0.5 - 0.5 * math.cos(math.pi * min(1, a / 1.6)); y = int(h * (1 - q))
    if y < h: out.paste(full.crop((0, y, w, h)), (0, y), full.crop((0, y, w, h)))
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((26 - l, 26 - t), word, font=f, fill=(0, 0, 0, 120))
    sh.alpha_composite(out); put(fr, sh, cx, cy, min(1, 0.6 + a / 0.25 * 0.4))

# 54 關鍵字放大：小字前半段先出，0.5 秒後關鍵字綜藝字卡從 0 猛然放大到 135% 再回 115%，抖 0.8 秒
def keyzoom(fr, pre, key, a, cx, cy, size=170):
    if a < 0: return
    small = txt(pre, int(size * 0.5)); big = txt(key, size, fill=YEL, stroke=DARK, sw=22)
    tw = small.width + big.width * 1.15 + 20; x0 = cx - tw / 2
    put(fr, small, x0 + small.width / 2, cy, min(1, a / 0.2), 0, min(1, a / 0.2))
    b = a - 0.5
    if b >= 0:
        s = 1.35 * ease_out(b / 0.15) if b < 0.15 else 1.35 - 0.2 * ease_out((b - 0.15) / 0.2)
        jit = 10 * math.sin(b * 70) * max(0, 1 - b / 0.8)
        put(fr, big, x0 + small.width + 20 + big.width * 1.15 / 2 + jit, cy, s, -4)

# 26 螢光筆：字淡入，強調色色塊 0.45 秒從左刷過下半部（8° 斜切）
def highlight(fr, word, a, cx, cy, size=160, col=(255, 230, 0)):
    if a < 0: return
    im = txt(word, size, fill=MAIN, stroke=DARK, sw=14); w, h = im.size
    q = ease_out((a - 0.25) / 0.45)
    if q > 0:
        bar = Image.new("RGBA", (w + 40, h), (0, 0, 0, 0)); d = ImageDraw.Draw(bar); x = int((w + 40) * q); sk = int(h * 0.5 * math.tan(math.radians(8)))
        d.polygon([(0, h * 0.5), (x, h * 0.5), (max(0, x - sk), h * 0.95), (0, h * 0.95)], fill=col + (235,))
        put(fr, bar, cx, cy + 6)
    put(fr, im, cx, cy, 1, 0, min(1, a / 0.25))

# 28 霓虹燈管：只有描邊＋柔光，每個字不同時間閃幾下後亮起
def neon(fr, word, a, cx, cy, size=150, col=(255, 90, 170), seed=3):
    if a < 0: return
    from PIL import ImageFilter
    import random as R
    f = font(size); rnd = R.Random(seed); chars = list(word)
    on_t = [0.15 + rnd.uniform(0, 0.7) for _ in chars]
    l, t, r, b = f.getbbox(word); w, h = r - l + 80, b - t + 80
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); x = 40 - l
    for k, c in enumerate(chars):
        dt = a - on_t[k]; lit = dt > 0.3 or (0 <= dt <= 0.3 and int(dt * 25) % 2 == 0)
        if int(a * 7) % 23 == k and a > 1.6: lit = False
        d.text((x, 40 - t), c, font=f, fill=(0, 0, 0, 0), stroke_width=7, stroke_fill=col + ((255,) if lit else (60,)))
        x += f.getlength(c)
    glow_ = lay.filter(ImageFilter.GaussianBlur(14)); glow_.alpha_composite(lay); glow_.alpha_composite(lay)
    put(fr, glow_, cx, cy)

# 40 色塊揭開：強調色色塊從左長到右蓋滿（0.38 秒），再從左收向右露出文字（0.38 秒）
def reveal(fr, word, a, cx, cy, size=150, col=(255, 77, 46)):
    if a < 0: return
    im = txt(word, size, fill=MAIN, stroke=DARK, sw=14); w, h = im.size
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if a >= 0.38: lay.alpha_composite(im)
    d = ImageDraw.Draw(lay)
    if a < 0.38: x0, x1 = 0, w * ease_out(a / 0.38)
    elif a < 0.76: x0, x1 = w * ease_in((a - 0.38) / 0.38), w
    else: x0 = x1 = 0
    if x1 > x0: d.rectangle([x0, 0, x1, h], fill=col + (255,))
    put(fr, lay, cx, cy)
