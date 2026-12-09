# Assemble the Kling clips for shot list L into one film. Hard picture cuts, each clip trimmed to its listed seconds, 1920x1080, 24 fps.
# PICTURE: short fade in at the start, fade out at the end; the torch shot is dimmed after the dunk; the family shot brightens very slowly.
# SOUND:
#  - each shot's sound starts BEFORE its picture and fades in under the previous shot; the bigger the loudness jump, the earlier (1.5 to 7 s).
#    (the early part is the opening of the incoming sound played backwards, so it joins seamlessly at the cut)
#  - crowd shots are hushed: Kling's crowd noise is muffled and turned down, and a soft footsteps-and-wind layer is laid over it
#  - the torch shot has ONE quench hiss at the moment of the dunk, then near silence
#  - faint crickets under the boy walking
import json,os,re,subprocess
B='/home/user/misc/storyboard'; C=B+'/clips/kling_l'; SND=B+'/sound'; T='/tmp/claude-0/s/493982551386/scratchpad/asm'; os.makedirs(T,exist_ok=True)
L=json.load(open(B+'/stills/l/shotlist.json'))
FADE_IN=1.5; FADE_OUT=3.0
NO_LEAD={'Out the door after his father'}          # this shot's sound must not start during the shot before it
HUSH={'On his fathers shoulders':(900,-8,-3),'Black shapes':(700,-12,-7),'SUNRISE':(1000,-10,None)}  # lowpass Hz, crowd dB, footsteps layer dB
def sh(a): subprocess.run(['ffmpeg','-y','-loglevel','error']+a,check=True)
def vol(f,ss,t):
    e=subprocess.run(['ffmpeg','-hide_banner','-ss',str(ss),'-t',str(t),'-i',f,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    m=re.search(r'mean_volume: (-?[\d.]+) dB',e); return max(-70.0,float(m.group(1))) if m else -70.0
def loop(src,dur,out,xf=0.5):
    # seamless loop of a short sound: copies chained with crossfades
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src],capture_output=True,text=True).stdout)
    n=int(dur/(d-xf))+2; fc=f"[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit={n}"+''.join(f'[s{i}]' for i in range(n))+';'; cur='[s0]'
    for i in range(1,n): fc+=f"{cur}[s{i}]acrossfade=d={xf}:c1=tri:c2=tri[x{i}];"; cur=f'[x{i}]'
    sh(['-i',src,'-filter_complex',fc+f"{cur}atrim=0:{dur}[o]",'-map','[o]',out])
def dunk_time(v):
    e=subprocess.run(['ffmpeg','-hide_banner','-i',v,'-vf','fps=8,signalstats,metadata=print:key=lavfi.signalstats.YAVG','-f','null','-'],capture_output=True,text=True).stderr
    y=[float(x) for x in re.findall(r'YAVG=([\d.]+)',e)]; best=max(range(8,len(y)-4),key=lambda i:sum(y[i-4:i])-sum(y[i:i+4])); return best/8.0
vparts=[]; A=[]
for i,x in enumerate(L):
    n=x['n']; d=x['seconds']; t=x['title']; src=f'{C}/shot{n:02d}.mp4'; v=f'{T}/v{n:02d}.mp4'; raw=f'{T}/r{n:02d}.wav'; a=f'{T}/a{n:02d}.wav'
    vf='scale=1920:1080,fps=24,setsar=1'; td=None; ss=0.0
    if t=='His family in the sun': vf+=f",eq=eval=frame:brightness='-0.06+0.08*t/{d}'"      # very slow, slight brightening
    pre_in=[]
    if t=='The torches go out':
        # start PRE seconds before the plunge, then stretch the dark aftermath to fill the shot; dim the lower frame fast so no straggler or ember shows,
        # leaving the stars and stone silhouettes at the top untouched
        td=dunk_time(src); cd=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src],capture_output=True,text=True).stdout)
        PRE=1.5; ss=max(0.0,td-PRE); pre=td-ss; k=max(1.0,min(2.7,(d-pre)/max(0.5,min(cd,8.6)-td)))   # stop before the camera tilts off the stones; print(f'torches plunge at {td:.2f} s in the clip -> {pre:.2f} s into the shot; dark tail slowed x{k:.2f}')
        pre_in=['-ss',f'{ss:.3f}']; td=pre
        vf=f"setpts='if(lt(T,{pre}),PTS,{pre}/TB+(PTS-{pre}/TB)*{k:.3f})',"+vf+f",tpad=stop_mode=clone:stop_duration=6[m];color=black:s=1920x1080:r=24,format=yuva420p,geq=lum=0:cb=128:cr=128:a='255*0.94*clip((Y-470)/130,0,1)',fade=t=in:st={pre+0.05}:d=0.35:alpha=1[k];[m][k]overlay=shortest=1"
    if t=='Father points': vf+=',eq=gamma=1.22:brightness=0.012'      # just a little brighter
    if t=='Light in his eyes':
        pre_in=['-ss','5.0']; vf='setpts=1.5*PTS,'+vf      # skip the part where the light creeps out from his nose; use only the full ribbon
        # the ribbon of sun appears across his whole face at once: very dim at first, then slowly brightening (blend from a shadowed grade to the real picture)
        vf+=",split[lo][hi];[lo]curves=all='0/0 0.16/0.16 1/0.21',eq=saturation=0.6[dk];[hi][dk]blend=all_expr='A*pow(clip((T-1.5)/10,0,1),1.7)+B*(1-pow(clip((T-1.5)/10,0,1),1.7))'"
    if i==0: vf+=f",fade=t=in:st=0:d={FADE_IN}"
    if i==len(L)-1: vf+=f",fade=t=out:st={d-FADE_OUT}:d={FADE_OUT}"
    sh(pre_in+['-i',src,'-t',str(d),'-an','-filter_complex',f'[0:v]{vf},format=yuv420p[o]','-map','[o]','-c:v','libx264','-crf','18','-preset','medium',v])
    has_a=subprocess.run(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=index','-of','csv=p=0',src],capture_output=True,text=True).stdout.strip()!=''
    if has_a: sh(['-i',src,'-t',str(d),'-vn','-ar','48000','-ac','2','-af',f'apad=whole_dur={d}',raw])
    else: sh(['-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-t',str(d),raw])
    if t in HUSH:
        lp,cdb,fdb=HUSH[t]
        if fdb is None: sh(['-i',raw,'-af',f'lowpass=f={lp},volume={cdb}dB',a])
        else:
            loop(f'{SND}/march.mp3',d,f'{T}/march{n}.wav')
            sh(['-i',raw,'-i',f'{T}/march{n}.wav','-filter_complex',f'[0:a]lowpass=f={lp},volume={cdb}dB[c];[1:a]volume={fdb}dB[m];[c][m]amix=inputs=2:normalize=0:duration=first[o]','-map','[o]',a])
    elif t=='The boy walks':
        loop(f'{SND}/crickets.mp3',d,f'{T}/crk.wav',0.3); loop(f'{SND}/march.mp3',d,f'{T}/stp.wav')
        sh(['-i',f'{T}/crk.wav','-i',f'{T}/stp.wav','-filter_complex','[0:a]highpass=f=1200,volume=20dB[k];[1:a]lowpass=f=3000,volume=-9dB[m];[k][m]amix=inputs=2:normalize=0:duration=first[o]','-map','[o]',a])
    elif t=='The torches go out':
        # before the plunge: quiet fire; at the plunge: ONE quench; after: hush, only faint crickets
        loop(f'{SND}/crickets.mp3',d,f'{T}/crk2.wav',0.3)
        sh(['-ss',f'{ss:.3f}','-i',raw,'-i',f'{SND}/quench.mp3','-i',f'{T}/crk2.wav','-filter_complex',
            f"[0:a]atrim=0:{td},lowpass=f=2500,volume=0.5,afade=t=out:st={max(0,td-0.15)}:d=0.15,apad=whole_dur={d}[c];[1:a]aresample=48000,volume=3dB,afade=t=out:st=2.8:d=1.2,adelay={int(td*1000)}:all=1[q];[2:a]highpass=f=1200,volume=12dB,afade=t=in:st={td+3}:d=4,volume='if(lt(t,{td+3}),0,1)':eval=frame[k];[c][q][k]amix=inputs=3:normalize=0:duration=first[o]",'-map','[o]','-t',str(d),a])
    else: sh(['-i',raw,'-c','copy',a])
    vparts.append(v); A.append((a,d,vol(a,0,3),vol(a,max(0,d-3),3)))
X=[0.0]
for i in range(1,len(A)):
    jump=abs(A[i][2]-A[i-1][3]); x=min(7.0,1.5+0.45*jump,A[i-1][1]*0.6,A[i][1]*0.6)
    if L[i]['title'] in NO_LEAD: x=0.15
    if L[i-1]['title']=='The torches go out': x=min(x,2.0)      # keep the dark hush long
    X.append(round(x,2)); print(f"cut into shot {i+1} ({L[i]['title']}): loudness jump {jump:.1f} dB -> sound starts {X[i]} s early")
ins=[]; fc=[]; mix=[]; t=0.0; N=len(A)
for i,(a,d,_,_) in enumerate(A):
    ins+=['-i',a]; last=(i==N-1); wide=(i==N-2)
    if wide:
        # level evened out, then a steady rise through this shot AND on under the last shot (its own tail played backwards, seamless), no dip at the cut
        dn=A[N-1][1]
        fc.append(f"[{i}:a]dynaudnorm=f=200:g=5:m=60:p=0.35,asplit=3[b{i}][p{i}][c{i}];[b{i}]volume='0.55+0.45*t/{d}':eval=frame,adelay={int(t*1000)}:all=1[B{i}]"); mix.append(f'[B{i}]')
        fc.append(f"[c{i}]atrim={d-dn}:{d},asetpts=PTS-STARTPTS,areverse,volume='1.0+0.35*t/{dn}':eval=frame,afade=t=out:st={dn-FADE_OUT}:d={FADE_OUT},adelay={int((t+d)*1000)}:all=1[C{i}]"); mix.append(f'[C{i}]')
    elif last:
        fc.append(f"[{i}:a]asplit=2[b{i}][p{i}];[b{i}]volume=-9dB,afade=t=out:st={d-FADE_OUT}:d={FADE_OUT},adelay={int(t*1000)}:all=1[B{i}]"); mix.append(f'[B{i}]')
    else:
        fo=max(0.15,min(X[i+1],3.5))
        fc.append(f"[{i}:a]asplit=2[b{i}][p{i}];[b{i}]afade=t=out:st={d-fo}:d={fo}:curve=qsin,adelay={int(t*1000)}:all=1[B{i}]"); mix.append(f'[B{i}]')
    if i>0 and not last: fc.append(f"[p{i}]atrim=0:{X[i]},areverse,afade=t=in:st=0:d={X[i]}:curve=qua,adelay={int((t-X[i])*1000)}:all=1[P{i}]"); mix.append(f'[P{i}]')
    else: fc.append(f"[p{i}]anullsink")
    t+=d
fc.append(''.join(mix)+f"amix=inputs={len(mix)}:normalize=0:duration=longest,afade=t=in:st=0:d={FADE_IN},alimiter=limit=0.95[out]")
sh(ins+['-filter_complex',';'.join(fc),'-map','[out]','-t',str(t),f'{T}/mix.wav'])
open(f'{T}/list.txt','w').write(''.join(f"file '{p}'\n" for p in vparts))
sh(['-f','concat','-safe','0','-i',f'{T}/list.txt','-i',f'{T}/mix.wav','-map','0:v','-map','1:a','-c:v','libx264','-crf','23','-preset','medium','-c:a','aac','-b:a','192k','-t',str(t),'-movflags','+faststart',B+'/First_Light.mp4'])
print(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration,size','-of','csv=p=0',B+'/First_Light.mp4'],capture_output=True,text=True).stdout)
