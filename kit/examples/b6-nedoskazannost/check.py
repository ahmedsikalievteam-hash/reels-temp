import sys,json,subprocess
sys.path.insert(0,'/home/claude/shims');import gigaam
r=gigaam.load_model('v3_rnnt')
def T(p,a,d):
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-t',str(d),'-i',p,'-ac','1','-ar','16000','_c.wav']);x=r.transcribe('_c.wav');return getattr(x,'text',x)
C=json.load(open('cuts.json'));S=C['cuts'];o=[0]
for q,(a,b) in enumerate(S):o.append(o[-1]+b-a+(C['hook'][1]-C['hook'][0] if q==0 else 0))
B=[0]+[min(o,key=lambda x:abs(x-t)) for t in(21,41,57)]+[o[-1]]
for p in sys.argv[1:]:print(p,'|',' / '.join(T(p,a,b-a) for a,b in zip(B,B[1:])))
for x in o[1:-1]:print(round(x,2),T('voice.wav',max(0,x-1.4),2.8))
