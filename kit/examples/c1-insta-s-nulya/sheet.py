from m3 import *
import sys
V=cv2.VideoCapture('/mnt/user-data/uploads/04d29aba-8382955739283489031.mp4')
def g(i):V.set(1,i);return cv2.resize(V.read()[1],(540,960),interpolation=cv2.INTER_AREA)
def o(fn,bn,i):return cv2.resize(np.clip(fn(Base(bn) if bn else None,i),0,255).astype(np.uint8),(540,960),interpolation=cv2.INTER_AREA)
P=[(20,o(hook2,'bH2',18)),(8,o(hook1,'bH1',36)),(262,o(body,'bB',S['perv']+58)),(640,o(body,None,S['vt']-3)),(1318,o(body,None,S['chet']+14)),(1452,o(body,'bB',1560))]
r=[]
def lb(x,w):
    im=Image.fromarray(x[...,::-1].copy());d=ImageDraw.Draw(im);f=font(B_,26);L=f.getlength(w);d.rounded_rectangle((14,14,34+L+10,56),12,fill=(30,30,32));d.text((29,44),w,font=f,fill=(255,255,255),anchor='ls');return np.array(im)[...,::-1]
for i,x in P:r.append(np.vstack([lb(g(i),'автор'),np.full((6,540,3),255,np.uint8),lb(x,'мы')]))
G=np.full((r[0].shape[0],14,3),40,np.uint8);R=[]
for k in(0,3):R.append(np.hstack([r[k],G,r[k+1],G,r[k+2]]))
cv2.imwrite('List avtor i my.jpg',np.vstack([R[0],np.full((26,R[0].shape[1],3),40,np.uint8),R[1]]),[1,93])
