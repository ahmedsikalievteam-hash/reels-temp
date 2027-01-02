import sys; sys.argv=["x"]
exec(open("/home/claude/edit/b10/render.py").read().split("# свет не рисуем")[0])
nx=NX*Z+CX; ny=NY*Z+CY; top=CAPT*Z+CY; lip=LIP*Z+CY
print("прыжки x/y",[(round(e/30,1),round(float(nx[e]-nx[e-1])),round(float(ny[e]-ny[e-1]))) for e in J[1:-1] if abs(nx[e]-nx[e-1])>14 or abs(ny[e]-ny[e-1])>12])
print("губа",[(round(a/30,1),round(float(lip[a:b].max()))) for a,b in LOWW],"кепка",top[CAPT>30].min().round(),"нос x",nx.min().round(),nx.max().round(),np.median(nx).round())
print("скорость кадра x,y px/кадр",[round(float(np.abs(np.diff(q)[[k for k in range(NF-1) if k+1 not in J]]).max()),2) for q in (CX,CY)])
