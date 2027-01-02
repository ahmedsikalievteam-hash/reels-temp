# Плавные надписи и вставки в наезде (02.01.2027, Ахмед: «как-то рвано это всё делает»).
# Было: размер текста округлялся до 2 px, место — до целого пикселя; на медленном хвосте наезда надпись прыгала. Стало: заготовка ВДВОЕ крупнее, масштаб и место в долях пикселя.
#   putf(F, (rgb, alpha), cx, cy, масштаб, непрозрачность, смаз, +1 отъезд / -1 наезд, центр камеры)
#   текст на кадре с камерой z: putf(F, заготовка_2x, 540+(x-540)*z, 960+(y-960)*z, z/2, 1, смаз) — тот же z и тот же центр, что у кадра
# Кривую камеры брать гладкую (scipy PchipInterpolator по точкам автора), не ломаную. Пример — kit/examples/c1-insta-s-nulya/m.py
import cv2,numpy as np
def putf(F,s,cx,cy,sc=1.,op=1.,mb=0.,sg=1,pc=(540,960)):
    """плавная вставка: масштаб и место в долях пикселя, смаз вдоль наезда"""
    if op<=0:return
    rgb,al=s;h,w=al.shape;n=1 if mb<=.0015 else min(16,2+int(mb*330));P=AL=0
    hw,hh=w*sc/2*1.06+4,h*sc/2*1.06+4;a,b=max(0,int(cx-hw)-20),max(0,int(cy-hh)-20);c,d=min(F.shape[1],int(cx+hw)+20),min(F.shape[0],int(cy+hh)+20)
    if c<=a or d<=b:return
    p=rgb*al[...,None];fl=cv2.INTER_LINEAR if sc<.97 else cv2.INTER_CUBIC
    for j in range(n):
        g=1+sg*mb*j/n;S_=sc*g;X,Y=pc[0]+(cx-pc[0])*g,pc[1]+(cy-pc[1])*g;M=np.float32([[S_,0,X-(w-1)/2*S_-a],[0,S_,Y-(h-1)/2*S_-b]])
        P=P+cv2.warpAffine(p,M,(c-a,d-b),flags=fl);AL=AL+cv2.warpAffine(al,M,(c-a,d-b),flags=fl)
    AL=np.clip(AL/n,0,1)[...,None]*op;F[b:d,a:c]=F[b:d,a:c]*(1-AL)+np.clip(P/n,0,255)*op
