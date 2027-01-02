from sfx import *
from m4 import A2 as _A2
import sys
TRACK="/home/claude/reels-temp/kit/audio/willix-we-never-made-it.m4a"
vo2=snp(aft('я',at('хорош',0,A2),A2),E2);bo=snp(at('больше',0,A2),E2);no=at('но',0,A2)
ch=snp(at('часть',0,A1),E1);r1=at('мои',0,A1);sc=snp(at('сейчас',1,A1)-3,E1)
b=at('блог')-1;BR=[snp(at('она')),snp([f for x,f in W2 if x=='что' and f>b][0]-4)]
BODY=[S['ya1'],S['perv'],S['vop'],S['vt'],S['kazh'],S['povt'],S['vse'],S['dob'],S['napsl']]+BR
# вырезано: 02.01 08:14 «и с чего начинать тебе»; 10:11 лишняя пауза перед «больше» (кадры 134–137 хука 2)
CUT={'v1':[(H1N+1421,H1N+1456)],'v2':[(134,138),(H2N+1421,H2N+1456)]}
def mp(v,f):return f-sum(b-a for a,b in CUT[v] if f>=b)
for v,hn,ev in(('v1',H1N,[0,ch,sc]),('v2',H2N,[0,no,vo2,bo])):
    w_=wave.open(v+'.wav');q_=np.frombuffer(w_.readframes(w_.getnframes()),np.int16).astype(np.float32);c_=240
    for z0,z1 in reversed(CUT[v]):a_,b_=z0*1600,z1*1600;q_=np.r_[q_[:a_-c_],q_[a_-c_:a_]*np.linspace(1,0,c_)+q_[b_-c_:b_]*np.linspace(0,1,c_),q_[b_:]]
    with wave.open(v+'c.wav','wb') as w_:w_.setnchannels(1);w_.setsampwidth(2);w_.setframerate(48000);w_.writeframes(q_.astype(np.int16).tobytes())
    r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',v+'c.wav','-af','ebur128=framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr
    g=-16.6-float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1])
    x=subprocess.run(['ffmpeg','-v','error','-i',v+'c.wav','-af',f'acompressor=threshold=-20dB:ratio=2:attack=8:release=120:makeup=1.5dB,volume={g:.2f}dB,alimiter=limit=0.82:attack=3:release=60:level=false','-ac','2','-ar','48000','-f','f32le','-'],capture_output=True,check=True).stdout
    x=np.frombuffer(x,np.float32).reshape(-1,2);n=len(x);o=x.copy();k=spk(x)/VR
    def put_(s,t,gain=1.):
        a=max(0,int(t/30*SR));m=min(len(s),n-a);o[a:a+m]+=s[:m]*gain*k
    off=3.9-.0   # пик удара через ~4 кадра после склейки, как у автора
    ev=[mp(v,138) if (v=='v2' and f==bo) else mp(v,f) for f in ev]
    for f in ev+[mp(v,hn+q) for q in BODY]:put_(BOOM,f+1.1,1.42)
    if v=='v2':put_(SHUT,no+.6,1.33)
    pv=mp(v,hn+S['perv']);put_(RISE,pv-10-len(RISE)/SR*30,.8)
    # подложка — вокал без инструментов, входит там же, где у автора
    m=rd(TRACK)[8*SR:];st=f2(mp(v,hn+S['ya1']+27));L=n-st;m=m[:L].copy();m=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar','48000','-ac','2','-i','-','-af','highpass=f=130,highpass=f=130','-f','f32le','-'],input=m.astype(np.float32).tobytes(),capture_output=True,check=True).stdout,np.float32).reshape(-1,2)[:L].copy();h=SR//20;env=lambda q:20*np.log10(np.sqrt((q[:len(q)//h*h].reshape(-1,h*2)**2).mean(1))+1e-9);e=env(x);loud=np.median(e[e>np.median(e)]);m*=10**((loud-18-np.median(env(m)))/20);a=int(.5*SR);m[:a]*=np.linspace(0,1,a)[:,None];a=int(1.2*SR);m[-a:]*=np.linspace(1,0,a)[:,None];o[st:]+=m
    p=abs(o).max();lim=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar','48000','-ac','2','-i','-','-af','volume=5.6dB,alimiter=limit=0.89:attack=2:release=50:level=false','-f','f32le','-'],input=o.astype(np.float32).tobytes(),capture_output=True,check=True).stdout
    o=np.frombuffer(lim,np.float32).reshape(-1,2)
    with wave.open(v+'_mix4.wav','wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(o,-1,1)*32767).astype(np.int16).tobytes())
    print(v,'пик до',round(float(p),2),subprocess.run(f"ffmpeg -hide_banner -nostats -i {v}_mix4.wav -af ebur128=framelog=quiet:peak=true -f null - 2>&1 | grep -E 'I:|Peak:'",shell=True,capture_output=True,text=True).stdout.split())
