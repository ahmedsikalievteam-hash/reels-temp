import cv2,numpy as np,torch,sys,json,time
from torch.jit._serialization import load
torch.set_num_threads(1);i=int(sys.argv[1])
K=[k for k in json.load(open("cuts.json")) if k["sc"] in("grow","free","sick","proof","liked","cola","save","cta2","cta3")]
K.sort(key=lambda k:k["a"]-k["b"]);B=[[] for _ in range(4)]
for k in K:min(B,key=lambda b:sum(q["b"]-q["a"] for q in b)).append(k)
m=load('/home/claude/models/rvm_mobilenetv3_fp32.torchscript',map_location='cpu').eval();t=time.time();n_=0;Y=560   # только верх кадра: вставки ниже не заходят
with torch.no_grad():
    for k in B[i]:
        r=[None]*4
        for n in [k["a"]]*6+list(range(k["a"],k["b"])):
            f=cv2.resize(cv2.imread(f"frh2/{n}.jpg"),(720,1280),interpolation=cv2.INTER_AREA)[:896]
            x=torch.from_numpy(f[...,::-1].copy()).permute(2,0,1)[None].float()/255;fg,al,*r=m(x,*r,downsample_ratio=.35);n_+=1
            cv2.imwrite(f"mth2/{n}.png",(al[0,0].numpy()*255).astype(np.uint8))
            if n_==20:print("к/с",round(20/(time.time()-t),1),flush=True)
print("готово",flush=True)
