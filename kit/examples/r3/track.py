import numpy as np, cv2, json
M=np.load('ref_masks.npy',mmap_mode='r'); an=json.load(open('ref_an.json')); cuts=[0]+an['cuts']+[len(M)]
BOX={1:(60,440,380,800),4:(340,620,720,1180),6:(450,250,720,680)}
bbs=[]
for s in range(len(cuts)-1):
    for i in range(cuts[s],cuts[s+1]):
        m=(np.asarray(M[i])>128).astype(np.uint8)
        if s in BOX:
            x0,y0,x1,y1=BOX[s]; mm=np.zeros_like(m); mm[y0:y1,x0:x1]=m[y0:y1,x0:x1]; m=mm
        n,lab,st,cen=cv2.connectedComponentsWithStats(m)
        if n<2: bbs.append(None); continue
        c=1+np.argmax(st[1:,4]); x,y,w,h,a=st[c]
        bbs.append([int(x),int(y),int(x+w),int(y+h),s])
json.dump(bbs,open('track.json','w'))
for s in range(len(cuts)-1):
    b=[x for x in bbs[cuts[s]:cuts[s+1]] if x]
    a=np.array([x[:4] for x in b]); print(s, a.min(0), a.max(0), 'w/h', np.median((a[:,2]-a[:,0])/(a[:,3]-a[:,1])).round(2))
