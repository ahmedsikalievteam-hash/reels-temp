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
    if x.get("med"):  # 28.12: медленные копии; порядок — поле och (сначала ролики с низкими пропусками)
        if any(gg == g for gg, _ in pub) and (k > 2 or now - pub.get((g, 1), now) >= timedelta(hours=48)): cands.append((-5, x.get("och", 99), x, g))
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
# 25.12 РЕЖИМ-ТЕСТ (Ахмед: «давай, пока так затестим»): 17:00 и 01:00 — только новый ролик, 21:00 — одна копия для проверки. Остальные копии на паузе.
# 26.12 (Ахмед: «2 новых и 3 копии»): новые — 01:00 и 17:00, копии — 09:00, 13:00, 21:00.
cands = [c for c in cands if c[2]["id"].endswith("_u1") == (hr < 5 or 15 <= hr < 19)]
# 26.12 (Ахмед: «давай утверждаю»): копии с 3-й — только с ЧБ-хуком (поле chb = порядок, ролик собран chb/chb.py). Есть готовая — идёт первой в 21:00, иначе копия 2.
cands = [c for c in cands if re.search(r"_u[12]$", c[2]["id"]) or c[2].get("chb") or c[2].get("med")]
cands = [((-1 if hr >= 19 else 5, c[1], c[2], c[3]) if c[2].get("chb") else c) for c in cands]  # ЧБ-хук — в 21:00, днём только если копии 2 кончились
# 26.12 (Ахмед: «да, давай»): 01:00 — широкий ролик (поле shir = порядок), 17:00 — про продажи/блог. Своих нет — берётся любой новый.
noch = hr < 12
cands.sort(key=lambda c: (c[0], c[2].get("chb", 0), bool(c[2].get("shir")) != noch, c[2].get("shir", 0), c[1]))
pick = next((c for c in cands if c[3] != last_g), cands[0] if cands else None)
print(pick[2]["id"] if pick else "NONE")
