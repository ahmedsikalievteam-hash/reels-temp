import sys,json,subprocess
sys.path.insert(0,'/home/claude/shims');import gigaam
f=sys.argv[1];r=gigaam.load_model('v3_rnnt');e=gigaam.load_model('v3_e2e_rnnt')
def T(m,p,a,d):
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-t',str(d),'-i',p,'-ac','1','-ar','16000','_c.wav']);x=m.transcribe('_c.wav');return getattr(x,'text',x)
for p in('voice.wav',f):print(p,'\n  ',T(r,p,0,12.75),'|',T(r,p,12.6,13))
o=0
for a,b in json.load(open('cuts.json'))[:-1]:
    o+=b-a;print(round(o,2),T(e,'voice.wav',max(0,o-1.4),2.8))
