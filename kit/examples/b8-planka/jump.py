# скачок носа на стыках по камере (px 1080) и смена крупности
import sys; sys.argv=["x"]; from render import *
for j in JA[1:-1]:
    f=lambda n:(NX[n]*Z[n]+CX[n],NY[n]*Z[n]+CY[n]); a,b=f(j-1),f(j); print(f"{j/30:.2f} x{b[0]*1.5-a[0]*1.5:+.0f} y{b[1]*1.5-a[1]*1.5:+.0f} масштаб {Z[j]/Z[j-1]:.2f}",end=" | ")
v=np.hypot(np.diff(CX),np.diff(CY)); v[[j-1 for j in JA[1:-1]]]=0; print("\nмакс сдвиг камеры за кадр",v.max().round(1),"в",round(v.argmax()/30,2),"| верх",CY.max().round(1))
