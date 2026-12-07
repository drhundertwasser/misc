# Assemble the Kling clips for shot list L into one film: hard picture cuts, each clip trimmed to its listed seconds, 1920x1080, 24 fps.
# SOUND: each shot's sound starts X seconds BEFORE its picture, fading in under the end of the previous shot while that shot's sound fades out.
# The early part is the first X seconds of the incoming sound played backwards, so it runs seamlessly into the real sound at the cut.
import json,os,subprocess
B='/home/user/misc/storyboard'; C=B+'/clips/kling_l'; T='/tmp/claude-0/s/493982551386/scratchpad/asm'; os.makedirs(T,exist_ok=True)
X=2.5   # seconds of lead-in / fade-out at each cut
L=json.load(open(B+'/stills/l/shotlist.json')); vparts=[]; ins=[]; fc=[]; mix=[]; t=0.0
for i,x in enumerate(L):
    n=x['n']; d=x['seconds']; src=f'{C}/shot{n:02d}.mp4'; v=f'{T}/v{n:02d}.mp4'; a=f'{T}/a{n:02d}.wav'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',src,'-t',str(d),'-an','-vf','scale=1920:1080,fps=24,setsar=1,format=yuv420p','-c:v','libx264','-crf','18','-preset','medium',v],check=True)
    has_a=subprocess.run(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=index','-of','csv=p=0',src],capture_output=True,text=True).stdout.strip()!=''
    if has_a: subprocess.run(['ffmpeg','-y','-loglevel','error','-i',src,'-t',str(d),'-vn','-ar','48000','-ac','2','-af',f'apad=whole_dur={d}',a],check=True)
    else: subprocess.run(['ffmpeg','-y','-loglevel','error','-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-t',str(d),a],check=True)
    vparts.append(v); ins+=['-i',a]; last=(i==len(L)-1)
    body=f"[{i}:a]asplit=2[b{i}][p{i}];[b{i}]" + (f"afade=t=out:st={d-2}:d=2" if last else f"afade=t=out:st={d-X}:d={X}:curve=qsin") + f",adelay={int(t*1000)}:all=1[B{i}]"
    fc.append(body); mix.append(f'[B{i}]')
    if i>0:
        fc.append(f"[p{i}]atrim=0:{X},areverse,afade=t=in:st=0:d={X}:curve=qsin,adelay={int((t-X)*1000)}:all=1[P{i}]"); mix.append(f'[P{i}]')
    else: fc.append(f"[p{i}]anullsink")
    t+=d
fc.append(''.join(mix)+f"amix=inputs={len(mix)}:normalize=0:duration=longest,alimiter=limit=0.95[out]")
subprocess.run(['ffmpeg','-y','-loglevel','error']+ins+['-filter_complex',';'.join(fc),'-map','[out]','-t',str(t),f'{T}/mix.wav'],check=True)
open(f'{T}/list.txt','w').write(''.join(f"file '{p}'\n" for p in vparts))
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',f'{T}/list.txt','-i',f'{T}/mix.wav','-map','0:v','-map','1:a','-c:v','libx264','-crf','23','-preset','medium','-c:a','aac','-b:a','192k','-t',str(t),'-movflags','+faststart',B+'/First_Light.mp4'],check=True)
print(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration,size','-of','csv=p=0',B+'/First_Light.mp4'],capture_output=True,text=True).stdout)
