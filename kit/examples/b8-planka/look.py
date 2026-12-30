# цвет без вырезки и без подмены фона (Ахмед, 26.12): одна коррекция на весь кадр, стена остаётся настоящей
import cv2,numpy as np
S=1.5; W,H=1080,1920
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); X=xx/S; Y=yy/S
VK=.45
r=np.sqrt(((X-360)/560)**2+((Y-520)/860)**2); VG=(1-VK*np.clip(r-.35,0,1)**1.5)[...,None].astype(np.float32)
RNG=np.random.default_rng(5); GR=np.repeat((cv2.GaussianBlur(RNG.normal(0,1,(H+80,W+80)).astype(np.float32),(0,0),.6)*2.6)[...,None],3,2)
_x=np.arange(256)/255.
def crv(p):
    from scipy.interpolate import PchipInterpolator
    a=np.array(p); return np.float32(PchipInterpolator(a[:,0],a[:,1])(_x)*255)
PRE={
 "A":[((0,.02),(.12,.075),(.35,.27),(.6,.52),(.85,.74),(1,.92)),((0,.015),(.12,.07),(.35,.275),(.6,.54),(.85,.765),(1,.94)),((0,.01),(.12,.062),(.35,.285),(.6,.565),(.85,.79),(1,.96))],
 "B":[((0,.03),(.12,.075),(.35,.225),(.6,.42),(.85,.60),(1,.86)),((0,.02),(.12,.07),(.35,.232),(.6,.445),(.85,.625),(1,.88)),((0,.012),(.12,.06),(.35,.245),(.6,.485),(.85,.655),(1,.92))],
 "C":[((0,.035),(.12,.075),(.35,.19),(.6,.345),(.85,.475),(1,.80)),((0,.022),(.12,.07),(.35,.20),(.6,.37),(.85,.49),(1,.82)),((0,.012),(.12,.06),(.35,.215),(.6,.42),(.85,.505),(1,.86))]}
LT={k:np.stack([crv(c) for c in v],1) for k,v in PRE.items()}
def look(f,n,WALL,p="B"):
    wb=np.float32(WALL).mean()/np.float32(WALL)*np.float32((1.0,1.0,1.0)); wb=1+(wb-1)*.55
    f=np.clip(f.astype(np.float32)*wb,0,255).astype(np.uint8); L=LT[p]
    o=np.stack([L[f[...,c],c] for c in range(3)],2)*VG; i=(n*37)%80; j=(n*53)%80; o=o+GR[i:i+H,j:j+W]
    return np.clip(o,0,255).astype(np.uint8)
