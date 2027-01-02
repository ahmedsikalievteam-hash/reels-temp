import torch,cv2,numpy as np,time,sys,json
torch.set_num_threads(1)
m=torch.jit.load('/home/claude/fuad1/rvm50.torchscript').eval()
name=sys.argv[1];R=eval(sys.argv[2])
cu=set()
if name=='bB':
    c=json.load(open('v2_cuts.json'));k=json.load(open('k.json'))['k2'];cu={x[0]-c[k][0] for x in c[k:]}
elif name=='bH1':cu={x[0] for x in json.load(open('v1_cuts.json'))[:4]}
else:cu={x[0] for x in json.load(open('v2_cuts.json'))[:3]}
c=cv2.VideoCapture(name+'.mp4');t0=time.time();n=0
with torch.no_grad():
    for a,b in R:
        c.set(1,a);rec=[None]*4;O=[]
        for i in range(a,b):
            r,f=c.read()
            if not r:break
            f=cv2.resize(f,(576,1024),interpolation=cv2.INTER_AREA);x=torch.from_numpy(f[...,::-1].copy()).float().permute(2,0,1)[None]/255
            if i==a or i in cu:
                rec=[None]*4
                for _ in range(3):_,p,*rec=m(x,*rec,.5)
            _,p,*rec=m(x,*rec,.5);O.append((p[0,0].numpy()*255).astype(np.uint8));n+=1
            if n%50==0:print(name,i,n,round(time.time()-t0),flush=True)
        np.save(f'm_{name}_{a}.npy',np.array(O))
