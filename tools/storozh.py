#!/usr/bin/env python3
# Сторож монтажа. Его запускает сама программа, а не память чата (хуки в .claude/settings.json).
#   start — при открытии чата, после обрыва и после КАЖДОГО сжатия памяти: кладёт в чат фундамент и «где остановились»
#   pre   — перед отправкой файла: вертикальный ролик от 12 с без пропуска ворот не уходит
# Сломался сам сторож — ничего не блокирует. Разовая просьба Ахмеда («покажи как есть», «сожми») или файл не по монтажу: положить рядом ФАЙЛ.razovo.txt с его словами или причиной.
import sys,json,os,subprocess,hashlib
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def start():
    try:subprocess.run("git fetch -q origin main && git merge -q --ff-only origin/main",shell=True,cwd=H,capture_output=True,timeout=25)
    except Exception:pass
    print("МОНТАЖ. Это положил сторож: фундамент Ахмеда и состояние роликов. Память чата могла сжаться — верить этому тексту и паспортам, а не воспоминаниям.\n")
    print(open(H+"/kit/FUNDAMENT.md").read())
    print("\nУровень, ниже которого не выдаём: kit/ETALON.md. Порядок: kit/PORYADOK.md. Претензии Ахмеда: kit/PRETENZII.md.\n")
    r=subprocess.run([sys.executable,H+"/tools/rolik.py"],capture_output=True,text=True,timeout=20);print(r.stdout)
def pre():
    i=json.load(sys.stdin).get("tool_input") or {};F=i.get("files") or [];F=[F] if isinstance(F,str) else F
    for f in F:
        if not str(f).lower().endswith((".mp4",".mov",".m4v")) or not os.path.exists(f) or os.path.exists(f+".razovo.txt"):continue
        s=json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height:format=duration","-of","json",f],capture_output=True,text=True,timeout=20).stdout);v=s["streams"][0]
        if v["height"]<=v["width"] or float(s["format"]["duration"])<12:continue
        h=hashlib.md5()
        with open(f,"rb") as q:
            for b in iter(lambda:q.read(1<<22),b""):h.update(b)
        if os.path.exists(os.path.expanduser("~/.montazh/dopusk/")+h.hexdigest()):continue
        sys.stderr.write(f"СТОРОЖ МОНТАЖА: «{os.path.basename(f)}» не отправлен, он не прошёл ворота. Запусти python3 {H}/tools/rolik.py (покажет следующий шаг), потом rolik.py gotovo ПАПКА ФАЙЛ. Если Ахмед сам просил показать именно этот файл или это не ролик по монтажу — положи рядом {f}.razovo.txt с его словами или причиной и отправь снова.\n");return 2
    return 0
try:sys.exit(pre() if sys.argv[1]=="pre" else start())
except SystemExit:raise
except Exception:sys.exit(0)
