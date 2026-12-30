# fsmerge.py <family> <weight> <out.ttf>  — latin+cyrillic fontsource → один ttf
import sys,glob
from fontTools.ttLib import TTFont
from fontTools.merge import Merger
fam,w,out=sys.argv[1:4]
fs=[]
for sub in ("latin","cyrillic"):
    g=glob.glob(f"/tmp/fs/x/*{fam}*/package/files/{fam}-{sub}-{w}-normal.woff2")
    if g:
        t=TTFont(g[0]); t.flavor=None; p=f"/tmp/fs/{fam}-{sub}-{w}.ttf"; t.save(p); fs.append(p)
if len(fs)==1: TTFont(fs[0]).save(out)
else: Merger().merge(fs).save(out)
print(out,len(fs))
