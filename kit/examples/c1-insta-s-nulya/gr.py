# цвет и свет по референсу: исходник → готовая основа
import sys
from grade import *
n=sys.argv[1];J=[(int(re.search(r'_(\d+)\.npy',f).group(1)),f) for f in glob.glob(f'm_{n}_*.npy')] if len(sys.argv)<3 else [(int(x),f'm_{n}_{x}.npy') for x in sys.argv[2:]]
if n=='bH1':import pad
c=cv2.VideoCapture(n+'.mp4')
for a,f in sorted(J):
    M=np.load(f);o=f'g_{n}_{a}.mp4';w=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1440x2560','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','13','-g','15','-threads','1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',o],stdin=subprocess.PIPE)
    c.set(1,a)
    for k in range(len(M)):
        r,x=c.read();kp=None
        if n=='bH1':x=pad.pad(x,a+k);w0=x;kp=pad.KEEP
        y,_=grade(x,M[k],k,kp,1.,pad.relight(x,M[k]) if kp is not None else None);w.stdin.write(y.tobytes())
    w.stdin.close();w.wait();print(o,len(M),flush=True)
