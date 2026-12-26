# e1 «За 4 месяца больше, чем за 4 года»: заголовок + список 1–7, пункт появляется, когда он его называет. Координаты — масштаб 720.
import json,subprocess,sys,numpy as np,cv2,freetype as FT
sys.path.insert(0,"/home/claude/reels-temp/tools")
from sub_miter import _blit,line_width
from PIL import Image
S=1.5;W,H=1080,1920;SS=3
FONT="/home/claude/fonts/tiktok-o28-w550.ttf";SIZE=40.45;STROKE=2.85;ANG=1.17
TITLE=[("Как за 4 месяца сделать",196),("больше, чем за 4 года",244.2)]
ITEMS=["Купи блокнот","Купи ручку","Кем хочешь стать","Выгрузи всё из головы","Запиши главное","Отмечай привычки","Кайфуй от процесса"]
LX,LY,STEP,DX=54.0,777,48.15,-.95
def text(draws):   # [(текст,x|None=центр,база,угол)] -> RGBA float
    f=np.zeros((H*SS,W*SS),np.uint8);o=f.copy();k=S*SS
    face=FT.Face(FONT);face.set_char_size(int(SIZE*k*64));st=FT.Stroker();st.set(int(STROKE*k*64),1,0,65536*4)
    ws=[]
    for t,x,b,ang in draws:
        ff=np.zeros_like(f);oo=np.zeros_like(f);w=line_width(face,t,0);ws.append(w/k)
        px=(x*k) if x is not None else W*SS/2-w/2
        for ch in t:
            face.load_char(ch,FT.FT_LOAD_NO_HINTING|FT.FT_LOAD_NO_BITMAP);xi=int(np.floor(px));v=FT.Vector(int((px-xi)*64),0);adv=face.glyph.advance.x/64
            g0=face.glyph.get_glyph();g=g0.to_bitmap(0,v,True);_blit(ff,g.bitmap,g.left,g.top,xi,int(b*k))
            g1=face.glyph.get_glyph();g1.stroke(st,True);g=g1.to_bitmap(0,v,True);_blit(oo,g.bitmap,g.left,g.top,xi,int(b*k));px+=adv
        if x is None:   # центр по краске
            c=np.where(oo.max(0)>0)[0];d=W*SS/2-(c[0]+c[-1])/2;M=np.float32([[1,0,d],[0,1,0]])
        else: M=cv2.getRotationMatrix2D((x*k,b*k),-ang,1)
        ff=cv2.warpAffine(ff,M,(W*SS,H*SS));oo=cv2.warpAffine(oo,M,(W*SS,H*SS));f=np.maximum(f,ff);o=np.maximum(o,oo)
    o=np.maximum(o,f);r=lambda z:cv2.resize(z,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    return r(o),r(f),ws
S_=json.load(open('cuts.json'));w=json.load(open('out_raw.json'))
def at(seq):
    q=seq.split();ws=[x['w'] for x in w]
    i=[i for i in range(len(ws)) if ws[i:i+len(q)]==q];assert len(i)==1,(seq,i);return w[i[0]]['s']
T=[at("купи блокнот"),at("купи ручку"),at("кем ты вообще хочешь"),at("выгрузи из головы"),at("запиши что для тебя"),at("отмечай привычки"),at("кайфуй от процесса")]
J=np.cumsum([0]+[b-a for a,b in S_])
T=[next((float(j) for j in J if 0<j-t<.12),t) for t in T]   # не раньше склейки
json.dump([{"t":t,"text":s} for t,s in zip(T,ITEMS)],open('items.json','w'),ensure_ascii=False,indent=1)
L=[]
for n in range(8):
    d=[(t,None,b,0) for t,b in TITLE]+[(f"{i+1}. {ITEMS[i]}" if i<n else f"{i+1}.",LX+i*DX,LY+i*STEP,ANG) for i in range(7)]
    a,f,ws=text(d);L.append((a[...,None],f[...,None]*255*np.ones(3,np.float32)))
assert all(max(a[:220].max(),a[400:1080].max(),a[1680:].max())==0 for a,_ in L);print("ширины",[round(x) for x in ws],"появление",[round(x,2) for x in T])
fr=[k for a,b in S_ for k in range(round(a*30),round(b*30))]
def comp(img,n):   # смешиваем только строки, где есть текст
    a,f=L[n];o=cv2.resize(img,(W,H),interpolation=cv2.INTER_LANCZOS4)
    for y0,y1 in((220,400),(1080,1680)):o[y0:y1]=np.clip(o[y0:y1].astype(np.float32)*(1-a[y0:y1])+f[y0:y1]+.5,0,255).astype(np.uint8)
    return o
if __name__=="__main__":
    c=cv2.VideoCapture('src.mp4')
    if sys.argv[1]=="--still":
        for t in map(float,sys.argv[2].split(",")):
            c.set(cv2.CAP_PROP_POS_FRAMES,fr[int(t*30)]);cv2.imwrite(f"still_{t}.png",comp(c.read()[1],sum(x<=t for x in T)))
        sys.exit()
    enc=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -i mix.wav -map 0:v -map 1:a -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -crf 17 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart".split()+[sys.argv[1]],stdin=subprocess.PIPE)
    need=set(fr);n=-1;out=0
    while out<len(fr):
        ok,im=c.read();n+=1
        if not ok:
            im=last
        last=im
        if n in need: enc.stdin.write(comp(im,sum(x<=out/30+1e-6 for x in T)).tobytes());out+=1
    enc.stdin.close();enc.wait();print("кадров",out,out/30)
