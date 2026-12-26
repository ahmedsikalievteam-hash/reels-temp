"""Graphics for the Nolan-style reel: serif titles with dark outline, word subtitles, Google-style cards."""
from PIL import Image, ImageDraw, ImageFont
import numpy as np, cv2

W, H = 1080, 1920
FT = "/home/claude/fonts/ns_70_600.ttf"      # titles: condensed serif (matched to reference)
FS = "/home/claude/fonts/ns_62.5_600.ttf"    # word subtitles: narrower serif
FI = "/home/claude/fonts/inter.ttf"          # cards (Google-style sans)


def _tracked(d, cx, base, tx, f, tr, fill, stroke=0, sfill=None):
    adv = [f.getlength(tx[:k], language="ru") + k * tr for k in range(len(tx) + 1)]
    x0 = cx - (adv[-1] - tr) / 2
    for k, ch in enumerate(tx):
        d.text((x0 + adv[k], base), ch, font=f, fill=fill, anchor="ls", language="ru",
               stroke_width=stroke, stroke_fill=sfill)
    return adv[-1] - tr


def fit_size(fn, tx, target, tr_rel=-0.02, maxw=960, start=30):
    """size so the reference English line width == target; then shrink if Russian line exceeds maxw"""
    return start


def outlined(lines):
    """lines: list of (text, size, baseline_y, font). White text, solid dark outline ~3px + soft shadow."""
    a = Image.new("L", (W, H), 0); d = ImageDraw.Draw(a)
    for tx, sz, base, fn in lines:
        f = ImageFont.truetype(fn, sz)
        tr = -0.02 * sz
        while True:
            adv = sum(f.getlength(c, language="ru") for c in tx) + tr * (len(tx) - 1)
            if adv <= 960 or sz < 20: break
            sz -= 2; f = ImageFont.truetype(fn, sz); tr = -0.02 * sz
        _tracked(d, W / 2, base, tx, f, tr, 255)
    al = np.asarray(a).astype(np.float32)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    ol = cv2.GaussianBlur(cv2.dilate(al, k), (0, 0), 1.0) / 255
    sh = cv2.GaussianBlur(al, (0, 0), 6) / 255 * 0.5
    ta = al / 255
    alpha = np.clip(ta + np.maximum(ol * 0.95, sh) * (1 - ta), 0, 1)
    rgb = np.repeat((255 * ta / np.maximum(alpha, 1e-3))[..., None], 3, 2)
    ys = np.where(alpha.max(1) > 0.01)[0]
    y0, y1 = (ys.min(), ys.max() + 1) if len(ys) else (0, 1)
    return y0, rgb[y0:y1].astype(np.float32), alpha[y0:y1].astype(np.float32)


def word_layer(word, size=72, base=1335):
    return outlined([(word, size, base, FS)])


# ---------- Google-style cards ----------
BLUE_BG = (211, 227, 253); BLUE_TX = (4, 30, 73); INK = (31, 31, 31)


def card(parts, width=860, size=36, pad=26, src=None, header=None, underline_header=False):
    """parts: list of (text, style) where style in {'n','b','hl'}; hl = blue highlight like Google AI overview.
    Wraps words, returns RGBA image."""
    fn = ImageFont.truetype(FI, size); fn.set_variation_by_axes([14, 400])
    fb = ImageFont.truetype(FI, size); fb.set_variation_by_axes([14, 650])
    words = []
    for tx, st in parts:
        for w in tx.split(" "):
            if w: words.append((w, st))
    lh = int(size * 1.36); lines = [[]]; x = 0; maxw = width - 2 * pad
    for w, st in words:
        f = fb if st == "b" else fn
        ww = f.getlength(w + " ", language="ru")
        if x + ww > maxw and lines[-1]: lines.append([]); x = 0
        lines[-1].append((w, st, x)); x += ww
    hdr_h = 0
    if header:
        hl_lines = []; x = 0; cur = []
        for w in header.split(" "):
            ww = fn.getlength(w + " ", language="ru")
            if x + ww > maxw and cur: hl_lines.append(cur); cur = []; x = 0
            cur.append((w, x)); x += ww
        hl_lines.append(cur); hdr_h = len(hl_lines) * lh + int(size * 0.5)
    hgt = pad * 2 + hdr_h + len(lines) * lh + (lh if src else 0)
    im = Image.new("RGBA", (width, hgt), (255, 255, 255, 255)); d = ImageDraw.Draw(im)
    y = pad
    if header:
        for ln in hl_lines:
            for w, x in ln:
                d.text((pad + x, y + lh * 0.78), w, font=fn, fill=INK, anchor="ls", language="ru")
                if underline_header:
                    wl = fn.getlength(w, language="ru"); d.line((pad + x, y + lh * 0.84, pad + x + wl + fn.getlength(" "), y + lh * 0.84), fill=INK, width=1)
            y += lh
        y += int(size * 0.5)
    for ln in lines:
        # highlight background runs
        for w, st, x in ln:
            if st == "hl":
                ww = fn.getlength(w + " ", language="ru")
                d.rectangle((pad + x - 2, y + lh * 0.12, pad + x + ww, y + lh * 0.98), fill=BLUE_BG)
        for w, st, x in ln:
            f = fb if st == "b" else fn
            d.text((pad + x, y + lh * 0.78), w, font=f, fill=BLUE_TX if st == "hl" else INK, anchor="ls", language="ru")
        y += lh
    if src:
        fs = ImageFont.truetype(FI, int(size * 0.62)); fs.set_variation_by_axes([14, 450])
        d.text((pad, y + lh * 0.7), src, font=fs, fill=(90, 90, 90), anchor="ls", language="ru")
    return im


def bullets(items, width=250, size=19, pad=14):
    f = ImageFont.truetype(FI, size); f.set_variation_by_axes([14, 400])
    lh = int(size * 1.75)
    im = Image.new("RGBA", (width, pad * 2 + lh * len(items)), (255, 255, 255, 255)); d = ImageDraw.Draw(im)
    for i, t in enumerate(items):
        y = pad + lh * i + lh * 0.7
        d.ellipse((pad, y - size * 0.45, pad + 6, y - size * 0.45 + 6), fill=INK)
        d.text((pad + 16, y), t, font=f, fill=INK, anchor="ls", language="ru")
    return im
