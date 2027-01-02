import cv2,json,numpy as np
from concurrent.futures import ThreadPoolExecutor as T
K=json.load(open('cuts.json'));bad=[]
def g(p):return cv2.resize(cv2.imread(p,cv2.IMREAD_REDUCED_GRAYSCALE_2),(135,240),interpolation=3).astype(np.float32)
def h(k):
    A=[g(f"fr/{n}.jpg") for n in range(k['a'],k['b'])];B=[g(f"frh2/{n}.jpg") for n in range(k['a'],k['b'])];m=np.mean([b-a for a,b in zip(A,B)]);r=[]
    for o in(-1,0,1):r.append(np.mean([abs(B[i]-A[i+o]-m).mean() for i in range(1,len(A)-1)]))
    return k['a'],[round(float(x),2) for x in r],sum(abs(B[i]-B[i-1]).max()==0 for i in range(1,len(B)))
with T(4) as p:R=list(p.map(h,K))
print("совпадает без сдвига:",sum(r[1][1]==min(r[1]) for r in R),"из",len(R),"повторов",sum(r[2] for r in R));print(R[:3])
