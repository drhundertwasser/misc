# Assemble the Kling clips for shot list L into one film: hard picture cuts, each clip trimmed to its listed seconds, 1920x1080, 24 fps.
# SOUND: each shot's sound starts BEFORE its picture, fading in under the end of the previous shot while that shot's sound fades out.
# The bigger the jump in loudness at a cut, the earlier the incoming sound starts (1.5 s for no change, up to 7 s for a big one).
# The early part is the opening seconds of the incoming sound played backwards, so it runs seamlessly into the real sound at the cut.
import json,os,re,subprocess
B='/home/user/misc/storyboard'; C=B+'/clips/kling_l'; T='/tmp/claude-0/s/493982551386/scratchpad/asm'; os.makedirs(T,exist_ok=True)
L=json.load(open(B+'/stills/l/shotlist.json')); vparts=[]; A=[]
def vol(f,ss,t):
    e=subprocess.run(['ffmpeg','-hide_banner','-ss',str(ss),'-t',str(t),'-i',f,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    m=re.search(r'mean_volume: (-?[\d.]+) dB',e); return max(-70.0,float(m.group(1))) if m else -70.0
for x in L:
    n=x['n']; d=x['seconds']; src=f'{C}/shot{n:02d}.mp4'; v=f'{T}/v{n:02d}.mp4'; a=f'{T}/a{n:02d}.wav'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',src,'-t',str(d),'-an','-vf','scale=1920:1080,fps=24,setsar=1,format=yuv420p','-c:v','libx264','-crf','18','-preset','medium',v],check=True)
    has_a=subprocess.run(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=index','-of','csv=p=0',src],capture_output=True,text=True).stdout.strip()!=''
    if has_a: subprocess.run(['ffmpeg','-y','-loglevel','error','-i',src,'-t',str(d),'-vn','-ar','48000','-ac','2','-af',f'apad=whole_dur={d}',a],check=True)
    else: subprocess.run(['ffmpeg','-y','-loglevel','error','-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-t',str(d),a],check=True)
    vparts.append(v); A.append((a,d,vol(a,0,3),vol(a,max(0,d-3),3)))
# lead-in for the cut INTO shot i
X=[0.0]
for i in range(1,len(A)):
    jump=abs(A[i][2]-A[i-1][3]); x=min(7.0,1.5+0.45*jump,A[i-1][1]*0.6,A[i][1]*0.6); X.append(round(x,2))
    print(f"cut into shot {i+1} ({L[i]['title']}): loudness jump {jump:.1f} dB -> sound starts {X[i]} s early")
ins=[]; fc=[]; mix=[]; t=0.0
for i,(a,d,_,_) in enumerate(A):
    ins+=['-i',a]; last=(i==len(A)-1); fo=2.0 if last else min(X[i+1],3.5)
    fc.append(f"[{i}:a]asplit=2[b{i}][p{i}];[b{i}]afade=t=out:st={d-fo}:d={fo}:curve=qsin,adelay={int(t*1000)}:all=1[B{i}]"); mix.append(f'[B{i}]')
    if i>0:
        fc.append(f"[p{i}]atrim=0:{X[i]},areverse,afade=t=in:st=0:d={X[i]}:curve=qua,adelay={int((t-X[i])*1000)}:all=1[P{i}]"); mix.append(f'[P{i}]')
    else: fc.append(f"[p{i}]anullsink")
    t+=d
fc.append(''.join(mix)+f"amix=inputs={len(mix)}:normalize=0:duration=longest,alimiter=limit=0.95[out]")
subprocess.run(['ffmpeg','-y','-loglevel','error']+ins+['-filter_complex',';'.join(fc),'-map','[out]','-t',str(t),f'{T}/mix.wav'],check=True)
open(f'{T}/list.txt','w').write(''.join(f"file '{p}'\n" for p in vparts))
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',f'{T}/list.txt','-i',f'{T}/mix.wav','-map','0:v','-map','1:a','-c:v','libx264','-crf','23','-preset','medium','-c:a','aac','-b:a','192k','-t',str(t),'-movflags','+faststart',B+'/First_Light.mp4'],check=True)
print(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration,size','-of','csv=p=0',B+'/First_Light.mp4'],capture_output=True,text=True).stdout)
