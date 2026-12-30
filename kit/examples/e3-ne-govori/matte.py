import cv2,numpy as np,torch,sys,time
from torch.jit._serialization import load
torch.set_num_threads(1);a,b=int(sys.argv[1]),int(sys.argv[2])
m=load('/home/claude/models/rvm_mobilenetv3_fp32.torchscript',map_location='cpu').eval()
c=cv2.VideoCapture('src.mp4');s=max(0,a-12);c.set(cv2.CAP_PROP_POS_FRAMES,s);r=[None]*4;O=[];t=time.time()
with torch.no_grad():
    for n in range(s,b):
        ok,f=c.read()
        if not ok:break
        x=torch.from_numpy(cv2.resize(f,(360,640),interpolation=cv2.INTER_AREA)[...,::-1].copy()).permute(2,0,1)[None].float()/255
        fg,al,*r=m(x,*r,downsample_ratio=.6)
        if n>=a:O.append((al[0,0].numpy()*255).astype(np.uint8))
        if n==s+20:print("к/с",20/(time.time()-t),flush=True)
np.save(f"mat_{a}.npy",np.array(O));print(a,len(O))
