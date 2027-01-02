# Сверка: референс и наш ролик парами, крупно. usage: para.py реф.mp4 наш.mp4 out.jpg кадрРеф:кадрНаш ...   (не меньше 14 пар, одинаковые по смыслу)
# Без этого листа ролик Ахмеду не отправлять: видно сразу, где не похоже — свет, крупность, шрифт, место текста, настоящая картинка или рисованная.
import sys,cv2,numpy as np
R,V=cv2.VideoCapture(sys.argv[1]),cv2.VideoCapture(sys.argv[2])
def g(c,i):
    c.set(1,i);r,f=c.read();return cv2.resize(f,(330,587),interpolation=cv2.INTER_AREA) if r else np.zeros((587,330,3),np.uint8)
o=[]
for p in sys.argv[4:]:
    a,b=map(int,p.split(':'));x=np.vstack([g(R,a),g(V,b)]);cv2.putText(x,p,(5,22),0,.7,(0,0,255),2);o.append(x)
while len(o)%8:o.append(o[0]*0)
for k in range(0,len(o),8):cv2.imwrite(sys.argv[3].replace('.jpg',f'_{k//8}.jpg'),np.hstack(o[k:k+8]),[1,90])
