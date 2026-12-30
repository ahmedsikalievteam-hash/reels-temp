import json, subprocess, cv2, numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
SRC = "raw.mp4"; OUT = sys.argv[1] if len(sys.argv) > 1 else "r7.mp4"
PREVIEW = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
FPS = 30; W, H = 1080, 1920
AUD0 = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=start_time", "-of", "csv=p=0", SRC], capture_output=True, text=True).stdout.strip() or 0)
env = np.concatenate([np.full(int(round(AUD0 * 100)), -90.0), np.load("env.npy")])
FLOOR = float(np.percentile(env[env > -90], 10)); SIL = FLOOR + 7; VOICE = FLOOR + 14
FALSE_A = [(12.80, 13.76),   # first «Второй.» — keep the second
           (51.85, 58.45)]   # «А потом ты… И только потом, и только после того… ты выбираешь формат.» — keep the last clean take
END = 80.9 + AUD0
KEEP = []; cur = AUD0 + 0.01
for a, b in FALSE_A: KEEP.append((cur, a + AUD0)); cur = b + AUD0
KEEP.append((cur, min(END, len(env) / 100 - 0.01)))
sil = cv2.blur((env < SIL).astype(np.float32).reshape(1, -1), (3, 1)).ravel() > 0.99
segs = []
for A, B in KEEP:
    cuts = []; s0 = None
    for k in range(int(A * 100), min(len(env), int(B * 100))):
        if sil[k] and s0 is None: s0 = k / 100
        if not sil[k] and s0 is not None:
            if k / 100 - s0 >= 0.55: cuts.append((s0 + 0.22, k / 100 - 0.15))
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
    parts = "".join(f"[0:a]atrim={a - AUD0}:{b - AUD0},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b-a-0.03}:d=0.03[a{i}];" for i, (a, b) in enumerate(segs))
    fc = parts + "".join(f"[a{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=0:a=1[ao]"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", SRC, "-filter_complex", fc, "-map", "[ao]", "-ar", "48000", "aud.wav"], check=True)

raw = json.load(open("raw_w.json")); wl = []
for s, e, w in raw:
    if w in ("–", "—", "-"): continue
    wl.append([s, e, w])
words = [[s + AUD0, e + AUD0, w] for s, e, w in wl if any(A - 0.05 <= s + AUD0 < B for A, B in KEEP)]
MAN = """Есть четыре вопроса,|которые я задаю|человеку,|когда помогаю ему|разобраться|с личным брендом,|и это лучшие вопросы|за 8 лет|моего опыта|в маркетинге.|Начинаем|с самого конца.|#1:Первый|вопрос —|это чего|я хочу добиться?|#2:Второй.|За что меня|должны знать,|чтобы это случилось?|#3:Третий.|Что мне делать,|чтобы меня знали|именно за это?|#4:А четвёртый|возвращает тебя|в сегодняшний день.|Чему мне надо|научиться сегодня,|чтобы всё это делать?|Многие хотят|качать личный бренд,|но сами|не понимают,|что это|и куда они идут.|И в итоге|они просто бродят|без цели.|Как Алиса|на развилке.|«Куда ты хочешь|попасть?»|«Не знаю».|«Тогда какая разница,|куда идти?»|Я так не хочу.|Я хочу понимать,|куда я иду.|И только когда|ты понял,|куда ты идёшь,|ты выбираешь|формат.|Тебе проще писать,|говорить,|тебе проще|быть в кадре?|Эту логику|хорошо объясняет|Калеб Ралстон.|Если твоя цель|зарабатывать|на личном бренде,|начни с того,|что именно тебе|нужно монетизировать.|Напиши слово|«КАРТА»|в комментариях,|и я скину|бесплатную|карту дохода|на личном бренде."""
chunks = []; k = 0
for ph in MAN.split("|"):
    num = None
    if ph.startswith("#"): num, ph = ph.split(":", 1)
    n = len([x for x in ph.split() if x != "—"])
    chunks.append((words[k:k + n], num or ph, bool(num))); k += n
assert k == len(words), (k, len(words), [w[2] for w in words[max(0,k-4):k+4]])
def onset(ot):
    if env[int((ot - 0.08) * 100)] > VOICE: return ot
    for kk in range(int((ot - 0.20) * 100), int((ot + 0.5) * 100)):
        if env[kk] > VOICE and env[kk + 1] > VOICE: return kk / 100
    return ot
ON = [o(onset(c[0][0])) for c, ph, isn in chunks]
spans = []
for i, (c, ph, isn) in enumerate(chunks):
    en = ON[i + 1] if i + 1 < len(chunks) else TOTAL
    spans.append((ON[i], min(en, o(c[-1][1]) + (0.6 if isn else 0.5)), ph, isn))
def wi(txt, n=1):
    for i, w in enumerate(words):
        if w[2].strip(",.«»?!").lower() == txt:
            n -= 1
            if n == 0: return i
    raise KeyError(txt)
ZA = [("начинаем", 1, 1), ("второй", 1, 0), ("третий", 1, 1), ("а", 1, 0), ("многие", 1, 1), ("и", 3, 0), ("как", 1, 1),
      ("я", 3, 0), ("и", 4, 1), ("тебе", 1, 0), ("эту", 1, 1), ("если", 1, 0), ("напиши", 1, 1)]
ZT = [(0.0, 0)] + [(o(onset(words[wi(t_, n_)][0])) - 0.02, z) for t_, n_, z in ZA]
for a, b in zip(ZT, ZT[1:]): assert a[0] < b[0], (a, b)
def zoom(t):
    z = 0
    for tt, zz in ZT:
        if tt <= t: z = zz
    return z
ZS = 1.18; FCX, FCY = 540, 800
def frame_at(img, z):
    if not z: return img
    cw, ch = int(W / ZS), int(H / ZS)
    x0 = int(np.clip(FCX - cw / 2, 0, W - cw)); y0 = int(np.clip(FCY - ch / 2, 0, H - ch))
    return cv2.resize(img[y0:y0 + ch, x0:x0 + cw], (W, H), interpolation=cv2.INTER_CUBIC)

FD = "/home/claude/fonts/"
TOP, BOT = np.array([233, 162, 81], np.float32), np.array([173, 119, 58], np.float32)   # gold gradient sampled from the reference
def layer(tx, fn, sz, cy, tr=0):
    f = ImageFont.truetype(FD + fn, sz)
    adv = [f.getlength(tx[:k], language="ru") + k * tr for k in range(len(tx) + 1)]
    b = Image.new("L", (W, H), 0); d = ImageDraw.Draw(b)
    for k, ch in enumerate(tx): d.text((200 + adv[k], cy), ch, font=f, fill=255, anchor="lm", language="ru")
    a = np.asarray(b).astype(np.float32) / 255
    cols = np.where(a.max(0) > 0)[0]; dx = int(round(W / 2 - (cols.min() + cols.max() + 1) / 2))
    a = np.roll(a, dx, axis=1)
    ys = np.where(a.max(1) > 0)[0]; y0, y1 = ys.min(), ys.max()
    g = np.clip((np.arange(H) - y0) / max(1, y1 - y0), 0, 1)[:, None, None]
    rgb = TOP * (1 - g) + BOT * g; rgb = np.broadcast_to(rgb, (H, W, 3))
    sh = cv2.GaussianBlur(a, (0, 0), 7) * 0.75
    out_a = np.clip(a + sh * (1 - a), 0, 1)
    col = rgb * (a / np.maximum(out_a, 1e-3))[..., None]
    Y0, Y1 = max(0, y0 - 40), min(H, y1 + 40)
    return (Y0, col[Y0:Y1].astype(np.float32), out_a[Y0:Y1])
def comp(fr, L):
    y0, rgb, al = L; a = al[..., None]
    reg = fr[y0:y0 + len(al)].astype(np.float32)
    fr[y0:y0 + len(al)] = (reg * (1 - a) + rgb * a).astype(np.uint8)
SUB_SZ = 92; CACHE = {}
def sub(tx, isn, z):
    key = (tx, isn, z)
    if key not in CACHE:
        cy = 1330 if z else 1230
        if isn: CACHE[key] = layer(tx, "josefin-sans300_lat.ttf", 150, cy, tr=2)
        else:
            sz = SUB_SZ
            while ImageFont.truetype(FD + "playfair-display900.ttf", sz).getlength(tx, language="ru") > 900: sz -= 2
            CACHE[key] = layer(tx, "playfair-display900.ttf", sz, cy)
    return CACHE[key]
def render(t, frame):
    z = zoom(t); fr = frame_at(frame, z).copy()
    for a, b, tx, isn in spans:
        if a <= t < b: comp(fr, sub(tx, isn, z)); break
    return fr
cap = cv2.VideoCapture(SRC); sfps = cap.get(cv2.CAP_PROP_FPS)
def src_time(t):
    for (a, b), a0 in zip(segs, acc):
        if a0 <= t < a0 + b - a: return a + t - a0
    return segs[-1][1]
if PREVIEW:
    for pt in PREVIEW:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(src_time(pt) * sfps))); ok, f = cap.read()
        cv2.imwrite(f"pv_{pt}.jpg", cv2.cvtColor(render(pt, cv2.cvtColor(f, cv2.COLOR_BGR2RGB)), cv2.COLOR_RGB2BGR))
    json.dump({"segs": segs, "spans": spans, "zoom": ZT, "total": TOTAL}, open("plan.json", "w"), ensure_ascii=False)
    sys.exit()
enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-i", "aud.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
fi = -1; nxt = 0.0
try:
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
    enc.stdin.close()
except BrokenPipeError: pass
enc.wait(); print("done", round(TOTAL, 2))
