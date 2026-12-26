"""Strong uniqueization. Voice timbre untouched (atempo keeps pitch).
python3 uniq2.py <in.mp4> <name> <variants>"""
import subprocess, sys
src, name = sys.argv[1], sys.argv[2]
want = [int(x) for x in sys.argv[3].split(",")]
dur = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",src],capture_output=True,text=True).stdout)
# 22.12 (Ахмед: «что за безобразие»): НИКОГДА не наклонять, не уменьшать, без размытых полей и шума.
# Кадр всегда ровный и на весь экран; масштаб ровно 105% у всех копий (Ахмед). Копия 2 — только 105%; копия 3 — новый заголовок (alt_*); 4-7 — ровный кадр, чуть медленнее.
V = {
 3: dict(sp=0.97,  z=1.05, eq="eq=contrast=1.02:saturation=1.03"),
 4: dict(sp=0.96,  z=1.05, eq="eq=contrast=1.03:saturation=1.05"),
 5: dict(sp=0.965, z=1.05, eq="eq=contrast=1.02:saturation=0.97:brightness=0.01"),
 6: dict(sp=0.97,  z=1.05, eq="eq=contrast=1.03:saturation=1.04:gamma=0.99"),
 7: dict(sp=0.965, z=1.05, eq="eq=contrast=1.02:saturation=1.02:brightness=0.01"),
}
import os
for k in want:
    out = f"/home/claude/pub/out2/{name}_s{k}.mp4"
    if k == 2:  # только масштаб 105%
        subprocess.run(["ffmpeg","-loglevel","error","-y","-i",src,"-map_metadata","-1","-vf","scale=iw*1.05:ih*1.05,crop=iw/1.05:ih/1.05,scale=1080:1920,format=yuv420p",
            "-c:v","libx264","-preset","veryfast","-crf","20","-c:a","aac","-b:a","160k","-movflags","+faststart",out], check=True)
        print(out, flush=True); continue
    alt = f"/home/claude/pub/alt_{name}.mp4"
    if k == 3 and os.path.exists(alt): src = alt
    p = V[k]; z = p["z"]; assert z == 1.05
    fw, fh = int(1080*z)//2*2, int(1920*z)//2*2
    t = (dur - 0.15) / p["sp"]
    fc = (f"[0:v]scale={fw}:{fh},crop=1080:1920,{p['eq']},setpts=PTS/{p['sp']},fps=30,format=yuv420p[v];"
          f"[0:a]atempo={p['sp']},aresample=48000[a]")
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",src,"-map_metadata","-1","-map_chapters","-1",
        "-filter_complex",fc,"-map","[v]","-map","[a]","-t",f"{t:.3f}",
        "-c:v","libx264","-preset","veryfast","-crf","20","-maxrate","8M","-bufsize","16M","-pix_fmt","yuv420p",
        "-c:a","aac","-b:a","192k","-movflags","+faststart",out], check=True)
    print(out, round(t,1), flush=True)
