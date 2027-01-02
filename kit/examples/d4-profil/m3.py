import glob,os,numpy as np,cv2
from fontTools.ttLib import TTFont
from PIL import ImageFont,Image,ImageDraw
import fontm as M
R=M.crop(600,372,425,480,705);O=[]
for p in glob.glob('/home/claude/edit/fonts_try/ttf2/*.ttf')+glob.glob('/home/claude/reels-temp/kit/fonts/*ond*.ttf'):
    try:O.append((M.score(lambda s,p=p:ImageFont.truetype(p,int(s)),'@TEMIRLAN.ANUARBEK',R,0),os.path.basename(p),p))
    except Exception as e:pass
O.sort(reverse=True);print(R.shape,[o[:2] for o in O[:4]])
f=TTFont("mont715.ttf");g=f["glyf"];G=g["uni043C"];c=G.coordinates
for i,(x,y) in enumerate(c):
    if 45<y<60:c[i]=(x,y+62)
    elif 165<y<180:c[i]=(x,y+50)
G.recalcBounds(g);f.save('mont715m.ttf')
def line(p,s,t,tr,xs=1):
    k=ImageFont.truetype(p,int(s*4));a=M.ren(k,t,tr*4);return cv2.resize(a,(int(a.shape[1]*xs),a.shape[0]))
rows=[]
def add(a,b):
    for x in(a,b):
        z=min(1,1400/x.shape[1]);x=cv2.resize(np.clip(x,0,1),None,fx=z,fy=z);rows.append(np.pad(x,((10,10),(20,1420-x.shape[1]))))
add(M.W['sub2'][1],line('mont715m.ttf',41.5,'и как можно',-4.3,.95));add(M.W['sub'][1],line('mont715m.ttf',41.5,'свои результаты',-4.3,.95))
T=M.crop(60,615,655,90,640,None,60,230);add(T,line('/home/claude/reels-temp/kit/fonts/Montserrat-700.ttf',41,'ПРОКАЧАЙ СВОЙ ПРОФИЛЬ',-2.6));print('загол',T.shape,line('mont715m.ttf',41,'ПРОКАЧАЙ СВОЙ ПРОФИЛЬ',-2.6).shape)
k=O[0];add(R,line(k[2],k[0][1],'@TEMIRLAN.ANUARBEK',k[0][2]))
cv2.imwrite('fcmp2.png',(np.vstack(rows)*255).astype(np.uint8))
