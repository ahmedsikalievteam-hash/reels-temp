import numpy as np, cv2, json
F=np.load('ref_frames.npy',mmap_mode='r'); M=np.load('ref_masks.npy',mmap_mode='r')
an=json.load(open('ref_an.json')); cuts=[0]+an['cuts']+[len(F)]
k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))
res=[]
for s in range(len(cuts)-1):
    a,b=cuts[s],cuts[s+1]
    idx=list(range(a+1,b-1)) if b-a>4 else list(range(a,b))
    if len(idx)>45: idx=idx[::max(1,len(idx)//45)]
    fr=[np.asarray(F[i]) for i in idx]
    med=np.median(np.stack([cv2.resize(f,(360,640)) for f in fr]).astype(np.float32),axis=0)
    valid=[]
    for i,f in zip(idx,fr):
        small=cv2.resize(f,(360,640)).astype(np.float32)
        diff=(np.abs(small-med).max(2)>22).astype(np.uint8)
        sm=(cv2.resize(np.asarray(M[i]),(360,640))>40).astype(np.uint8)
        n,lab=cv2.connectedComponents(sm)
        over=np.zeros_like(sm)
        for c in range(1,n):
            comp=lab==c
            hsv=cv2.cvtColor(small.astype(np.uint8),cv2.COLOR_BGR2HSV)[comp]
            blue=((hsv[:,0]>95)&(hsv[:,0]<125)&(hsv[:,1]>90)&(hsv[:,2]>90)).mean()
            if s not in (1,4,6): over[comp]=1
        BOX={1:(60,440,380,800),4:(340,620,720,1180),6:(450,250,720,680)}
        if s in BOX:
            x0,y0,x1,y1=[v//2 for v in BOX[s]]; over[y0:y1,x0:x1]=sm[y0:y1,x0:x1]
        g=cv2.cvtColor(small.astype(np.uint8),cv2.COLOR_BGR2GRAY)
        txt=np.zeros_like(sm); band=slice(int(0.69*640),int(0.80*640))
        txt[band]=(g[band]>210).astype(np.uint8)
        if s==0 and i<31: txt[120:215,20:340]=1
        bad=np.maximum(cv2.dilate(over,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))),cv2.dilate(txt,np.ones((5,5),np.uint8)))
        valid.append(~cv2.resize(bad,(720,1280),interpolation=cv2.INTER_NEAREST).astype(bool))
    bg=np.zeros((1280,720,3),np.float32)
    for r0 in range(0,1280,160):
        st=np.stack([x[r0:r0+160] for x in fr]).astype(np.float32); vv=np.stack([v[r0:r0+160] for v in valid])
        st[~vv]=np.nan; bg[r0:r0+160]=np.nanmedian(st,axis=0)
    hole=np.isnan(bg).any(2)
    cv2.imwrite(f'bg{s:02d}.png',np.nan_to_num(bg,nan=0).astype(np.uint8)); cv2.imwrite(f'hole{s:02d}.png',hole.astype(np.uint8)*255)
    res.append((s,round(hole.mean()*100,1)))
print(res)
