import numpy as np, cv2, json
M=np.load('ref_masks.npy',mmap_mode='r'); F=np.load('ref_frames.npy',mmap_mode='r')
an=json.load(open('ref_an.json')); cuts=[0]+an['cuts']+[len(M)]
k15=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(31,31))
out=[]
for s in range(len(cuts)-1):
    a,b=cuts[s],cuts[s+1]
    idx=list(range(a+1,b-1)) if b-a>4 else list(range(a,b))
    if len(idx)>40: idx=idx[::max(1,len(idx)//40)]
    if s==0: idx=[i for i in idx if i>=31] + [i for i in idx if i<31]  # plate frames last
    stack=[];valid=[]
    for i in idx:
        m=cv2.dilate(M[i],k15)>40
        # subtitle text: bright pixels in the subtitle band
        f=F[i]; g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
        t=np.zeros_like(m); band=slice(int(0.70*1280),int(0.80*1280))
        t[band]=cv2.dilate((g[band]>215).astype(np.uint8),np.ones((9,9),np.uint8))>0
        if s==0 and i<31: t[250:420]=True  # hook plate area
        v=~(m|t)
        stack.append(f); valid.append(v)
    va=np.stack(valid); bg=np.zeros((1280,720,3),np.float32)
    for r0 in range(0,1280,160):
        st=np.stack([x[r0:r0+160] for x in stack]).astype(np.float32); vv=va[:,r0:r0+160]
        st[~vv]=np.nan
        bg[r0:r0+160]=np.nanmedian(st,axis=0)
    hole=np.isnan(bg).any(2)
    bg=np.nan_to_num(bg,nan=255).astype(np.uint8)
    cv2.imwrite(f'bg{s:02d}.png',bg); cv2.imwrite(f'hole{s:02d}.png',hole.astype(np.uint8)*255)
    out.append((s,a,b,round(hole.mean()*100,2)))
print(out)
