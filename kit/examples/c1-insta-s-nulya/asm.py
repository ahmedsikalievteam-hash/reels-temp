import subprocess
for v,h,o in(('v1','q_h1.mp4','Instagram-s-nulya-1-aypad'),('v2','q_h2.mp4','Instagram-s-nulya-2-ne-hvastayus')):
    open(v+'.txt','w').write('\n'.join(f"file '{x}'" for x in(h,'q_b0.mp4','q_b618.mp4','q_b1221.mp4','q_b1412.mp4')))
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',v+'.txt','-i',v+'_mix2.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000','-tag:v','avc1','-movflags','+faststart','w_'+v+'.mp4'],check=True)
    print(subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_name,duration,nb_frames','-of','csv','w_'+v+'.mp4'],capture_output=True,text=True).stdout.split())
