import sys;sys.argv=["render.py"]
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):exec(open('render.py').read().replace('if __name__=="__main__":\n    if sys.argv[1]=="still"','if 0:\n    if sys.argv[1]=="still"'))
for a,x,y,s,e in INS:
    T=[]
    for n in range(s,e,2):
        m=cv2.imread(f"mth2/{FR[n]}.png",0)
        if m is None:continue
        w=(a(n/30) if callable(a) else a).shape;x0,x1=[int((v+OX[n])/Z[n]) for v in(x,x+w[1]/S)];q=np.where((m[:,max(0,x0):x1]>128).sum(1)>10)[0];T.append(q[0]*Z[n]-OY[n])
    print(round(s/30,1),"вставка x",round(x),"–",round(x+w[1]/S),"y",y,round(y+w[0]/S),"кепка от",round(min(T)),"до",round(max(T)))
