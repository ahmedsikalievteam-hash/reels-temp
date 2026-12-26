from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

F = "/home/claude/fonts/"
W, H = 1080, 860
S = 2  # supersample for static layer

def font(name, size, wght=None):
    f = ImageFont.truetype(F + name, size)
    if wght:
        try: f.set_variation_by_axes([14, wght] if name == "inter.ttf" else [wght])
        except Exception: pass
    return f

THEMES = {
    "gym":    dict(bg=(20, 18, 15), card=(30, 28, 25), edge=(70, 64, 54), ink=(238, 228, 208), sub=(170, 160, 140),
                   acc=(201, 170, 105), btn_bg=None, btn_ink=(200, 190, 170), glow=(60, 48, 28)),
    "coffee": dict(bg=(28, 20, 15), card=(244, 237, 226), edge=(244, 237, 226), ink=(122, 52, 24), sub=(70, 55, 45),
                   acc=(122, 52, 24), btn_bg=(30, 24, 20), btn_ink=(244, 237, 226), glow=(80, 45, 25)),
    "school": dict(bg=(17, 24, 21), card=(226, 233, 225), edge=(226, 233, 225), ink=(44, 88, 60), sub=(55, 70, 60),
                   acc=(44, 88, 60), btn_bg=(30, 44, 36), btn_ink=(226, 233, 225), glow=(30, 60, 45)),
}

CX, CY, CW, CH = 120, 200, 840, 500  # card box


def _static(kind, label, title, foot):
    th = THEMES[kind]
    im = Image.new("RGB", (W * S, H * S), th["bg"])
    # soft glow behind card
    g = Image.new("L", (W // 4, H // 4), 0)
    ImageDraw.Draw(g).ellipse((W // 8 - 170, H // 8 - 90, W // 8 + 170, H // 8 + 110), fill=255)
    g = g.filter(ImageFilter.GaussianBlur(40)).resize((W * S, H * S))
    im = Image.composite(Image.new("RGB", im.size, th["glow"]), im, g.point(lambda v: v * 0.55))
    d = ImageDraw.Draw(im)
    # shadow
    sh = Image.new("L", (W * S, H * S), 0)
    ImageDraw.Draw(sh).rounded_rectangle(((CX + 6) * S, (CY + 18) * S, (CX + CW + 6) * S, (CY + CH + 22) * S), 26 * S, fill=150)
    sh = sh.filter(ImageFilter.GaussianBlur(18 * S))
    im = Image.composite(Image.new("RGB", im.size, (0, 0, 0)), im, sh)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((CX * S, CY * S, (CX + CW) * S, (CY + CH) * S), 26 * S, fill=th["card"], outline=th["edge"], width=2 * S)
    mono = font("jbmono500.ttf", 21 * S)
    d.text((CX * S, (CY - 46) * S), label, font=mono, fill=(200, 190, 170) if kind != "gym" else (190, 175, 140))
    # icon circle + title
    d.ellipse(((CX + 40) * S, (CY + 34) * S, (CX + 84) * S, (CY + 78) * S), fill=th["acc"])
    d.ellipse(((CX + 52) * S, (CY + 46) * S, (CX + 72) * S, (CY + 66) * S), outline=th["card"], width=3 * S)
    d.text(((CX + 100) * S, (CY + 56) * S), title, font=font("cg_600-italic.ttf", 44 * S), fill=th["ink"] if kind != "gym" else th["ink"], anchor="lm")
    d.text(((CX + CW - 40) * S, (CY + 56) * S), "2026 · ИТОГИ ГОДА", font=font("jbmono500.ttf", 16 * S), fill=th["sub"], anchor="rm")
    d.line(((CX + 40) * S, (CY + 100) * S, (CX + CW - 40) * S, (CY + 100) * S), fill=tuple(int(c * 0.75 + e * 0.25) for c, e in zip(th["card"], th["sub"])), width=S)
    d.text(((CX + 40) * S, (CY + CH - 46) * S), foot, font=font("jbmono500.ttf", 16 * S), fill=th["sub"], anchor="lm")
    return im.resize((W, H), Image.LANCZOS)


def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3


class Card:
    """cols: list of dict(x, big, unit_pre, unit_post, label, t_on, size)"""
    def __init__(self, kind, label, title, foot, cols, share_t=None, divs=()):
        self.kind, self.cols, self.share_t, self.divs = kind, cols, share_t, divs
        self.th = THEMES[kind]
        self.base = _static(kind, label, title, foot)
        self.fbig = {}
        self.fl = font("jbmono500.ttf", 20)
        self.fbtn = font("inter.ttf", 24, 600)

    def big(self, s):
        if s not in self.fbig: self.fbig[s] = font("cg_600-normal.ttf", s)
        return self.fbig[s]

    def frame(self, t, t0):
        """t: current output time, t0: card appearance time. returns RGB np array W x H"""
        im = self.base.copy(); d = ImageDraw.Draw(im); th = self.th
        for x in self.divs:
            d.line((CX + x, CY + 140, CX + x, CY + 380), fill=tuple(int(c * 0.6 + e * 0.4) for c, e in zip(th["card"], th["sub"])), width=2)
        for c in self.cols:
            k = ease((t - c["t_on"]) / 0.7) if t >= c["t_on"] else 0.0
            val = c["big"]
            if isinstance(val, int):
                txt = c.get("pre", "") + (str(int(round(val * k))) if k > 0 else "0") + c.get("post", "")
            else:
                txt = val
            a = 1.0 if t >= c["t_on"] else 0.28
            col = tuple(int(cc * a + bb * (1 - a)) for cc, bb in zip(th["ink"], th["card"]))
            if c.get("top"):
                d.text((CX + c["x"], CY + 122), c["top"], font=self.fl, fill=th["sub"])
            d.text((CX + c["x"] - 6, CY + c.get("y", 300)), txt, font=self.big(c.get("size", 190)), fill=col, anchor="ls", features=["lnum"])
            for i, ln in enumerate(c["label"].split("\n")):
                d.text((CX + c["x"], CY + 340 + i * 28), ln, font=self.fl, fill=th["sub"])
        # share button
        bx1, by1, bx2, by2 = CX + CW - 250, CY + CH - 72, CX + CW - 40, CY + CH - 22
        hot = self.share_t is not None and t >= self.share_t
        if hot:
            p = ease((t - self.share_t) / 0.25)
            fill = tuple(int(a * p + b * (1 - p)) for a, b in zip(th["acc"] if self.kind == "gym" else th["acc"], th["btn_bg"] or th["card"]))
            ink = (25, 20, 15) if self.kind == "gym" else th["btn_ink"]
            grow = int(6 * (1 - abs(1 - 2 * min(1, (t - self.share_t) / 0.5))))
            d.rounded_rectangle((bx1 - grow, by1 - grow, bx2 + grow, by2 + grow), 10, fill=fill)
        else:
            if th["btn_bg"]: d.rounded_rectangle((bx1, by1, bx2, by2), 10, fill=th["btn_bg"])
            else: d.rounded_rectangle((bx1, by1, bx2, by2), 10, outline=th["sub"], width=2)
            ink = th["btn_ink"]
        d.text(((bx1 + bx2) / 2, (by1 + by2) / 2), "Поделиться ↗", font=self.fbtn, fill=ink, anchor="mm")
        arr = np.asarray(im)
        # entrance: slide up + fade, slow push
        e = ease((t - t0) / 0.4)
        z = 1.0 + 0.025 * min(1, (t - t0) / 6)
        import cv2
        M = np.float32([[z, 0, (1 - z) * W / 2], [0, z, (1 - z) * H / 2 + 40 * (1 - e)]])
        out = cv2.warpAffine(arr, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
        if e < 1:
            bg = np.full_like(out, self.th["bg"])
            out = cv2.addWeighted(out, e, bg, 1 - e, 0)
        return out
