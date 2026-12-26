import numpy as np, cv2, json
F=np.load('ref_frames.npy',mmap_mode='r')
an=json.load(open('ref_an.json')); cuts=[0]+an['cuts']+[len(F)]
k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(21,21))
res=[]
for s in range(len(cuts)-1):
    a,b=cuts[s],cuts[s+1]
    idx=list(range(a+1,b-1)) if b-a>4 else list(range(a,b))
    if len(idx)>40: idx=idx[::max(1,len(idx)//40)]
    if s==0: idx=[i for i in idx if i>=31]+[i for i in idx if i<31]
    fr=[np.asarray(F[i]) for i in idx]
    med=np.median(np.stack([cv2.resize(f,(360,640)) for f in fr]).astype(np.float32),axis=0)
    for it in range(2):
        valid=[]
        for f in fr:
            d=np.abs(cv2.resize(f,(360,640)).astype(np.float32)-med).max(2)>22
            d=cv2.dilate(d.astype(np.uint8),k)>0
            valid.append(~cv2.resize(d.astype(np.uint8),(720,1280),interpolation=cv2.INTER_NEAREST).astype(bool))
        bg=np.zeros((1280,720,3),np.float32)
        for r0 in range(0,1280,160):
            st=np.stack([x[r0:r0+160] for x in fr]).astype(np.float32); vv=np.stack([v[r0:r0+160] for v in valid])
            st[~vv]=np.nan; bg[r0:r0+160]=np.nanmedian(st,axis=0)
        hole=np.isnan(bg).any(2)
        med=cv2.resize(np.where(hole[...,None],np.median(np.stack(fr),axis=0),bg).astype(np.float32),(360,640))
    cv2.imwrite(f'bg{s:02d}.png',np.nan_to_num(bg,nan=0).astype(np.uint8)); cv2.imwrite(f'hole{s:02d}.png',hole.astype(np.uint8)*255)
    res.append((s,round(hole.mean()*100,1)))
print(res)
