"""Strong uniqueization. Voice timbre untouched (atempo keeps pitch).
python3 uniq2.py <in.mp4> <name> <variants>"""
import subprocess, sys
src, name = sys.argv[1], sys.argv[2]
want = [int(x) for x in sys.argv[3].split(",")]
dur = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",src],capture_output=True,text=True).stdout)
# 28.12 (Ахмед: «Разрешаю вернуть»): снова «медленная» уникализация — 22 из 27 живых против 2 из 12 у 105% (PUBLISH.md, анализ 28.12).
# Рецепт задаётся полем med в queue.json, а не номером копии: A = настройки бывших копий 2, B = бывших копий 4 (оба проверены), C, D — тот же медленный тип, ещё не проверены.
# Один рецепт — один раз на ролик: одинаковые настройки дают почти тот же файл, такие копии получили 0-2 просмотра.
# python3 uniq2.py <in.mp4> <name> <номер копии> <A|B|C|D>. Старая версия «только 105%» — uniq2_105_arhiv.py
V = {
 "A": dict(sp=0.965, z=0.95, dx=16, dy=-12, rot=-0.8, cb="colorbalance=bs=0.04:rs=-0.02:bm=0.03", eq="eq=contrast=1.04:saturation=0.92:brightness=0.02", n=6, fps=30, eqa="equalizer=f=250:t=q:w=1:g=2",  vol=-1.5),
 "B": dict(sp=0.96, z=0.955, dx=20, dy=18, rot=-0.6,  cb="colorbalance=gs=-0.02:bs=0.05:bh=0.02", eq="eq=contrast=1.05:saturation=1.12:brightness=-0.01", n=7, fps=30, eqa="equalizer=f=1200:t=q:w=1:g=1.5", vol=-1.0),
 "C": dict(sp=0.97, z=0.958, dx=-12, dy=14, rot=-0.5, cb="colorbalance=rs=0.03:bs=0.03:gm=-0.02", eq="eq=contrast=1.06:saturation=1.10:gamma=0.98", n=5, fps=30, eqa="equalizer=f=3000:t=q:w=1:g=1.5", vol=0.5),
 "D": dict(sp=0.965, z=0.962, dx=-14, dy=10, rot=0.7, cb="colorbalance=bs=0.05:gs=0.01:bh=0.02", eq="eq=contrast=1.05:saturation=1.08:brightness=0.01", n=6, fps=30, eqa="equalizer=f=600:t=q:w=1:g=-1", vol=-0.5),
}
med = sys.argv[4]
import os
for k in want:
    out = f"/home/claude/pub/out2/{name}_m{k}_{med}.mp4"
    mr, bs = ("6M","12M") if dur > 100 else ("7M","14M")  # GitHub не берёт файлы больше 100 МБ
    p = V[med]; z = p["z"]
    fw, fh = int(1080*z)//2*2, int(1920*z)//2*2
    ox, oy = (1080-fw)//2 + p["dx"]//2, (1920-fh)//2 + p["dy"]//2
    fc_v = (f"[0:v]split[a][b];[a]scale=1080:1920,boxblur=30:3,{p['eq']}[bg];"
            f"[b]scale={fw}:{fh},format=rgba,rotate={p['rot']}*PI/180:c=none:ow=iw:oh=ih[fg];"
            f"[bg][fg]overlay={ox}:{oy},{p['cb']},{p['eq']},noise=alls={p['n']}:allf=t,setpts=PTS/{p['sp']},fps={p['fps']},format=yuv420p[v]")
    t = (dur - 0.15) / p["sp"]
    fc = (f"[0:a]atempo={p['sp']},highpass=f=60,{p['eqa']},volume={p['vol']}dB,aresample=48000[a0];"
          f"anoisesrc=c=pink:a=0.004:r=48000:d={t+1:.2f}[n];[a0][n]amix=inputs=2:duration=first:weights=1 1:normalize=0[a]")
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",src,"-map_metadata","-1","-map_chapters","-1",
        "-filter_complex",f"{fc_v};{fc}","-map","[v]","-map","[a]","-t",f"{t:.3f}",
        "-c:v","libx264","-preset","veryfast","-crf","21","-maxrate",mr,"-bufsize",bs,"-pix_fmt","yuv420p",
        "-c:a","aac","-b:a","160k","-movflags","+faststart",out], check=True)
    print(out, round(t,1), flush=True)
