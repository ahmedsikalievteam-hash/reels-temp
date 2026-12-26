import json,subprocess,cv2,numpy as np,sys,os
from concurrent.futures import ThreadPoolExecutor
def g(u):
    b=subprocess.run(["curl","-sL","-m","15",u],capture_output=True).stdout
    return cv2.imdecode(np.frombuffer(b,np.uint8),1) if len(b)>1500 else None
rows=[]
for t in sys.argv[2:]:
    U=json.load(open(t+".json"))[:22]
    with ThreadPoolExecutor(10) as ex: I=list(ex.map(g,U))
    sh=np.zeros((2*230,11*170,3),np.uint8)
    for k,i in enumerate(I):
        if i is None: continue
        s=min(170/i.shape[1],230/i.shape[0]); i=cv2.resize(i,None,fx=s,fy=s)[:230,:170]; y,x=k//11*230,k%11*170; sh[y:y+i.shape[0],x:x+i.shape[1]]=i; cv2.putText(sh,f"{t}:{k}",(x+3,y+20),0,.65,(0,0,255),2)
    rows.append(sh)
cv2.imwrite(sys.argv[1],np.vstack(rows))
