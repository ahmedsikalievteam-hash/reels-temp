import json, subprocess, cv2, numpy as np, mediapipe as mp
from PIL import Image, ImageDraw, ImageFont
from mediapipe.tasks.python import vision, BaseOptions

SRC, REF, OUT = "raw.mp4", "ref.mp4", "toxic_v4.mp4"
W, H, FPS, S = 1080, 1920, 30, 1080 / 720  # S: ref(720) -> out(1080)
MF = "/home/claude/fonts/montserrat.ttf"

words = json.load(open("raw.mp4.words.json"))
fix = {0: "токсичные", 1: "привычки", 2: None, 7: "которые", 17: "жёстко", 18: "расставлять", 19: "приоритеты",
       20: "прекращай", 21: "общение", 26: "твоё", 37: "чётко", 41: "проявляются", 42: "самоуважение", 49: "даётся",
       62: "нарциссом", 72: "о", 76: None, 81: "по-прежнему", 82: None, 99: None, 100: "разочарованием", 107: None,
       134: None, 146: "саморазвитии", 149: None}
for i, w in enumerate(words):
    t = fix.get(i, w["w"].strip()) if i in fix else w["w"].strip()
    w["t"] = None if t is None else t.lower().strip(".,!?—«»\"")

# speech chunks (pause cutting)
chunks = []
for w in words:
    if chunks and w["s"] - chunks[-1][1] <= 0.22:
        chunks[-1][1] = max(chunks[-1][1], w["e"]); chunks[-1][2].append(w)
    else:
        chunks.append([w["s"], w["e"], [w]])
segs = [(max(0, a - 0.06), b + 0.10, ws) for a, b, ws in chunks]
def out_t(st):
    acc = 0.0
    for a, b, _ in segs:
        if st < a: return acc
        if st < b: return acc + st - a
        acc += b - a
    return acc
total = sum(b - a for a, b, _ in segs)

# subtitles: phrases <=6 words / 30 chars, break on pause or sentence end
phr, cur = [], []
for i, w in enumerate(words):
    if w["t"] is None: continue
    if cur:
        prev = cur[-1]
        if (w["s"] - prev["e"] > 0.25 or len(cur) >= 6 or sum(len(x["t"]) + 1 for x in cur) + len(w["t"]) > 30
                or words[words.index(prev)]["w"].strip()[-1] in ".?!" or (words[words.index(prev)]["w"].strip()[-1] == "," and len(cur) >= 2)):
            phr.append(cur); cur = []
    cur.append(w)
if cur: phr.append(cur)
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
            (at(16), ["1. Жёсткие приоритеты"], "B"),
            (at(36), ["2. Чёткие границы"], "C"),
            (at(56), ["2. Чёткие границы"], "E"),
            (at(75), ["3. Эмоциональная отстранённость"], "F"),
            (at(101), ["3. Эмоциональная отстранённость"], "G"),
            (at(129), ["3. Эмоциональная отстранённость"], "G")]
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
    inseg = any(a <= st < b for a, b, _ in segs)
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
