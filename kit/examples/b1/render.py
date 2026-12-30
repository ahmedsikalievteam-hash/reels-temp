import json, subprocess, cv2, numpy as np, sys, math, wave
from PIL import Image, ImageDraw, ImageFont, ImageChops

SRC = "src.mp4"; OUT = sys.argv[1] if len(sys.argv) > 1 else "b1_v1.mp4"
PREVIEW = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
FPS = 30; W, H = 1080, 1920; S = 1.5  # референс 720×1280 → ×1.5
F = "/home/claude/fonts/"

# ---------- нарезка ----------
env = np.load("env.npy"); FL = float(np.percentile(env, 10))
segs = json.load(open("cuts.json"))["segs"]
acc = []; t = 0
for a, b in segs: acc.append(t); t += b - a
TOTAL = t
def o(tt):
    for (a, b), a0 in zip(segs, acc):
        if tt < a: return a0
        if tt <= b: return a0 + tt - a
    return TOTAL

# ---------- слова: тайминги rnnt + форма e2e ----------
RAW = json.load(open("g_raw.json")); E2E = json.load(open("g_e2e.json"))
def norm(x): return x.lower().strip(",.?!«»—:…").replace("ё", "е")
words = []
for w in RAW:
    if max((min(b, w["e"]) - max(a, w["s"])) for a, b in segs) < 0.5 * (w["e"] - w["s"]): continue
    x = w["w"]
    cand = [e for e in E2E if abs(e["s"] - w["s"]) < 0.45 and norm(e["w"]) == norm(x).replace("ё", "е")]
    if cand: x = min(cand, key=lambda e: abs(e["s"] - w["s"]))["w"]
    words.append([w["s"], w["e"], x])
FIX = {"сказать": "сказать:", "Я": "я", "Тем": "тем", "«карта»": "«КАРТА»", "знать": "знать,", "продаёшь": "продаёшь",
       "проблема": "проблема", "разберись,": "разберись:"}
for w in words:
    if w[2] in FIX: w[2] = FIX[w[2]]
def fixat(t0, new):
    w = min(words, key=lambda w: abs(w[0] - t0))
    if abs(w[0] - t0) > 0.15: raise KeyError(t0)
    w[2] = new
fixat(0.60, "Дай"); fixat(41.69, "знать,"); fixat(136.78, "«Я"); fixat(141.58, "пути».")
fixat(161.77, "действительно")
fixat(157.58, "Но"); fixat(28.20, "по-другому:"); fixat(28.36, ""); fixat(11.32, "что-то"); fixat(11.48, "")
fixat(6.12, "8"); fixat(134.10, "50"); fixat(9.20, "продажи —")
fixat(39.13, "а"); fixat(128.94, "— отойди."); fixat(174.52, "и я")
words = [w for w in words if w[2]]
def snap(t):
    k = int(t * 100)
    if env[k] > FL + 10: return t
    for kk in range(k, k + 20):
        if env[kk] > FL + 10: return kk / 100
    return t
def onset(ot):
    k0 = int(ot * 100)
    if env[max(0, k0 - 12):k0 - 2].max() > FL + 14: return ot
    for kk in range(k0 - 15, k0 + 40):
        if env[kk] > FL + 14 and env[kk + 1] > FL + 14: return kk / 100
    return ot
WON = [o(onset(snap(w[0]))) for w in words]
WEND = [o(w[1]) for w in words]
def at(word, after=0.0):  # after — время в ИСХОДНИКЕ
    for i, w in enumerate(words):
        if w[0] >= after - 0.01 and norm(w[2]).startswith(word.lower()): return WON[i]
    raise KeyError(word)
def end_of(word, after=0.0):
    for i, w in enumerate(words):
        if w[0] >= after - 0.01 and norm(w[2]).startswith(word.lower()): return WEND[i]
    raise KeyError(word)

# ---------- шрифты ----------
def inter(sz, wg, op=14):
    f = ImageFont.truetype(F + "inter.ttf", sz); f.set_variation_by_axes([op, wg]); return f
SERIF = F + "b_nsd.ttf"
def fit(mk, txt, width):
    for s in range(10, 300):
        f = mk(s); b = f.getbbox(txt, language="ru")
        if b[2] - b[0] >= width: return s
SUB_SZ = fit(lambda s: inter(s, 400), "Nothing works.", 259 * S)
HOOK_SZ = fit(lambda s: inter(s, 650), "how to get people to buy", 467 * S)
LAB_SZ = fit(lambda s: inter(s, 400), "CURRENT STATE =", 454 * S)
SER_SZ = fit(lambda s: ImageFont.truetype(SERIF, s), "N - Name", 462 * S)
SUB_Y = 1180

MAXBOX = 745
def box_layer(lines, font, cy, pitch, padx, pady, emoji_lines=None):
    """стопка белых плашек с чёрным текстом; каждая строка — своя плашка, плашки по центру"""
    def bw(f):
        capH = f.getbbox("Н", language="ru")[3] - f.getbbox("Н", language="ru")[1]
        return max((lambda t: (f.getbbox(t[1:].lstrip() if t.startswith(("❌", "✅")) else t, language="ru")[2] - f.getbbox(t[1:].lstrip() if t.startswith(("❌", "✅")) else t, language="ru")[0]) + (int(capH * 1.2) if t.startswith(("❌", "✅")) else 0))(t) for t in lines) + 2 * padx
    while bw(font) > MAXBOX:
        font = font.font_variant(size=font.size - 1)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    asc = font.getbbox("ЙА", language="ru"); top_ink = asc[1]
    cap = font.getbbox("Н", language="ru"); capH = cap[3] - cap[1]
    n = len(lines); y_first = cy - (n - 1) * pitch / 2; todo = []
    for i, tx in enumerate(lines):
        ly = y_first + i * pitch
        em = None
        if tx.startswith(("❌", "✅")): em, tx = tx[0], tx[1:].lstrip()
        b = font.getbbox(tx, language="ru"); tw = b[2] - b[0]
        ew = int(capH * 1.05) + int(capH * 0.15) if em else 0
        tot = tw + ew
        x0 = W / 2 - tot / 2
        bx0, bx1 = x0 - padx, x0 + tot + padx
        by0, by1 = ly - capH / 2 - pady, ly + capH / 2 + pady + capH * 0.12
        d.rectangle((int(bx0), int(by0), int(bx1), int(by1)), fill=(255, 255, 255, 255))
        todo.append((em, tx, b, x0, ew, ly, capH))
    for em, tx, b, x0, ew, ly, capH in todo:
        if em:
            e = emoji_img(em, int(capH * 1.05)); im.alpha_composite(e, (int(x0), int(ly - e.height / 2 + capH * 0.06)))
        d.text((x0 + ew - b[0], ly + capH / 2), tx, font=font, fill=(0, 0, 0, 255), anchor="ls", language="ru")
    a = np.asarray(im).astype(np.float32); ys = np.where(a[..., 3].max(1) > 0)[0]; y0, y1 = ys.min(), ys.max() + 1
    return ("t", y0, a[y0:y1, :, :3], a[y0:y1, :, 3] / 255)
def emoji_img(ch, size):
    f = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
    im = Image.new("RGBA", (136, 128), (0, 0, 0, 0)); ImageDraw.Draw(im).text((68, 64), ch, font=f, embedded_color=True, anchor="mm")
    bb = im.getbbox(); im = im.crop(bb)
    return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)

SUBF = inter(SUB_SZ, 400)
def sub_layer(tx, cy=SUB_Y): return box_layer([tx], SUBF, cy, 0, round(9.5 * S), round(9.5 * S))
HOOKF = inter(HOOK_SZ, 650)
LABF = inter(LAB_SZ, 400)
def serif_layer(lines, cy, scale=1.0, maxw=840):
    f = ImageFont.truetype(SERIF, int(SER_SZ * scale))
    while max(f.getlength(t) for t in lines) * 0.98 > maxw: f = ImageFont.truetype(SERIF, f.size - 2)
    cap = f.getbbox("Н")[3] - f.getbbox("Н")[1]
    pitch = cap * 1.18
    a = Image.new("L", (W, H), 0); d = ImageDraw.Draw(a)
    y_first = cy - (len(lines) - 1) * pitch / 2
    for i, tx in enumerate(lines):
        trk = -0.02 * f.size  # плотная разрядка, как у автора
        adv = [f.getlength(tx[:k], language="ru") + k * trk for k in range(len(tx) + 1)]
        b = Image.new("L", (W * 2, H), 0); db = ImageDraw.Draw(b)
        for k, ch in enumerate(tx): db.text((200 + adv[k], y_first + i * pitch + cap / 2), ch, font=f, fill=255, anchor="ls", language="ru")
        cols = np.where(np.asarray(b).max(0) > 0)[0]; dx = int(round(W / 2 - (cols.min() + cols.max() + 1) / 2))
        b = ImageChops.offset(b, dx, 0).crop((0, 0, W, H))
        a = ImageChops.lighter(a, b)
    al = np.asarray(a).astype(np.float32) / 255
    glow = np.clip(cv2.GaussianBlur(al, (0, 0), 9) * 1.1, 0, 1) * 0.55 + cv2.GaussianBlur(al, (0, 0), 3) * 0.35
    alpha = np.clip(al + glow * (1 - al), 0, 1)
    rgb = np.ones((H, W, 3), np.float32) * 255
    ys = np.where(alpha.max(1) > 0.01)[0]; y0, y1 = ys.min(), ys.max() + 1
    return ("t", y0, rgb[y0:y1], alpha[y0:y1])

# ---------- секундомер ----------
TCX, TCY = 157, 285
DIG = ImageFont.truetype(F + "arimo700.ttf", 74)
TIM = {}
def timer_layer(num, frac):
    key = (num, round(frac, 3))
    if key in TIM: return TIM[key]
    sc = 4; im = Image.new("RGBA", (300 * sc, 330 * sc), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy = 150 * sc, 175 * sc
    def C(r, col): d.ellipse((cx - r * sc, cy - r * sc, cx + r * sc, cy + r * sc), fill=col)
    # кнопка сбоку (45°) и головка сверху
    ang = math.radians(-45)
    p0 = (cx + 100 * sc * math.cos(ang), cy + 100 * sc * math.sin(ang)); p1 = (cx + 132 * sc * math.cos(ang), cy + 132 * sc * math.sin(ang))
    d.line((p0, p1), fill=(0, 0, 0, 255), width=14 * sc)
    perp = ang + math.pi / 2; L = 15 * sc
    d.line(((p1[0] - L * math.cos(perp), p1[1] - L * math.sin(perp)), (p1[0] + L * math.cos(perp), p1[1] + L * math.sin(perp))), fill=(0, 0, 0, 255), width=12 * sc)
    d.rectangle((cx - 12 * sc, cy - 132 * sc, cx + 12 * sc, cy - 100 * sc), fill=(0, 0, 0, 255))
    d.rounded_rectangle((cx - 47 * sc, cy - 155 * sc, cx + 47 * sc, cy - 132 * sc), 4 * sc, fill=(0, 0, 0, 255))
    C(113, (0, 0, 0, 255)); C(104, (255, 255, 255, 255)); C(86, (0, 0, 0, 255))
    if frac > 0:
        r = 80 * sc; d.pieslice((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * frac, fill=(255, 255, 255, 255))
    d.text((cx, cy + 2 * sc), str(num), font=ImageFont.truetype(F + "arimo700.ttf", 96 * sc), fill=(255, 255, 255, 255), anchor="mm",
           stroke_width=6 * sc, stroke_fill=(0, 0, 0, 255))
    im = im.resize((300, 330), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    ly = ("i", TCX - 150, TCY - 175, a[..., :3], a[..., 3] / 255)
    TIM[key] = ly; return ly

# ---------- события ----------
EV = []
def ev(t0, t1, kind, p): EV.append((t0, t1, kind, p))
T_HOOK = at("прямо")
def hook_layer(lines, font, cy, pitch, padx, pady):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    capH = font.getbbox("Н", language="ru")[3] - font.getbbox("Н", language="ru")[1]
    bbs = [font.getbbox(t, language="ru") for t in lines]; tw = max(b[2] - b[0] for b in bbs)
    y_first = cy - (len(lines) - 1) * pitch / 2
    d.rectangle((int(W / 2 - tw / 2 - padx), int(y_first - capH / 2 - pady), int(W / 2 + tw / 2 + padx), int(y_first + (len(lines) - 1) * pitch + capH / 2 + pady + capH * 0.25)), fill=(255, 255, 255, 255))
    for i, (t, b) in enumerate(zip(lines, bbs)):
        d.text((W / 2 - (b[2] - b[0]) / 2 - b[0], y_first + i * pitch + capH / 2), t, font=font, fill=(0, 0, 0, 255), anchor="ls", language="ru")
    a = np.asarray(im).astype(np.float32); ys = np.where(a[..., 3].max(1) > 0)[0]; y0, y1 = ys.min(), ys.max() + 1
    return ("t", y0, a[y0:y1, :, :3], a[y0:y1, :, 3] / 255)
HOOK = hook_layer(["За минуту расскажу,", "как сделать так,", "чтобы у тебя покупали"], HOOKF, SUB_Y, round(40 * S), round(10 * S), round(8 * S))
ev(0, T_HOOK, "lay", HOOK)
t_now = at("сейчас", 3.5)
ev(T_HOOK, t_now, "lay", serif_layer(["прямо"], 1080, 0.62))
ev(t_now, at("это", 4.3), "lay", serif_layer(["прямо", "СЕЙЧАС"], 1250, 1.0) if False else None)
EV.pop()
L_NOW = serif_layer(["прямо"], 1080, 0.62); L_NOW2 = serif_layer(["СЕЙЧАС"], 1228, 1.0)
ev(t_now, at("это", 4.3), "lay", L_NOW); ev(t_now, at("это", 4.3), "lay", L_NOW2)
# 1 — назови боль
ev(at("первое"), end_of("боль") + 0.35, "lay", serif_layer(["1 — Назови", "конкретную боль"], 1240))
# плохо / хорошо
ev(at("хочешь"), at("хочешь") + 0.6, "flash", (190, 15, 25))
T_GOOD = at("хорошо", 44.0); ev(T_GOOD, T_GOOD + 0.6, "flash", (15, 95, 35))
# 2 — покажи разрыв (заголовок под субтитрами)
ev(at("покажи"), end_of("быть", 59.0) + 0.35, "lay", serif_layer(["Покажи разрыв"], 1340))
# сейчас / можешь — ярлыки вместо субтитров
t_s = at("сейчас", 104.0)
LAB = {}
def lab(lines): return box_layer(lines, LABF, 0, 0, 1, 1) if False else lines
steps = [(t_s, ["СЕЙЧАС ="]), (at("утра", 105.5), ["СЕЙЧАС =", "❌С утра до вечера"]),
         (at("берешься", 106.3), ["СЕЙЧАС =", "❌С утра до вечера", "❌За каждого клиента"]),
         (at("недоволен", 108.4), ["СЕЙЧАС =", "❌С утра до вечера", "❌За каждого клиента", "❌Недоволен доходом"]),
         (at("а", 110.0), ["А МОЖЕШЬ ="]), (at("меньшим", 111.5), ["А МОЖЕШЬ =", "✅Меньше клиентов"]),
         (at("брать", 113.0), ["А МОЖЕШЬ =", "✅Меньше клиентов", "✅Брать с них больше"]),
         (at("свободного", 115.5), ["А МОЖЕШЬ =", "✅Меньше клиентов", "✅Брать с них больше", "✅Больше свободы"])]
T_LAB_END = end_of("времени", 116.0) + 0.3
_all = [l for _, ls in steps for l in ls]
while True:
    _c = LABF.getbbox("Н")[3] - LABF.getbbox("Н")[1]
    if max(LABF.getlength(l[1:] if l[0] in "❌✅" else l) + (int(_c * 1.2) if l[0] in "❌✅" else 0) for l in _all) + 2 * round(14 * S) <= MAXBOX: break
    LABF = LABF.font_variant(size=LABF.size - 1)
PITCH = round(65 * S * LABF.size / LAB_SZ)
for k, (t0, lines) in enumerate(steps):
    t1 = steps[k + 1][0] if k + 1 < len(steps) else T_LAB_END
    ev(t0, t1, "big", box_layer(lines, LABF, SUB_Y - 40 + (len(lines) - 1) * PITCH / 2, PITCH, round(14 * S), round(13 * S)))
T_BAD2 = at("недоволен", 108.4); ev(T_BAD2, T_BAD2 + 0.6, "flash", (190, 15, 25))
# косячат почти все
ev(at("вот", 129.8), end_of("все", 131.0) + 0.4, "big", serif_layer(["вот тут косячат", "почти все"], 1220))
# ---------- звуки (как в референсе) ----------
SFX = [("sfx/tick.wav", 0.0), ("sfx/sparkle.wav", t_now - 0.08), ("sfx/buzz.wav", at("хочешь") - 0.05),
       ("sfx/ding.wav", T_GOOD - 0.05), ("sfx/buzz2.wav", T_BAD2 - 0.05), ("sfx/soft.wav", at("ценностью") - 0.05)]
SFX_MAXLEN = {0: T_HOOK + 0.05}
T_TIMER_END = end_of("продавать", 156.0)

# ---------- субтитры ----------
chunks = []; cur = []
for i, w in enumerate(words):
    if cur:
        last = words[cur[-1]][2][-1]; txt = " ".join(words[k][2] for k in cur + [i])
        if last in ".?!»…" or (last in ",:—" and len(cur) >= 1) or SUBF.getlength(txt, language="ru") > 520 or len(cur) >= 4: chunks.append(cur); cur = []
    cur.append(i)
if cur: chunks.append(cur)
SUBS = []
for n, c in enumerate(chunks):
    a = WON[c[0]]; b = WON[chunks[n + 1][0]] if n + 1 < len(chunks) else TOTAL
    tx = " ".join(words[k][2] for k in c)
    if tx and tx[0].islower() and (n == 0 or SUBS[-1][2][-1] in ".?!" or SUBS[-1][2][-2:] in (".»", "?»", "!»")): tx = tx[0].upper() + tx[1:]
    SUBS.append((a, min(b, WEND[c[-1]] + 0.5), tx))
json.dump([{"t": round(a, 3), "text": tx} for a, b, tx in SUBS], open("subs.json", "w"), ensure_ascii=False)

def comp(fr, ly):
    if ly is None: return
    if ly[0] == "t":
        _, y0, rgb, al = ly; h = al.shape[0]
        reg = fr[y0:y0 + h].astype(np.float32); a = al[..., None]
        fr[y0:y0 + h] = (reg * (1 - a) + rgb * a).astype(np.uint8)
    else:
        _, x0, y0, rgb, al = ly; h, w_ = al.shape
        reg = fr[y0:y0 + h, x0:x0 + w_].astype(np.float32); a = al[..., None]
        fr[y0:y0 + h, x0:x0 + w_] = (reg * (1 - a) + rgb * a).astype(np.uint8)
GRAD = np.linspace(0.70, 1.0, H)[:, None, None].astype(np.float32)
SC = {}
def render(t, frame):
    fr = frame.copy()
    for t0, t1, kind, p in EV:
        if kind == "flash" and t0 <= t < t1:
            u = t - t0; pk = 0.62 * (u / 0.07 if u < 0.07 else (1 if u < 0.17 else max(0, 1 - (u - 0.17) / 0.38)))
            a = GRAD * pk; fr = (fr.astype(np.float32) * (1 - a) + np.array(p, np.float32) * a).astype(np.uint8)
    big = False; lay = False
    for t0, t1, kind, p in EV:
        if not (t0 <= t < t1): continue
        if kind == "lay": comp(fr, p); lay = True
        elif kind == "big": comp(fr, p); big = True
    if not big and t >= T_HOOK:
        for a, b, tx in SUBS:
            if a <= t < b:
                if tx not in SC: SC[tx] = sub_layer(tx)
                # во время заголовка «прямо СЕЙЧАС» / «назови боль» субтитр не нужен
                if any(t0 <= t < t1 and kind == "lay" and p is not None and p[1] < SUB_Y + 40 and p[1] + p[3].shape[0] > SUB_Y - 40 for t0, t1, kind, p in EV): break
                comp(fr, SC[tx]); break
    el = min(t, T_TIMER_END) / T_TIMER_END
    num = max(0, math.ceil(59 * (1 - el) - 1e-6)) if t > 0 else 59
    comp(fr, timer_layer(min(59, num), round(el * 240) / 240))
    return fr

def src_frame(cap, st):
    cap.set(cv2.CAP_PROP_POS_MSEC, st * 1000); ok, f = cap.read()
    return cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2RGB), (W, H), interpolation=cv2.INTER_LANCZOS4)
cap = cv2.VideoCapture(SRC); sfps = cap.get(cv2.CAP_PROP_FPS)
if PREVIEW:
    for pt in PREVIEW:
        for (a, b), a0 in zip(segs, acc):
            if a0 <= pt < a0 + b - a: st = a + pt - a0; break
        cv2.imwrite(f"pv_{pt}.jpg", cv2.cvtColor(render(pt, src_frame(cap, st)), cv2.COLOR_RGB2BGR))
    json.dump({"total": TOTAL, "subs": SUBS, "ev": [(a, b, k) for a, b, k, _ in EV], "sfx": SFX}, open("plan.json", "w"), ensure_ascii=False, indent=0)
    sys.exit()

# ---------- звук: голос + эффекты ----------
parts = "".join(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={b-a-0.02}:d=0.02[a{i}];" for i, (a, b) in enumerate(segs))
fc = parts + "".join(f"[a{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=0:a=1[ao]"
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", SRC, "-filter_complex", fc, "-map", "[ao]", "-ar", "48000", "-ac", "2", "voice.wav"], check=True)
def rd(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "2", "-ar", "48000", "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, 2).copy()
mix = rd("voice.wav")
for j, (p, t0) in enumerate(SFX):
    s = rd(p)
    if j in SFX_MAXLEN:
        L = int(SFX_MAXLEN[j] * 48000); s = s[:L].copy(); fd = min(len(s), 2400); s[-fd:] *= np.linspace(1, 0, fd)[:, None]
    s = s * 0.56  # голос Ахмеда на 5 дБ тише голоса автора — звуки в той же пропорции
    k = int(max(0, t0) * 48000); n = min(len(s), len(mix) - k)
    if n > 0: mix[k:k + n] += s[:n]
mix = np.clip(mix, -1, 1)
with wave.open("aud.wav", "wb") as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(48000); wf.writeframes((mix * 32767).astype(np.int16).tobytes())

enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-i", "aud.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
cap = cv2.VideoCapture(SRC)
fi = -1; nxt = 0.0
while True:
    ok, f = cap.read()
    if not ok: break
    fi += 1; s = fi / sfps; cur = None
    for (a, b), a0 in zip(segs, acc):
        if a <= s < b: cur = a0 + s - a; break
    if cur is None: continue
    fr = None
    while nxt <= cur + 1e-6:
        if fr is None: fr = cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2RGB), (W, H), interpolation=cv2.INTER_LANCZOS4)
        enc.stdin.write(render(nxt, fr).tobytes()); nxt += 1 / FPS
enc.stdin.close(); enc.wait()
print("done", round(TOTAL, 2))
