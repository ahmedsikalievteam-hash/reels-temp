import subprocess,json,sys,numpy as np,cv2
i=int(sys.argv[1]);K=sorted(json.load(open("cuts.json")),key=lambda k:k["a"]-k["b"]);B=[[] for _ in range(4)]
for k in K:min(B,key=lambda b:sum(q["b"]-q["a"]+40 for q in b)).append(k)
W,H=1260,2240
for k in B[i]:
    a,n=k["a"],k["b"]-k["a"]+1
    p=subprocess.Popen(["ffmpeg","-v","error","-threads","1","-ss",f"{(a-.5)/30:.5f}","-i","ic/orig.mov","-fps_mode","passthrough","-frames:v",str(n),"-vf",f"scale={W}:{H}:flags=lanczos:in_color_matrix=bt709:in_range=pc,format=bgr24","-f","rawvideo","-"],stdout=subprocess.PIPE)
    for j in range(n):
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3:print("нет кадра",a+j);break
        cv2.imwrite(f"frh2/{a+j}.jpg",np.frombuffer(b,np.uint8).reshape(H,W,3),[1,96])
    p.stdout.close();p.wait()
print("готово",i,flush=True)
