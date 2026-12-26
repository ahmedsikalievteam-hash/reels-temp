# «Эмоциональная незрелость» — копия @bryanlowwww. v1
import json, subprocess, sys, numpy as np, cv2, re
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[1]; PREVIEW = sys.argv[2] if len(sys.argv) > 2 else None
F = "/home/claude/fonts/montserrat.ttf"; W, H = 1080, 1920
def font(sz, wt):
    f = ImageFont.truetype(F, sz); f.set_variation_by_axes([wt]); return f
def fit(text, width, wt):
    s = 10
    while font(s + 1, wt).getlength(text) <= width: s += 1
    return s
# размеры из референса (720→1080, ×1.5)
HOOK_SZ = fit("How do you know if you're", 705, 550)
SUB_SZ = fit("emotional immaturity is", 363, 500)
TIT_SZ = fit("#1 - Shut up first", 490, 500)
NUM_SZ = 10
while True:
    bb = ImageDraw.Draw(Image.new("L", (10, 10))).textbbox((0, 0), "#1", font=font(NUM_SZ + 1, 700))
    if bb[3] - bb[1] > 57: break
    NUM_SZ += 1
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
# ---------- слова ----------
def snap(t):
    k = int(t * 100)
    if env[k] > FL + 10: return t
    for kk in range(k, k + 20):
        if env[kk] > FL + 10: return kk / 100
    return t
words = []
for w in json.load(open("g_e2e.json")):
    w["s"] = snap(w["s"]); w["e"] = min(max(w["e"], w["s"] + 0.04), w["s"] + 0.8)
    if max((min(b, w["e"]) - max(a, w["s"])) for a, b in segs) < 0.5 * (w["e"] - w["s"]): continue
    words.append([w["s"], w["e"], w["w"]])
FIX = {"извиняются": "извинятся"}
PUNCT = {"молчит": ".", "третье": ":", "пятое": ":", "четвёртое": ":", "нормально": ".", "другой": ":", "согласились": ",", "связь": ","}
for w in words:
    if w[2].lower() == "значит,": w[2] = w[2][:-1]
    key = re.sub(r"[^\wё-]", "", w[2].lower())
    if key in PUNCT and w[2][-1] not in ".?!": w[2] = re.sub(r"[,.:]$", "", w[2]) + PUNCT[key]
def onset(ot):
    k0 = int(ot * 100)
    if env[max(0, k0 - 12):k0 - 2].max() > FL + 14: return ot
    for kk in range(k0 - 15, k0 + 40):
        if env[kk] > FL + 14 and env[kk + 1] > FL + 14: return kk / 100
    return ot
WON = [o(onset(w[0])) for w in words]
def clean(x):  # как в референсе: строчные, без точек и запятых
    x = FIX.get(x, x)
    x = x.lower().replace("ё", "е") if False else x.lower()
    return re.sub(r"[.,;:!—]+$", "", x).strip()
fs = font(SUB_SZ, 500)
def lines_of(ws):
    # 2 строки примерно поровну
    best = None
    for k in range(1, len(ws)):
        a, b = " ".join(ws[:k]), " ".join(ws[k:])
        m = max(fs.getlength(a), fs.getlength(b))
        if best is None or m < best[0]: best = (m, [a, b])
    if fs.getlength(" ".join(ws)) <= 380 and len(ws) <= 3: return [" ".join(ws)]
    return best[1] if len(ws) > 1 else [ws[0]]
words = [w for w in words if w[2].strip() not in ("—", "-")]
WON = [o(onset(w[0])) for w in words]
WD = lambda ks: fs.getlength(" ".join(clean(words[k][2]) for k in ks))
# предложения → фразы по запятым → куски ≤ 2 строк (как у автора: 2 строки по ~3 слова)
MAXW = 720
sents = []; cur = []
for i, w in enumerate(words):
    cur.append(i)
    if w[2][-1] in ".?!" or (w[2][-1] == "»" and len(w[2]) > 1 and w[2][-2] in ".?!"): sents.append(cur); cur = []
if cur: sents.append(cur)
def split_even(ks):
    n = max(1, round(WD(ks) / MAXW + 0.49))
    if n == 1: return [ks]
    tot = WD(ks); out = []; c = []
    for k in ks:
        c.append(k)
        if WD(c) >= tot / n * 0.92 and len(out) < n - 1: out.append(c); c = []
    if c: out.append(c)
    return out
chunks = []
for sn in sents:
    cl = []; c = []
    for k in sn:
        c.append(k)
        if words[k][2][-1] in ",:—": cl.append(c); c = []
    if c: cl.append(c)
    acc_ = []
    for c in cl:
        if acc_ and WD(acc_ + c) <= MAXW and words[acc_[-1]][2][-1] != ":": acc_ += c
        else:
            if acc_: chunks += split_even(acc_)
            acc_ = list(c)
    if acc_: chunks += split_even(acc_)
k = 0
while k < len(chunks):
    if len(chunks[k]) == 1 and k > 0 and WD(chunks[k-1] + chunks[k]) <= 700 and words[chunks[k-1][-1]][2][-1] not in ".?!":
        chunks[k-1] += chunks[k]; del chunks[k]; continue
    k += 1
SUBS = []
for n, c in enumerate(chunks):
    a = WON[c[0]]; b = WON[chunks[n + 1][0]] if n + 1 < len(chunks) else TOTAL
    SUBS.append((a, min(b, o(words[c[-1]][1]) + 0.6), lines_of([clean(words[k][2]) for k in c])))
json.dump([{"t": round(a, 3), "text": " ".join(l)} for a, b, l in SUBS], open("subs.json", "w"), ensure_ascii=False)
def at(word, after=0.0):
    for i, w in enumerate(words):
        if w[0] >= after - 0.01 and w[2].lower().strip(",.?!«»—:").startswith(word.lower()): return i
    raise KeyError(word)
def sent_end(i):  # конец первой фразы пункта
    for k in range(i, len(words)):
        if words[k][2][-1] in ".?!": return o(words[k][1]) + 0.15
    return TOTAL
TITLES = []
def T(w0, af, w1, lines, kind, tail=0.35):
    i = at(w0, af); j = at(w1, words[i][0])
    TITLES.append((WON[i], o(words[j][1]) + tail, lines, kind))
T("как", 0, "незрелый", ["Как тебе понять, что ты", "эмоционально незрелый"], "hook")
T("первое", 28, "молчанием", ["#1"], "num"); T("второе", 43, "можно", ["#2"], "num"); T("третье", 63, "войну", ["#3"], "num")
T("четв", 76, "счёт", ["#4"], "num"); T("пятое", 92, "другой", ["#5"], "num")
T("первое", 107, "молчит", ["#1 - Сначала молчит"], "tit", 0.6); T("второе", 113, "себя", ["#2 - Смотрит на себя"], "tit", 0.6)
T("третье", 124, "часть", ["#3 - Полностью отвечает", "за свою часть"], "tit", 0.6)
# ---------- слои ----------
def layer(lines, f, cy, pitch, shadow=0.45):
    im = Image.new("RGBA", (W, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    n = len(lines); y0 = 200 - pitch * (n - 1) / 2
    sh = Image.new("RGBA", (W, 400), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    for k, l in enumerate(lines):
        bb = d.textbbox((0, 0), l, font=f, anchor="ls")
        x = (W - (bb[2] - bb[0])) / 2 - bb[0]  # центр по чернилам
        y = y0 + k * pitch
        mid = d.textbbox((0, 0), "Нн", font=f, anchor="ls"); y += -(mid[1] + mid[3]) / 2
        d.text((x, y), l, font=f, fill=(255, 255, 255, 255), anchor="ls")
        ds.text((x + 2, y + 3), l, font=f, fill=(0, 0, 0, int(255 * shadow)), anchor="ls")
    from PIL import ImageFilter
    sh = sh.filter(ImageFilter.GaussianBlur(4)); sh.alpha_composite(im)
    a = np.array(sh); top = int(cy - 200)
    return top, cv2.cvtColor(a, cv2.COLOR_RGBA2BGRA)
cache = {}
def get(key, maker):
    if key not in cache: cache[key] = maker()
    return cache[key]
SUB_Y = 1215; SUB_P = round(23 * 1.5 * SUB_SZ / SUB_SZ)
def blend(fr, lay):
    top, a = lay; y0 = max(0, top); y1 = min(H, top + a.shape[0]); s = a[y0 - top:y1 - top]
    al = s[:, :, 3:4].astype(np.float32) / 255
    fr[y0:y1] = (fr[y0:y1] * (1 - al) + s[:, :, :3] * al).astype(np.uint8)
TY = [338, 494, 467, 463, 412, 389, 370, 402, 356]  # центр заголовка: на волосах, ≥45 px над лбом (замер по кадрам, 21.12)
def draw(fr, t):
    for (a, b, lines, kind), cy in zip(TITLES, TY):
        if a - 0.01 <= t < b:
            if kind == "hook": blend(fr, get(("h",) + tuple(lines), lambda: layer(lines, font(HOOK_SZ, 550), cy, 58)))
            elif kind == "num": blend(fr, get(("n",) + tuple(lines), lambda: layer(lines, font(NUM_SZ, 700), cy, 60)))
            else: blend(fr, get(("t",) + tuple(lines), lambda: layer(lines, font(TIT_SZ, 500), cy, 62)))
    for a, b, lines in SUBS:
        if a - 0.01 <= t < b:
            blend(fr, get(("s",) + tuple(lines), lambda: layer(lines, fs, SUB_Y, 35, 0.6)))
json.dump({"total": TOTAL, "titles": [(a, b, l) for a, b, l, k in TITLES], "subs": SUBS}, open("plan.json", "w"), ensure_ascii=False, indent=0)
# ---------- кадр: чуть ближе и по центру (по скриншоту Ахмеда 21.12) ----------
Z = 1.16; CX = 470; Y0 = 60
X0 = max(0, int(CX - W / Z / 2)); CW, CH = int(W / Z), int(H / Z)
def frame_crop(f): return cv2.resize(f[Y0:Y0 + CH, X0:X0 + CW], (W, H), interpolation=cv2.INTER_LINEAR)
# ---------- видео ----------
def src_t(tt):
    for (a, b), a0 in zip(segs, acc):
        if tt < a0 + (b - a): return a + tt - a0
    return segs[-1][1]
if PREVIEW:
    cap = cv2.VideoCapture("raw.mp4")
    for p in PREVIEW.split(","):
        tt = float(p); cap.set(cv2.CAP_PROP_POS_MSEC, src_t(tt) * 1000); ok, fr = cap.read(); fr = frame_crop(fr); draw(fr, tt); cv2.imwrite(f"pv_{tt}.jpg", fr)
    raise SystemExit
parts = "".join(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={b-a-0.02}:d=0.02[a{i}];" for i, (a, b) in enumerate(segs))
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "raw.mp4", "-filter_complex", parts + "".join(f"[a{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=0:a=1[ao]", "-map", "[ao]", "-ar", "48000", "aud.wav"], check=True)
FPS = 30; N = int(TOTAL * FPS)
rd = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", "raw.mp4", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", "aud.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
si = -1; fr = None
for n in range(N):
    tt = n / FPS; need = int(round(src_t(tt) * FPS))
    while si < need:
        buf = rd.stdout.read(W * H * 3)
        if not buf: break
        fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3); si += 1
    out = frame_crop(fr); draw(out, tt); enc.stdin.write(out.tobytes())
enc.stdin.close(); enc.wait(); rd.kill(); print("done", round(TOTAL, 2))
