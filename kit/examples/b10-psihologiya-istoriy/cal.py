import sys; KK_=int(sys.argv[1]); sys.argv=["x"]
exec(open("/home/claude/edit/b10/render.py").read().split('if __name__=="__main__":')[0])
O=[]
for s,(a,b) in enumerate(SEG):
    if s%4!=KK_: continue
    L=[];R=[]
    for n in np.linspace(a+2,b-3,4).astype(int):
        f=head(n).astype(np.float32); l=f[640:980:4,20:110:4].reshape(-1,3); r_=f[700:1000:4,985:1065:4].reshape(-1,3)
        for q,D in ((l,L),(r_,R)):
            m=(q.min(1)>150)&(np.abs(q[:,2]-q[:,0])<45)
            if m.mean()>.6: D.append(np.median(q[m],0))
    O.append([s]+list(np.median(L,0) if L else [np.nan]*3)+list(np.median(R,0) if R else [np.nan]*3))
np.save(f"cal_{KK_}.npy",np.array(O,float))
