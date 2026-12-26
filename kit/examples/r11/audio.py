import json,numpy as np,subprocess,soundfile as sf
sr=44100
def L(f): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","2","-ar",str(sr),"-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
raw=L('raw.mp4');nv=L('sep/htdemucs/ref44/no_vocals.wav');vo=L('ref44.wav')
FPS=30;SEG=[(round(a*FPS),round(b*FPS)) for a,b in json.load(open('cuts.json'))['segs']]
fd=int(.012*sr);P=[]
for a,b in SEG:
    s=raw[a*sr//FPS:b*sr//FPS].copy();n=(b-a)*sr//FPS
    if len(s)<n: s=np.vstack([s,np.zeros((n-len(s),2),np.float32)])
    r=np.linspace(0,1,fd)[:,None];s[:fd]*=r;s[-fd:]*=r[::-1];P.append(s)
v=np.vstack(P)
def rms(x): m=x.mean(1);h=441;n=len(m)//h;return 20*np.log10(np.sqrt((m[:n*h].reshape(n,h)**2).mean(1))+1e-7)
c0=int(20.52*sr);w=nv[c0:c0+int(.2*sr)];k=np.abs(w).max(1).argmax();c=w[max(0,k-int(.012*sr)):k+int(.075*sr)].copy()
c[-int(.03*sr):]*=np.linspace(1,0,int(.03*sr))[:,None];c[:40]*=np.linspace(0,1,40)[:,None]
off=int(.012*sr)
ref_rel=rms(c).max()-np.percentile(rms(L('sep/htdemucs/ref44/vocals.wav')[:71*sr]),90)
vp=np.percentile(rms(v),90);print('voice p90',vp,'peak',np.abs(v).max(),'click rel ref',ref_rel)
g=10**((vp+ref_rel-rms(c).max())/20);mix=v.copy()
J=json.load(open('sfx.json'))
for t in J['clicks']:
    i=int(t*sr)
    if i+len(c)<len(mix): mix[i:i+len(c)]+=c*g
p=np.abs(mix).max();print('mix peak',p,len(mix)/sr)
if p>.98: mix*=.98/p
sf.write('mix.wav',mix,sr,subtype='PCM_16')
