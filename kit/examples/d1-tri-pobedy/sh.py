import json,sys,subprocess,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
for t in sys.argv[1:]:
    L=json.load(open(t+'.json'));g=lambda u:subprocess.run(['curl','-sL','-m','20',u],capture_output=True).stdout
    with ThreadPoolExecutor(6) as ex:D=list(ex.map(g,L))
    T=[]
    for i,b in enumerate(D):
        im=cv2.imdecode(np.frombuffer(b,np.uint8),1) if len(b)>500 else None
        if im is None: im=np.zeros((300,200,3),np.uint8)
        s=min(200/im.shape[1],340/im.shape[0]);im=cv2.resize(im,None,fx=s,fy=s);c=np.zeros((340,200,3),np.uint8);c[:im.shape[0],:im.shape[1]]=im;cv2.putText(c,str(i),(4,26),0,.9,(0,255,255),2);T.append(c)
    while len(T)%13:T.append(np.zeros((340,200,3),np.uint8))
    cv2.imwrite(f'../rf/pin_{t}.jpg',np.vstack([np.hstack(T[i:i+13]) for i in range(0,len(T),13)]));print(t,len(L))
