# Assemble First Light (shot list L). Hard picture cuts, 1920x1080, 24 fps, fade in / fade out.
# SOUND is built from clean layers that run continuously across the cuts (so no cut is ever abrupt and nothing is played backwards):
#   wind (whole film), crickets (night, featured under the boy walking, back after the torches go out), torch crackle (until the dunk),
#   many soft footsteps (while they walk), a silent crowd breathing and rustling (from the big march on, never dies), dawn birds (from first light, growing to the end),
#   ONE quench at the dunk. Kling's own sound is used only on the intimate close shots, levelled and faded at both ends. No crowd noise from Kling anywhere.
import json,os,re,subprocess,sys
B='/home/user/misc/storyboard'; C=B+'/clips/kling_l'; SND=B+'/sound'; T='/tmp/claude-0/s/493982551386/scratchpad/asm'; os.makedirs(T,exist_ok=True)
L=json.load(open(B+'/stills/l/shotlist.json'))
FADE_IN=1.5; FADE_OUT=3.0; PRE=3.0     # PRE: the torches are dunked this many seconds into their shot
ONLY=[int(a) for a in sys.argv[1:] if a.isdigit()]     # rebuild the picture of these shots only
def sh(a): subprocess.run(['ffmpeg','-y','-loglevel','error']+a,check=True)
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
def vol(f,ss=None,t=None):
    a=['ffmpeg','-hide_banner']+(['-ss',str(ss),'-t',str(t)] if ss is not None else [])+['-i',f,'-vn','-af','volumedetect','-f','null','-']
    m=re.search(r'mean_volume: (-?[\d.]+) dB',subprocess.run(a,capture_output=True,text=True).stderr); return max(-80.0,float(m.group(1))) if m else -80.0
def dunk_time(v):
    e=subprocess.run(['ffmpeg','-hide_banner','-i',v,'-vf','fps=8,signalstats,metadata=print:key=lavfi.signalstats.YAVG','-f','null','-'],capture_output=True,text=True).stderr
    y=[float(x) for x in re.findall(r'YAVG=([\d.]+)',e)]; best=max(range(8,len(y)-4),key=lambda i:sum(y[i-4:i])-sum(y[i:i+4])); return best/8.0
def env(p):
    e=str(p[-1][1])
    for (t0,v0),(t1,v1) in reversed(list(zip(p,p[1:]))): e=f"if(lt(t,{t1}),{v0}+({v1-v0})*(t-{t0})/({t1-t0}),{e})"
    return e
# ---------- picture ----------
ST={}; t=0.0
for x in L: ST[x['title']]=t; t+=x['seconds']
TOTAL=t; vparts=[]; DUNK=ST['The torches go out']+PRE
if 'audio' not in sys.argv:
  for i,x in enumerate(L):
    n=x['n']; d=x['seconds']; ti=x['title']; src=f'{C}/shot{n:02d}.mp4'; v=f'{T}/v{n:02d}.mp4'
    if ONLY and n not in ONLY: continue
    base='scale=1920:1080,fps=24,setsar=1'; vf=base; pre_in=[]
    if ti=='His family in the sun': vf+=f",eq=eval=frame:brightness='-0.06+0.08*t/{d}'"      # very slow, slight brightening
    if ti=='The torches go out':
        # the dunk lands PRE seconds into the shot; the dark aftermath is slowed to fill the rest; any leftover orange glint is faded to black (stars and stones untouched)
        td=dunk_time(src); cd=dur(src); ss=max(0.0,td-PRE); pre=td-ss; k0=PRE/pre; k=max(1.0,min(2.5,(d-PRE)/max(0.5,cd-td-0.1)))
        print(f'torches: plunge at {td:.2f} s in the clip; lead-in x{k0:.2f}, dark tail x{k:.2f}')
        pre_in=['-ss',f'{ss:.3f}']
        r=f"clip((T-{PRE+0.05})/0.45,0,1)"; mk="255*clip((r(X,Y)-b(X,Y)-10)/18,0,1)*clip((r(X,Y)-40)/30,0,1)"
        vf=(f"setpts='if(lt(T,{pre}),PTS*{k0:.3f},{PRE}/TB+(PTS-{pre}/TB)*{k:.3f})',"+base+",tpad=stop_mode=clone:stop_duration=8,split=3[o][m0][d0];"
            f"[m0]scale=480:270,format=gbrp,geq=r='{mk}':g='{mk}':b='{mk}',format=gray,gblur=sigma=7,lutyuv=y='clip(val*4,0,255)',scale=1920:1080,format=gray[m];"
            f"[d0]lutrgb=r='min(val,18+(val-18)*0.07)':g='min(val,17+(val-17)*0.07)':b='min(val,17+(val-17)*0.09)'[dim];[o]split[o1][o2];[o1][dim]blend=all_expr='A*(1-{r})+B*{r}'[dk];[o2][dk][m]maskedmerge")
    if ti=='Black shapes':   # Kling pulls back and shows the tops of the stones; push in to cancel that so the stones always run out of the top of the frame
        vf="scale=3840:2160,fps=24,zoompan=z='1+0.62*min(in/60,1)':x='(iw-iw/zoom)*0.56':y='(ih-ih/zoom)*0.55':d=1:s=1920x1080:fps=24,setsar=1"
    if ti=='His father': vf='setpts=1.6*PTS,'+base       # use only the first six seconds, slowed: the smile stays a hint
    if ti=='Light in his eyes':
        # only the sunlit skin is held back at first and then released: the light is there on every face at once, very dim, and slowly brightens. Nothing else is graded.
        f="pow(clip((T-0.5)/9,0,1),1.5)"
        vf=(base+",split=3[o][m0][d0];[m0]scale=480:270,format=gbrp,geq=r='255*clip((r(X,Y)-b(X,Y)-22)/40,0,1)*clip((r(X,Y)-80)/60,0,1)':g='255*clip((r(X,Y)-b(X,Y)-22)/40,0,1)*clip((r(X,Y)-80)/60,0,1)':b='255*clip((r(X,Y)-b(X,Y)-22)/40,0,1)*clip((r(X,Y)-80)/60,0,1)',"
            "format=gray,gblur=sigma=5,scale=1920:1080,format=gray[m];[d0]lutrgb=r='val*0.22':g='val*0.24':b='val*0.3'[dim];"
            f"[o]split[o1][o2];[o1][dim]blend=all_expr='A*{f}+B*(1-{f})'[dk];[o2][dk][m]maskedmerge")
    if i==0: vf+=f",fade=t=in:st=0:d={FADE_IN}"
    if i==len(L)-1: vf+=f",fade=t=out:st={d-FADE_OUT}:d={FADE_OUT}"
    sh(pre_in+['-i',src,'-t',str(d),'-an','-filter_complex',f'[0:v]{vf},format=yuv420p[o]','-map','[o]','-c:v','libx264','-crf','18','-preset','medium',v])
for x in L: vparts.append(f"{T}/v{x['n']:02d}.mp4")
# ---------- sound ----------
s=lambda ti: ST[ti]
W,O,V,BW,MS,SH,SE,BS,TQ,CS,FP,LE,SR,FA,TA,HF=[ST[x['title']] for x in L]
LAY={  # file: (target mean dB, extra filter, envelope over film time)
 'wind2':(-37,'',[(0,.6),(O,.6),(O+2,1),(TA,1),(TOTAL,1.5)]),
 'crickets2':(-36,'highpass=f=800,',[(0,0),(O-1,0),(O+2,.6),(BW-1,.6),(BW+1,1.7),(MS-1,1.7),(MS+1,.5),(DUNK-1,.5),(DUNK+2,1.1),(FP,1.0),(LE+3,0)]),
 'torches2':(-32,'',[(0,.9),(BW-1,1),(BW+1,.6),(MS-1,.6),(MS+1,1),(DUNK-0.1,1),(DUNK+0.1,0)]),
 'steps2':(-30,'',[(0,0),(V-1,0),(V+1,.9),(BW-1,.9),(BW+1,.6),(MS-1,.6),(MS+1,1),(SE,1),(SE+2,.5),(BS,.4),(BS+4,0)]),
 'march3':(-26,'',[(0,0),(SH-2.5,0),(SH+1.5,1.3),(SE-0.5,1.3),(SE+2,.4),(BS,.35),(BS+4,0)]),     # the big march: thousands of feet
 'field3':(-30,'',[(0,0),(SH-2.5,0),(SH+1.5,1.2),(SE-0.5,1.2),(SE+2,.3),(BS,.3),(BS+4,0)]),      # and a wide field of torches
 'hush2':(-36,'lowpass=f=5000,',[(0,0),(SH-1,0),(SH+2,.5),(BS,.8),(DUNK,.8),(DUNK+2,.9),(CS,.7),(TA,.7),(TOTAL,1.7)]),
 'birds2':(-38,'',[(0,0),(FP,0),(LE,.4),(SR,.8),(TA,1.0),(TOTAL,1.8)]),
}
ins=[]; fc=[]; mix=[]; k=0
for name,(tg,flt,pts) in LAY.items():
    src=f'{SND}/{name}.mp3'; d0=dur(src); g=tg-vol(src); lp=f'{T}/{name}.wav'; one=f'{T}/{name}_loop.wav'
    # a seamless loop: the end of the clip is crossfaded into its own first 2 seconds, then the loop is repeated to the film's length
    e=d0-0.1; F="aresample=48000,aformat=channel_layouts=stereo"
    sh(['-i',src,'-i',src,'-i',src,'-filter_complex',f"[0:a]{F},atrim=2:{e-2},asetpts=PTS-STARTPTS[body];[1:a]{F},atrim={e-2}:{e},asetpts=PTS-STARTPTS,afade=t=out:st=0:d=2[tl];[2:a]{F},atrim=0:2,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=2[hd];[tl][hd]amix=inputs=2:normalize=0[x];[body][x]concat=n=2:v=0:a=1[o]",'-map','[o]',one])
    n=int(TOTAL/(e-2))+2; open(f'{T}/{name}.txt','w').write(f"file '{one}'\n"*n)
    sh(['-f','concat','-safe','0','-i',f'{T}/{name}.txt','-t',str(TOTAL),'-af',f"{flt}volume={g:.1f}dB,volume='{env(pts)}':eval=frame",lp])
    ins+=['-i',lp]; mix.append(f'[{k}:a]'); k+=1
ins+=['-i',f'{SND}/quench.mp3']; fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume=-5dB,afade=t=out:st=2.6:d=1.4,adelay={int(DUNK*1000)}:all=1[q]"); mix.append('[q]'); k+=1
CLOSE={'The boy wakes':-29,'Out the door after his father':-32,'Cold stone':-31,'Father points':-33,'Light in his eyes':-34,'His family in the sun':-34,'His father':-34}   # Kling's own sound, target mean dB
for x in L:
    ti=x['title']
    if ti not in CLOSE: continue
    src=f"{C}/shot{x['n']:02d}.mp4"; d=x['seconds']
    if subprocess.run(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=index','-of','csv=p=0',src],capture_output=True,text=True).stdout.strip()=='': continue
    raw=f"{T}/c{x['n']:02d}.wav"; sh(['-i',src,'-t',str(d),'-vn','-ar','48000','-ac','2',raw]); g=min(12,CLOSE[ti]-vol(raw))
    ins+=['-i',raw]; fc.append(f"[{k}:a]volume={g:.1f}dB,afade=t=in:st=0:d=0.8,afade=t=out:st={d-1.2}:d=1.2,adelay={int(ST[ti]*1000)}:all=1[c{k}]"); mix.append(f'[c{k}]'); k+=1
fc.append(''.join(mix)+f"amix=inputs={len(mix)}:normalize=0:duration=longest,volume=6dB,afade=t=in:st=0:d={FADE_IN},afade=t=out:st={TOTAL-FADE_OUT}:d={FADE_OUT},alimiter=limit=0.9[out]")
sh(ins+['-filter_complex',';'.join(fc),'-map','[out]','-t',str(TOTAL),f'{T}/mix.wav'])
open(f'{T}/list.txt','w').write(''.join(f"file '{p}'\n" for p in vparts))
sh(['-f','concat','-safe','0','-i',f'{T}/list.txt','-i',f'{T}/mix.wav','-map','0:v','-map','1:a','-c:v','libx264','-crf','23','-preset','medium','-c:a','aac','-b:a','192k','-t',str(TOTAL),'-movflags','+faststart',B+'/First_Light.mp4'])
print('film',dur(B+'/First_Light.mp4'))
for x in L:
    a=ST[x['title']]; d=x['seconds']; print(f"{x['n']:2d} {x['title'][:28]:28s} start {vol(f'{T}/mix.wav',a,2):6.1f}  mid {vol(f'{T}/mix.wav',a+d/2-1,2):6.1f}  end {vol(f'{T}/mix.wav',a+d-2,2):6.1f} dB")
