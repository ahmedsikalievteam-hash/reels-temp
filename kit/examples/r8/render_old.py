import json, subprocess, cv2, numpy as np, sys
from PIL import Image, ImageDraw, ImageFont, ImageChops

SRC = "raw.mp4"; OUT = sys.argv[1] if len(sys.argv) > 1 else "r5_v1.mp4"
PREVIEW = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
FPS = 30; W, H = 1080, 1920
F = "/home/claude/fonts/"

# ---------- cuts (false starts) + true-silence trimming ----------
AUD0 = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=start_time", "-of", "csv=p=0", SRC], capture_output=True, text=True).stdout.strip() or 0)
env = np.concatenate([np.full(int(round(AUD0 * 100)), -90.0), np.load("env.npy")])
START, END = 0.84, 83.85
FALSE = [(20.45, 23.30),   # first «А когда рядом и чистая половина, и грязная» -> keep the repeat
         (28.10, 28.66),   # «в-» stutter/click before «Второе» right after «сравнить»
         (33.68, 34.38),   # false start «Чисты…» -> keep «Чистые ступеньки»
         (40.78, 45.95),   # first «Как сделать это у себя? Покажи, как у клиента было до тебя.» -> keep the full repeat
         (57.55, 64.68),   # first «Тогда, возможно, надо начать,» -> keep the 2nd full take «Тогда, возможно, надо начать с самого предложения.»
         (67.30, 77.40)]   # messy CTA takes -> keep the last clean CTA
KEEP = []; cur = START
for a, b in FALSE: KEEP.append((cur, a)); cur = b
KEEP.append((cur, END))
sil = cv2.blur((env < -48).astype(np.float32).reshape(1, -1), (3, 1)).ravel() > 0.99
segs = []
for A, B in KEEP:
    cuts = []; s0 = None
    for k in range(int(A * 100), min(len(env), int(B * 100))):
        if sil[k] and s0 is None: s0 = k / 100
        if not sil[k] and s0 is not None:
            if k / 100 - s0 >= 0.40: cuts.append((s0 + 0.10, k / 100 - 0.12))
            s0 = None
    c = A
    for c0, c1 in cuts:
        if c0 <= A or c1 >= B: continue
        segs.append([c, c0]); c = c1
    segs.append([c, B])
acc = []; t = 0
for a, b in segs: acc.append(t); t += b - a
TOTAL = t
def o(tt):
    for (a, b), a0 in zip(segs, acc):
        if tt < a: return a0
        if tt <= b: return a0 + tt - a
    return TOTAL
if not PREVIEW:
    parts = "".join(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b-a-0.03}:d=0.03[a{i}];" for i, (a, b) in enumerate(segs))
    fc = parts + "".join(f"[a{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=0:a=1[ao]"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", SRC, "-filter_complex", fc, "-map", "[ao]", "-ar", "48000", "aud.wav"], check=True)

# ---------- words ----------
w1 = [w for w in json.load(open("words_med.json")) if w[0] < 57.5]
for w_ in w1:
    if w_[2] == "Чистые" and 34 < w_[0] < 34.4: w_[0] = 34.42  # starts right after the cut false start
w2 = [[64.74, 65.08, "тогда,"], [65.10, 65.62, "возможно,"], [65.78, 65.88, "надо"], [65.88, 66.20, "начать"], [66.20, 66.34, "с"], [66.34, 66.56, "самого"], [66.56, 67.20, "предложения."],
      [77.42, 77.82, "Напиши"], [77.82, 78.00, "слово"], [78.00, 78.34, "«КАРТА»"], [78.34, 78.42, "в"], [78.42, 78.88, "комментариях,"], [78.88, 79.00, "и"], [79.00, 79.12, "я"], [79.12, 79.30, "скину"],
      [79.30, 79.80, "бесплатную"], [79.80, 80.08, "Карту"], [80.08, 80.50, "дохода,"], [80.60, 80.76, "которая"], [80.76, 81.16, "поможет"], [81.16, 81.38, "тебе"], [81.38, 81.96, "продавать"],
      [81.96, 82.52, "чаще,"], [82.88, 83.08, "больше"], [83.08, 83.36, "и"], [83.36, 83.68, "дороже."]]
words = []
for a, b, x in w1 + w2:
    if words and x.startswith("-"): words[-1][2] += x; words[-1][1] = b; continue
    words.append([a + AUD0, b + AUD0, x])
FIX = {"продает.": "продаёт.", "мой": "моет", "ступенький": "ступеньки", "было-стало.": "«было — стало».", "получать": "получает", "еще": "ещё", "четко": "чётко", "Все": "Все"}
for w in words: w[2] = FIX.get(w[2], w[2])
words = [w for w in words if any(A - 0.02 <= w[0] < B for A, B in KEEP)]
for w in words:
    if w[2] == "вот" and w[0] < 1.5: w[2] = "Вот"
    if w[2] == "а" and 23.0 < w[0] < 23.6: w[2] = "А"
def onset(ot):
    if env[int((ot - 0.08) * 100)] > -42: return ot + 0.06
    for kk in range(int((ot - 0.15) * 100), int((ot + 0.5) * 100)):
        if env[kk] > -36 and env[kk + 1] > -36: return kk / 100 + 0.04
    return ot
WON = [o(onset(w[0])) for w in words]
# phrase chunks like the reference: ≤4 words / ≤24 chars, break after punctuation
chunks = []; cur = []
for i, w in enumerate(words):
    if cur:
        ln = sum(len(words[k][2]) + 1 for k in cur) + len(w[2])
        last = words[cur[-1]][2][-1]
        if last in ".?!" or (last in ",:" and len(cur) >= 2) or len(cur) >= 4 or ln > 24: chunks.append(cur); cur = []
    cur.append(i)
if cur: chunks.append(cur)
SUBS = []
for n, c in enumerate(chunks):
    a = WON[c[0]]; b = WON[chunks[n + 1][0]] if n + 1 < len(chunks) else TOTAL
    SUBS.append((a, min(b, o(words[c[-1]][1]) + 0.5), " ".join(words[k][2] for k in c)))
def at(word, after=0.0):
    for i, w in enumerate(words):
        if w[0] >= after - 0.01 and w[2].lower().strip(",.?!«»").startswith(word.lower()): return WON[i]
    raise KeyError(word)

# ---------- text rendering ----------
def layer_text(lines, font_fn, size, var=None, outline=4, shadow=0.55, fill=(255, 255, 255), tr=0):
    """lines: list of (text, center_y). returns (y0, rgb, alpha)"""
    f = ImageFont.truetype(font_fn, size)
    if var: f.set_variation_by_axes(var)
    a = Image.new("L", (W, H), 0); d = ImageDraw.Draw(a)
    for tx, cy in lines:  # each line centred by its real ink, not by advance width
        adv = [f.getlength(tx[:k], language="ru") + k * tr for k in range(len(tx) + 1)]
        b = Image.new("L", (W, H), 0); db = ImageDraw.Draw(b)
        for k, ch in enumerate(tx): db.text((200 + adv[k], cy), ch, font=f, fill=255, anchor="lm", language="ru")
        cols = np.where(np.asarray(b).max(0) > 0)[0]; dx = int(round(W / 2 - (cols.min() + cols.max() + 1) / 2))
        a.paste(ImageChops.lighter(a, ImageChops.offset(b, dx, 0)))
    al = np.asarray(a).astype(np.float32)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * outline + 1, 2 * outline + 1))
    ol = cv2.GaussianBlur(cv2.dilate(al, k), (0, 0), 1.0) / 255 * 0.85
    sh = cv2.GaussianBlur(al, (0, 0), 7) / 255 * shadow
    ta = al / 255; alpha = np.clip(ta + np.maximum(ol, sh) * (1 - ta), 0, 1)
    rgb = np.zeros((H, W, 3), np.float32) + np.array(fill, np.float32) * (ta / np.maximum(alpha, 1e-3))[..., None]
    ys = np.where(alpha.max(1) > 0.01)[0]; y0, y1 = ys.min(), ys.max() + 1
    return ("t", y0, rgb[y0:y1], alpha[y0:y1])
MONT = F + "montserrat.ttf"; LIT = F + "g_merri900.ttf"; OSW = F + "g_oswald500.ttf"
def fit(fn, en, width, var=None):
    for s in range(20, 220):
        f = ImageFont.truetype(fn, s)
        if var: f.set_variation_by_axes(var)
        if f.getlength(en) >= width: return s
SUB_SIZE = fit(MONT, "This video proves that", 580, [650])
SUB_Y = 1235  # below his lips (mouth ends ~1120 in this take) — Ахмед 13.12
def sub_layer(tx): return layer_text([(tx, SUB_Y)], MONT, SUB_SIZE, [650], outline=3, shadow=0.6)
BIG = fit(LIT, "Контраст", 583)  # same on-screen width as "Contrast" in the reference
L_CONTRAST = layer_text([("Контраст", 1235)], LIT, BIG, outline=5, shadow=0.7)
L_CONTRAST2 = layer_text([("Контраст", 1235), ("ПРОДАЁТ", 1235 + int(BIG * 1.0))], LIT, BIG, outline=5, shadow=0.7)
LBL = fit(OSW, "2) The Contrast Effect", 667)
L_T1 = layer_text([("1) Трансформация", 1345)], OSW, LBL, outline=3, shadow=0.6)
L_T1b = layer_text([("1) Трансформация", 1345), ("НЕЗАКРЫТАЯ ПЕТЛЯ", 1496)], OSW, LBL, outline=3, shadow=0.6)
_ar = layer_text([("↓", 1421)], "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", int(LBL * 0.8), outline=3, shadow=0.6)
def _merge(a, b):
    y0 = min(a[1], b[1]); y1 = max(a[1] + a[3].shape[0], b[1] + b[3].shape[0])
    rgb = np.zeros((y1 - y0, W, 3), np.float32); al = np.zeros((y1 - y0, W), np.float32)
    for _, yy, r, aa in (a, b):
        sl = slice(yy - y0, yy - y0 + aa.shape[0]); x = aa[..., None]
        rgb[sl] = rgb[sl] * (1 - x) + r * x; al[sl] = al[sl] + aa * (1 - al[sl])
    return ("t", y0, rgb, al)
L_T1b = _merge(L_T1b, _ar)
L_T2 = layer_text([("2) Эффект контраста", 1360)], OSW, LBL, outline=3, shadow=0.6)
def twelve(with_eyes):
    f = ImageFont.truetype(OSW, LBL); a = Image.new("L", (W, H), 0); d = ImageDraw.Draw(a)
    d.text((W * 0.39, 1400), "1)", font=f, fill=255, anchor="mm"); d.text((W * 0.61, 1400), "2)", font=f, fill=255, anchor="mm")
    al = np.asarray(a).astype(np.float32); k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    ol = cv2.GaussianBlur(cv2.dilate(al, k), (0, 0), 1.0) / 255 * 0.85; ta = al / 255
    alpha = np.clip(ta + ol * (1 - ta), 0, 1); rgb = np.repeat((255 * ta / np.maximum(alpha, 1e-3))[..., None], 3, 2)
    out = [("t", 1300, rgb[1300:1520], alpha[1300:1520])]
    if with_eyes: out.append(emoji("👀", W * 0.5, 1400, 64))
    return out
def emoji(ch, cx, cy, size):
    f = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
    im = Image.new("RGBA", (136, 128), (0, 0, 0, 0)); ImageDraw.Draw(im).text((68, 64), ch, font=f, embedded_color=True, anchor="mm")
    im = im.resize((int(size * 136 / 128), size), Image.LANCZOS); a = np.asarray(im).astype(np.float32)
    return ("i", int(cx - im.width / 2), int(cy - im.height / 2), a[..., :3], a[..., 3] / 255)
def pill(text, cx, cy):  # like the reference "17.4M views": big bold text, white rounded plate, everything centred
    def F_(sz):
        f = ImageFont.truetype(MONT, sz); f.set_variation_by_axes([750]); return f
    sz = 20
    while F_(sz + 1).getlength(text, language="ru") <= 470: sz += 1
    f = F_(sz); l, t_, r, b = f.getbbox(text, language="ru"); tw, th = r - l, b - t_; px, py = 34, 30
    x0, y0, x1, y1 = int(round(cx - tw / 2 - px)), int(round(cy - th / 2 - py)), int(round(cx + tw / 2 + px)), int(round(cy + th / 2 + py))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0, y0, x1, y1), 22, fill=(255, 255, 255, 255))
    d.text((cx - tw / 2 - l, cy - th / 2 - t_), text, font=f, fill=(0, 0, 0), language="ru")
    a = np.asarray(im).astype(np.float32)[y0:y1 + 1]
    return ("t", y0, a[..., :3], a[..., 3] / 255)
def views_label(text, x, y):
    im = Image.new("RGBA", (300, 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(MONT, 28); f.set_variation_by_axes([600])
    d.text((4, 25), "▷ " + text, font=f, fill=(255, 255, 255), anchor="lm", stroke_width=1, stroke_fill=(30, 30, 30))
    a = np.asarray(im).astype(np.float32); return ("i", x, y, a[..., :3], a[..., 3] / 255)
def red_arrow(x0, y0, x1, y1):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line((x0, y0, x1, y1), fill=(220, 20, 20, 255), width=12)
    import math
    ang = math.atan2(y1 - y0, x1 - x0); L = 34
    for s in (+0.55, -0.55):
        d.line((x1, y1, x1 - L * math.cos(ang + s), y1 - L * math.sin(ang + s)), fill=(220, 20, 20, 255), width=12)
    a = np.asarray(im).astype(np.float32); ys = np.where(a[..., 3].max(1) > 0)[0]; y0_, y1_ = ys.min(), ys.max() + 1
    return ("t", y0_, a[y0_:y1_, :, :3], a[y0_:y1_, :, 3] / 255)

# ---------- the stairs video (cleaned) ----------
BR = []; cap_b = cv2.VideoCapture("broll_clean.mp4")
while True:
    ok, f = cap_b.read()
    if not ok: break
    BR.append(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
NB = len(BR)
def inset_frame(k, box):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    src = BR[max(0, min(NB - 1, k))]
    sc = max(w / 720, h / 1280); im = cv2.resize(src, (int(720 * sc), int(1280 * sc)), interpolation=cv2.INTER_AREA)
    ox = (im.shape[1] - w) // 2; oy = (im.shape[0] - h) // 2
    return im[oy:oy + h, ox:ox + w]
TOP = 1320; KS = 0.85
def mv(box):
    x0, y0, x1, y1 = box; cx = W / 2; w, h = (x1 - x0) * KS, (y1 - y0) * KS
    return (int(cx - w / 2), TOP, int(cx + w / 2), min(H - 8, int(TOP + h)))
def mp_(x, y, box):  # map a point that sat on an old inset box to the moved one
    x0, y0, x1, y1 = box; cx = (x0 + x1) / 2
    return (W / 2 + (x - cx) * KS, TOP + (y - y0) * KS)
INS = mv((312, 1103, 717, 1755))

# ---------- events ----------
EV = []  # (t0, t1, kind, payload)
def ev(t0, t1, kind, payload): EV.append((t0, t1, kind, payload))
w = at
t_hook_end = w("Парень")
ev(0, w("контраст"), "inset", (INS, 0)); ev(0, t_hook_end, "lay", [pill("17,4 млн просмотров", W / 2, INS[3] - 60)])
ev(w("контраст"), w("продаёт"), "big", L_CONTRAST); ev(w("продаёт"), t_hook_end, "big", L_CONTRAST2)
ev(w("контраст"), t_hook_end, "inset", (INS, 0))
ev(t_hook_end, t_hook_end + NB / 30, "full", 0)
B17 = mv((347, 1095, 711, 1737)); ev(w("собрал"), w("из"), "inset", (B17, 40)); ev(w("собрал"), w("из"), "lay", [views_label("17,2 млн", B17[0] + 12, B17[3] - 56)])
ev(w("двух"), w("просмотры"), "lay", twelve(False)); ev(w("просмотры"), w("Первое"), "lay", twelve(True))
ev(w("Первое"), w("Тебе"), "lay", [L_T1]); ev(w("Тебе"), w("А", 23.0), "lay", [L_T1b])
SBS0 = (323, 1110, 717, 1818); SBS = mv(SBS0)
ev(w("А", 23.0), w("Второе", 28.0), "inset", (SBS, 60))
ev(w("ты", 25.0), w("Второе", 28.0), "lay", [red_arrow(*mp_(400, 1480, SBS0), *mp_(455, 1545, SBS0)), red_arrow(*mp_(700, 1460, SBS0), *mp_(640, 1530, SBS0))])
ev(w("Это", 31.5), w("Чистые"), "lay", [L_T2])
BOK0 = (515, 1095, 711, 1752); ev(w("Чистые"), w("но", 36.5), "inset", (mv(BOK0), 115)); ev(w("Чистые"), w("но", 36.5), "lay", [emoji("✅", *mp_(584, 1210, BOK0), 64)])
ev(w("но", 36.5), w("и", 39.0), "inset", (mv((323, 1095, 705, 1762)), 100))
BM0 = (312, 1095, 660, 1752); ev(w("и", 39.0), w("Как", 45.0), "inset", (mv(BM0), 121)); ev(w("и", 39.0), w("Как", 45.0), "lay", [emoji("💰", *mp_(518, 1272, BM0), 56), emoji("💰", *mp_(596, 1272, BM0), 56)])

def comp(fr, ly):
    if ly[0] == "t":
        _, y0, rgb, al = ly; h = al.shape[0]
        reg = fr[y0:y0 + h].astype(np.float32); a = al[..., None]
        fr[y0:y0 + h] = (reg * (1 - a) + rgb * a).astype(np.uint8)
    else:
        _, x0, y0, rgb, al = ly; h, w_ = al.shape
        reg = fr[y0:y0 + h, x0:x0 + w_].astype(np.float32); a = al[..., None]
        fr[y0:y0 + h, x0:x0 + w_] = (reg * (1 - a) + rgb * a).astype(np.uint8)
SC = {}
def render(t, frame):
    fr = frame.copy()
    big = False
    for t0, t1, kind, p in EV:
        if not (t0 <= t < t1): continue
        k = int((t - t0) * 30)
        if kind == "full":
            fr = cv2.resize(BR[min(NB - 1, k)], (W, H), interpolation=cv2.INTER_CUBIC)
        elif kind == "inset":
            box, start = p; fr[box[1]:box[3], box[0]:box[2]] = inset_frame(start + k % max(1, NB - start), box)
    for t0, t1, kind, p in EV:
        if not (t0 <= t < t1): continue
        if kind == "lay":
            for ly in p: comp(fr, ly)
        elif kind == "big": comp(fr, p); big = True
    if not big:
        for a, b, tx in SUBS:
            if a <= t < b:
                if tx not in SC: SC[tx] = sub_layer(tx)
                comp(fr, SC[tx]); break
    return fr

cap = cv2.VideoCapture(SRC); sfps = cap.get(cv2.CAP_PROP_FPS)
if PREVIEW:
    for pt in PREVIEW:
        for (a, b), a0 in zip(segs, acc):
            if a0 <= pt < a0 + b - a: st = a + pt - a0; break
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(st * sfps))); ok, f = cap.read()
        cv2.imwrite(f"pv_{pt}.jpg", cv2.cvtColor(render(pt, cv2.cvtColor(f, cv2.COLOR_BGR2RGB)), cv2.COLOR_RGB2BGR))
    json.dump({"segs": segs, "total": TOTAL, "ev": [(a, b, k) for a, b, k, _ in EV], "subs": SUBS}, open("plan.json", "w"), ensure_ascii=False)
    sys.exit()
enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-i", "aud.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
fi = -1; nxt = 0.0
while True:
    ok, f = cap.read()
    if not ok: break
    fi += 1; s = fi / sfps; cur = None
    for (a, b), a0 in zip(segs, acc):
        if a <= s < b: cur = a0 + s - a; break
    if cur is None: continue
    fr = cv2.cvtColor(f, cv2.COLOR_BGR2RGB)
    while nxt <= cur + 1e-6:
        enc.stdin.write(render(nxt, fr).tobytes()); nxt += 1 / FPS
enc.stdin.close(); enc.wait()
print("done", round(TOTAL, 2))
