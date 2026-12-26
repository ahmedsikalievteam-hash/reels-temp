# движок: skia, координаты 720×1280, всё — функция времени
import skia,math,numpy as np
W,H=720,1280; FY=640; PB=838
BG,INK,RED,STONE,GREY,LG,MID="#F7F6F4","#0C0D0E","#F04C3A","#C9BF93","#A7ADB0","#D9DCDD","#798788"
TF={w:skia.Typeface.MakeFromFile(f"/home/claude/fonts/inter-tight{w}.ttf") for w in (400,500,600,700)}
def hexc(c,a=1.0): v=int(c[1:],16); return skia.Color4f(((v>>16)&255)/255,((v>>8)&255)/255,(v&255)/255,max(0,min(1,a)))
def mixc(a,b,k):
    k=max(0,min(1,k)); A=[int(a[i:i+2],16) for i in (1,3,5)]; B=[int(b[i:i+2],16) for i in (1,3,5)]; return "#%02x%02x%02x"%tuple(round(x+(y-x)*k) for x,y in zip(A,B))
cl=lambda v,a=0.,b=1.:max(a,min(b,v))
def E(t,a,d=.5): p=cl((t-a)/d); return 1-(1-p)**3
def IO(t,a,d=.6): p=cl((t-a)/d); return p*p*(3-2*p)
def BK(t,a,d=.45,s=1.6):
    p=cl((t-a)/d); return 0. if p<=0 else 1+(s+1)*(p-1)**3+s*(p-1)**2
def IN(t,a,b,d=.3): return cl((t-a)/d)*cl((b-t)/d)
class C:
    def __init__(s,cv): s.c=cv; s.al=1.
    def P(s,col,a=1,st=0,cap=True):
        p=skia.Paint(AntiAlias=True); p.setColor4f(hexc(col,a*s.al))
        if st: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(st); p.setStrokeCap(skia.Paint.kRound_Cap if cap else skia.Paint.kButt_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
        return p
    def push(s,x=0,y=0,k=1,r=0,ky=None): s.c.save(); s.c.translate(x,y); (r and s.c.rotate(r)); s.c.scale(k,k if ky is None else ky)
    def pop(s): s.c.restore()
    def rr(s,x,y,w,h,r,col,a=1,st=0): s.c.drawRoundRect(skia.Rect.MakeXYWH(x,y,w,h),r,r,s.P(col,a,st))
    def circ(s,x,y,r,col,a=1,st=0): s.c.drawCircle(x,y,r,s.P(col,a,st))
    def line(s,x0,y0,x1,y1,col,st=2,a=1,dash=None):
        p=s.P(col,a,st)
        if dash: p.setPathEffect(skia.DashPathEffect.Make(dash,0))
        s.c.drawLine(x0,y0,x1,y1,p)
    def path(s,pts,col,a=1,st=0,close=False):
        p=skia.Path(); p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]; close and p.close(); s.c.drawPath(p,s.P(col,a,st))
    def txt(s,t,x,y,size,w=600,col=INK,a=1,al="c",tr=0):
        f=skia.Font(TF[w],size); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); f.setHinting(skia.FontHinting.kNone); 
        if not tr:
            m=f.measureText(t); X=x-(m/2 if al=="c" else m if al=="r" else 0); s.c.drawString(t,X,y,f,s.P(col,a)); return m
        ws=[f.measureText(q)+tr for q in t]; m=sum(ws)-tr; X=x-(m/2 if al=="c" else m if al=="r" else 0)
        for q,d in zip(t,ws): s.c.drawString(q,X,y,f,s.P(col,a)); X+=d
        return m
# ---- человек: голова-круг и плечи аркой, низ стоит на y
NOW=[0.]
def man(c,x,y,k=1,head=GREY,body=GREY,a=1,walk=None,rot=0,ember=0):
    dy=-max(0,math.sin(NOW[0]*2.7+x*.11+y*.05))*1.5*k
    if walk is not None: dy=-abs(math.sin(walk*math.pi*2.2))*3.2*k; rot+=math.sin(walk*math.pi*2.2)*4
    c.push(x,y+dy,k,rot); c.circ(0,-37,7.6,head,a)
    p=skia.Path(); p.moveTo(-10,0); p.lineTo(-10,-15); p.arcTo(skia.Rect.MakeLTRB(-10,-26,10,-6),180,180,False); p.lineTo(10,0); p.close(); c.c.drawPath(p,c.P(body,a))
    if ember>0: c.circ(0,-13,4.6*ember,RED,a)
    c.pop()
def tag(c,x,y,k=1,col=RED,a=1,rot=0,text="−20%",rope=True):
    if rope: c.line(x,-60,x,y-44*k,INK,1.6,a*.55)
    c.push(x,y,k,rot); p=skia.Path(); p.moveTo(0,-46); p.lineTo(26,-24); p.lineTo(26,30); p.quadTo(26,36,20,36); p.lineTo(-20,36); p.quadTo(-26,36,-26,30); p.lineTo(-26,-24); p.close()
    c.c.save(); c.c.scale(1.5,1); c.c.drawPath(p,c.P(col,a)); c.c.restore(); c.circ(0,-26,4.5,BG,a); c.txt(text,0,16,23,700,INK if col==STONE else "#ffffff",a); c.pop()
def rays(c,x,y,r0,r1,n,col,a=1,st=3,a0=-165,a1=-15):
    for i in range(n):
        q=math.radians(a0+(a1-a0)*i/(n-1)); c.line(x+math.cos(q)*r0,y+math.sin(q)*r0,x+math.cos(q)*r1,y+math.sin(q)*r1,col,st,a)
def gear(c,x,y,r,n,rot,col,a=1,hole=.36,st=0,hc=BG):
    pts=[]
    for i in range(n):
        for q,R in ((-.30,.80),(-.17,1),(.17,1),(.30,.80)):
            g=(i+q)/n*2*math.pi+rot; pts.append((x+math.cos(g)*r*R,y+math.sin(g)*r*R))
    c.path(pts,col,a,st,True); c.circ(x,y,r*hole,hc if not st else col,a,st)
def cross(c,x,y,r,p,col=RED,st=7,a=1):
    q=cl(p*2); c.line(x-r,y-r,x-r+2*r*q,y-r+2*r*q,col,st,a) if q>0 else None; q=cl(p*2-1); c.line(x+r,y-r,x+r-2*r*q,y-r+2*r*q,col,st,a) if q>0 else None
def check(c,x,y,r,p,col="#ffffff",st=6,a=1):
    A,B,D=(x-r*.5,y+r*.05),(x-r*.1,y+r*.42),(x+r*.55,y-r*.38); q=cl(p*2.2); l=lambda u,v,k:(u[0]+(v[0]-u[0])*k,u[1]+(v[1]-u[1])*k)
    if p>0: c.line(*A,*l(A,B,q),col,st,a)
    if p>.45: c.line(*B,*l(B,D,cl((p-.45)/.55)),col,st,a)
def stamp(c,t,x,y,t0,text,col=INK,size=34,rot=-4):
    p=cl((t-t0)/.22)
    if p<=0: return
    k=1.5-.5*(1-(1-p)**3); f=skia.Font(TF[700],size); w=f.measureText(text)+44; c.push(x,y,k,rot); c.rr(-w/2,-size*.86,w,size*1.72,10,col,p); c.txt(text,0,size*.36,size,700,"#ffffff",p); c.pop()
# ---- выкладка покупателей внизу
PX0,PN,PP,PR=424,12,20.5,29
def slot(i): return PX0+10+(i%PN)*PP, PB-4-(i//PN)*PR
HX=542
def conv(c,t,t0,x0,y0,i,k0=1.,col0=(RED,GREY),hx=HX,wk=.55):
    """человек идёт к люку, падает и встаёт в ряд покупателей; True — уже внизу"""
    if t<t0: man(c,x0,y0,k0,*col0); return False
    d=wk*(.6+.4*abs(hx-x0)/400); p=(t-t0)/d; X,Y=slot(i); kk=.62
    if p<1: e=p*p*(3-2*p); man(c,x0+(hx-x0)*e,y0+(FY-y0)*cl(p*2.4),k0,col0[0],mixc(col0[1],RED,p),walk=p*d*1.6); return False
    q=(t-t0-d)/.42
    if q<1: u=cl((q-.74)/.26) if i>=56 else cl((q-.46)/.54); man(c,hx+(X-hx)*u,FY+(Y-FY)*(q*q),k0+(kk-k0)*q,RED,RED,rot=(X-hx)*.3*math.sin(u*math.pi)); return False
    return True
