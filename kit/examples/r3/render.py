import json, subprocess, cv2, numpy as np, sys
from PIL import Image, ImageDraw, ImageFont

SRC = "raw.mp4"; OUT = sys.argv[1] if len(sys.argv) > 1 else "r3_v1.mp4"
PREVIEW = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
FPS = 30; W, H = 1080, 1920

# ---- timeline (audio start offset handled) ----
AUD0 = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=start_time", "-of", "csv=p=0", SRC], capture_output=True, text=True).stdout.strip() or 0)
env = np.concatenate([np.full(int(round(AUD0 * 100)), -90.0), np.load("env.npy")])
KEEP = [(0.0, 27.08), (27.74, 34.62), (47.70, 54.95)]  # 27.1-27.7: false start «но и на то…» — keep the retake  # drop failed CTA takes, keep last clean one
sil = cv2.blur((env < -48).astype(np.float32).reshape(1, -1), (3, 1)).ravel() > 0.99
segs = []
for A, B in KEEP:
    cuts = []; s0 = None
    for k in range(int(A * 100), min(len(env), int(B * 100))):
        if sil[k] and s0 is None: s0 = k / 100
        if not sil[k] and s0 is not None:
            if k / 100 - s0 >= 0.40: cuts.append((s0 + 0.10, k / 100 - 0.12))
            s0 = None
    cur = A
    for c0, c1 in cuts:
        if c0 <= A or c1 >= B: continue
        segs.append([cur, c0]); cur = c1
    segs.append([cur, B])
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

# ---- words / subtitles ----
words = [[w[0] + AUD0, w[1] + AUD0, w[2].strip()] for s in json.load(open("raw.mp4.json")) for w in s["w"]]
j = []
for w in words:
    if j and w[2].startswith("-"): j[-1][2] += w[2]; j[-1][1] = w[1]
    elif w[2] == "—": continue
    else: j.append(w)
for w in j:  # whisper glued the false start onto the retake: real «но и» of the retake is at 27.80-28.04
    if w[2] == "но" and abs(w[0] - 27.00) < 0.05: w[0], w[1] = 27.80, 27.92
    if w[2] == "и" and abs(w[0] - 27.20) < 0.05: w[0], w[1] = 27.92, 28.04
words = [w for w in j if any(A - 0.05 <= w[0] < B for A, B in KEEP)]
MAN = """Самый опасный|маркетолог —|это таргетолог,|который умеет|писать тексты,|это копирайтер,|который шарит|в продажах,|это продажник,|который понимает|психологию,|креативщик,|который дружит|с цифрами,|и стратег,|который не только|придумывает,|но и понимает,|как всё|реализовать.|Тебе не надо|быть лучшим|в чём-то одном,|но такое сочетание|в одном человеке|встречается|крайне редко,|и вот именно это|делает тебя|опасным.|Когда я собираю|команду,|я смотрю не только|на основной навык|человека,|но и на то,|что он ещё умеет.|Если ты сильно|в своём деле,|а зарабатываешь|мало,|возможно, тебе|не хватает|как раз|второго навыка.|Напиши слово|«КАРТА»|в комментариях,|я скину|бесплатную|диагностику,|чтобы понять,|чего не хватает|конкретно тебе."""
chunks = []; k = 0
for ph in MAN.split("|"):
    n = len([x for x in ph.split() if x != "—"])
    chunks.append((words[k:k + n], ph)); k += n
assert k == len(words), (k, len(words), [w[2] for w in words[k-3:]])
def onset(ot):
    if env[int((ot - 0.08) * 100)] > -42: return ot + 0.23
    for kk in range(int((ot - 0.15) * 100), int((ot + 0.5) * 100)):
        if env[kk] > -36 and env[kk + 1] > -36: return kk / 100 + 0.10
    return ot
ON = [o(onset(c[0][0])) for c, ph in chunks]
spans = []
for i, (c, ph) in enumerate(chunks):
    en = ON[i + 1] if i + 1 < len(chunks) else TOTAL
    spans.append((ON[i], min(en, o(c[-1][1]) + 0.5), ph))

# ---- scenes: (ref scene index, start word index in `words`) ----
def wi(txt, after=0):
    for i in range(after, len(words)):
        if words[i][2].strip(",.«»—").lower() == txt.strip(",.«»—"): return i
    raise KeyError(txt)
SC = [(0, 0), (1, wi("это")), (2, wi("который")), (3, wi("это", wi("тексты,"))), (4, wi("который", wi("копирайтер,"))),
      (5, wi("это", wi("продажах,"))), (6, wi("креативщик")), (7, wi("который", wi("креативщик"))), (8, wi("и", wi("цифрами"))),
      (9, wi("который", wi("стратег"))), (10, wi("тебе")), (1, wi("когда")), (8, wi("если")), (10, wi("напиши"))]
SCT = []
for n, (s, i) in enumerate(SC):
    t0 = 0.0 if n == 0 else o(onset(words[i][0]))
    SCT.append((t0, s))
SCT_END = [SCT[i + 1][0] if i + 1 < len(SCT) else TOTAL + 1 for i in range(len(SCT))]
an = json.load(open("ref_an.json")); RC = [0] + an["cuts"] + [535]
track = json.load(open("track.json"))
HOLE = [cv2.resize(cv2.dilate(cv2.imread(f"hole{s:02d}.png", 0), np.ones((5, 5), np.uint8)), (W, H)) > 0 for s in range(11)]
FIT = json.load(open("fit.json"))
STATIC = {}
for _s in range(11):
    _b = np.array([x[:4] for x in track[RC[_s]:RC[_s + 1]] if x])
    STATIC[_s] = list(np.median(_b, axis=0) * 1.5)  # one steady position per scene — no jitter
BG = [cv2.cvtColor(cv2.resize(cv2.imread(f"bgl{s:02d}.png"), (W, H), interpolation=cv2.INTER_CUBIC), cv2.COLOR_BGR2RGB) for s in range(11)]
HOOK_END = SCT[1][0]

def ref_box(t):
    for n, (t0, s) in enumerate(SCT):
        if t0 <= t < SCT_END[n]:
            a, b = RC[s], RC[s + 1]; d = SCT_END[n] - t0
            if n == len(SCT) - 1: d = TOTAL - t0
            return s, STATIC[s]
    return 10, [v * 1.5 for v in track[RC[11] - 1][:4]]

# ---- Ahmed sticker ----
RM = np.load("raw_masks.npy", mmap_mode="r")
CUT_Y = 1360  # head + beard + shoulders, straight cut like the reference sticker
def sticker(frame, fi):
    m = cv2.resize(np.asarray(RM[min(fi, len(RM) - 1)]), (W, H))
    m = cv2.GaussianBlur(m, (0, 0), 1.2).astype(np.float32) / 255
    m = np.clip((m - 0.35) / 0.3, 0, 1)
    m[CUT_Y:] = 0
    return frame[:CUT_Y], m[:CUT_Y]

def place(bg, frame, fi, box, hole=None):
    x0, y0, x1, y1 = box
    rh = y1 - y0; rw = x1 - x0
    touches = y1 >= H - 8
    sc0 = rw / W
    img0, m0 = sticker(frame, fi)
    best = None
    for grow in (1.0, 1.08, 1.16, 1.25, 1.35, 1.45, 1.55):
        sc = sc0 * grow
        nw, nh = int(W * sc), int(CUT_Y * sc)
        cx = (x0 + x1) / 2; px = int(cx - nw / 2); py = int(y0 - 0.03 * nh - (grow - 1) * 0.35 * CUT_Y * sc0)
        if hole is None: best = (sc, nw, nh, px, py); break
        mm = cv2.resize(m0, (nw, nh)) > 0.5
        canvas = np.zeros((H, W), bool)
        X0, Y0 = max(0, px), max(0, py); X1, Y1 = min(W, px + nw), min(H, py + nh)
        canvas[Y0:Y1, X0:X1] = mm[Y0 - py:Y1 - py, X0 - px:X1 - px]
        unc = (hole & ~canvas).sum()
        best = (sc, nw, nh, px, py)
        if unc < 300: break
    sc, nw, nh, px, py = best
    img = cv2.resize(img0, (nw, nh), interpolation=cv2.INTER_AREA); m = cv2.resize(m0, (nw, nh))
    X0, Y0 = max(0, px), max(0, py); X1, Y1 = min(W, px + nw), min(H, py + nh)
    if X1 <= X0 or Y1 <= Y0: return bg
    sub = img[Y0 - py:Y1 - py, X0 - px:X1 - px].astype(np.float32); a = m[Y0 - py:Y1 - py, X0 - px:X1 - px, None]
    reg = bg[Y0:Y1, X0:X1].astype(np.float32)
    bg[Y0:Y1, X0:X1] = (reg * (1 - a) + sub * a).astype(np.uint8)
    return bg

def place_fixed(bg, frame, fi, fit):
    _, sc, px, py, _ = fit
    img0, m0 = sticker(frame, fi)
    nw, nh = int(W * sc), int(CUT_Y * sc)
    img = cv2.resize(img0, (nw, nh), interpolation=cv2.INTER_AREA); m = cv2.resize(m0, (nw, nh))
    X0, Y0 = max(0, px), max(0, py); X1, Y1 = min(W, px + nw), min(H, py + nh)
    sub = img[Y0 - py:Y1 - py, X0 - px:X1 - px].astype(np.float32); a = m[Y0 - py:Y1 - py, X0 - px:X1 - px, None]
    reg = bg[Y0:Y1, X0:X1].astype(np.float32)
    bg[Y0:Y1, X0:X1] = (reg * (1 - a) + sub * a).astype(np.uint8)
    return bg

# ---- text ----
F_SUB = ImageFont.truetype("/home/claude/fonts/c_onest700.ttf", 49)  # Proxima-like with Cyrillic, sized by ref pixels
F_HOOK = ImageFont.truetype("/home/claude/fonts/c_onest700.ttf", 62)
def draw_tracked(d, xy_c, y, ln, f, tr, fill):
    adv = [f.getlength(ln[:k], language="ru") + k * tr for k in range(len(ln) + 1)]
    x0 = xy_c - (adv[-1] - tr) / 2
    for k, ch in enumerate(ln): d.text((x0 + adv[k], y), ch, font=f, fill=fill, anchor="ls", language="ru")
    return x0, x0 + adv[-1] - tr
def sub_layer(tx):
    im = Image.new("L", (W, 120), 0); d = ImageDraw.Draw(im)
    draw_tracked(d, W / 2, 78, tx, F_SUB, -1, 255)
    a = np.asarray(im).astype(np.float32)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    ol = cv2.GaussianBlur(cv2.dilate(a, k), (0, 0), 0.8) / 255
    sh = cv2.GaussianBlur(a, (0, 0), 4) / 255 * 0.45
    ta = a / 255; al = np.clip(ta + np.maximum(ol, sh) * (1 - ta), 0, 1)
    rgb = np.repeat((255 * ta / np.maximum(al, 1e-3))[..., None], 3, 2)
    return rgb, al
def hook_layer(lines):
    # geometry measured on the reference plate (1080x1920): plate1 y415-545, plate2 y540-612, baselines 500 / 570
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rows = [(415, 545, 500), (540, 612, 570)]
    for i, ln in enumerate(lines):
        adv = F_HOOK.getlength(ln, language="ru") - len(ln)
        t, b, _ = rows[i]
        d.rounded_rectangle((W / 2 - adv / 2 - 24, t, W / 2 + adv / 2 + 24, b), 22, fill=(255, 255, 255, 255))
    for i, ln in enumerate(lines):
        draw_tracked(d, W / 2, rows[i][2], ln, F_HOOK, -1, (0, 0, 0, 255))
    arr = np.asarray(im).astype(np.float32)
    return arr[..., :3], arr[..., 3] / 255
HOOK = hook_layer(["Самый опасный", "маркетолог"])
cache = {}
def comp(fr, rgb, al, cy, alpha=1.0):
    h = al.shape[0]; y0 = int(cy - h / 2)
    reg = fr[y0:y0 + h].astype(np.float32); a = al[..., None] * alpha
    fr[y0:y0 + h] = (reg * (1 - a) + rgb * a).astype(np.uint8)

SUB_Y = 1443 - 30 + 30  # text centre as in reference (y=0.75H)
def render(t, frame, fi):
    s, box = ref_box(t)
    fr = BG[s].copy()
    fr = place(fr, frame, fi, box, None)
    if t < HOOK_END:
        rgb, al = HOOK; comp(fr, rgb, al, H / 2)
    for a, b, tx in spans:
        if a <= t < b:
            if tx not in cache: cache[tx] = sub_layer(tx)
            rgb, al = cache[tx]; comp(fr, rgb, al, SUB_Y + 10); break
    return fr

cap = cv2.VideoCapture(SRC); sfps = cap.get(cv2.CAP_PROP_FPS)
def src_time(t):
    for (a, b), a0 in zip(segs, acc):
        if a0 <= t < a0 + b - a: return a + t - a0
    return segs[-1][1]
if PREVIEW:
    for pt in PREVIEW:
        st = src_time(pt); fi = int(round(st * sfps))
        cap.set(cv2.CAP_PROP_POS_FRAMES, fi); ok, f = cap.read()
        img = render(pt, cv2.cvtColor(f, cv2.COLOR_BGR2RGB), fi)
        cv2.imwrite(f"pv_{pt}.jpg", cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
    json.dump({"segs": segs, "spans": spans, "scenes": SCT, "total": TOTAL}, open("plan.json", "w"), ensure_ascii=False)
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
        enc.stdin.write(render(nxt, fr, fi).tobytes()); nxt += 1 / FPS
enc.stdin.close(); enc.wait()
print("done", round(TOTAL, 2))
