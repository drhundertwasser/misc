# Assemble First Light (shot list L), round 8. Hard picture cuts, 1920x1080, 24 fps, fade in / fade out.
# SOUND is built from clean layers that run continuously across the cuts (so no cut is ever abrupt and nothing is played backwards):
#   wind (whole film), crickets (night, featured under the boy walking, back after the torches go out), torch crackle (until the dunk),
#   many soft footsteps (while they walk), a silent crowd breathing and rustling (from the big march on, never dies), dawn birds (from first light, growing to the end),
#   ONE quench at the dunk. Kling's own sound is used only on the intimate close shots, levelled and faded at both ends. No crowd noise from Kling anywhere.
import json,math,os,re,subprocess,sys
B='/home/user/misc/storyboard'; C=B+'/clips/kling_l'; SND=B+'/sound'; T='/tmp/claude-0/s/493982551386/scratchpad/asm'; os.makedirs(T,exist_ok=True)
L=json.load(open(B+'/stills/l/shotlist.json'))
for x in L:
    if x['title']=='The torches go out': x['seconds']=20.8     # was 20: the rise at the end is eased in, and the row is held standing for a moment before the cut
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
def rgb(p,n):   # average red, green and blue of frame n of a clip
    raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-vf',f"select=eq(n\\,{n}),scale=480:270",'-vsync','0','-frames:v','1','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True).stdout
    return [sum(raw[k::3])/(len(raw)/3) for k in range(3)]
RITE9='shot09_rite'; RISE9='shot09_rise'    # the torch shot's renders after the dunk: the shared lift of faces, and everyone rising
def env(p):
    e=str(p[-1][1])
    for (t0,v0),(t1,v1) in reversed(list(zip(p,p[1:]))): e=f"if(lt(t,{t1}),{v0}+({v1-v0})*(t-{t0})/({t1-t0}),{e})"
    return e
# ---------- picture ----------
ST={}; t=0.0
for x in L: ST[x['title']]=t; t+=x['seconds']
TOTAL=t; vparts=[]
CARD=11.6      # 10 s held, then a 1.6 s fade out
TD=dunk_time(f'{C}/shot09a.mp4'); TSS=max(0.0,TD-PRE); DUNK=ST['The torches go out']+(TD-TSS); print(f'torches: plunge at {TD:.2f} s in clip A -> {TD-TSS:.2f} s into the shot')
if 'audio' not in sys.argv:
  for i,x in enumerate(L):
    n=x['n']; d=x['seconds']; ti=x['title']; src=f'{C}/shot{n:02d}.mp4'; v=f'{T}/v{n:02d}.mp4'
    if ONLY and n not in ONLY: continue
    base='scale=1920:1080,fps=24,setsar=1'; vf=base; pre_in=[]
    if ti=='His family in the sun': vf+=f",eq=eval=frame:brightness='-0.06+0.08*t/{d}'"      # very slow, slight brightening
    # (a lift of the father's hand and forearm in this shot was tried and dropped: the shot is graded exactly as in the earlier cut)
    if ti=='The torches go out':
        # One continuous piece of action from three renders. Each one starts on the exact frame where the one before it ends, so nothing changes at a join.
        # A: torches into the water, the light dies, and everyone stays bowed and motionless (the whole clip, to A_OUT).
        # D: they stay bowed, then every face lifts to the sky together and holds (starts on A's frame at A_OUT, ends on a key picture). E: all rise as one and stand (starts on D's last frame).
        # Nothing is moving but smoke and water at either join. Each join is a 6-frame blend from the outgoing clip's last frame, and D and E are matched in level
        # to the frame they start on (a render comes back a touch darker than the picture it was started from).
        A=f'{C}/shot09a.mp4'; Dc=f'{C}/{RITE9}.mp4'; Ec=f'{C}/{RISE9}.mp4'; A_OUT=7.0; D_OUT=8.0; X=0.25
        a=rgb(A,round(A_OUT*24)); d0=rgb(Dc,0); gd=[a[k]/d0[k] for k in range(3)]; dn=rgb(Dc,round(D_OUT*24)); e0=rgb(Ec,0); ge=[gd[k]*dn[k]/e0[k] for k in range(3)]
        cm=lambda g: f"colorchannelmixer=rr={g[0]:.4f}:gg={g[1]:.4f}:bb={g[2]:.4f}"; print('torch shot level match',[round(x,3) for x in gd],[round(x,3) for x in ge])
        hold=f"tpad=stop_mode=clone:stop_duration={X}"
        # E is eased in: it starts at S0 of normal speed and reaches full speed after R seconds of the render, so the rise begins gently out of the stillness
        # instead of everything starting to move at once on the join (which reads as a splice). Frames in between are blended.
        S0=0.4; R=1.5; ease=f"setpts='if(lt(T,{R}),{R/(1-S0):.4f}*log(({S0}+{(1-S0)/R:.4f}*T)/{S0}),{R/(1-S0)*math.log(1/S0):.4f}+T-{R})/TB',minterpolate=fps=24:mi_mode=blend"
        sh(['-t',f'{A_OUT:.3f}','-i',A,'-t',f'{D_OUT:.3f}','-i',Dc,'-i',Ec,'-filter_complex',
            f"[0:v]{base},{hold}[a];[1:v]{base},{cm(gd)},{hold}[d];[2:v]{ease},{base},{cm(ge)}[e];[a][d]xfade=transition=fade:duration={X}:offset={A_OUT:.3f}[ad];[ad][e]xfade=transition=fade:duration={X}:offset={A_OUT+D_OUT:.3f},tpad=stop_mode=clone:stop_duration=2,format=yuv420p[o]",
            '-map','[o]','-t',str(d),'-an','-c:v','libx264','-crf','18','-preset','medium',v]); continue
    if ti=='Black shapes': vf='fps=24,scale=3840:2160,crop=2370:1334:820:455,scale=1920:1080,setsar=1'    # same fixed framing as before (tops of the stones out of frame); the render itself is locked off
    if ti=='His father': vf="setpts='if(lt(T,5.5),PTS/1.8,5.5/1.8/TB+(PTS-5.5/TB)*1.56)',minterpolate=fps=24:mi_mode=blend,"+base   # the smile starts about 3 s in and grows gently to the end
    if ti=='He takes it all in': vf='setpts=1.23*PTS,'+base      # stop before the arms start to come down: hands stay up to the cut
    if ti=='Light in his eyes':
        # only the sunlit skin is held back at first and then released: the light is there on every face at once, very dim, and slowly brightens. Nothing else is graded.
        f="pow(clip((T-0.5)/9,0,1),1.5)"
        vf=(base+",split=3[o][m0][d0];[m0]scale=480:270,format=gbrp,geq=r='255*clip((r(X,Y)-b(X,Y)-22)/40,0,1)*clip((r(X,Y)-80)/60,0,1)':g='255*clip((r(X,Y)-b(X,Y)-22)/40,0,1)*clip((r(X,Y)-80)/60,0,1)':b='255*clip((r(X,Y)-b(X,Y)-22)/40,0,1)*clip((r(X,Y)-80)/60,0,1)',"
            "format=gray,gblur=sigma=5,scale=1920:1080,format=gray[m];[d0]lutrgb=r='val*0.22':g='val*0.24':b='val*0.3'[dim];"
            f"[o]split[o1][o2];[o1][dim]blend=all_expr='A*{f}+B*(1-{f})'[dk];[o2][dk][m]maskedmerge")
    if i==0: vf+=f",fade=t=in:st=0:d={FADE_IN}"
    sh(pre_in+['-i',src,'-t',str(d),'-an','-filter_complex',f'[0:v]{vf},format=yuv420p[o]','-map','[o]','-c:v','libx264','-crf','18','-preset','medium',v])
for x in L: vparts.append(f"{T}/v{x['n']:02d}.mp4")
# end title card: fades in after the last shot has faded out
sh(['-loop','1','-t',str(CARD),'-i',B+'/title_card.png','-vf',f'scale=1920:1080,fps=24,setsar=1,fade=t=out:st={CARD-1.6}:d=1.6,format=yuv420p','-c:v','libx264','-crf','18','-preset','medium',f'{T}/vcard.mp4'])
vparts.append(f'{T}/vcard.mp4')
# ---------- sound ----------
s=lambda ti: ST[ti]
W,O,V,BW,MS,SH,SE,BS,TQ,CS,FP,LE,SR,FA,TA,HF=[ST[x['title']] for x in L]
LAY={  # file: (target mean dB, extra filter, envelope over film time)
 'wind3':(-36,'',[(0,.6),(O,.6),(O+2,1),(TA,1),(TOTAL,1.5)]),
 'crickets2':(-36,'highpass=f=800,',[(0,0),(O-1,0),(O+2,.6),(BW-1,.6),(BW+1,1.7),(MS-1,1.7),(MS+1,.5),(DUNK-1,.5),(DUNK+0.5,.08),(DUNK+4.5,.08),(DUNK+10,1.1),(FP,1.0),(LE+3,0)]),     # a hush after the torches hiss out, then the night comes back as the faces lift to the stars
 'torches2':(-32,'',[(0,.9),(DUNK-0.1,1),(DUNK+0.1,0)]),
 'march':(-35,'lowpass=f=3500,',[(0,0),(BW-0.5,0),(BW+1.5,1),(MS-1.5,1),(MS+0.5,0)]),     # soft footsteps under the boy walking (the earlier ones)
 'walk_opt_C':(-42.4,'',[(0,0),(SH-1.5,0),(SH+1.5,1.2),(SE-1,1.2),(SE+1.5,0)]),     # the big walk: many separate walkers layered, mostly the brush of grass, no beat and no single walker. Kept very low (9 dB under the level it was auditioned at)
 'field3':(-28,'highpass=f=220,',[(0,0),(SH-1.5,0),(SH+1.5,.7),(SE-1,.7),(SE+2,.3),(BS,.3),(BS+4,0)]),            # and their torches (low rumble removed and 3 dB down: stacked on the near torches it made a roar)
 'birds2':(-38,'',[(0,0),(FP,0),(LE,.4),(SR,.8),(TA,1.0),(TOTAL,1.8)]),
}
ins=[]; fc=[]; mix=[]; k=0
for name,(tg,flt,pts) in LAY.items():
    src=f'{SND}/{name}.mp3'; d0=dur(src); g=tg-vol(src); lp=f'{T}/{name}.wav'; one=f'{T}/{name}_loop.wav'
    # a seamless loop: the end of the clip is crossfaded into its own first 2 seconds, then the loop is repeated to the film's length
    e=d0-0.1; xf=min(2.0,d0/5); F="aresample=48000,aformat=channel_layouts=stereo"
    sh(['-i',src,'-i',src,'-i',src,'-filter_complex',f"[0:a]{F},atrim={xf}:{e-xf},asetpts=PTS-STARTPTS[body];[1:a]{F},atrim={e-xf}:{e},asetpts=PTS-STARTPTS,afade=t=out:st=0:d={xf}[tl];[2:a]{F},atrim=0:{xf},asetpts=PTS-STARTPTS,afade=t=in:st=0:d={xf}[hd];[tl][hd]amix=inputs=2:normalize=0[x];[body][x]concat=n=2:v=0:a=1[o]",'-map','[o]',one])
    n=int(TOTAL/(e-xf))+2; open(f'{T}/{name}.txt','w').write(f"file '{one}'\n"*n)
    sh(['-f','concat','-safe','0','-i',f'{T}/{name}.txt','-t',str(TOTAL+CARD),'-af',f"{flt}volume={g:.1f}dB,volume='{env(pts)}':eval=frame",lp])
    ins+=['-i',lp]; mix.append(f'[{k}:a]'); k+=1
ins+=['-i',f'{SND}/quench.mp3']; fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume=-5dB,afade=t=out:st=2.6:d=1.4,adelay={int(DUNK*1000)}:all=1[q]"); mix.append('[q]'); k+=1
CLOSE={'The boy wakes':-27,'Out the door after his father':-27,'The village sets off':-27,'His mother and sister':-34,'He senses it':-29,'Cold stone':-29,'Father points':-30,'Light in his eyes':-31,'His family in the sun':-31,'His father':-31}   # sync sound from the shots, target mean dB (not the crowd shots; mother's breath kept low)
for x in L:
    ti=x['title']
    if ti not in CLOSE: continue
    src=f"{C}/shot{x['n']:02d}.mp4"; d=x['seconds']
    if subprocess.run(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=index','-of','csv=p=0',src],capture_output=True,text=True).stdout.strip()=='': continue
    raw=f"{T}/c{x['n']:02d}.wav"; sh(['-i',src,'-t',str(d),'-vn','-ar','48000','-ac','2',raw]); g=min(12,CLOSE[ti]-vol(raw))
    ins+=['-i',raw]; fc.append(f"[{k}:a]volume={g:.1f}dB,afade=t=in:st=0:d=0.8,afade=t=out:st={d-1.2}:d=1.2,adelay={int(ST[ti]*1000)}:all=1[c{k}]"); mix.append(f'[c{k}]'); k+=1
fc.append(''.join(mix)+f"amix=inputs={len(mix)}:normalize=0:duration=longest,volume=6dB,afade=t=in:st=0:d={FADE_IN},afade=t=out:st={TOTAL+CARD-1.6}:d=1.6,alimiter=limit=0.9,apad=pad_dur=1[out]")
sh(ins+['-filter_complex',';'.join(fc),'-map','[out]','-t',str(TOTAL+CARD),f'{T}/mix.wav'])
LEAD=5.0
sh(['-f','lavfi','-i',f'color=black:s=1920x1080:r=24:d={LEAD}','-vf','setsar=1,format=yuv420p','-c:v','libx264','-crf','18',f'{T}/vblack.mp4'])
open(f'{T}/list.txt','w').write(f"file '{T}/vblack.mp4'\n"+''.join(f"file '{p}'\n" for p in vparts))
sh(['-i',f'{T}/wind3.wav','-i',f'{T}/mix.wav','-filter_complex',f"[0:a]atrim=0:{LEAD+FADE_IN},asetpts=PTS-STARTPTS,volume=2.2,afade=t=in:st=0:d=2.5,afade=t=out:st={LEAD}:d={FADE_IN}[w];[1:a]adelay={int(LEAD*1000)}:all=1[m];[w][m]amix=inputs=2:normalize=0:duration=longest[o]",'-map','[o]',f'{T}/mix_lead.wav'])
TOTAL+=LEAD
sh(['-f','concat','-safe','0','-i',f'{T}/list.txt','-i',f'{T}/mix_lead.wav','-map','0:v','-map','1:a','-c:v','libx264','-crf','23','-preset','medium','-c:a','aac','-b:a','192k','-t',str(TOTAL+CARD),'-movflags','+faststart',B+'/First_Light.mp4'])
print('film',dur(B+'/First_Light.mp4'))
for x in L:
    a=ST[x['title']]; d=x['seconds']; print(f"{x['n']:2d} {x['title'][:28]:28s} start {vol(f'{T}/mix.wav',a,2):6.1f}  mid {vol(f'{T}/mix.wav',a+d/2-1,2):6.1f}  end {vol(f'{T}/mix.wav',a+d-2,2):6.1f} dB")
