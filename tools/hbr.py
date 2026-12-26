# рендер строки с кернингом (HarfBuzz) + обводка (freetype), суперсэмплинг. Координаты в пикселях кадра.
import freetype as FT, uharfbuzz as hb, numpy as np
from functools import lru_cache
@lru_cache(None)
def _hb(path):
    return hb.Face(hb.Blob.from_file_path(path))
def layout(path,text,size,track=0,kern=True):
    fc=_hb(path);f=hb.Font(fc);u=fc.upem;b=hb.Buffer();b.add_str(text);b.guess_segment_properties()
    hb.shape(f,b,{'kern':kern,'liga':False});x=0;o=[]
    for i,p in zip(b.glyph_infos,b.glyph_positions):
        o.append((i.codepoint,x+p.x_offset*size/u,-p.y_offset*size/u)); x+=p.x_advance*size/u+track
    return o,x-track
def masks(path,text,size,x,base,W,H,track=0,stroke=0,join='round',SS=4,kern=True,x0=0,y0=0):
    """fill, outline (0..1) массив HxW, сдвиг окна x0,y0; x — точка начала строки, base — базовая линия"""
    face=FT.Face(path);face.set_char_size(int(round(size*SS*64)))
    F=np.zeros((H*SS,W*SS),np.uint8);O=np.zeros_like(F)
    lay,w=layout(path,text,size,track,kern)
    st=FT.Stroker();st.set(max(1,int(stroke*SS*64)),0,{'round':0,'bevel':1,'miter':3}[join],4*65536)
    def blit(buf,bm,l,t,X,Y):
        h,w=bm.rows,bm.width
        if not h or not w:return
        a=np.array(bm.buffer,np.uint8).reshape(h,bm.pitch)[:,:w];X+=l;Y-=t
        a0,b0=max(X,0),max(Y,0);a1,b1=min(X+w,buf.shape[1]),min(Y+h,buf.shape[0])
        if a1>a0 and b1>b0: buf[b0:b1,a0:a1]=np.maximum(buf[b0:b1,a0:a1],a[b0-Y:b1-Y,a0-X:a1-X])
    for g,gx,gy in lay:
        face.load_glyph(g,FT.FT_LOAD_NO_HINTING|FT.FT_LOAD_NO_BITMAP)
        px=(x-x0+gx)*SS;py=(base-y0+gy)*SS;xi=int(np.floor(px));yi=int(np.floor(py))
        v=FT.Vector(int((px-xi)*64),-int((py-yi)*64))
        gl=face.glyph.get_glyph();b=gl.to_bitmap(FT.FT_RENDER_MODE_NORMAL,v,True);blit(F,b.bitmap,b.left,b.top,xi,yi)
        if stroke>0:
            gl=face.glyph.get_glyph();gl.stroke(st,True);b=gl.to_bitmap(FT.FT_RENDER_MODE_NORMAL,v,True);blit(O,b.bitmap,b.left,b.top,xi,yi)
    d=lambda a:a.reshape(H,SS,W,SS).mean((1,3))/255
    O=np.maximum(O,F);return d(F),d(O),w
