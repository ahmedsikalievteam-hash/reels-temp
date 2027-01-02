import subprocess,numpy as np,wave,sys,json
from hooks import *
import body as bd
Z="/home/claude/moy-blog/brand/zvuki/";SR=48000
def ld(f,mx=1.2,sp=1.0):
    b=subprocess.run(["ffmpeg","-v","error","-i",Z+f,"-ar","48000","-af",f"asetrate=48000*{sp},aresample=48000","-ac","1","-f","f32le","-"],capture_output=True,check=True).stdout;a=np.frombuffer(b,np.float32).copy();pk=abs(a).max();i=np.argmax(abs(a)>pk*.06);a=a[max(0,i-60):i+int(mx*SR)]/pk;n=min(len(a),int(.06*SR));a[-n:]*=np.linspace(1,0,n);return a
Q={"wh":ld("ES_Swooshes, Whoosh, Softs - Epidemic Sound.mp3",1.0),"sw":ld("ES_Swooshes, Swish, Fly Swat, Plastic, Swipe In Air - Epidemic Sound.mp3",.25),"ck":ld("Granular, Button, Select   (15).mp3",.3),"key":ld("dig_click_07.mp3",.15),"pop":ld("j_pop.mp3",.5),"hit":ld("ES_Objects, Household, Clothes Peg, Plastic, Click, Close 03 - Epidemic Sound.mp3",.4,.7),"ok":ld("ES_User Interface, Click, UI Buttons, Confirm, Option - Epidemic Sound.mp3",.8)}
s=S;at=bd.at
Bv=[(s['nach']-1,'sw',.6),(at('нуля')-5,'ck',.6),(at('нуля')+2,'hit',.8),(s['ya1'],'sw',.5),(s['perv']-3,'wh',.7),(s['nik'],'sw',.5)]
Bv+=[(at('твое')-2+k*3.3,'key',.55) for k in range(9)]+[(at('тебя')+k*2.4,'key',.55) for k in range(5)]+[(at('чем')+k*1.9,'key',.5) for k in range(12)]
Bv+=[(s['vop']-3,'wh',.6),(at('три'),'hit',.7),(s['p1'],'sw',.5),(s['p2'],'ck',.7),(s['p3'],'ck',.7),(s['vt']-3,'wh',.6),(s['razb'],'sw',.5)]
Bv+=[(at('десять')-9+j*1.5,'pop',.32+.02*j) for j in range(10)]+[(s['kazh'],'hit',.6),(s['inst'],'sw',.6)]+[(s['inst']+3+k*1.3,'key',.5) for k in range(9)]+[(at('тик'),'sw',.5)]+[(at('тик')+3+k*1.3,'key',.4) for k in range(9)]
Bv+=[(at('набрал'),'ck',.7),(at('больше')+6,'ok',.55),(at('больше')+12,'ck',.5),(s['povt']-3,'wh',.6)]+[(at('пятьдесят')+k*1.6,'key',.55) for k in range(10)]+[(at('пятьдесят')+17,'hit',.8)]
Bv+=[(s[k],'hit',.65) for k in('potom','huki','form','temy','pros')]+[(s['vse']-3,'wh',.6),(at('изучил'),'hit',.6),(s['tret'],'hit',.9),(s['tret']+6,'ck',.7),(s['nap30']-2,'wh',.8),(s['dob']-3,'wh',.55),(s['chet'],'hit',.9),(s['chet']+8,'ck',.7),(s['napsl']-3,'wh',.6),(s['blog'],'pop',.7),(at('она')-1,'sw',.35),(s['nab']-1,'sw',.6)]+[(s['nab']+3+k*3.2,'key',.45) for k in range(14)]+[(at('каждый',1)-3,'wh',.55)]
H1e=[(x+1,'pop',.62) for x in(2,15,28,41,54,66)]+[(76,'sw',.5),(a1('программы')-2,'ck',.7),(a1('консультации')-2,'ck',.7),(a1('лично')-2,'ck',.7),(H1N-13,'wh',.58)]
H2e=[(0,'wh',.5),(a2('но')-1,'sw',.6),(a2('маркетинге'),'ck',.5),(a2('соцсетях')-3,'ck',.5),(a2('хорош'),'hit',.7),(87,'wh',.6),(a2('лет'),'hit',.6),(133,'sw',.5)]+[(136+k*2,'key',.55) for k in range(17)]+[(a2('долларов')+4,'hit',.8),(a2('продаж'),'ck',.6)]
for v,hk,ev in(('v1',H1N,H1e),('v2',H2N,H2e)):
    subprocess.run(['python3','/home/claude/reels-temp/tools/mix_fon.py',v+'.wav',v+'_m0.wav'],check=True)
    w=wave.open(v+'_m0.wav');n=w.getnframes();m=np.frombuffer(w.readframes(n),np.int16).reshape(-1,2).astype(np.float32)/32768;o=np.zeros(n+SR*2,np.float32)
    B=[e for e in Bv if not(v=='v1' and e[0]<s['nach'])]
    for f,k,g in ev+[(a+hk,b,c) for a,b,c in B]:
        x=Q[k];i=int(max(0,f)/30*SR);o[i:i+len(x)]+=x*g*.22
    y=m+o[:n,None];p=abs(y).max();y*=min(1,.89/p)
    with wave.open(v+'_mix.wav','wb') as q:q.setnchannels(2);q.setsampwidth(2);q.setframerate(SR);q.writeframes((y*32767).astype(np.int16).tobytes())
    open(v+'.txt','w').write('\n'.join(f"file '{x}'" for x in(['p_h1.mp4','p_b1.mp4'] if v=='v1' else['p_h2.mp4','p_b2.mp4'])+['p_c.mp4','p_d.mp4']))
    o_='Instagram-s-nulya-1-aypad' if v=='v1' else 'Instagram-s-nulya-2-ne-hvastayus'
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',v+'.txt','-i',v+'_mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000','-tag:v','avc1','-movflags','+faststart',o_+'.mp4'],check=True)
    print(subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_name,duration,nb_frames','-of','csv',o_+'.mp4'],capture_output=True,text=True).stdout)
