import numpy as np,subprocess
v=np.fromfile('voice.f32',np.float32);N=len(v)
m=np.frombuffer(subprocess.run("ffmpeg -v error -ss 8 -i /home/claude/reels-temp/kit/audio/willix-we-never-made-it.m4a -t 60 -ac 2 -ar 48000 -f f32le -".split(),capture_output=True).stdout,np.float32).reshape(-1,2)
def lufs(a):
    return float(subprocess.run('ffmpeg -hide_banner -f f32le -ar 48000 -ac 2 -i - -af ebur128 -f null -'.split(),input=a.astype(np.float32).tobytes(),capture_output=True).stderr.decode().split('Integrated loudness:')[-1].split('LUFS')[0].split(':')[1])
v=v*10**((-18-lufs(np.stack([v,v],1)))/20);print('пик голоса',abs(v).max())
def loud(a):
    a=a if a.ndim==1 else a.mean(1);k=len(a)//4800;e=20*np.log10(np.sqrt((a[:k*4800].reshape(k,4800)**2).mean(1))+1e-9);return np.median(e[e>np.percentile(e,40)])
print('музыка сек',len(m)/48000,'голос',loud(v),'музыка',loud(m[:N]))
g=10**((loud(v)-4.5-loud(m[:N]))/20);mm=m[:N]*g
fo=int(1.3*48000);mm=mm.copy();mm[-fo:]*=np.linspace(1,0,fo)[:,None]**1.5;mm[:4800]*=np.linspace(0,1,4800)[:,None]
o=v[:,None]+mm;pk=abs(o).max();print('пик',pk)
lu=lambda a:subprocess.run("ffmpeg -hide_banner -f f32le -ar 48000 -ac 2 -i - -af ebur128 -f null -".split(),input=a.astype(np.float32).tobytes(),capture_output=True).stderr.decode().split('Integrated loudness:')[-1].split('LUFS')[0].strip()
print('LUFS голос',lu(np.stack([v,v],1)),'микс',lu(o))
if pk>.88:o*=.88/pk
o.astype(np.float32).tofile('mix.f32');subprocess.run("ffmpeg -v error -y -f f32le -ar 48000 -ac 2 -i mix.f32 mix.wav".split())
