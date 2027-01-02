"""Общая очередь publisher/queue.json (main в reels-temp) — главная. Локальная queue.json — только её свежая копия.
01.01.2027 (Ахмед): раньше локальная копировалась поверх общей и стирала чужие правки подписей.
  q_sync.py pull            — взять свежую из main (ролики, которых там ещё нет, остаются)
  q_sync.py publish <id>    — в свежей из main поменять у <id> только status, published_at, post; добавить новые ролики; запушить
  q_sync.py cap <id> <file> — свежая подпись ролика в файл
Env для проверки: REPO, QL (локальная очередь)."""
import json, os, subprocess, sys, time
R = os.environ.get("REPO", "/home/claude/reels-temp"); QL = os.environ.get("QL", "/home/claude/pub/queue.json"); F = "publisher/queue.json"
def git(*a, ok=True):
    r = subprocess.run(["git", "-c", "user.name=bot", "-c", "user.email=bot@local", *a], cwd=R, capture_output=True, text=True)
    if ok and r.returncode: raise SystemExit(f"git {a[0]}: {r.stderr[-300:]}")
    return r
def main_q():
    git("fetch", "-q", "origin", "main"); q = json.loads(git("show", f"origin/main:{F}").stdout)
    assert isinstance(q, list) and len(q) > 50, "очередь в main не похожа на очередь"
    return q
def save(q, p):
    with open(p + ".tmp", "w") as f: json.dump(q, f, ensure_ascii=False, indent=1)
    os.replace(p + ".tmp", p)
local = lambda: json.load(open(QL))
def plus_new(q):
    have = {x["id"] for x in q}; new = [x for x in local() if x["id"] not in have]; return q + new, [x["id"] for x in new]
cmd = sys.argv[1]
if cmd == "pull":
    L = {x["id"]: x for x in local()}; q = main_q(); d = [x["id"] for x in q if L.get(x["id"]) != x]
    for x in q:  # ролик уже вышел, а отметка не дошла до main — не выпустить его второй раз
        l = L.get(x["id"], {})
        if l.get("status") == "published" and x["status"] == "ready": x.update({k: l[k] for k in ("status", "published_at", "post") if k in l}); print("ВНИМАНИЕ: в main не отмечен выход", x["id"])
    q, new = plus_new(q); save(q, QL); print(f"очередь свежая из main: {len(q)}, обновилось {len(d)}, только у меня {new}")
elif cmd == "cap":
    c = [x for x in main_q() if x["id"] == sys.argv[2]] or [x for x in local() if x["id"] == sys.argv[2]]; open(sys.argv[3], "w").write(c[0]["caption"])
elif cmd == "publish":
    i = sys.argv[2]; me = [x for x in local() if x["id"] == i][0]; assert me["status"] == "published" and me.get("post"), me
    for n in range(6):
        q, new = plus_new(main_q())
        for x in q:
            if x["id"] == i: x.update(status="published", published_at=me["published_at"], post=me["post"])
        git("reset", "-q", "--hard", "origin/main"); save(q, f"{R}/{F}"); git("add", F); git("commit", "-qm", f"published {i}")
        if git("push", "-q", "origin", "HEAD:main", ok=False).returncode == 0: save(q, QL); print("pushed", i, "новые:", new); break
        time.sleep(2 + n)
    else: raise SystemExit("НЕ ЗАПУШЕНО: отметка осталась только локально")
