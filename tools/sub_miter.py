# рендер строки: белая заливка + чёрная обводка с острыми (miter) или круглыми углами, через freetype-py
import freetype as FT, numpy as np
from PIL import Image
def _blit(buf,bm,left,top,x,y):
    h,w=bm.rows,bm.width
    if h==0 or w==0: return
    a=np.array(bm.buffer,dtype=np.uint8).reshape(h,bm.pitch)[:,:w]
    X=x+left;Y=y-top
    H,W=buf.shape
    x0,y0=max(X,0),max(Y,0);x1,y1=min(X+w,W),min(Y+h,H)
    if x1<=x0 or y1<=y0: return
    buf[y0:y1,x0:x1]=np.maximum(buf[y0:y1,x0:x1],a[y0-Y:y1-Y,x0-X:x1-X])
def line_width(face,text,track):
    w=0
    for ch in text:
        face.load_char(ch,FT.FT_LOAD_NO_HINTING|FT.FT_LOAD_NO_BITMAP); w+=face.glyph.advance.x/64+track
    return w-track
def draw_line(fill,outl,face,text,cx,base,track,stroke,join='miter',miter=4.0):
    """fill,outl: uint8 arrays (H,W). cx,base,track,stroke в пикселях этих массивов."""
    W=line_width(face,text,track); x=cx-W/2
    st=FT.Stroker()
    lj={'miter':3,'round':FT.FT_STROKER_LINEJOIN_ROUND,'bevel':FT.FT_STROKER_LINEJOIN_BEVEL}[join]
    st.set(int(stroke*64),FT.FT_STROKER_LINECAP_BUTT,lj,int(miter*65536))
    for ch in text:
        face.load_char(ch,FT.FT_LOAD_NO_HINTING|FT.FT_LOAD_NO_BITMAP)
        adv=face.glyph.advance.x/64
        xi=int(np.floor(x)); fx=int(round((x-xi)*64))
        g=face.glyph.get_glyph()
        g2=face.glyph.get_glyph()
        v=FT.Vector(fx,0)
        bg=g.to_bitmap(FT.FT_RENDER_MODE_NORMAL,v,True)
        _blit(fill,bg.bitmap,bg.left,bg.top,xi,int(base))
        g2.stroke(st,True)   # обводка наружу и внутрь от контура; внутреннюю часть перекрывает заливка
        bs=g2.to_bitmap(FT.FT_RENDER_MODE_NORMAL,v,True)
        _blit(outl,bs.bitmap,bs.left,bs.top,xi,int(base))
        x+=adv+track
    return W
def render_sub(path,lines,W,H,size,track,stroke,bases,join='miter',miter=4.0,SS=4,black=0):
    """Возвращает RGBA PIL WxH. Все размеры в пикселях итогового кадра."""
    face=FT.Face(path); face.set_char_size(int(size*SS*64))
    fill=np.zeros((H*SS,W*SS),np.uint8); outl=np.zeros_like(fill)
    ws=[draw_line(fill,outl,face,t,W*SS/2,b*SS,track*SS,stroke*SS,join,miter)/SS for t,b in zip(lines,bases)]
    f=fill.astype(float)/255; o=np.maximum(outl.astype(float)/255,f)
    rgba=np.zeros((H*SS,W*SS,4),np.uint8)
    rgba[...,:3]=(black+(255-black)*f[...,None]).astype(np.uint8); rgba[...,3]=(o*255).astype(np.uint8)
    return Image.fromarray(rgba).resize((W,H),Image.LANCZOS),ws
