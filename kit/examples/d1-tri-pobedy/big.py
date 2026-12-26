import json,sys,subprocess,cv2,numpy as np,re
for a in sys.argv[1:]:
    t,i=a.split(':');u=json.load(open(t+'.json'))[int(i)]
    for sz in ('originals','1200x','736x'):
        b=subprocess.run(['curl','-sL','-m','30',re.sub(r'/(236x|474x|564x|736x)/',f'/{sz}/',u)],capture_output=True).stdout
        im=cv2.imdecode(np.frombuffer(b,np.uint8),1) if len(b)>2000 else None
        if im is not None: cv2.imwrite(f'{t}_{i}.png',im);print(a,sz,im.shape,u);break
