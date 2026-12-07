# Assemble the Kling clips for shot list L into one film: hard cuts, each clip trimmed to its listed seconds, 1920x1080, 24 fps, natural sound.
import json,os,subprocess
B='/home/user/misc/storyboard'; C=B+'/clips/kling_l'; T='/tmp/claude-0/s/493982551386/scratchpad/asm'; os.makedirs(T,exist_ok=True)
L=json.load(open(B+'/stills/l/shotlist.json')); parts=[]
for x in L:
    n=x['n']; src=f'{C}/shot{n:02d}.mp4'; out=f'{T}/p{n:02d}.mp4'
    has_a=subprocess.run(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=index','-of','csv=p=0',src],capture_output=True,text=True).stdout.strip()!=''
    a=['-i',src] if has_a else ['-i',src,'-f','lavfi','-i','anullsrc=r=48000:cl=stereo']
    subprocess.run(['ffmpeg','-y','-loglevel','error']+a+['-t',str(x['seconds']),'-vf','scale=1920:1080,fps=24,setsar=1,format=yuv420p','-map','0:v','-map','0:a' if has_a else '1:a',
      '-c:v','libx264','-crf','18','-preset','medium','-c:a','aac','-ar','48000','-ac','2','-b:a','192k','-shortest',out],check=True)
    parts.append(out)
open(f'{T}/list.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',f'{T}/list.txt','-c','copy','-movflags','+faststart',B+'/First_Light.mp4'],check=True)
print(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration,size','-of','csv=p=0',B+'/First_Light.mp4'],capture_output=True,text=True).stdout)
