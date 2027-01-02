import sys,json,re,numpy as np
sys.argv=["x","../base.wav","0","0"];exec(open('sl.py').read())
E=[(x['w'].lower().replace('ё','е'),x['s'],x['e']) for x in json.load(open('../fw.json'))]
import difflib
def sim(h,w):   # кусок слова тоже считается
    if h in w:return 1.
    return max(difflib.SequenceMatcher(None,h,w[i:i+len(h)]).ratio() for i in range(0,max(1,len(w)-len(h)+1)))
out=open('full.txt','w');fl=[]
for p,tag in((sys.argv[1],'b'),):
  for sp in(1.0,.7):
    A=L(p,sp);D=len(A)/16000*sp;t=0
    while t<D-.3:
        W=.6;h=T(A[int(t/sp*16000):int((t+W)/sp*16000)]).lower().replace('ё','е').split()
        ex=[w for w,s,e in E if e>t-.06 and s<t+W+.06];out.write(f"{sp} {t:.2f} {' '.join(h)} || {' '.join(ex)}\n")
        # порядок: каждое услышанное слово должно лечь на своё ожидаемое
        i=0;bad=[]
        for x in h:
            j=next((k for k in range(i,len(ex)) if sim(x,ex[k])>=.55),None)
            if j is None:bad.append(x)
            else:i=j+1
        if bad:fl.append((round(t,2),sp,' '.join(h),'ждали: '+' '.join(ex),bad))
        t+=.12
fl.sort()
for f in fl:print(*f,sep=' | ')
print('помечено',len(fl))
