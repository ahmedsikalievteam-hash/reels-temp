import json, subprocess, cv2, numpy as np, sys
from PIL import Image, ImageFont
import gfx
from gfx import W, H

SRC = "raw.mp4"; OUT = sys.argv[1] if len(sys.argv) > 1 else "r4_v1.mp4"
PREVIEW = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
FPS = 30

# ---------- cuts ----------
AUD0 = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=start_time", "-of", "csv=p=0", SRC], capture_output=True, text=True).stdout.strip() or 0)
env = np.concatenate([np.full(int(round(AUD0 * 100)), -90.0), np.load("env.npy")])
END = 89.62
FALSE = [(6.55, 11.23),   # «потому что если мы так и проживём свою… / Потому что давайте честно, если мы…» -> keep 3rd take
         (16.05, 17.33),  # pause before «Так что слушай внимательно» — Ахмед: too long
         (55.88, 57.90),  # «Чаще просто заменить привычку.» -> keep «Часто проще заменить привычку, чем…»
         (70.78, 72.18)]  # first «это вообще сейчас,» -> keep the repeat
KEEP = []; cur = 0.0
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

# ---------- words (medium model), fixes ----------
words = [[a + AUD0, b + AUD0, w] for a, b, w in json.load(open("words_med.json"))]
j = []
for w in words:
    if w[2] in ("—", "-"): continue
    if j and w[2].startswith("-"): j[-1][2] += w[2]; j[-1][1] = w[1]; continue
    j.append(w)
FIX = {"блокно": "блокнот", "проживем": "проживём", "сорвешься,": "сорвёшься,", "сорвешься.": "сорвёшься.", "нее": "неё",
       "черно-белый": "чёрно-белый", "четвертый.": "четвёртый.", "тренажерном": "тренажёрном", "беспокоить».": "беспокоить»."}
for w in j: w[2] = FIX.get(w[2], w[2])
for w in j:  # medium put «Часто» before the silence; real onset is 57.95
    if w[2] == "Часто": w[0] = 57.95
words = [w for w in j if any(A - 0.02 <= w[0] < B for A, B in KEEP)]

def onset(ot):
    if env[int((ot - 0.08) * 100)] > -42: return ot + 0.06
    for kk in range(int((ot - 0.15) * 100), int((ot + 0.5) * 100)):
        if env[kk] > -36 and env[kk + 1] > -36: return kk / 100 + 0.04
    return ot
WON = [o(onset(w[0])) for w in words]
SUBS = []
for i, w in enumerate(words):
    en = WON[i + 1] if i + 1 < len(words) else TOTAL
    SUBS.append((WON[i], min(en, o(w[1]) + 0.5), w[2]))

def at(word, after=0.0):
    """output time of first occurrence of `word` (prefix match, case-insensitive) at/after original time `after`"""
    for i, w in enumerate(words):
        if w[0] >= after - 0.01 and w[2].lower().strip(",.?!«»").startswith(word.lower()):
            return WON[i]
    raise KeyError(word)

# ---------- title / card layers ----------
FT = gfx.FT
def ref_size(en, width):
    for s in range(20, 200):
        f = ImageFont.truetype(FT, s)
        if f.getlength(en) - 0.02 * s * (len(en) - 1) >= width: return s
    return 60
S1 = ref_size("How to systematically stop", 879); S2 = ref_size("DOOMSCROLLING", 606); S3 = ref_size("(Follow this protocol)", 365)
S4 = ref_size("Your phone will be the reason", 628); S5 = ref_size("YOU NEVER ACHIEVE YOUR DREAMS.", 845)
SS = ref_size("Step 1) CATCH THE REACH", 826); SA = ref_size("It all begins with awareness...", 746)
SP = ref_size("PUT YOUR PHONE", 890); SF = ref_size("FOLLOW FOR PART 4", 753); SU = ref_size("(Put this to USE)", 374)
def T(*lines): return gfx.outlined([(tx, sz, base, FT) for tx, sz, base in lines])
L = {
    "t1": T(("Как системно перестать", S1, 340), ("ЗАЛИПАТЬ В ТЕЛЕФОНЕ", S2, 428), ("(Следуй этому протоколу)", S3, 496)),
    "t2": T(("Из-за телефона ты проживёшь", S4, 390), ("НЕ ТУ ЖИЗНЬ, КОТОРУЮ ХОЧЕШЬ.", S5, 474)),
    "s1": T(("Шаг 1) ЛОВИ СЕБЯ", SS, 352)),
    "aw": T(("Всё начинается с осознанности...", SA, 322)),
    "s2": T(("Шаг 2) НАЙДИ, ГДЕ ТЫ ЗАЛИПАЕШЬ", SS, 352)),
    "s3": T(("Шаг 3) СДЕЛАЙ ТЕЛЕФОН СКУЧНЫМ", SS, 352)),
    "s4": T(("Шаг 4) НЕ БОРИСЬ, А ЗАМЕНЯЙ", SS, 352)),
    "move": T(("Двигайся", ref_size("Get Active", 380), 345)),
    "s5": T(("Шаг 5) КОГДА СОРВЁШЬСЯ", SS, 352)),
    "down": T(("УБЕРИ", SP, 400), ("ТЕЛЕФОН", SP, 530)),
    "fol": T(("ПОДПИШИСЬ НА СЛЕДУЮЩИЕ ЧАСТИ", SF, 352), ("(Применяй это)", SU, 446)),
}
FACE_TOP = 575
def img_layer(pil, x0, y0, w=None):
    im = pil.convert("RGBA")
    if w: im = im.resize((int(w), int(im.height * w / im.width)), Image.LANCZOS)
    if y0 + im.height > FACE_TOP:
        y0 = max(110, FACE_TOP - im.height)
        if y0 + im.height > FACE_TOP:
            k = (FACE_TOP - 110) / im.height; cx = x0 + im.width / 2
            im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS); y0 = 110; x0 = cx - im.width / 2
    a = np.asarray(im).astype(np.float32)
    return ("img", int(x0), int(y0), a[..., :3], a[..., 3] / 255)
def asset(name, box720):
    x0, y0, x1, y1 = box720
    im = Image.open(f"assets/{name}").convert("RGB")
    return img_layer(im, x0 * 1.5, y0 * 1.5, (x1 - x0) * 1.5)
C_CHRONIC = gfx.card([("Хроническое залипание в телефоне —", "n"), ("чаще всего симптом скрытой эмоциональной, психологической или средовой проблемы,", "hl"), ("а не просто вредная привычка.", "n")], width=860, size=34)
C_HABIT = gfx.card([("«", "n"), ("Привычку нельзя стереть: нейронные связи остаются;", "b"), ("её можно только заменить —", "n"), ("сохраняешь тот же триггер и награду, но меняешь само действие.", "b"),
                    ("Пустота приводит к срыву, поэтому старую тягу нужно закрыть", "n"), ("новым поведением.»", "b")], width=762, size=27,
                   header="Как пишет Чарльз Дахигг в книге «Сила привычки»:", underline_header=True)
C_ALGO = gfx.card([("Алгоритмы созданы, чтобы удерживать внимание:", "n"), ("каждое твоё действие превращается в бесконечную петлю, которая выжимает максимум экранного времени ради прибыли и рекламы.", "hl")],
                  width=948, size=32, src="Национальные институты здоровья США · +1")
B_LEFT = gfx.bullets(["Зарядка вне спальни", "Телефон в ящике", "Часы на руке", "Книга на столе", "Спальня без экранов"], width=262, size=20)
B_RIGHT = gfx.bullets(["Зарядка у кровати", "Телефон на столе", "Будильник в телефоне", "Телефон всегда рядом", "Розетка у дивана"], width=262, size=20)
GT = Image.new("RGBA", (60, 70), (0, 0, 0, 0))
from PIL import ImageDraw
ImageDraw.Draw(GT).text((30, 52), ">", font=ImageFont.truetype(gfx.FI, 64), fill=(255, 255, 255), anchor="ms", stroke_width=3, stroke_fill=(20, 20, 20))

EV = []
def ev(t0, t1, layers): EV.append((t0, t1, layers))
w = at
ev(0.0, w("Потому", 11.0), [L["t1"]])
ev(w("Потому", 11.0), w("Шаг", 18.0), [L["t2"]])
ev(w("Шаг", 18.0), w("Как", 20.0), [L["s1"]])
ev(w("Как", 20.0), w("Чаще", 25.0), [L["aw"]])
ev(w("Телефон", 29.5), w("Шаг", 32.0), [img_layer(C_CHRONIC, 110, 228)])
ev(w("Шаг", 32.0), w("Больше", 35.0), [L["s2"]])
ev(w("Больше", 35.0), w("За", 39.0), [asset("bedman.png", (230, 160, 500, 402))])
ev(w("Шаг", 44.5), w("Удали", 47.5), [L["s3"]])
ev(w("Удали", 47.5), w("Включи", 49.0), [asset("why_ru.png", (154, 155, 566, 428))])
ev(w("Включи", 49.0), w("Поставь", 50.5), [asset("gray.png", (140, 166, 580, 464))])
ev(w("Поставь", 50.5), w("Шаг", 52.5), [asset("dnd.png", (170, 160, 550, 416))])
ev(w("Шаг", 52.5), w("Часто", 57.0), [L["s4"]])
ev(w("Часто", 57.0), w("Положи", 61.0), [img_layer(C_HABIT, 159, 135)])
ev(w("Положи", 61.0), w("или", 63.5), [asset("notebook.png", (160, 120, 556, 340))])
ev(w("или", 63.5), w("Шаг", 65.5), [L["move"]])
ev(w("Шаг", 65.5), w("Если", 74.5), [L["s5"]])
ev(w("Если", 74.5), w("потому", 76.0), [L["down"]])
ev(w("потому", 76.0), w("не", 79.8), [img_layer(C_ALGO, 66, 255)])
ev(w("не", 79.8), w("Вот", 84.0), [asset("road.png", (94, 114, 321, 318)), asset("bedman.png", (411, 114, 639, 318)),
                                   img_layer(GT, 510, 300), img_layer(B_LEFT, 122 * 1.5, 345 * 1.5), img_layer(B_RIGHT, 447 * 1.5 - 20, 345 * 1.5)])
ev(w("Вот", 84.0), TOTAL + 1, [L["fol"]])

# ---------- Ahmed frame: zoom-out 0.8 on blurred self so the titles sit above his head like in the reference ----------
Z = 0.80
def base(fr):
    return fr.copy()  # NEVER zoom him out (Ахмед, 13.12): full frame; text may touch hair, face must stay visible
def comp(fr, rgb, al, x0, y0):
    h, w_ = al.shape
    X0, Y0 = max(0, x0), max(0, y0); X1, Y1 = min(W, x0 + w_), min(H, y0 + h)
    a = al[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, None]; r = rgb[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    reg = fr[Y0:Y1, X0:X1].astype(np.float32)
    fr[Y0:Y1, X0:X1] = (reg * (1 - a) + r * a).astype(np.uint8)
WC = {}
def render(t, frame):
    fr = base(frame)
    for t0, t1, layers in EV:
        if t0 <= t < t1:
            for ly in layers:
                if ly[0] == "img": _, x0, y0, rgb, al = ly; comp(fr, rgb, al, x0, y0)
                else: y0, rgb, al = ly; comp(fr, rgb, al, 0, y0)
    for a, b, tx in SUBS:
        if a <= t < b:
            if tx not in WC: WC[tx] = gfx.word_layer(tx)
            y0, rgb, al = WC[tx]; comp(fr, rgb, al, 0, y0); break
    return fr

cap = cv2.VideoCapture(SRC); sfps = cap.get(cv2.CAP_PROP_FPS)
if PREVIEW:
    for pt in PREVIEW:
        for (a, b), a0 in zip(segs, acc):
            if a0 <= pt < a0 + b - a: st = a + pt - a0; break
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(st * sfps))); ok, f = cap.read()
        cv2.imwrite(f"pv_{pt}.jpg", cv2.cvtColor(render(pt, cv2.cvtColor(f, cv2.COLOR_BGR2RGB)), cv2.COLOR_RGB2BGR))
    json.dump({"segs": segs, "total": TOTAL, "ev": [(a, b) for a, b, _ in EV]}, open("plan.json", "w"))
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
