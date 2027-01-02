import cv2,json,numpy as np,sys
from scipy.ndimage import gaussian_filter1d
K=json.load(open("cuts.json"))["frames"]; k=int(sys.argv[1])
if k<4:
    c=cv2.VideoCapture("orig.mp4"); O={}
    for n,(a,b) in enumerate(K):
        if n%4!=k: continue
        c.set(1,a); v=[]
        for f in range(a,b):
            i=c.read()[1]; i=i[::8,::8]; q=i[20:120,list(range(2,27))+list(range(154,178))].reshape(-1,3).astype(int); m=(q.min(1)>115)&(np.abs(q[:,2]-q[:,0])<62); v.append(np.median(q[m],0) if m.sum()>300 else [np.nan]*3)
        v=np.array(v,float)
        for z in range(3): w=np.isnan(v[:,z]); v[w,z]=np.interp(np.flatnonzero(w),np.flatnonzero(~w),v[~w,z]) if w.any() and not w.all() else v[w,z]
        O[str(n)]=gaussian_filter1d(v,min(8,len(v)/3),axis=0,mode="nearest")
    np.savez(f"wb_{k}.npz",**O)
else:
    D={}; [D.update({int(x):z[x] for x in z.files}) for z in (np.load(f"wb_{j}.npz") for j in range(4))]; V=np.concatenate([D[n] for n in range(len(K))]); T=np.array([206.,209.,210.]); G=T/V; np.save("wb.npy",G); print(len(G),np.isnan(G).sum(),G.min(0).round(2),G.max(0).round(2))
