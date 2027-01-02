import json, subprocess, cv2, numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
SRC = "raw.mov"; OUT = sys.argv[1] if len(sys.argv) > 1 else "r6.mp4"
PREVIEW = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
FPS = 30; W, H = 1080, 1920
AUD0 = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=start_time", "-of", "csv=p=0", SRC], capture_output=True, text=True).stdout.strip() or 0)
env = np.concatenate([np.full(int(round(AUD0 * 100)), -90.0), np.load("env.npy")])
FALSE_A = [(38.78, 40.11)]  # «Может ты начинаешь,» — false start, keep the retake «может ты плохо начинаешь разговор»
END = 61.40 + AUD0 + 0.15
KEEP = []; cur = AUD0 + 0.01  # never start before the audio stream starts (else audio leads the picture by AUD0)
for a, b in FALSE_A: KEEP.append((cur, a + AUD0)); cur = b + AUD0
KEEP.append((cur, min(END, len(env) / 100 - 0.01)))
sil = cv2.blur((env < -58).astype(np.float32).reshape(1, -1), (3, 1)).ravel() > 0.99  # true silence only (noise floor ~ -64 dB, word tails -50..-58)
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

# ---- words ----
raw = json.load(open("raw_w.json")); wl = []
for s, e, w in raw:
    if w in ("–", "—", "-"): continue
    if s >= 57.0 and s < 57.1 and w == "и": wl += [[57.00, 57.28, "директ,"], [57.46, 57.52, "и"]]; continue
    if wl and w.startswith("-"): wl[-1][2] += w; wl[-1][1] = e; continue
    wl.append([s, e, w])
words = [[s + AUD0, e + AUD0, w] for s, e, w in wl if any(A - 0.05 <= s + AUD0 < B for A, B in KEEP)]
MAN = """это привычки|топ-уровня|для тех, кто|серьёзно занимается|продажами|поехали|первая часть дня —|только новые клиенты|без почты|без чатов|без вчерашних|проблем|ты зарабатываешь|завтрашние деньги|пока все ещё|пьют кофе|вторая —|с вечера решай|с кем будешь|работать завтра|кому звонишь?|кому пишешь?|чтобы утром|ты не думал|а просто сел|и делал|третье —|пересматривай|не те звонки|где ты молодец|а те, где тебе|сказали «дорого»|и ты сдулся|одно дело —|смотреть лёгкую|продажу|другое — где|ты слился|профи смотрят|вторую|и последняя|хватит учиться|всему сразу|одна проблема|в неделю|та, из-за которой|ты сейчас|теряешь сделки|может, ты плохо|начинаешь разговор|придумай новую|первую фразу|напиши на стикер|и говори её|в каждом звонке|всю неделю|так растут|быстрее всего|но если клиентов|нет вообще|привычки|не спасут|сначала найди|где у тебя затык|в привлечении|клиентов|или уже|в продажах|напиши слово|«КАРТА»|в директ|и я скину|бесплатную|диагностику|которая поможет|определить|ключевую проблему"""
chunks = []; k = 0
for ph in MAN.split("|"):
    n = len([x for x in ph.split() if x != "—"])
    chunks.append((words[k:k + n], ph)); k += n
assert k == len(words), (k, len(words), [w[2] for w in words[k-3:k+3]])
FLOOR = float(np.percentile(env[env > -90], 10)); VOICE = FLOOR + 14   # voice threshold from this take's noise floor (v1.9)
def onset(ot):
    # inside a phrase: the word start itself; after a pause: first frame where his voice really starts
    if env[int((ot - 0.08) * 100)] > VOICE: return ot
    for kk in range(int((ot - 0.20) * 100), int((ot + 0.5) * 100)):
        if env[kk] > VOICE and env[kk + 1] > VOICE: return kk / 100
    return ot
ON = [o(onset(c[0][0])) for c, ph in chunks]
spans = []
for i, (c, ph) in enumerate(chunks):
    en = ON[i + 1] if i + 1 < len(chunks) else TOTAL
    spans.append((ON[i], min(en, o(c[-1][1]) + 0.5), ph))

# ---- scenes: (anchor word, nth occurrence, ref bg, (x, bottom) in 720-space, title) ----
def wi(txt, n=1):
    for i, w in enumerate(words):
        if w[2].strip(",.«»?!").lower() == txt:
            n -= 1
            if n == 0: return i
    raise KeyError(txt)
T1, T2, T3, T4 = ["1. Утро — только клиенты"], ["2. Готовься", "с вечера"], ["3. Разбирай провалы"], ["4. Одна проблема", "в неделю"]
SC = [("это", 1, 0, (190, 888), None), ("первая", 1, 1, (190, 905), T1), ("только", 1, 2, (0, 1076), None),
      ("без", 1, 3, (379, 694), None), ("без", 2, 4, (379, 694), None), ("без", 3, 5, (190, 526), None),
      ("ты", 1, 6, (379, 1010), None), ("пока", 1, 6, (0, 1065), None), ("вторая", 1, 7, (190, 886), T2),
      ("кому", 1, 8, (0, 556), None), ("кому", 2, 9, (379, 507), None), ("чтобы", 1, 10, (0, 1280), None), ("сел", 1, 10, (379, 1280), None),
      ("третье", 1, 12, (190, 886), T3), ("а", 2, 13, (379, 505), None), ("и", 2, 13, (0, 1160), None),
      ("одно", 1, 14, (190, 505), None), ("другое", 1, 15, (0, 590), None), ("слился", 1, 15, (379, 640), None),
      ("профи", 1, 16, (0, 1097), None), ("и", 3, 17, (190, 886), T4), ("та", 1, 18, (379, 1090), None),
      ("может", 1, 19, (0, 560), None), ("придумай", 1, 19, (379, 505), None),
      ("напиши", 1, 20, (0, 1140), None), ("говори", 1, 20, (379, 680), None), ("каждом", 1, 20, (190, 750), None), ("так", 1, 20, (190, 870), None),
      ("но", 1, 16, (0, 1097), None), ("привычки", 2, 16, (379, 1090), None),
      ("сначала", 1, 13, (379, 505), None), ("привлечение", 1, 13, (0, 1160), None),
      ("напиши", 2, 2, (0, 1076), None)]
SCT = []
for n, (tx, occ, bg, pos, title) in enumerate(SC):
    i = wi(tx, occ); t0 = 0.0 if n == 0 else o(onset(words[i][0])) - 0.02
    SCT.append((t0, bg, pos, title))
for a, b in zip(SCT, SCT[1:]): assert a[0] < b[0], (a, b)
BG = {s: cv2.cvtColor(cv2.resize(cv2.imread(f"bgl{s:02d}.png"), (W, H), interpolation=cv2.INTER_CUBIC), cv2.COLOR_BGR2RGB) for s in set(x[1] for x in SCT)}
def scene(t):
    cur = SCT[0]
    for x in SCT:
        if x[0] <= t: cur = x
    # a title stays for the whole background scene it opened
    title = None
    for x in SCT:
        if x[0] <= t:
            if x[3] is not None: title = (x[1], x[3])
            elif title and x[1] != title[0]: title = None
    return cur, (title[1] if title else None)

# ---- Ahmed sticker (keyed, cut like the reference rectangle 341x406 @720) ----
RM = np.load("raw_masks.npy", mmap_mode="r")
RW, RH = 512, 609; DY = 40; SHOW = 1500  # raw rows shown: head + shirt (Ахмед 15.12: shirt must be visible)
SC_A = (RH - DY) / SHOW; AW = int(W * SC_A)
def place(bg, frame, fi, pos):
    x0 = int(pos[0] * 1.5); yb = int(pos[1] * 1.5); y0 = yb - RH
    m = cv2.resize(np.asarray(RM[min(fi, len(RM) - 1)]), (W, H))
    m = cv2.GaussianBlur(m, (0, 0), 1.2).astype(np.float32) / 255; m = np.clip((m - 0.5) / 0.25, 0, 1)
    nh = int(H * SC_A); ox = (RW - AW) // 2
    img = cv2.resize(frame, (AW, nh), interpolation=cv2.INTER_AREA); mm = cv2.resize(m, (AW, nh))
    can = np.zeros((RH, RW, 3), np.uint8); ca = np.zeros((RH, RW), np.float32)
    hh = min(RH - DY, nh); can[DY:DY + hh, ox:ox + AW] = img[:hh]; ca[DY:DY + hh, ox:ox + AW] = mm[:hh]
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + RW), min(H, y0 + RH)
    sub = can[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0].astype(np.float32); a = ca[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, None]
    reg = bg[Y0:Y1, X0:X1].astype(np.float32)
    bg[Y0:Y1, X0:X1] = (reg * (1 - a) + sub * a).astype(np.uint8)
    return bg

# ---- text (fonts matched to the reference by pixel width) ----
FD = "/home/claude/fonts/"
def font(fn, sz, var=None):
    f = ImageFont.truetype(FD + fn, sz)
    if var: f.set_variation_by_axes([var])
    return f
def text_layer(lines, fn, sz, var, cy_list, tr=0, stroke=0, shadow=0.0, sh_r=5):
    f = font(fn, sz, var); im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
    for ln, cy in zip(lines, cy_list):
        adv = [f.getlength(ln[:k], language="ru") + k * tr for k in range(len(ln) + 1)]
        b = Image.new("L", (W, H), 0); db = ImageDraw.Draw(b)
        for k, ch in enumerate(ln): db.text((200 + adv[k], cy), ch, font=f, fill=255, anchor="lm", language="ru")
        cols = np.where(np.asarray(b).max(0) > 0)[0]; dx = int(round(W / 2 - (cols.min() + cols.max() + 1) / 2))
        for k, ch in enumerate(ln): d.text((200 + dx + adv[k], cy), ch, font=f, fill=255, anchor="lm", language="ru")
    a = np.asarray(im).astype(np.float32) / 255
    out_a = a.copy(); col = a.copy()
    if stroke:
        ol = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * stroke + 1, 2 * stroke + 1)))
        out_a = np.maximum(out_a, ol)
    if shadow:
        sh = cv2.GaussianBlur(np.maximum(a, out_a), (0, 0), sh_r) * shadow
        out_a = np.clip(out_a + sh * (1 - out_a), 0, 1)
    rgb = np.repeat((255 * col / np.maximum(out_a, 1e-3)).clip(0, 255)[..., None], 3, 2)
    ys = np.where(out_a.max(1) > 0.004)[0]; y0, y1 = ys.min(), ys.max() + 1
    return (y0, rgb[y0:y1], out_a[y0:y1])
def comp(fr, L, alpha=1.0):
    y0, rgb, al = L; a = al[..., None] * alpha
    reg = fr[y0:y0 + len(al)].astype(np.float32)
    fr[y0:y0 + len(al)] = (reg * (1 - a) + rgb * a).astype(np.uint8)
def fit(fn, var, txt, width, tr=0):
    s = 20
    while font(fn, s + 1, var).getlength(txt, language="ru") + len(txt) * tr <= width: s += 1
    return s
HOOK = [text_layer(["Привычки топ-уровня"], "arimo400.ttf", min(126, fit("arimo400.ttf", None, "Привычки топ-уровня", 880, -3)), None, [370], tr=-3, stroke=10, shadow=0.3),
        text_layer(["(для тех, кто серьёзно занимается продажами)"], "arimo400.ttf", fit("arimo400.ttf", None, "(для тех, кто серьёзно занимается продажами)", 640, -1), None, [448], tr=-1, stroke=3, shadow=0.3)]
TSZ = 69
TCACHE = {}
def title_layer(lines):
    key = tuple(lines)
    if key not in TCACHE:
        sz = min(TSZ, min(fit("montserrat.ttf", 550, ln, 880, -1) for ln in lines))
        cys = [585] if len(lines) == 1 else [552, 625]
        TCACHE[key] = text_layer(lines, "montserrat.ttf", sz, 550, cys, tr=-1, shadow=0.85, sh_r=6)
    return TCACHE[key]
SUB_SZ = 59; SUB_Y = 1410; SCACHE = {}
def sub_layer(tx):
    if tx not in SCACHE:
        sz = min(SUB_SZ, fit("inter-tight500.ttf", None, tx, 860))
        SCACHE[tx] = text_layer([tx], "inter-tight500.ttf", sz, None, [SUB_Y], shadow=0.9, sh_r=5)
    return SCACHE[tx]

def render(t, frame, fi):
    (t0, bg, pos, _), title = scene(t)
    fr = BG[bg].copy()
    fr = place(fr, frame, fi, pos)
    if bg == 0:
        for L in HOOK: comp(fr, L)
    if title: comp(fr, title_layer(title))
    for a, b, tx in spans:
        if a <= t < b: comp(fr, sub_layer(tx)); break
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
    json.dump({"segs": segs, "spans": spans, "scenes": [(a, b, c) for a, b, c, d in SCT], "total": TOTAL}, open("plan.json", "w"), ensure_ascii=False)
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
