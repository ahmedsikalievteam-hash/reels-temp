import json,numpy as np,wave,subprocess
exec(open('cut.py').read().split("for nme,S in")[0])
for t0,t1 in((106.7,107.9),(3.6,4.5),(30.8,31.8),(8.8,9.2)):
    print(t0,[int(x) for x in e[int(t0*200):int(t1*200):6]])
PRE,POST=.035,.055
def build(name,segs):
    out=[];cuts=[];T=0;st=a
    for s0,s1 in segs:
        k0=int(np.floor((s0-PRE)*30));k1=int(np.ceil((s1+POST)*30));x=a[k0*1600:k1*1600].copy();f=480
        x[:f]*=np.linspace(0,1,f);x[-f:]*=np.linspace(1,0,f);out.append(x);cuts.append([T,k0,k1]);T+=k1-k0
    y=np.concatenate(out);w=wave.open(f'{name}.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes());w.close()
    json.dump(cuts,open(f'{name}_cuts.json','w'));print(name,round(T/30,2),'с, кусков',len(cuts))
P={k:json.load(open(f'plan_{k}.json')) for k in('H1','H2','B')}
P['H1']=[p for p in P['H1'] if not 3.8<p[0]<4.4]
if __name__=='__main__':
    build('v1',P['H1']+P['B']);build('v2',P['H2']+P['B'])
