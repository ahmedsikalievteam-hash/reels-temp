import cv2, numpy as np, json
RM=np.load('raw_masks.npy',mmap_mode='r')
# Ahmed's typical silhouette (intersection-ish: 30th percentile over time) at 1080x1920, cut at CUT_Y
CUT_Y=1360
sel=np.asarray(RM[::25]).astype(np.float32)
am=np.percentile(sel,30,axis=0)
am=cv2.resize(am,(1080,1920))>128; am[CUT_Y:]=False; am=am[:CUT_Y]
import sys
res=json.load(open('fit.json'))
for s in [int(x) for x in sys.argv[1].split(',')]:
    h=cv2.resize(cv2.imread(f'hole{s:02d}.png',0),(1080,1920))>0
    h[int(0.69*1920):int(0.80*1920)]=False  # subtitle band: covered by my subtitles
    n,lab,st,_=cv2.connectedComponentsWithStats(h.astype(np.uint8))
    if n<2: res[s]=None; continue
    hm=h; ys,xs=np.where(hm); x,y,w,hh=xs.min(),ys.min(),xs.max()-xs.min(),ys.max()-ys.min()
    best=None
    for sc in np.linspace(0.6,1.6,21)*(w/1080):
        nw,nh=int(1080*sc),int(CUT_Y*sc)
        m=cv2.resize(am.astype(np.uint8),(nw,nh),interpolation=cv2.INTER_NEAREST)>0
        for dy in range(-int(0.25*nh),int(0.10*nh),12):
            for dx in range(-60,61,15):
                px=int(x+w/2-nw/2+dx); py=int(y+dy)
                can=np.zeros_like(hm); X0,Y0=max(0,px),max(0,py); X1,Y1=min(1080,px+nw),min(1920,py+nh)
                if X1<=X0 or Y1<=Y0: continue
                can[Y0:Y1,X0:X1]=m[Y0-py:Y1-py,X0-px:X1-px]
                unc=(hm&~can).sum()
                score=unc+0.02*sc*1080*1920*0  # prefer coverage
                if best is None or (unc,sc)<(best[0],best[1]): best=(int(unc),float(sc),px,py,int(hm.sum()))
                if unc==0: break
    res[str(s)]=best; print(s,best,flush=True)
json.dump(res,open('fit.json','w'))
