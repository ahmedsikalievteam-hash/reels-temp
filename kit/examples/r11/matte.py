import sys,cv2,numpy as np,torch,subprocess,time
sys.path.insert(0,'rvm/RobustVideoMatting')
from model import MattingNetwork
torch.set_num_threads(2)
var,ds,t0,nf,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
m=MattingNetwork(var).eval();m.load_state_dict(torch.load(f'rvm/rvm_{var}.pth',map_location='cpu'))
W,H=1080,1920
p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(t0),'-i','raw.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,bufsize=W*H*3)
w=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','gray','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','ultrafast','-crf','8','-pix_fmt','gray',out],stdin=subprocess.PIPE)
r=[None]*4;t=time.time()
with torch.inference_mode():
    for i in range(nf):
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        x=torch.from_numpy(np.frombuffer(b,np.uint8).reshape(1,H,W,3).copy()).permute(0,3,1,2).float()/255
        f,a,*r=m(x,*r,ds);w.stdin.write((a[0,0].numpy()*255+.5).astype(np.uint8).tobytes())
        if i%100==0: print(i,time.time()-t,flush=True)
w.stdin.close();w.wait();print('done',i,time.time()-t)
