# Ловушка на фальстарты и лишние слова (Ахмед, 24.12: «ты не вырезал некоторые моменты»). Запускать ДО рендера и на готовом ролике.
# usage: falstart.py слова.json сценарий.txt     слова.json — из tools/gtrans.py (v3_rnnt); сценарий — поле ru карточки на доске
# 1) огрызки: 1–3 слова, зажатые между паузами; 2) чего нет в сценарии или что пропущено
import difflib,json,re,sys
W=json.load(open(sys.argv[1])); n=lambda s:re.sub(r"[^\wё]","",s.lower()).replace("ё","е")
S=[n(x) for x in re.findall(r"[\w-]+",open(sys.argv[2]).read())] if len(sys.argv)>2 else []; S=[p for p in S if p]
t=[n(w["w"]) for w in W]; out=[]
gap=lambda i:W[i+1]["s"]-W[i]["e"] if i+1<len(W) else 9
i=0
while i<len(W):   # огрызок = после слова пауза ≥0,45 с, а до него тоже ≥0,35 с
    j=i
    while gap(j)<.35: j+=1
    if j-i<3 and gap(j)>=.45 and (i==0 or gap(i-1)>=.35):
        out.append((W[i]["s"],f"ОГРЫЗОК? «{' '.join(w['w'] for w in W[i:j+1])}» — потом пауза {gap(j):.2f} с и «{' '.join(w['w'] for w in W[j+1:j+4])}»"))
    i=j+1
if S:
    for op,a,b,c,d in difflib.SequenceMatcher(a=S,b=t,autojunk=False).get_opcodes():
        if op in("insert","replace"): out.append((W[c]["s"],f"НЕТ В СЦЕНАРИИ: «{' '.join(t[c:d])}»"+(f" (в сценарии «{' '.join(S[a:b])}»)" if op=="replace" else "")+f" — вокруг: …{' '.join(t[max(0,c-3):c])} [{' '.join(t[c:d])}] {' '.join(t[d:d+3])}…"))
        elif op=="delete": out.append((W[min(c,len(W)-1)]["s"],f"пропущено из сценария: «{' '.join(S[a:b])}»"))
for s,m in sorted(out): print(f"{s:6.2f} с — {m}")
print("Каждую строку прочитать глазами: сбой/повтор — вырезать, живое отступление от сценария — оставить.")
