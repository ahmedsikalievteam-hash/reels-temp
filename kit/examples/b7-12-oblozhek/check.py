import sys,json,subprocess,numpy as np
sys.path.insert(0,'/home/claude/shims');import gigaam,torch;torch.set_num_threads(2)
r=gigaam.load_model('v3_rnnt');N=sys.argv[2] if len(sys.argv)>2 else '0'
def T(p,a,d,w=False):
    f=f'_c{N}.wav';subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-t',str(d),'-i',p,'-ac','1','-ar','16000',f]);x=r.transcribe(f,word_timestamps=w);return x if w else getattr(x,'text',x)
K=json.load(open('cuts.json'));o=[0]
for a,b in K:o.append(o[-1]+(b-a)/30)
if N=='0':
    B=[0,18.53,35.3,o[-1]];print('|',' / '.join(T('voice.wav',a,b-a) for a,b in zip(B,B[1:])))
else:
    for x in o[1:-1]:print(round(x,2),T('voice.wav',max(0,x-1.3),2.6))
