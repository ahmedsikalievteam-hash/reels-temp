import json, subprocess, cv2, numpy as np, mediapipe as mp
from PIL import Image, ImageDraw, ImageFont
from mediapipe.tasks.python import vision, BaseOptions

SRC, REF, OUT = "raw.mp4", "ref.mp4", "toxic_v2.mp4"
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
for i, p in enumerate(phr):
    st = out_t(p[0]["s"]) - 0.04
    en = out_t(phr[i + 1][0]["s"]) - 0.04 if i + 1 < len(phr) else total
    txt = " ".join(x["t"] for x in p)
    if len(txt) > 17 and len(p) > 1:  # two balanced lines
        best = min(range(1, len(p)), key=lambda k: abs(len(" ".join(x["t"] for x in p[:k])) - len(" ".join(x["t"] for x in p[k:]))))
        lines = [" ".join(x["t"] for x in p[:best]), " ".join(x["t"] for x in p[best:])]
    else:
        lines = [txt]
    subs.append((st, en, lines))
json.dump(subs, open("subs.json", "w"), ensure_ascii=False, indent=0)

# sections: (start word idx, header lines, plate)
def at(i): return out_t(words[i]["s"]) - 0.05
sections = [(0.0, ["10/10 «Токсичных» привычек", "Каждому мужчине СТОИТ перенять"], "A"),
            (at(16), ["1. Жёсткие приоритеты"], "B"),
            (at(36), ["2. Чёткие границы"], "C"),
            (at(56), ["2. Чёткие границы"], "E"),
            (at(75), ["3. Эмоциональная отстранённость"], "F"),
            (at(101), ["3. Эмоциональная отстранённость"], "G"),
            (at(129), ["3. Эмоциональная отстранённость"], "G")]
# fixed: outro keeps last collage; header hidden at outro like ref end
outro_t = at(129)

# --- plates from reference: only compliant panels, Ben masked out (transparent), nothing painted over
seg_img = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
    base_options=BaseOptions(model_asset_path="/tmp/seg.tflite"), running_mode=vision.RunningMode.IMAGE,
    output_confidence_masks=True))
panels = {"A": (1.5, [(24, 254, 186, 524)]), "B": (5.5, [(24, 240, 238, 556)]), "C": (10.5, [(15, 244, 350, 632)]),
          "E": (18.0, [(16, 248, 338, 570)]), "F": (23.0, [(36, 244, 345, 632)]), "G": (31.5, [(22, 246, 300, 620)])}
cap = cv2.VideoCapture(REF); plates = {}; srcs = {}
for k, (t, rects) in panels.items():
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = cap.read()
    rgb = cv2.cvtColor(f, cv2.COLOR_BGR2RGB)
    m = 1 - seg_img.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)).confidence_masks[0].numpy_view()
    ben = cv2.dilate((m > 0.3).astype(np.uint8), np.ones((9, 9), np.uint8))
    x0, y0, x1, y1 = rects[0]
    a_ = np.full(rgb.shape[:2], 255, np.uint8); a_[ben > 0] = 0
    srcs[k] = Image.fromarray(np.dstack([rgb, a_])[y0:y1, x0:x1])
pair = {"A": "B", "B": "E", "C": "F", "E": "G", "F": "C", "G": "B"}
RX0, RY0, RX1, RY1 = 505, 252, 705, 560
def cover(im, w, h):
    iw, ih = im.size; r = max(w / iw, h / ih); im = im.resize((int(iw * r) + 1, int(ih * r) + 1), Image.LANCZOS)
    iw, ih = im.size; return im.crop(((iw - w) // 2, (ih - h) // 2, (iw - w) // 2 + w, (ih - h) // 2 + h))
for k, (t, rects) in panels.items():
    pl = Image.new("RGBA", (W, int(1280 * S)), (0, 0, 0, 0))
    x0, y0, x1, y1 = rects[0]
    pl.alpha_composite(srcs[k].resize((int((x1 - x0) * S), int((y1 - y0) * S)), Image.LANCZOS), (int(x0 * S), int(y0 * S)))
    r = cover(srcs[pair[k]], int((RX1 - RX0) * S), int((RY1 - RY0) * S))
    pl.alpha_composite(r, (int(RX0 * S), int(RY0 * S)))
    plates[k] = pl
cap.release()

# --- text
def mfont(sz, wg):
    f = ImageFont.truetype(MF, sz); f.set_variation_by_axes([wg]); return f
def fit(text, wg, target_w_for, ref_text, maxw):
    sz = 40
    while mfont(sz + 1, wg).getlength(ref_text) <= target_w_for: sz += 1
    while mfont(sz, wg).getlength(text) > maxw: sz -= 1
    return sz
HS = fit("2. Hard boundaries", 600, 424 * S, "2. Hard boundaries", 10**9)
SS = fit("number one ruthless", 500, 570, "number one ruthless", 10**9)
def header_layer(lines):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sz = min(fit(l, 600, 424 * S, "2. Hard boundaries", 0.94 * W) for l in lines)
    f = mfont(sz, 600)
    ys = [216 * S] if len(lines) == 1 else [194 * S, 238 * S]
    for l, y in zip(lines, ys):
        d.text((W / 2, y), l, font=f, fill="white", anchor="mm", language="ru", stroke_width=4, stroke_fill="black")
    return im
hcache = {}
fS = mfont(SS, 500)
def sub_layer(lines):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for j, l in enumerate(lines):
        y = 1450 + j * 62 - (31 if len(lines) == 2 else 0)
        d.text((W / 2, y), l, font=fS, fill="white", anchor="mm", language="ru", stroke_width=2, stroke_fill=(0, 0, 0))
    return im
scache = {}

# --- audio (cut pauses, natural sound)
parts = "".join(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={b-a-0.02}:d=0.02[a{i}];" for i, (a, b, _) in enumerate(segs))
fc = parts + "".join(f"[a{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=0:a=1,loudnorm=I=-16:TP=-1.5[ao]"
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", SRC, "-filter_complex", fc, "-map", "[ao]", "-ar", "48000", "aud.wav"], check=True)

seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
    base_options=BaseOptions(model_asset_path="/tmp/seg.tflite"), running_mode=vision.RunningMode.VIDEO,
    output_confidence_masks=True))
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
    m = 1 - seg.segment_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), int(st * 1000)).confidence_masks[0].numpy_view()
    ema = m if ema is None else 0.6 * m + 0.4 * ema
    mk = cv2.GaussianBlur(np.clip((ema - 0.35) / 0.3, 0, 1), (0, 0), 2)
    base = Image.fromarray(rgb).convert("RGBA")
    sec = [s for s in sections if ct >= s[0]][-1]
    base.alpha_composite(plates[sec[2]], (0, 0))
    person = Image.fromarray(np.dstack([rgb, (mk * 255).astype(np.uint8)]))
    base.alpha_composite(person)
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
print("done", round(total, 2), "HS", HS, "SS", SS)
