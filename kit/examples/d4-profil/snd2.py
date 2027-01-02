import numpy as np,subprocess,wave,sys,json
sys.argv=['x','none']
try:import render2 as R
except SystemExit:pass
SR=48000
def rd(p,ch=2):return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac",str(ch),"-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True,stdin=subprocess.DEVNULL).stdout,np.float32).reshape(-1,ch).copy()
def wr(p,o):
    with wave.open(p,'wb') as w:w.setnchannels(o.shape[1]);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o.clip(-1,1)*32767).astype(np.int16).tobytes())
# голос из оригинала по той же нарезке + место под заставку
a=rd('orig.mov',1)[:,0];V=[]
for s in R.PL['segs']:
    y=a[s[0]*1600:s[1]*1600].copy();y=np.pad(y,(0,(s[1]-s[0])*1600-len(y)));y[:288]*=np.linspace(0,1,288);y[-288:]*=np.linspace(1,0,288);V.append(y)
v=np.concatenate(V+[np.zeros(R.TAIL*1600)]);wr('voice.wav',v[:,None])
print(subprocess.run([sys.executable,'/home/claude/reels-temp/tools/mix_fon.py','voice.wav','mix0.wav'],capture_output=True,text=True).stdout)
o=rd('mix0.wav');n=R.N*1600;o=np.pad(o,((0,max(0,n-len(o))),(0,0)))[:n]
env=lambda x:np.sqrt((x[:len(x)//2400*2400].reshape(-1,2400,x.shape[1])**2).mean((1,2)))
ve=env(rd('razbor/vocals.wav'));ve=np.median(ve[ve>np.median(ve)]);me=env(rd('voice.wav'));nv=rd('razbor/no_vocals.wav')
gv=10**(-20/20);print('голос автора',round(20*np.log10(ve),1))
EV=[(198,R.F_nm),(303,R.F_l1),(347,R.F_l2),(381,R.F_l3),(516,R.H1),(563,R.H2),(595,R.H3),(762,R.GC[4]),(1461,R.NV+11),(1490,R.NV+40)]
for f,t in EV:
    if f>1400:continue
    i=int(f*1600);w=nv[i-2400:i+7200];k=int(np.abs(w).max(1).argmax());L=int((1.9 if f>1400 else .42)*SR);c=nv[i-2400:i-2400+L].copy()
    g=gv/ve*(1.26 if f<1490 else .55);pk=np.abs(c).max()*g;g*=min(1,.56/pk);c*=g;c[:240]*=np.linspace(0,1,240)[:,None];q=min(len(c)//2,9600);c[-q:]*=(np.linspace(1,0,q)**2)[:,None]
    j=int(t*1600)-2400;c=c[:max(0,n-j)];o[j:j+len(c)]+=c;print(f,'→',round(t/30,2),'пик',round(20*np.log10(np.abs(c).max()+1e-9),1),'удар на',round((k-2400)/1600,1),'кадре')
o*=min(1,.95/np.abs(o).max());wr('mix.wav',o);print('длина',len(o)/SR)
