# -*- coding: utf-8 -*-
# 伸港全新大面寬百坪別墅 2380萬（小明聖誕版）：T12 斜帶字流開頭＋頂部主題條＋飄雪
import json, math, re, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, r"C:\Users\User\.codex\skills\yimin-house-tour-video\scripts")
from reel_fx import W, H, FPS, FONT_H, FONT_B, ease, serif, gold, caption, badge, emoji, put, scaled, confetti, make_stamp
import fx64
WORDS = json.load(open("vo_words.json", encoding="utf8"))
SR, PRE = 48000, 2.6
VERT = set()
SEGS = [
    ("clip", "g2", 0.0, 8.2, [(0.0, 2.4, "{聖誕老人}也來看房"), (2.52, 4.25, "伸港{全新別墅}"), (4.4, 5.3, "{8米}面寬"), (5.38, 6.4, "建坪{破百}"), (6.72, 8.2, "開價2380萬")]),
    ("tts", 0, ["伸港{全新透天別墅}", "{113年}完工", "地坪{76坪}"]),
    ("tts", 1, ["{8米}大面寬", "門前就能{停車}", "旁邊是8米寬的{安靜巷子}"]),
    ("tts", 2, ["客廳{採光好}", "空間{超寬敞}", "{大沙發}也擺得下"]),
    ("clip", "g1", 0.0, 6.2, [(0.0, 2.25, "{7房3廳8衛}"), (2.4, 4.45, "{三代同堂}也好規劃"), (4.62, 6.15, "頂樓還有{露台}")]),
    ("tts", 3, ["房間{都很方正}", "放雙人床{還很寬}"]),
    ("tts", 4, ["樓上還有{起居室}", "可以當{第二個客廳}"]),
    ("tts", 5, ["{國道三號}交流道約15分", "{台61線}", "{大肚}也差不多15分", "離{彰濱工業區}很近"]),
    ("tts", 6, ["全新{百坪別墅}", "開價只要", "{2380萬}！"]),
    ("clip", "g1", 6.8, 9.1, [(0.08, 2.3, "想看屋就私訊{小明}")]),
]
GAP = {0: 0.15, 1: 0.12, 2: 0.12, 3: 0.15, 4: 0.12, 5: 0.12, 6: 0.15, 7: 0.15, 8: 0.15}
BLUR = []
def blur_clip(im, src, st): return im
def pcm(p, ss=None, to=None):
    a = ["ffmpeg", "-v", "error"] + (["-ss", str(ss)] if ss is not None else []) + (["-to", str(to)] if to is not None else [])
    return np.frombuffer(subprocess.check_output(a + ["-i", p, "-vn", "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"]), np.int16).astype(np.float32)
def _rms(x):
    x = x[np.abs(x) > 300]; return float(np.sqrt(np.mean(x ** 2))) if len(x) else 1.0
tts_parts, clip_parts, audio, subs, seg_t, t = [], [], [np.zeros(int(PRE * SR), np.float32)], [], [], PRE
for n, sg in enumerate(SEGS):
    if sg[0] == "clip":
        _, src, a, b, ss = sg; seg = pcm(f"{src}.mp4", a, b); f = int(0.06 * SR); seg[-f:] *= np.linspace(1, 0, f)
        clip_parts.append((len(audio), seg)); subs += [(t + s, t + e, d, n, j) for j, (s, e, d) in enumerate(ss)]
    else:
        _, i, disp = sg; text, ws = WORDS[str(i)][0], WORDS[str(i)][1:]
        a0, a1 = max(0.0, ws[0][0] - 0.05), ws[-1][0] + ws[-1][1] + 0.12
        seg = pcm(f"vo_{i:02d}.wav")[int(a0 * SR):int(a1 * SR)]; tts_parts.append(seg)
        chunks = [c for c in re.split("[，、！。？]", text) if c]; assert len(chunks) == len(disp), (i, chunks)
        bounds = [sum(len(c) for c in chunks[:j]) for j in range(len(chunks))]; starts, k, acc = [], 0, 0
        for w0, wd, wt in ws:
            while k < len(bounds) and bounds[k] <= acc: starts.append(w0); k += 1
            acc += len(wt)
        while len(starts) < len(chunks): starts.append(ws[-1][0])
        st = [t + s - a0 for s in starts]; dur = len(seg) / SR
        subs += [(st[j], st[j + 1] - 0.04 if j + 1 < len(chunks) else t + dur + 0.2, disp[j], n, j) for j in range(len(chunks))]
    dur = len(seg) / SR; g = GAP.get(n, 0.1)
    seg_t.append((t, t + dur + g)); audio += [seg, np.zeros(int(g * SR), np.float32)]; t += dur + g
CARD_T = t + 0.2; audio.append(np.zeros(int(0.2 * SR), np.float32))
r = _rms(np.concatenate(tts_parts))
for idx, seg in clip_parts: audio[idx] = seg * (r / _rms(seg))
vo = np.concatenate(audio); ca = pcm("end.mp4"); ca *= r / _rms(ca); T_END = CARD_T + len(ca) / SR
END_SUBS = [(1.14, 2.25, "大家好，我是"), (2.25, 3.35, "某房屋{王小明}"), (3.82, 5.05, "秉持{用心服務}"), (5.05, 6.27, "{貼近}您的需求"), (6.77, 8.05, "讓買賣房屋"), (8.05, 9.41, "成為{安心}的事")]
subs += [(CARD_T + s, CARD_T + e, d, 99, j) for j, (s, e, d) in enumerate(END_SUBS)]
def sub_t(n, j): return next(s[0] for s in subs if s[3] == n and s[4] == j)
print("TOTAL", round(CARD_T, 2), round(T_END, 2), [round(a, 2) for a, _ in seg_t])
# ---------- 畫面 ----------
class Reader:
    def __init__(self, path, size, fmt="rgb24", ss=0, vf=""):
        self.w, self.h = size; self.n = 4 if fmt == "rgba" else 3
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", path, "-vf", f"fps={FPS}{vf}", "-f", "rawvideo", "-pix_fmt", fmt, "-"], stdout=subprocess.PIPE); self.i, self.cur = -1, None
    def get(self, i):
        while self.i < i:
            b = self.p.stdout.read(self.w * self.h * self.n)
            if len(b) < self.w * self.h * self.n: break
            self.cur = Image.frombytes("RGBA" if self.n == 4 else "RGB", (self.w, self.h), b); self.i += 1
        return self.cur
def clip_layout(fg):
    bg = fg.resize((341, 192)).crop((100, 0, 208, 192)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(16))
    fr = Image.blend(bg, Image.new("RGB", (W, H), (25, 15, 45)), 0.45).convert("RGBA")
    z = 1.3; fw, fh = int(1080 * z), int(608 * z); fr.alpha_composite(fg.resize((fw, fh), Image.BICUBIC).convert("RGBA"), ((W - fw) // 2, 640)); return fr
IMG = {}
AI_IMG = {"a11", "a12", "a13", "a14", "a15", "a16", "a17", "a18"}
BAKED = {"a11", "a14", "a15", "a16", "a17", "a18"}
def img(n):
    if n not in IMG:
        im = Image.open(f"img/{n}.jpg").convert("RGB"); IMG[n] = clean_ai(im) if n in BAKED else im
    return IMG[n]
def crop916(im, z=1.0, cx=0.5, cy=0.5):
    s = max(W / im.width, H / im.height) * z; hw, hh = W / 2 / s, H / 2 / s
    x0 = min(max(im.width * cx - hw, 0), im.width - 2 * hw); y0 = min(max(im.height * cy - hh, 0), im.height - 2 * hh)
    return im.transform((W, H), Image.AFFINE, (1 / s, 0, x0, 0, 1 / s, y0), Image.BICUBIC).convert("RGBA")
def clean_ai(im):
    im = im.copy(); w_, h_ = im.size; bx = (int(w_ * 0.70), 0, w_, int(h_ * 0.10))
    im.paste(im.crop((bx[0], bx[3], bx[2], bx[3] * 2)), (bx[0], 0)); return im
B_AI = badge("AI示意圖", 46, (0, 0, 0, 170))
B_AIV = badge("AI生成畫面僅供參考", 38, (0, 0, 0, 150))
B_AREA = badge("坪數為權狀・無增建", 40, (0, 0, 0, 160))
VREAD = {}
CUR = {"vid": False, "name": ""}
def kb(t, t0, t1, n, cx=0.5, cy=0.5):
    if n.startswith("vid:"):
        _, src, ss = n.split(":"); key = (n, t0); CUR["vid"] = True
        if key not in VREAD: VREAD[key] = Reader(f"{src}.mp4", (1080, 1920), ss=float(ss), vf=",scale=1080:1920")
        return VREAD[key].get(int((t - t0) * FPS)).convert("RGBA")
    CUR["vid"] = False; CUR["name"] = n
    return crop916(img(n), 1.04 + 0.08 * (t - t0) / max(0.1, t1 - t0), cx, cy)
SHOTS = {1: [("a19", 0.5)], 2: [("a12", 0.5)], 3: [("a15", 0.5), ("a14", 0.5), ("a16", 0.5)], 5: [("a17", 0.5), ("a18", 0.5)], 6: [("a11", 0.5)], 7: [("a19", 0.5)], 8: [("a13", 0.5)]}
ADDON = set()
READERS = {}
def shot(t):
    n = max(k for k in range(len(SEGS)) if seg_t[k][0] <= t); t0, t1 = seg_t[n]; sg = SEGS[n]
    if sg[0] == "clip":
        if n not in READERS:
            READERS[n] = Reader(f"{sg[1]}.mp4", (1080, 1920), ss=sg[2], vf=",scale=1080:1920") if sg[1] in VERT else Reader(f"{sg[1]}.mp4", (1080, 608), ss=sg[2], vf=",scale=1080:608")
        k_ = int((t - t0) * FPS); fg = blur_clip(READERS[n].get(k_).copy(), sg[1], sg[2] + k_ / FPS)
        return (fg.convert("RGBA") if sg[1] in VERT else clip_layout(fg)), t0, n
    lst = SHOTS[n]; nch = len(sg[2]); cuts = [t0] + [sub_t(n, round(k * nch / len(lst))) for k in range(1, len(lst))] + [t1]
    k = max(j for j in range(len(lst)) if cuts[j] <= t)
    return kb(t, cuts[k], cuts[k + 1], *lst[k]), cuts[k], n
def banner_layer():
    bn = Image.open("banner.png").convert("RGBA"); bn = bn.resize((W, int(bn.height * W / bn.width)), Image.LANCZOS)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); top = H - bn.height
    d.rectangle([0, top + int(bn.height * 0.905), W, H], fill=(255, 255, 255, 240)); im.alpha_composite(bn, (0, top)); return im
BOTTOM = banner_layer()
SUB_IMG = {(s[3], s[4]): caption(s[2]) for s in subs}
# ---------- 開頭：蔡小姐式 0 秒粉紅大字疑問封面 → 0.35 秒切頂部主題條＋發問字幕＋粉紅圈黃箭頭指聖誕老公公 ----------
ROUND = r"C:\Users\User\AppData\Local\Microsoft\Windows\Fonts\GenSenRounded2TW-H.otf"
PINK, YEL = (224, 48, 107), (255, 214, 0)
def rtext(s, size, fill, stroke=14, sc=(255, 255, 255)):
    f = ImageFont.truetype(ROUND, size); b = f.getbbox(s, stroke_width=stroke)
    im = Image.new("RGBA", (b[2] - b[0] + 20, b[3] - b[1] + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((10 - b[0], 10 - b[1]), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sc); return im
def mk_bar():
    im = Image.new("RGBA", (W, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([30, 70, W - 30, 200], 30, fill=(25, 20, 35, 235))
    f = ImageFont.truetype(ROUND, 64); parts = [("聖誕老人來看", (255, 255, 255)), ("百坪別墅", YEL)]
    tw = sum(f.getlength(s) for s, _ in parts); x = (W - tw) / 2
    for s, c in parts: d.text((x, 135), s, font=f, fill=c, anchor="lm"); x += f.getlength(s)
    tg = ImageFont.truetype(ROUND, 40); w_ = tg.getlength("小明帶看") + 44
    d.rounded_rectangle([60, 30, 60 + w_, 92], 20, fill=PINK + (255,)); d.text((60 + w_ / 2, 61), "小明帶看", font=tg, fill=(255, 255, 255), anchor="mm"); return im
BAR = mk_bar()
PREBG, T12R = None, None
def snow(fr, t, n=70):
    d = ImageDraw.Draw(fr)
    for k in range(n):
        sp = 60 + (k * 37) % 90; x = (k * 157 + 40 * math.sin(t * 1.3 + k)) % W; y = ((k * 263) % H + sp * t) % H; r = 3 + k % 5
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 200))
def pre_frame(t):
    global PREBG, T12R
    if PREBG is None:
        g = Reader("g2.mp4", (1080, 608), ss=0.3, vf=",scale=1080:608").get(0)
        PREBG = Image.blend(clip_layout(g).convert("RGB"), Image.new("RGB", (W, H), (10, 45, 25)), 0.35).convert("RGBA")
        T12R = Reader("t12.mov", (1080, 1920), fmt="rgba")
    fr = PREBG.copy(); snow(fr, t); ov = T12R.get(int(t * FPS))
    k = min(1.0, (PRE - t) / 0.25)
    if k < 1: ov = ov.copy(); ov.putalpha(ov.getchannel("A").point(lambda v: int(v * k)))
    fr.alpha_composite(ov); return fr
# ---------- 特效 ----------
BIG = gold("2380萬", serif(240), stroke=16, top=(255, 245, 170), bot=(220, 30, 40))
DONE = badge("113年完工", 84, (200, 20, 30, 245)); WIDE = badge("8米大面寬", 90, (200, 20, 30, 245)); PARK = badge("門前停車", 80, (20, 120, 200, 245))
LAYOUT = badge("7房 3廳 8衛", 90, (200, 20, 30, 245)); ROOF = badge("頂樓露台", 80, (30, 140, 70, 245)); LIV2 = badge("第二個客廳", 86, (180, 130, 20, 245))
STAMP1 = make_stamp("超寬敞", 100); STAMP2 = make_stamp("格局方正", 90)
TREE, PHONE = emoji("\U0001F384", 150), emoji("\U0001F4DE", 130)
LIFE = [("\U0001F6E3", "國道三號交流道", "約15分", 7, 0), ("\U0001F697", "台61線", "約15分", 7, 1), ("\U0001F3D9", "大肚", "約15分", 7, 2), ("\U0001F3ED", "彰濱工業區", "很近", 7, 3)]
LIFE_E = [emoji(e, 74) for e, *_ in LIFE]
def life_card(t):
    shown = [k for k, (e, n_, no, i, j) in enumerate(LIFE) if t >= sub_t(i, j)]
    P = Image.new("RGBA", (980, 110 + 112 * len(LIFE) + 10), (0, 0, 0, 0)); d = ImageDraw.Draw(P)
    d.rounded_rectangle([0, 0, 979, 110 + 112 * max(1, len(shown)) + 10], 44, fill=(255, 255, 255, 238))
    ft, fn, fm = ImageFont.truetype(FONT_H, 60), ImageFont.truetype(FONT_H, 52), ImageFont.truetype(FONT_B, 42)
    d.text((490, 24), "伸港生活圈", font=ft, fill=(190, 20, 40), anchor="ma")
    for k in shown:
        e, name, note, i, j = LIFE[k]; y = 110 + k * 112; P.alpha_composite(LIFE_E[k], (40, y))
        d.text((135, y + 10), name, font=fn, fill=(30, 30, 30)); d.text((840, y + 18), note, font=fm, fill=(200, 20, 30), anchor="ra")
        cx, cy = 910, y + 38; d.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], fill=(46, 170, 90))
        d.line([(cx - 14, cy + 1), (cx - 4, cy + 12), (cx + 16, cy - 12)], fill=(255, 255, 255), width=9, joint="curve")
    return P
def pop(im, a, d=0.15): return scaled(im, 0.4 + 0.6 * ease(a / d))
def stamp(fr, im, s, t, x, y, rot): put(fr, scaled(im, (2.4 - 1.4 * ease((t - s) / 0.14)) * 0.8).rotate(rot, resample=Image.BICUBIC, expand=True), x, y)
def slam(fr, t, s, conf):
    b = t - s; put(fr, scaled(BIG, 2.3 - 1.3 * ease(b / 0.18)), W / 2, 600); confetti(fr, b, conf)
    if b < 0.35: k = 1 - b / 0.35; return int(22 * k * math.sin(b * 90)), int(14 * k * math.cos(b * 75))
    return 0, 0
def fx(fr, t, n):
    dx = dy = 0; a = t - seg_t[n][0]
    if n == 0:
        s = sub_t(0, 4)
        if t >= s: dx, dy = slam(fr, t, s, 0.5)
    if n == 1:
        fr.alpha_composite(B_AREA, ((W - B_AREA.width) // 2, 300))
        s = sub_t(1, 1)
        if t >= s: put(fr, pop(DONE, t - s), W / 2, 450)
        s = sub_t(1, 2)
        if t >= s: fx64.odometer(fr, "76", t - s, W / 2, 680, label="地坪", unit="坪", cell=(150, 200))
    if n == 2:
        put(fr, pop(WIDE, a), W / 2, 440)
        s = sub_t(2, 1)
        if t >= s: put(fr, pop(PARK, t - s), W / 2, 570)
    if n == 3:
        s = sub_t(3, 1)
        if t >= s: stamp(fr, STAMP1, s, t, W - 280, 520, -8)
    if n == 4:
        put(fr, pop(LAYOUT, a), W / 2, 440)
        s = sub_t(4, 2)
        if t >= s: put(fr, pop(ROOF, t - s), W / 2, 565)
    if n == 5:
        s = sub_t(5, 0) + 0.4
        if t >= s: stamp(fr, STAMP2, s, t, W - 300, 520, -8)
    if n == 6:
        s = sub_t(6, 1)
        if t >= s: put(fr, pop(LIV2, t - s), W / 2, 440)
    if n == 7:
        fr.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 70))); P = life_card(t)
        put(fr, P, W / 2, 280 + P.height / 2 - 50 * (1 - ease(a / 0.3)), ease(a / 0.3))
    if n == 8:
        put(fr, pop(TREE, a).rotate(8 * math.sin(a * 8), resample=Image.BICUBIC), 160, 420)
        s = sub_t(8, 2)
        if t >= s: dx, dy = slam(fr, t, s, 0.35)
    if n == 9:
        s = sub_t(9, 0) + 1.0
        if t >= s: put(fr, PHONE.rotate(20 * math.sin((t - s) * 22), resample=Image.BICUBIC), 160, 470)
    return dx, dy
END = None
def frame(t):
    global END
    if t < PRE:
        fr = pre_frame(t)
        if t >= 0.35: fr.alpha_composite(BAR)
        fr.alpha_composite(BOTTOM); return fr.convert("RGB")
    if t >= CARD_T:
        if END is None: END = Reader("end.mp4", (1080, 608), vf=",scale=1080:608")
        fg = END.get(int((t - CARD_T) * FPS))
        bg = fg.resize((341, 192)).crop((100, 0, 208, 192)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(14))
        fr = Image.blend(bg, Image.new("RGB", (W, H), (10, 20, 45)), 0.45).convert("RGBA"); fr.paste(fg, (0, 380))
    else:
        fr, cut, n = shot(t)
        if 0 <= t - cut < 0.1: fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - (t - cut) / 0.1)))))
        dx, dy = fx(fr, t, n)
        if dx or dy: fr = fr.transform((W, H), Image.AFFINE, (1, 0, -dx, 0, 1, -dy), Image.BICUBIC)
        if SEGS[n][0] == "clip": fr.alpha_composite(B_AIV, (W - 40 - B_AIV.width, 230))
        elif CUR["name"] in AI_IMG: fr.alpha_composite(B_AI, (W - 40 - B_AI.width, 230))
        snow(fr, t, 45); fr.alpha_composite(BAR)
    for s, e, d, n, j in subs:
        if not (s <= t < e) or (n == 0 and j == 4) or (n == 8 and j == 2): continue
        if n in (7, 8, 99): cy = int(H * 0.68)
        elif n == 2: cy = 1420
        elif SEGS[n][0] == "clip": cy = int(H * 0.62) if SEGS[n][1] in VERT else 1440
        else: cy = int(H * 0.56)
        put(fr, scaled(SUB_IMG[(n, j)], 0.86 + 0.14 * ease((t - s) / 0.12)), W / 2, cy)
    fr.alpha_composite(BOTTOM)
    return fr.convert("RGB")
def sfx_events():
    E = [("whoosh", 0.0, None), ("ding", 0.35, None), ("whoosh", PRE - 0.15, None)]
    E += [("whoosh", a - 0.12, None) for a, b in seg_t[1:]] + [("whoosh", CARD_T - 0.12, None)]
    E += [("sparkle", 0.6, 1.2), ("drumroll", sub_t(0, 3), sub_t(0, 4) - sub_t(0, 3)), ("cash", sub_t(0, 4), None), ("success", sub_t(0, 4) + 0.25, None),
          ("pop", sub_t(1, 1), None), ("drumroll", sub_t(1, 2), 0.8), ("ding", sub_t(1, 2) + 0.9, None),
          ("pop", seg_t[2][0], None), ("pop", sub_t(2, 1), None),
          ("pop", sub_t(3, 1), None), ("click", sub_t(3, 1) + 0.12, None),
          ("pop", seg_t[4][0], None), ("pop", sub_t(4, 2), None),
          ("pop", sub_t(5, 0) + 0.4, None), ("click", sub_t(5, 0) + 0.52, None),
          ("pop", sub_t(6, 1), None),
          ("pop", seg_t[7][0], None), ("pop", seg_t[8][0], None), ("drumroll", sub_t(8, 1) - 0.1, sub_t(8, 2) - sub_t(8, 1) + 0.1), ("cash", sub_t(8, 2), None), ("success", sub_t(8, 2) + 0.25, None),
          ("click", sub_t(9, 0) + 1.0, None), ("applause", CARD_T + 7.6, 2.4)]
    E += [("ding", sub_t(i, j), None) for e, n_, no, i, j in LIFE]
    json.dump({"T_ALL": T_END, "events": E}, open("sfx_events.json", "w", encoding="utf8"), ensure_ascii=False)
if len(sys.argv) > 1 and sys.argv[1] == "EVENTS": sfx_events(); print("events ok"); sys.exit()
with wave.open("vo_full.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.clip(np.concatenate([vo, ca]), -32767, 32767).astype(np.int16).tobytes())
if len(sys.argv) > 1:
    ts = sorted(float(x) for x in sys.argv[1].split(","))
    for k in range(int(ts[-1] * FPS) + 1):
        tt = k / FPS
        if any(abs(tt - x) < 0.5 / FPS for x in ts): frame(tt).save(f"pv_{tt:.1f}.jpg", quality=85)
        elif tt < PRE: pass
        elif tt < CARD_T and SEGS[max(j for j in range(len(SEGS)) if seg_t[j][0] <= tt)][0] == "clip": shot(tt)
        elif tt >= CARD_T: frame(tt)
    sys.exit()
BGM = r"C:\Users\User\Desktop\音樂\Pixabay質感精選\豪宅2_RealEstateLuxuryARP.mp3"
wr = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", "vo_full.wav", "-i", "sfx.wav", "-stream_loop", "-1", "-i", BGM, "-filter_complex",
    f"[1:a]loudnorm=I=-15:TP=-1.5[vo];[3:a]atrim=0:{T_END:.2f},loudnorm=I=-27:TP=-2,afade=t=out:st={T_END - 1.5:.2f}:d=1.5[bg];[vo][2:a][bg]amix=inputs=3:duration=first:normalize=0[a]",
    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "raw.mp4"], stdin=subprocess.PIPE)
for k in range(int(T_END * FPS)): wr.stdin.write(frame(k / FPS).tobytes())
wr.stdin.close(); wr.wait(); print("ok")
