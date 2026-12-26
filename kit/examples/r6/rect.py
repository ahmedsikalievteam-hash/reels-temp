import cv2,numpy as np,json,sys
W0,H0=341,406
cap=cv2.VideoCapture('ref.mp4'); out=[]
while True:
    ok,f=cap.read()
    if not ok: break
    g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32)
    gy=np.abs(np.diff(g,axis=0)); gx_=np.abs(np.diff(g,axis=1))
    best=(0,None)
    for gx in (0,190,379):
        x1=min(720,gx+W0)
        # horizontal edge strength per row along the segment (median → needs the whole segment straight)
        rows=np.median(gy[:,gx+5:x1-5],axis=1)
        for y in np.argsort(rows)[-6:]:
            y=int(y)+1
            if y<H0-40: continue
            sc=rows[y-1]
            t=max(0,y-H0); v=0;nv=0
            if gx>0: v+=np.median(gx_[t:y,gx-1]); nv+=1
            if x1<720: v+=np.median(gx_[t:y,x1-1]); nv+=1
            s=sc+(v/nv if nv else 0)
            if s>best[0]: best=(s,(gx,y))
    # bottom at frame edge: test full-height columns only
    for gx in (0,190,379):
        x1=min(720,gx+W0); v=0;nv=0
        if gx>0: v+=np.median(gx_[1280-H0:,gx-1]);nv+=1
        if x1<720: v+=np.median(gx_[1280-H0:,x1-1]);nv+=1
        if nv and v>best[0]: best=(v,(gx,1280))
    out.append([float(best[0]),best[1]])
json.dump(out,open('rect.json','w'))
