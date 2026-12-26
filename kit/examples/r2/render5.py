import json, subprocess, cv2, numpy as np, mediapipe as mp
from PIL import Image, ImageDraw, ImageFont
from mediapipe.tasks.python import vision, BaseOptions

SRC, REF, OUT = "raw.mp4", "ref.mp4", "toxic_v6.mp4"
W, H, FPS, S = 1080, 1920, 30, 1080 / 720  # S: ref(720) -> out(1080)
MF = "/home/claude/fonts/montserrat.ttf"

words = json.load(open("raw.words.medium.json"))
fix = {15: "первое", 16: None, 17: "жёстко", 18: "расставлять", 20: "прекращай", 26: "твоё", 31: None, 32: "видишься", 33: None,
       39: None, 40: "чётко", 44: "проявляются", 45: "самоуважение", 53: "даётся", 79: None, 84: "по-прежнему", 85: None,
       99: "обернутся", 103: "разочарованием", 136: None, 141: "версией"}
for i, w in enumerate(words):
    t = fix[i] if i in fix else w["w"]
    w["t"] = None if t is None else t.lower().strip(".,!?—–«»\"")
    w["w0"] = w["w"]
    if w["t"] == "об": w["t"] = "о"
    if w["t"] == "отстраненность": w["t"] = "отстранённость"
    if w["t"] == "ахмед": w["t"] = "Ахмед"
# word "другим" is spoken in the gap after "позволяешь" (missed by the model)
k = [i for i, w in enumerate(words) if w["w"] == "позволяешь"][0]
words.insert(k + 1, {"w": "другим", "w0": "другим", "t": "другим", "s": 28.2, "e": 28.7, "p": 1})

# --- cut by real audio energy: drop false start (<1.28s), shorten silences, keep word edges
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", SRC, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
A = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
hop = 160  # 10ms
db = np.array([20 * np.log10(np.sqrt((A[i:i + hop] ** 2).mean()) + 1e-9) for i in range(0, len(A) - hop, hop)])
floor = np.percentile(db, 15); voiced = db > floor + 9
runs = []; i = 0; n = len(voiced)
while i < n:
    if voiced[i]:
        j = i
        while j < n and voiced[j]: j += 1
        runs.append([i * 0.01, j * 0.01]); i = j
    else: i += 1
runs = [r for r in runs if r[1] > 1.28]
runs[0][0] = max(runs[0][0], 1.28)
# merge runs separated by short gaps (inside words / breaths), then build kept segments with natural gaps
merged = [runs[0]]
for r in runs[1:]:
    if r[0] - merged[-1][1] < 0.12: merged[-1][1] = r[1]
    else: merged.append(r)
ends = [w["e"] for w in words if w["w0"][-1:] in ".?!"]
segs = []
for k, (a0, b0) in enumerate(merged):
    pre = 0.06
    if k + 1 < len(merged):
        gap = merged[k + 1][0] - b0
        sent = any(abs(e - b0) < 0.35 for e in ends)
        keep = min(gap, 0.30 if b0 > 40.0 and b0 < 40.5 else (0.20 if sent else 0.10))
    else:
        keep = 0.25
    segs.append((max(1.28, a0 - pre), b0 + keep, []))
# merge overlapping
m2 = [list(segs[0])]
for a0, b0, _ in segs[1:]:
    if a0 <= m2[-1][1]: m2[-1][1] = max(m2[-1][1], b0)
    else: m2.append([a0, b0, []])
segs = [tuple(x) for x in m2]
def out_t(st):
    acc = 0.0
    for a_, b_, _ in segs:
        if st < a_: return acc
        if st < b_: return acc + st - a_
        acc += b_ - a_
    return acc
total = sum(b_ - a_ for a_, b_, _ in segs)
# subtitles: clauses (split on punctuation), long clauses split evenly into chunks of <=4 words / <=26 chars
clauses, cur = [], []
for w in words:
    if w["t"] is None:
        if cur and w["w0"][-1:] in ".?!,": clauses.append(cur); cur = []
        continue
    cur.append(w)
    if w["w0"][-1:] in ".?!,": clauses.append(cur); cur = []
if cur: clauses.append(cur)
phr = []
for c in clauses:
    n = len(c); L = sum(len(x["t"]) + 1 for x in c)
    k = max(1, -(-n // 4), -(-L // 26))
    size = -(-n // k)
    for j in range(0, n, size): phr.append(c[j:j + size])
# glue 1-word chunks to neighbours when the clause continues
subs = []
def _w(t):
    from PIL import ImageFont as _F
    f = _F.truetype("/home/claude/fonts/tts.ttf", 67); f.set_variation_by_axes([36, 100, 500, 0]); return f.getlength(t, language="ru")
for i, p in enumerate(phr):
    st = out_t(p[0]["s"]) - 0.04
    en = out_t(phr[i + 1][0]["s"]) - 0.04 if i + 1 < len(phr) else total
    ws = [x["t"] for x in p]
    if _w(" ".join(ws)) <= 0.72 * 1080 and len(" ".join(ws)) <= 22:
        lines = [" ".join(ws)]
    else:
        best = min(range(1, len(ws)), key=lambda k: max(_w(" ".join(ws[:k])), _w(" ".join(ws[k:])))) if len(ws) > 1 else 1
        lines = [" ".join(ws[:best]), " ".join(ws[best:])] if len(ws) > 1 else ws
    subs.append((st, en, lines))
json.dump(subs, open("subs.json", "w"), ensure_ascii=False, indent=0)

# sections: (start word idx, header lines, plate)
def at(i): return out_t(words[i]["s"]) - 0.05
sections = [(0.0, ['10/10 "Токсичных" привычек', "Мужчине СТОИТ перенять"], "A"),
            (at(15), ["1. Жёсткие приоритеты"], "B"),
            (at(38), ["2. Чёткие границы"], "C"),
            (at(60), ["2. Чёткие границы"], "E"),
            (at(79), ["3. Эмоциональная отстранённость"], "F"),
            (at(105), ["3. Эмоциональная отстранённость"], "G"),
            (at(132), ["3. Эмоциональная отстранённость"], "G")]
# fixed: outro keeps last collage; header hidden at outro like ref end
outro_t = at(129)

# --- text: TikTok Sans, sizes/positions measured from the reference (x1.5)
TT = "/home/claude/fonts/tts.ttf"
def tfont(sz, wg):
    f = ImageFont.truetype(TT, sz); f.set_variation_by_axes([36, 100, wg, 0]); return f
fH = tfont(72, 600); fS = tfont(67, 500)
HMAX, SMAX = 0.76 * W, 0.72 * W
def wrap(text, f, maxw):
    ws = text.split(); lines = [ws[0]]
    for w in ws[1:]:
        if f.getlength(lines[-1] + " " + w, language="ru") <= maxw: lines[-1] += " " + w
        else: lines.append(w)
    return lines
def header_layer(lines):
    f = fH
    if len(lines) == 2:  # intro: keep exactly two lines like the reference, shrink to fit margins
        sz = 72
        while max(tfont(sz, 600).getlength(l, language="ru") for l in lines) > 0.80 * W: sz -= 1
        f = tfont(sz, 600); out = lines
    else:
        out = []
        for l in lines: out += wrap(l, fH, HMAX)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    step = 63; y0 = 320 - step * (len(out) - 1) / 2
    for j, l in enumerate(out):
        d.text((W / 2, y0 + j * step), l, font=f, fill="white", anchor="mm", language="ru", stroke_width=4, stroke_fill="black")
    return im
hcache = {}
def sub_layer(lines):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for j, l in enumerate(lines):
        d.text((W / 2, 1293 + j * 65), l, font=fS, fill="white", anchor="mm", language="ru", stroke_width=3, stroke_fill="black")
    return im
scache = {}
# --- audio (cut pauses, natural sound)
parts = "".join(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={b-a-0.02}:d=0.02[a{i}];" for i, (a, b, _) in enumerate(segs))
fc = parts + "".join(f"[a{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=0:a=1,loudnorm=I=-16:TP=-1.5[ao]"
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", SRC, "-filter_complex", fc, "-map", "[ao]", "-ar", "48000", "aud.wav"], check=True)

cap = cv2.VideoCapture(SRC); sfps = cap.get(cv2.CAP_PROP_FPS)
enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                        "-i", "-", "-i", "aud.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
fi = 0; nxt = 0.0; ema = None
while True:
    ok, f = cap.read()
    if not ok: break
    st = fi / sfps; fi += 1
    inseg = any(a_ <= st < b_ for a_, b_, _ in segs)
    if not inseg: continue
    ct = out_t(st)
    rgb = cv2.cvtColor(cv2.resize(f, (W, H)), cv2.COLOR_BGR2RGB)
    base = Image.fromarray(rgb).convert("RGBA")
    sec = [s for s in sections if ct >= s[0]][-1]
    key = tuple(sec[1])
    if key not in hcache: hcache[key] = header_layer(sec[1])
    base.alpha_composite(hcache[key])
    for a, b, lines in subs:
        if a <= ct < b:
            k = tuple(lines)
            if k not in scache: scache[k] = sub_layer(lines)
            base.alpha_composite(scache[k]); break
    data = np.asarray(base.convert("RGB")).tobytes()
    while nxt <= ct + 1e-6:
        enc.stdin.write(data); nxt += 1 / FPS
enc.stdin.close(); enc.wait()
print("done", round(total, 2))
