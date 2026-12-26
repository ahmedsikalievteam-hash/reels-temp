"""Новый заголовок на подложке для 3-й копии (правило Ахмеда 21.12).
alt_title.py <src.mp4> <name> "<заголовок>" <центр_y> <секунд> [шрифт.ttf] [вес]
Подложка — тёмная скруглённая плашка; если старый заголовок в этом месте — плашка его закрывает."""
import sys, subprocess
from PIL import Image, ImageDraw, ImageFont
src, name, text, cy, dur = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), float(sys.argv[5])
fp = sys.argv[6] if len(sys.argv) > 6 else "/home/claude/fonts/montserrat.ttf"; wt = int(sys.argv[7]) if len(sys.argv) > 7 else 700
MINW = int(sys.argv[8]) if len(sys.argv) > 8 else 0; MINH = int(sys.argv[9]) if len(sys.argv) > 9 else 0  # закрыть старый заголовок целиком
W, H = 1080, 1920
def F(sz):
    f = ImageFont.truetype(fp, sz)
    try: f.set_variation_by_axes([wt])
    except Exception: pass
    return f
words = text.split(); lines = [text]
sz = 78
while F(sz).getlength(text) > 900 and sz > 60: sz -= 2
if F(sz).getlength(text) > 900:  # две строки поровну
    best = min(range(1, len(words)), key=lambda k: max(F(sz).getlength(" ".join(words[:k])), F(sz).getlength(" ".join(words[k:]))))
    lines = [" ".join(words[:best]), " ".join(words[best:])]
    while max(F(sz).getlength(l) for l in lines) > 900: sz -= 2
f = F(sz); pitch = int(sz * 1.18)
im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
wmax = max(d.textbbox((0, 0), l, font=f)[2] - d.textbbox((0, 0), l, font=f)[0] for l in lines)
bh = max(pitch * len(lines) + 44, MINH); bw = min(1060, max(wmax + 80, MINW))
d.rounded_rectangle([(W - bw) / 2, cy - bh / 2, (W + bw) / 2, cy + bh / 2], radius=28, fill=(12, 12, 12, 255 if MINW else 175))
for k, l in enumerate(lines):
    bb = d.textbbox((0, 0), l, font=f, anchor="ls"); mid = d.textbbox((0, 0), "Нн", font=f, anchor="ls")
    y = cy - pitch * (len(lines) - 1) / 2 + k * pitch - (mid[1] + mid[3]) / 2
    d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], y), l, font=f, fill="white", anchor="ls")
png = f"/home/claude/pub/alt_{name}.png"; im.save(png)
out = f"/home/claude/pub/alt_{name}.mp4"
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-i", png, "-filter_complex",
    f"[0:v]scale=1080:1920[b];[b][1:v]overlay=0:0:enable='lt(t,{dur})',format=yuv420p[v]", "-map", "[v]", "-map", "0:a",
    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "copy", out], check=True)
print(out)
