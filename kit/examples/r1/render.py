import json, subprocess, cv2, numpy as np, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from mkcards import cards

SRC = "raw.mov"; OUT = sys.argv[1] if len(sys.argv) > 1 else "r1_v1.mp4"
FPS = 30; W, H = 1080, 1920
PREVIEW = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
F = "/home/claude/fonts/"

# ---------- 1. cut list from energy envelope ----------
env = np.load("env.npy")  # dB per 10ms
sil = cv2.blur((env < -46).astype(np.float32).reshape(1, -1), (3, 1)).ravel() > 0.99  # true silence only
KEEP = [(0.48, 73.55), (75.08, 76.42), (83.50, 90.15)]
segs = []
for a, b in KEEP:
    cuts = []; s0 = None
    for k in range(int(a * 100), int(b * 100)):
        if sil[k] and s0 is None: s0 = k / 100
        if not sil[k] and s0 is not None:
            if k / 100 - s0 >= 0.28: cuts.append((s0 + 0.05, k / 100 - 0.07))
            s0 = None
    cur = a
    for c0, c1 in cuts:
        segs.append([cur, c0]); cur = c1
    segs.append([cur, b])
# exact cut list = Ahmed's own edit (13.12)
segs = [[0.48, 28.185], [29.64, 33.77], [36.675, 73.55], [75.08, 76.42], [83.755, 90.15]]
acc = []; t = 0
for s0, e0 in segs: acc.append(t); t += e0 - s0
TOTAL = t

def o(tt):  # original time -> output time
    for (s0, e0), a0 in zip(segs, acc):
        if tt < s0: return a0
        if tt <= e0: return a0 + tt - s0
    return TOTAL

# ---------- 2. audio ----------
if not PREVIEW:
    parts = "".join(f"[0:a]atrim={s0}:{e0},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={e0-s0-0.04}:d=0.04[a{i}];" for i, (s0, e0) in enumerate(segs))
    fc = parts + "".join(f"[a{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=0:a=1[ao]"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", SRC, "-filter_complex", fc, "-map", "[ao]", "-ar", "48000", "aud.wav"], check=True)

# ---------- 3. words & subtitles ----------
words = []
for s in json.load(open("raw.mov.json")):
    for w in s["w"]:
        words.append([w[0], w[1], w[2].strip()])
words = [w for w in words if (0.40 <= w[0] < 76.40) or (83.40 <= w[0] < 90.15)]
# join hyphen-split tokens
j = []
for w in words:
    if j and w[2].startswith("-"): j[-1][2] += w[2]; j[-1][1] = w[1]
    else: j.append(w)
words = j
FIX = {"причем": "Причём", "потокор.": "потока.", "сарафанная": "сарафанное", "топ": "топ", "что": "что", "ну": "Ну,", "но": "Но"}
for w in words:
    if w[2] in FIX: w[2] = FIX[w[2]]
    if w[2] == "10" : w[2] = "10"
# "в топ 10" -> "в топ-10"
k = 0; jj = []
while k < len(words):
    w = words[k]
    if w[2] == "топ" and k + 1 < len(words) and words[k + 1][2][0].isdigit():
        jj.append([w[0], words[k + 1][1], "топ-" + words[k + 1][2]]); k += 2; continue
    jj.append(w); k += 1
words = jj
# "сделать" lower after comma etc is fine; "Сделать это красиво, что" -> "чтобы"
for i, w in enumerate(words):
    if w[2] == "что" and i + 1 < len(words) and words[i + 1][2] == "просто" and words[i - 1][2].startswith("красиво"): w[2] = "чтобы"
ow = [(o(a), o(b), w) for a, b, w in words]

def strip(t): return t.rstrip(".,")
for w in words:
    w[2] = {"пришел": "пришёл", "прошел": "прошёл", "настоящая": "настоящее"}.get(w[2], w[2])
ow = [(o(a), o(b), w, a) for a, b, w in words]
MAN = """это самое|хитро-маркетинговое|трюк в истории|Посмотрите просто|на то, что делает|компания Яндекс|и компания Spotify|Они буквально|заставляют сотни|миллионов людей|хвастаться тем|сколько они сидят|в их приложениях|И они это делают|в декабре|Когда реклама|стоит дороже всего|и самое крутое|люди сами|распространяют|их рекламу|В прошлом году|итогами поделились|больше 600 миллионов|раз|Просто представьте|сколько это|бесплатных показов|от самих|пользователей|Причём на данных|которые у них|и так лежали|Ну это просто|гениально|Но вот как|эту идею можно|забрать именно вам|Представим, что|у вас спортзал|Скиньте каждому|клиенту карточку|«Ты пришёл 147 раз|ты тренировался|больше, чем 80%|людей»|и кнопку поделиться|прямо на ней|Есть у вас кофейня|напишите|«Ты в топ-10|кофеманов|нашего города»|Есть у вас|онлайн-школа|скажите|«Ты прошёл 38 уроков|и сдал 12 домашек|ты в топ-5%|потока»|Сделать это красиво|чтобы просто|хотелось выложить|потому что|их друзья|будут это видеть|спрашивать, где это|вот вам и настоящее|сарафанное радио|Если твоим клиентам|есть чем похвастаться|просто дай им повод|А если у тебя бизнес|и ты хочешь найти|такие же идеи|под себя|пиши слово «разбор»|и я подскажу|как тебе внедрить|подобные идеи"""
# token counts per manual chunk, matched to whisper tokens ("80%" = "80 процентов", "топ-5%" = "топ-5 процентов", drop "там")
toks = [w for w in ow]
chunks = []; k = 0
for ph in MAN.split("|"):
    n = len(ph.replace("80%", "80 x").replace("топ-5%", "топ-5 x").split())
    # whisper has extra filler 'там' twice
    seg = []
    while len(seg) < n:
        if toks[k][2] in ("там", "там,") : k += 1; continue
        seg.append(toks[k]); k += 1
    chunks.append((seg, ph))
assert k >= len(toks) - 1, (k, len(toks))
spans = []
def onset(ot):
    # after a pause: first real voice frame; mid-phrase: whisper start runs early -> small delay
    if env[int((ot - 0.08) * 100)] > -42: return ot + 0.23
    for k in range(int((ot - 0.15) * 100), int((ot + 0.5) * 100)):
        if env[k] > -36 and env[k + 1] > -36: return k / 100 + 0.10
    return ot
ON = [o(onset(c[0][3])) for c, ph in chunks]
for i, (c, ph) in enumerate(chunks):
    st = ON[i]
    en = ON[i + 1] if i + 1 < len(chunks) else c[-1][1] + 0.5
    en = min(en, c[-1][1] + 0.6)
    spans.append((st, en, ph))

# ---------- 4. events (original times) ----------
EV = dict(
    hook=(0.0, o(2.80)),
    wr=(o(6.80), o(12.10)),
    s1=(o(17.60), o(19.60)),
    gl=(o(19.85), o(23.75)),
    s2=(o(24.70), o(27.95)),
    gym=(o(38.95), o(50.36)),
    cof=(o(50.36), o(55.34)),
    sch=(o(55.34), o(62.10)),
    s3=(o(68.36), o(70.60)),
    cta=(o(86.60), TOTAL + 1),
)
gym, cof, sch = cards()
gym.cols[0]["t_on"] = o(44.58); gym.cols[1]["t_on"] = o(46.90); gym.share_t = o(49.10)
cof.cols[0]["t_on"] = EV["cof"][0] + 0.1; cof.cols[1]["t_on"] = o(53.10)
sch.cols[0]["t_on"] = o(58.00); sch.cols[1]["t_on"] = o(59.30); sch.cols[2]["t_on"] = o(60.80)
CARD = {"gym": gym, "cof": cof, "sch": sch}
BR = {"wr": ("br/wr.mp4", 3.9), "gl": ("br/gl.mp4", 3.4), "gv": ("br/gv.mp4", 2.8), "ct": ("br/ct.mp4", 2.0)}
json.dump({"segs": segs, "spans": spans, "EV": EV, "total": TOTAL}, open("plan.json", "w"), ensure_ascii=False, indent=0)

# ---------- 5. text layers ----------
def inter(size, w):
    f = ImageFont.truetype(F + "inter.ttf", size); f.set_variation_by_axes([14 if size < 40 else 32, w]); return f
fSub = inter(46, 400)

def plate_lines(lines, font, pad=(16, 8), radius=0, gap=0, bold_stroke=0):
    """stacked white plates, black text; returns RGBA"""
    sizes = []
    for ln in lines:
        bb = font.getbbox(ln, language="ru"); sizes.append((bb[2] - bb[0], bb))
    asc, desc = font.getmetrics()
    lh = int(font.size * 1.18) + pad[1] * 2 - 2
    wmax = max(s[0] for s in sizes) + pad[0] * 2
    im = Image.new("RGBA", (wmax + 8, lh * len(lines) + gap * (len(lines) - 1) + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, (ln, (tw, bb)) in enumerate(zip(lines, sizes)):
        x0 = (im.width - tw - pad[0] * 2) // 2; y0 = 4 + i * (lh + gap)
        d.rounded_rectangle((x0, y0, x0 + tw + pad[0] * 2, y0 + lh), radius, fill=(255, 255, 255, 255))
        d.text((im.width // 2, y0 + lh // 2 + 1), ln, font=font, fill=(0, 0, 0), anchor="mm", language="ru",
               stroke_width=bold_stroke, stroke_fill=(0, 0, 0))
    return im

HOOK = plate_lines(["Самый хитрый маркетинговый", "трюк в истории"], inter(60, 700), pad=(20, 9), radius=16, gap=-14)
CTA = plate_lines(["Пиши", "«РАЗБОР»"], inter(84, 800), pad=(16, 4), radius=0, gap=-2)
sub_cache = {}
def sub_img(t):
    if t not in sub_cache: sub_cache[t] = plate_lines([t], fSub, pad=(12, 5))
    return sub_cache[t]

def serif(lines, track=-0.025):
    """lines: list of (text, font_file, size) -- condensed display serif, tight tracking, soft glow"""
    fit = []
    for tx, ff, sz in lines:
        while True:
            f = ImageFont.truetype(F + ff, sz)
            if f.getlength(tx, language="ru") + (len(tx) - 1) * track * sz <= 900 or sz < 40: break
            sz -= 2
        fit.append((tx, ff, sz))
    lines = fit
    fonts = [ImageFont.truetype(F + ff, sz) for _, ff, sz in lines]
    hs = [int(sz * 0.92) for _, _, sz in lines]
    Wd = 1080; Hd = sum(hs) + 120
    im = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    y = 60
    for (tx, _, sz), f, h in zip(lines, fonts, hs):
        tr = track * sz
        adv = [f.getlength(tx[:i], language="ru", features=["lnum"]) + i * tr for i in range(len(tx) + 1)]
        tw = adv[-1] - tr; x0 = Wd / 2 - tw / 2
        for i, ch in enumerate(tx):
            d.text((x0 + adv[i], y + h * 0.78), ch, font=f, fill=(255, 255, 255, 255), anchor="ls", language="ru", features=["lnum"])
        y += h
    a = np.asarray(im)[:, :, 3]
    glow = cv2.GaussianBlur(cv2.resize(a, (Wd // 4, Hd // 4)), (0, 0), 5)
    glow = cv2.resize(glow, (Wd, Hd)).astype(np.float32)
    dark = cv2.GaussianBlur(cv2.resize(a, (Wd // 4, Hd // 4)), (0, 0), 2.5)
    dark = cv2.resize(dark, (Wd, Hd)).astype(np.float32) * 0.30
    rgb = np.zeros((Hd, Wd, 3), np.float32); al = np.zeros((Hd, Wd), np.float32)
    for col, aa in (((0, 0, 0), dark), ((255, 255, 255), glow * 0.45), ((255, 255, 255), a.astype(np.float32))):
        aa = aa / 255.0
        rgb = rgb * (1 - aa[..., None]) + np.array(col, np.float32) * aa[..., None]
        al = al + aa * (1 - al)
    out = np.zeros((Hd, Wd, 4), np.float32); out[..., :3] = rgb; out[..., 3] = al * 255
    return Image.fromarray(out.clip(0, 255).astype(np.uint8))

S1 = serif([("Spotify", "nsd_normal.ttf", 200), ("ничего не платит", "nsd_italic.ttf", 92), ("за охват", "nsd_normal.ttf", 150)])
S2 = serif([("600 миллионов", "nsd_normal.ttf", 112), ("бесплатных показов", "nsd_italic.ttf", 128)])
S3 = serif([("Сарафанное радио", "nsd_normal.ttf", 132)])

def to_np(im):
    a = np.asarray(im); return a[..., :3].astype(np.float32), a[..., 3].astype(np.float32) / 255
LAY = {k: to_np(v) for k, v in dict(HOOK=HOOK, CTA=CTA, S1=S1, S2=S2, S3=S3).items()}

def comp(frame, rgb, al, cx, cy, scale=1.0, alpha=1.0):
    if scale != 1.0:
        h, w = al.shape
        nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
        rgb = cv2.resize(rgb, (nw, nh)); al = cv2.resize(al, (nw, nh))
    h, w = al.shape
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    fx0, fy0 = max(0, x0), max(0, y0); fx1, fy1 = min(frame.shape[1], x0 + w), min(frame.shape[0], y0 + h)
    if fx1 <= fx0 or fy1 <= fy0: return
    r = rgb[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0]; a = al[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0, None] * alpha
    reg = frame[fy0:fy1, fx0:fx1].astype(np.float32)
    frame[fy0:fy1, fx0:fx1] = (reg * (1 - a) + r * a).astype(np.uint8)

def pop(t, t0, d=0.16):
    k = min(1, max(0, (t - t0) / d)); e = 1 - (1 - k) ** 3
    return 1.06 - 0.06 * e, e

# ---------- 6. video ----------
LUT = np.clip(np.array([((i / 255) ** 0.97) * 255 * 1.0 for i in range(256)]), 0, 255)
LUT = np.clip((LUT - 128) * 1.06 + 128 + 2, 0, 255).astype(np.uint8)
SPLIT = 860
def person_panel(fr):
    # head+beard+chest fully visible: crop 1080 x 1178 from y=70, scale 0.9, reflect-pad sides
    crop = fr[70:1248]
    sm = cv2.resize(crop, (972, 1060), interpolation=cv2.INTER_AREA)
    return cv2.copyMakeBorder(sm, 0, 0, 54, 54, cv2.BORDER_REFLECT)

class Clip:
    def __init__(self, path): self.cap = cv2.VideoCapture(path); self.i = -1; self.f = None
    def at(self, idx):
        while self.i < idx:
            ok, f = self.cap.read()
            if not ok: break
            self.i += 1; self.f = cv2.cvtColor(f, cv2.COLOR_BGR2RGB)
        return self.f
clips = {k: Clip(p) for k, (p, d) in BR.items()}


# ---- globe: replace English counter with Russian ----
fCnt = ImageFont.truetype(F + "montserrat.ttf", 92); fCnt.set_variation_by_axes([850])
fCap = inter(34, 500)
band_a = np.zeros((860, 1), np.float32)
for y in range(860):
    band_a[y] = np.clip(min((y - 330) / 40, (760 - y) / 40), 0, 1)
def globe(top, st):
    top = top.astype(np.float32)
    top = top * (1 - band_a[..., None]) + np.array([32, 29, 33], np.float32) * band_a[..., None]
    im = Image.fromarray(top.astype(np.uint8)); d = ImageDraw.Draw(im)
    a0 = EV["gl"][0] + 0.2; a1 = o(22.30)
    k = min(1, max(0, (st - a0) / (a1 - a0))); k = 1 - (1 - k) ** 2
    n = int(600_000_000 * k)
    d.text((540, 500), f"{n:,}".replace(",", " "), font=fCnt, fill=(170, 155, 245), anchor="mm")
    if k >= 1:
        al = min(1, (st - a1) / 0.3)
        col = tuple(int(c * al + b * (1 - al)) for c, b in zip((170, 155, 245), (32, 29, 33)))
        d.text((540, 590), "раз люди поделились итогами года", font=fCap, fill=col, anchor="mm")
    return np.asarray(im)

WR_A = np.zeros((860, 1, 1), np.float32)
for y in range(860): WR_A[y] = np.clip(min((y - 45) / 25, (410 - y) / 25), 0, 1)
def hide_photos(top):
    sm = cv2.resize(top, (54, 43), interpolation=cv2.INTER_AREA)
    sm = cv2.GaussianBlur(sm, (0, 0), 1.2)
    bl = cv2.resize(sm, (1080, 860), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    return (top * (1 - WR_A) + bl * WR_A).astype(np.uint8)

def active(t):
    for k, (a, b) in EV.items():
        if a <= t < b: yield k

def render(st, fr):
    fr = cv2.LUT(fr, LUT)
    act = set(active(st))
    top = None
    for k in ("wr", "gl", "gv", "ct"):
        if k in act:
            a, b = EV[k]; dur = BR[k][1]; span = b - a
            rel = (st - a) * (dur / span if span > dur else 1.0)
            top = clips[k].at(min(int(rel * 30), int(dur * 30) - 1))
            if k == "gl": top = globe(top, st)
            if k == "wr": top = hide_photos(top)
    for k in ("gym", "cof", "sch"):
        if k in act: top = CARD[k].frame(st, EV[k][0])
    if top is not None:
        out = np.empty((H, W, 3), np.uint8)
        out[:SPLIT] = top; out[SPLIT:] = person_panel(fr)
        sub_y = SPLIT
    else:
        out = fr.copy(); sub_y = 1150
    big = None
    for k, lay, y in (("s1", "S1", 1210), ("s2", "S2", 1190), ("s3", "S3", 1190)):
        if k in act: big = (lay, y, EV[k][0])
    if "hook" in act:
        rgb, al = LAY["HOOK"]; comp(out, rgb, al, W / 2, 1150)
    elif "cta" in act:
        sc, al_ = pop(st, EV["cta"][0]); rgb, al = LAY["CTA"]; comp(out, rgb, al, W / 2, 1180, sc, al_)
    elif big:
        sc, al_ = pop(st, big[2], 0.22); rgb, al = LAY[big[0]]; comp(out, rgb, al, W / 2, big[1], sc, al_)
    else:
        for a, b, tx in spans:
            if a <= st < b:
                rgb, al = to_np(sub_img(tx)); comp(out, rgb, al, W / 2, sub_y); break
    return out

cap = cv2.VideoCapture(SRC); sfps = cap.get(cv2.CAP_PROP_FPS)
if PREVIEW:
    for pt in PREVIEW:
        # find original time for output pt
        for (s0, e0), a0 in zip(segs, acc):
            if a0 <= pt < a0 + e0 - s0: ot = s0 + pt - a0; break
        cap.set(cv2.CAP_PROP_POS_MSEC, ot * 1000); ok, f = cap.read()
        fr = cv2.cvtColor(cv2.resize(f, (W, H)), cv2.COLOR_BGR2RGB)
        # clips need sequential; reopen
        clips = {k: Clip(p) for k, (p, d) in BR.items()}
        img = render(pt, fr)
        cv2.imwrite(f"pv_{pt}.jpg", cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
    sys.exit()

enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-i", "aud.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
fi = 0; nxt = 0.0
while True:
    ok, f = cap.read()
    if not ok: break
    st_src = fi / sfps; fi += 1
    cur = None
    for (s0, e0), a0 in zip(segs, acc):
        if s0 <= st_src < e0: cur = a0 + st_src - s0; break
    if cur is None: continue
    if nxt > cur + 1 / FPS: continue
    fr = cv2.cvtColor(f if f.shape[:2] == (H, W) else cv2.resize(f, (W, H)), cv2.COLOR_BGR2RGB)
    while nxt <= cur + 1e-6:
        enc.stdin.write(render(nxt, fr).tobytes()); nxt += 1 / FPS
enc.stdin.close(); enc.wait()
print("done", round(TOTAL, 2))
