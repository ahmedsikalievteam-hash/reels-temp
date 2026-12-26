"""Выбор ролика на слот (правило Ахмеда 13.12):
слоты каждые 4 часа; разные ролики по очереди;
копия 2 ролика — через 48 ч после копии 1 (как только подошло — в приоритете);
копия k>1 только после копии k-1; копии 3–5 — когда угодно.
Не больше 2 новых уникальных роликов (копия 1) в сутки по Еревану.\nПриоритет: просроченная копия 2 -> новый ролик (копия 1) -> копии 3–5 (по порядку очереди).
Не ставить подряд тот же ролик, если есть другой вариант. Печатает id или NONE."""
import json, re, sys
from datetime import datetime, timedelta, timezone
q = json.load(open("/home/claude/pub/queue.json"))
now = datetime.now(timezone.utc)
def grp(x): m = re.match(r"(.+)_u(\d+)$", x["id"]); return (m.group(1), int(m.group(2)))
def ts(s): return datetime.fromisoformat(s)
pub = {}
for x in q:
    if x["status"] == "published" and x.get("published_at"):
        pub[grp(x)] = ts(x["published_at"])
last = max(((t, k) for k, t in pub.items()), default=(None, None))
last_g = last[1][0] if last[1] else None
cands = []
loc4 = timezone(timedelta(hours=4)); today4 = now.astimezone(loc4).date()
busy = {g for (g, kk), tt in pub.items() if tt.astimezone(loc4).date() == today4}  # 21.12: не больше 1 версии одного ролика в сутки
for i, x in enumerate(q):
    if x["status"] != "ready": continue
    g, k = grp(x)
    if g in busy: continue
    if k == 1:
        # max 2 new unique reels (copy 1) per local day, Yerevan UTC+4 (Ахмед, 13.12)
        loc = timezone(timedelta(hours=4)); today = now.astimezone(loc).date()
        n_today = sum(1 for (gg, kk), tt in pub.items() if kk == 1 and tt.astimezone(loc).date() == today)
        if n_today < 2: cands.append((1, i, x, g))
        continue
    prev = pub.get((g, k - 1))
    if prev is None: continue
    if k == 2:
        if now - prev >= timedelta(hours=48): cands.append((0, i, x, g))
    else: cands.append((2, i, x, g))
# 22.12 (анализ 44 пробных): в слотах 05–17 ч по Еревану «мёртвых» публикаций 40% против 17% вечером/ночью,
# поэтому новый ролик (копия 1) днём уступает копиям и ждёт слота 17:00–05:00. Если копий нет — выходит сразу.
hr = now.astimezone(loc4).hour
if 5 <= hr < 17 and any(c[0] != 1 for c in cands):
    cands = [(3, i, x, g) if p == 1 else (p, i, x, g) for p, i, x, g in cands]
cands.sort(key=lambda c: (c[0], c[1]))
pick = next((c for c in cands if c[3] != last_g), cands[0] if cands else None)
print(pick[2]["id"] if pick else "NONE")
