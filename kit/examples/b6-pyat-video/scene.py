SUBS=json.load(open("subs.json")); SZ=35.3; SCY=1088; HAIR=[380]+[404]*9+[380]*3; WN=[24]*9+[13]+[24]*3; SG=[11]*9+[6]+[11]*3; WALL=(205,213,221)
_c=np.cumsum([0]+[b-a for a,b in K]); C1,C2,C3,C4,C5,C6,C7=[G(n) for n in (291,628,int(_c[3]),1422,int(_c[7]),int(_c[8]),2392)]; JN=[q[0] for q in json.load(open('nose.json'))]; C7=min(JN,key=lambda j:abs(j-C7)); P0=JN[0]
FACES=json.load(open("faces.json"))
for c in (P0,C1,C2,C3,C4,C5,C6,C7):   # новый титр встаёт вместе с новой карточкой, старый на ней не висит
    q=min((q for q in SUBS if F(q[0])>=c),key=lambda q:q[0]); q[0]=min(q[0],c/30) if q[0]-c/30<.3 else q[0]
def draw(im,n):
    if n<P0:
        for i,(f,b) in enumerate(FACES.items()): paste(im,face(f,*b,120),102+(i%4)*132,84+(i//4)*132)
    elif n<C1 or C6<=n<C7:   # 5 превью: сначала размытые с номерами, в конце — открытые
        w,h=180,133
        for k in range(5):
            x,y=(78+k*192,84) if k<3 else (174+(k-3)*192,84+h+12); paste(im,(pix if n<C1 else card)(k+1,w,h),x,y)
            if n<C1: put_at(im,str(k+1),x+w/2,y+h/2)
    elif n<C6:
        k=1+sum(n>=c for c in (C2,C3,C4,C5)); put(im,block(f"{k}/5",BL,36,98,.05,2.6)); paste(im,card(k,344,254),188,132)
    else: put(im,block("пиши «ГАЗ»",BL,46,232,.045,3))
def put_at(im,t,x,y):
    y0,o,c,_=block(t,BL,34,y,.05,2.6); d=round((x-360)*S); put(im,(y0,np.roll(o,d,1),np.roll(c,d,1),0))
