# Первая команда любого монтажа (Ахмед, 2.01.2027: «Никогда не делай ролик, если он некачественный»).
# usage: kachestvo.py исходник.mp4 [ещё.mp4]   Код 1 = СТОП: не монтировать, сразу сказать Ахмеду и попросить оригинал.
# Приложение Claude отдаёт видео размером около 25 МБ: чем длиннее дубль, тем хуже картинка (4,5 мин пришли в 540x960, 0,63 Мбит/с).
import json,subprocess,sys
bad=0
for f in sys.argv[1:]:
    j=json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height,bit_rate,avg_frame_rate:format=duration,size","-of","json",f],capture_output=True,text=True,check=True).stdout);s,m=j["streams"][0],j["format"]
    w,h=s["width"],s["height"];d=float(m["duration"]);br=float(s.get("bit_rate") or float(m["size"])*8/d)/1e6;need=.9*min(1,w*h/921600);R=[]
    if min(w,h)<720:R.append(f"короткая сторона {min(w,h)} при норме от 720")
    if br<need:R.append(f"{br:.2f} Мбит/с при норме от {need:.2f}")
    print(f"{'СТОП' if R else 'можно'}: {f.split('/')[-1]} — {w}x{h}, {br:.2f} Мбит/с, {d:.0f} с, {float(m['size'])/1e6:.1f} МБ"+(" — "+"; ".join(R) if R else ""));bad|=bool(R)
sys.exit(bad)
