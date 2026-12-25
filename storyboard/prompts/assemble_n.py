# Assemble First Light (shot list L), round 8. Hard picture cuts, 1920x1080, 24 fps, fade in / fade out.
# SOUND is built from clean layers that run continuously across the cuts (so no cut is ever abrupt and nothing is played backwards):
#   wind (whole film), crickets (night, featured under the boy walking, back after the torches go out), torch crackle (until the dunk),
#   many soft footsteps (while they walk), a silent crowd breathing and rustling (from the big march on, never dies), dawn birds (from first light, growing to the end),
#   ONE quench at the dunk. Kling's own sound is used only on the intimate close shots, levelled and faded at both ends. No crowd noise from Kling anywhere.
import json,os,re,subprocess,sys
B='/home/user/misc/storyboard'; C=B+'/clips/kling_l'; SND=B+'/sound'; T='/tmp/claude-0/s/493982551386/scratchpad/asm'; os.makedirs(T,exist_ok=True)
L=json.load(open(B+'/stills/l/shotlist.json'))
# 21 Dec, the cut review (the user: "swap shots 12 and 13 in the film, so the sunrise comes before the light in his eyes"): shot 13, the sunrise, now plays BEFORE shot 12,
# the light in his eyes. The gold light used to be on his face before the sun had risen. Both shots are 15 s, so nothing else moves. The shots keep their numbers and file names.
# 22 Dec (the user): "I now see that swapping ... was a mistake. So swap them back." The swap is undone: shot 12, the light in his eyes, plays before shot 13, the sunrise, as in the
# first cut (his father points -> the light in his eyes -> the sunrise). The line that swapped them was:
#   _i=[x['n'] for x in L]; _a,_b=_i.index(12),_i.index(13); L[_a],L[_b]=L[_b],L[_a]
for x in L:
    # 22 Dec (the user): "Cut one second off the head of the wide shot sunrise shot (the one after the boy with sun on eyes)": 14 s, from 1 s into the render
    if x['title']=='SUNRISE': x['seconds']=14
    # 23 Dec (the user): "2:20 the start of the close up of the boy before the light appears on his eyes is frozen / extremely slow motion, please fix". Measured: for the first
    # 2.7 s of the take nothing moves (the boy changes a third as much as in the rest of the shot); his first blink starts at 2.75 s. The frozen head is cut off:
    # the shot now opens half a second before that blink. 12.75 s, from 2.25 s into the render.
    if x['title']=='Light in his eyes': x['seconds']=12.75
    if x['title']=='The torches go out': x['seconds']=20     # ONE render with no joins, 20 seconds like the original shot (the newer video model makes takes this long)
FADE_IN=1.5; FADE_OUT=3.0; PRE=3.0     # PRE: the torches are dunked this many seconds into their shot
ONLY=[int(a) for a in sys.argv[1:] if a.isdigit()]     # rebuild the picture of these shots only
# FL_HQ=<folder>: write every shot's picture, exactly as the film shows it (1920x1080, 24 fps, its grade, fades and the dip), nearly lossless into that folder and stop there.
# Nothing of the film itself is touched. These are the inputs of the 4K version (prompts/master_4k.py).
HQDIR=os.environ.get('FL_HQ')
def sh(a): subprocess.run(['ffmpeg','-y','-loglevel','error']+a,check=True)
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
def vol(f,ss=None,t=None):
    a=['ffmpeg','-hide_banner']+(['-ss',str(ss),'-t',str(t)] if ss is not None else [])+['-i',f,'-vn','-af','volumedetect','-f','null','-']
    m=re.search(r'mean_volume: (-?[\d.]+) dB',subprocess.run(a,capture_output=True,text=True).stderr); return max(-80.0,float(m.group(1))) if m else -80.0
def dunk_time(v):
    e=subprocess.run(['ffmpeg','-hide_banner','-i',v,'-vf','fps=8,signalstats,metadata=print:key=lavfi.signalstats.YAVG','-f','null','-'],capture_output=True,text=True).stderr
    y=[float(x) for x in re.findall(r'YAVG=([\d.]+)',e)]; best=max(range(8,len(y)-4),key=lambda i:sum(y[i-4:i])-sum(y[i:i+4])); return best/8.0
TORCH9='shot09_k45_nat_draft_full'    # the torch shot's render (approved as a low-resolution draft, then finished at full quality)
def env(p):
    e=str(p[-1][1])
    for (t0,v0),(t1,v1) in reversed(list(zip(p,p[1:]))): e=f"if(lt(t,{t1}),{v0}+({v1-v0})*(t-{t0})/({t1-t0}),{e})"
    return e
# ---------- picture ----------
ST={}; t=0.0
for x in L: ST[x['title']]=t; t+=x['seconds']
TOTAL=t; vparts=[]
# The ending, the user's pick (22 Dec): "Let's go with dip to color... at end of father shot: 1 sec fade to color; then: stay on color for 1 sec; then: 1 sec fade from color to credits card".
# The color is the sunlight on the father's face in the last second of his shot, measured there (prompts/ending_dip.py: the brightest sunlit skin, averaged): #ecb984.
ENDCOL='ecb984'; DIP=1.0; HOLD=1.0
CARD=HOLD+11.6      # 1 s of the color held, then the card: 1 s coming up from the color, 9 s held, a 1.6 s fade out. Before: CARD=11.6, a hard cut to the card (10 s held, 1.6 s fade out)
TD=dunk_time(f'{C}/{TORCH9}.mp4'); TSS=0.0; DUNK=ST['The torches go out']+(TD-TSS); print(f'torches: plunge at {TD:.2f} s in the clip -> {TD-TSS:.2f} s into the shot')
if 'audio' not in sys.argv:
  for i,x in enumerate(L):
    n=x['n']; d=x['seconds']; ti=x['title']; src=f'{C}/shot{n:02d}.mp4'; v=f'{T}/v{n:02d}.mp4'
    if HQDIR: v=f'{HQDIR}/v{n:02d}.mp4'
    if ONLY and n not in ONLY: continue
    base='scale=1920:1080,fps=24,setsar=1'; vf=base; pre_in=[]
    if ti=='SUNRISE':
        # the user's pick (21 Dec): a new render of the same shot in which four of the people shift their weight (the earlier one read as a still),
        # finished at full quality, with the same sun and sky glow (version 9: no lens flare, the sun on the horizon, a very wide glow) laid over it by
        # prompts/r8_sunglow.py. The glow's sky matte is fixed: it used to spill a thin bright line onto every stone edge ('outlined in crayon').
        # Before it: shot13_glow09.mp4
        src=f'{C}/shot13_r11_draftSun1_full.mp4'   # 24 Dec, 8:44 PM EST, his click on card K: "Shot 13, the sunrise: put the finished Sun 1 shot in the film. Free." The film's own framing, no Heel Stone, the sun from a low cap to half its disc. Before: shot13_r9_draftV_full_glow.mp4
        #; pre_in=['-ss','1']     # the first second is cut off (22 Dec)
        vf='scale=1920:-2,crop=1920:1080,fps=24,setsar=1'     # 1888x1072: fill the frame without stretching
    if ti=='His family in the sun':
        src=f'{C}/shot14_k45_draft_full.mp4'     # the new family shot (mother, sister, father and the boy together in the first sun), approved as a draft and finished at full quality
        vf='scale=1920:-2,crop=1920:1080,fps=24,setsar=1'     # 1888x1072 render: fill the frame without stretching. No grade: the light grows by itself in this take
    # (a lift of the father's hand and forearm in this shot was tried and dropped: the shot is graded exactly as in the earlier cut)
    if ti=='The torches go out':
        # ONE render, start to finish, with no joins inside the shot: the shot as it was in the earlier cut (torches into the water, the light dies, a few quiet
        # moments, then they stand and walk to the stones) with one change: nobody stirs the dead torches. (Joined versions showed their joins; a version
        # with everyone frozen and moving in unison looked strange and was dropped.)
        src=f'{C}/{TORCH9}.mp4'
        vf='scale=1920:-2,crop=1920:1080,fps=24,setsar=1'     # this render is 1888x1072: fill the frame without stretching it (5 lines trimmed top and bottom)
    if ti=='Black shapes':
        src=f'{C}/shot08_r8_hair9.mp4'     # the approved wind-in-hair version (hair test D): the hair streams the same way as the flames for the whole shot
        vf='fps=24,scale=3840:2160,crop=2370:1334:820:455,scale=1920:1080,setsar=1'    # same fixed framing as before (tops of the stones out of frame); the render itself is locked off
    if ti=='Father points':
        # 23 Dec (the user, card M: "simply remove the sun glow, let's go back to an earlier version of dad pointing where we didn't see what he's pointing at"; his pick: B): the shot as it was in the first cut, with the red on the horizon at a quarter (r9_grades.dawn 0.25 on shot11.mp4). Before: shot11_k4edit2_dim50.mp4.
        src=f'{C}/shot11_orig_dim25.mp4'   #     # the same shot, same performance and camera move, with only the horizon light changed: the first light of dawn is small, on the horizon, where he points (the shot's sound is unchanged)
    if ti=='His father':
        src=f'{C}/shot16_mc_v2_film.mp4'     # the new take (the user's pick, 20 Dec): draft 4's movement and closed-mouth smile on the film's side-lit picture, rendered from the code-made movement, then made film-ready by r8_father_mc.py (24 fps, 10.0 s, the side-to-side rocking near the end taken out, the sunlight growing as in version B). Before it: shot16_sunB.mp4
        vf='scale=1920:-2,crop=1920:1080,fps=24,setsar=1'     # already 1920x1080, 24 fps, 10.0 s: nothing is changed here. The shot's sound is unchanged
    if ti=='He takes it all in':
        # the user's pick (20 Dec): the new hands-raised shot. Individuals only, people larger against the great arch; the arms rise out from the sides into a wide V and stay there,
        # and the raised arms cast faint shadow shafts in the sunlit haze (the stones cast none: 'too many shadows when we included the stones'). Approved as a draft, finished at full quality.
        # Before it: shot15.mp4 slowed with setpts=1.23*PTS so the cut came before the arms started down.
        src=f'{C}/shot15_r9_draftD4_full.mp4'
        vf='scale=1920:-2,crop=1920:1080,fps=24,setsar=1'     # 1888x1072 render: fill the frame without stretching. The sound of this shot is the film's layered mix, unchanged
    if ti=='The boy walks':
        # the user's pick (21 Dec): a new take of the same shot (the boy under the stars, the camera low in the grass and rising to him), in which his father (left) and his mother (right)
        # walk in line with him, side by side, seen from the front and cut off at the shoulders, so that the cut to the three pairs of feet from behind (the next shot) follows.
        # Approved as a draft, finished at full quality. The same 12 seconds; the shot's sound is unchanged. Before it: shot04.mp4.
        # 23 Dec (the user: "in the shot at 0:39, the mom doesn't appear to be wearing the backpack with baby" and "weird dust is flying up from the ground all around the boy's feet"):
        # the same shot again, with the band of the baby sack across his mother's chest (the child is on her back, as in the next shot) and no dust. Approved as a draft, finished at
        # full quality, approved for the film 23 Dec 5:28 PM EST. The same 12 seconds; the shot's sound is unchanged. Before it: shot04_r9_draftN5_full.mp4.
        src=f'{C}/shot04_r10_draftA_full.mp4'
        vf='scale=1920:-2,crop=1920:1080,fps=24,setsar=1'     # 1888x1072 render: fill the frame without stretching
    if n in (5,6):
        # the user's pick (21 Dec): ONE continuous 23-second take in place of the mother shot and the march shot: their walking feet in the thick of the crowd, the tilt up,
        # his mother's arm round him, his parents' look, the camera rising over them like a drone into the very wide view of the march, then the zoom, ending on the same last
        # frame as the march shot it replaces. Approved as a draft, finished at full quality. Shot 5 is its first 10 seconds and shot 6 the 13 seconds that follow, frame after
        # frame, so the 'cut' between them is no cut. Before it: shot05.mp4 and shot06.mp4.
        # Then the user's pick (22 Dec): the same take made again, with three changes he asked for: his mother puts her arm round him WITHOUT looking at him (her eyes stay on the way
        # ahead; the smile he never liked is gone with the look), his father has darker hair and a plain long-sleeved tunic as in the rest of the film (no white hair, no fur cape),
        # and the boy's tunic matches shot 4 (the darker leather over his shoulders, the pale cord belt). The same 23 seconds, the same feet at the start, the same rise, wide view and
        # zoom; the sound is unchanged. Before it: shot05_r9_draftZ_full.mp4.
        # Then the user's pick (22 Dec, 11:15 AM EST): the same take once more with THE CAMERA HELD LOW UNTIL THE RISE, so their backs against the stars hide the crowd ahead and the
        # march is a surprise again when the camera lifts over them ("the big surprise was great and we've lost that surprise"). Before it: shot05_r9_draftZL2_full.mp4.
        src=f'{C}/shot05_r9_draftZM1_full.mp4'
        vf='scale=1920:-2,crop=1920:1080,fps=24,setsar=1'     # 1888x1072 render: fill the frame without stretching
        if n==6: pre_in=['-ss','10']     # the take from 10.0 s on (frame 240)
    if ti=='Light in his eyes':
        # the user's pick (20 Dec): the band of sun spreads across the boy's whole face, and the same spread grows on the people behind him.
        # Made by prompts/r9_grades.py spread2 from shot12.mp4; the film's own grade (the sunlit skin held back at first, then released) is already in it.
        # 1920x1080, 24 fps, 15.0 s: nothing is changed here. The shot's sound is unchanged. Before it: the same grade done here in ffmpeg on shot12.mp4 (see the history of this file)
        # Then the user's pick (21 Dec): a new render, finished at full quality: the light is faintly on his face from the first frame and grows from deep red
        # to gold on every face, he blinks twice (about 3 and 12 s), and his pupils narrow a little as the light grows (prompts/r9_pupils.py moves the
        # picture's own pixels inside each iris; nothing is painted). Before it: shot12_spread2.mp4 with vf=base. The shot's sound is unchanged (it still comes from shot12.mp4).
        # 24 Dec (the user): "the shot of the boy with the sun in his eyes still looks frozen at the start or extremely slow-motion. it needs to look normal."
        # Measured: the whole take hardly moved. A new render that asks for natural movement first (k4_video.py eyesR11live), finished at full quality; his click on card N, 8:42 PM EST:
        # "Shot 12, light in his eyes: put the finished close-up with natural movement in the film. Free."  Before: shot12_r9_draftG_full_pupils.mp4. Same slot, same head cut, same sound.
        src=f'{C}/shot12_r11_draftLive_full.mp4'; pre_in=['-ss','2.25']     # the frozen first 2.25 s are cut off (23 Dec)
        vf='scale=1920:-2,crop=1920:1080,fps=24,setsar=1'     # 1888x1072 render: fill the frame without stretching
    if i==0: vf+=f",fade=t=in:st=0:d={FADE_IN}"
    if ti=='His father': vf+=f",fade=t=out:st={d-DIP}:d={DIP}:color=0x{ENDCOL}"     # the last second of the last shot fades to the sunlight color
    sh(pre_in+['-i',src,'-t',str(d),'-an','-filter_complex',f'[0:v]{vf},format=yuv420p[o]','-map','[o]','-c:v','libx264','-crf','8' if HQDIR else '18','-preset','medium',v])
if HQDIR: print('full-quality parts written to',HQDIR); sys.exit()
for x in L: vparts.append(f"{T}/v{x['n']:02d}.mp4")
# end title card: the sunlight color held for a second, then the card comes up out of it
sh(['-f','lavfi','-i',f'color=c=0x{ENDCOL}:s=1920x1080:r=24:d={HOLD}','-loop','1','-t',str(CARD-HOLD),'-i',B+'/title_card.png','-filter_complex',
    f'[0:v]setsar=1,format=yuv420p[h];[1:v]scale=1920:1080,fps=24,setsar=1,fade=t=in:st=0:d={DIP}:color=0x{ENDCOL},fade=t=out:st={CARD-HOLD-1.6}:d=1.6,format=yuv420p[c];[h][c]concat=n=2:v=1[o]',
    '-map','[o]','-c:v','libx264','-crf','18','-preset','medium',f'{T}/vcard.mp4'])
vparts.append(f'{T}/vcard.mp4')
# ---------- sound ----------
s=lambda ti: ST[ti]
W,O,V,BW,MS,SH,SE,BS,TQ,CS,FP,LE,SR,FA,TA,HF=[ST[x['title']] for x in L]
LAY={  # file: (target mean dB, extra filter, envelope over film time)
 'wind3':(-36,'',[(0,.6),(O,.6),(O+2,1),(TA,1),(TOTAL,1.5)]),
 'crickets2':(-36,'highpass=f=800,',[(0,0),(O-1,0),(O+2,.6),(BW-1,.6),(BW+1,1.7),(MS-1,1.7),(MS+1,.5),(DUNK-1,.5),(DUNK+0.5,.08),(DUNK+4.5,.08),(DUNK+10,1.1),(FP,1.0),(LE+3,0)]),     # a hush after the torches hiss out, then the night comes back as they stand and walk to the stones
 'torches2':(-32,'',[(0,.9),(DUNK-0.1,1),(DUNK+0.1,0)]),
 'march':(-35,'lowpass=f=3500,',[(0,0),(BW-0.5,0),(BW+1.5,1),(SH+1,1),(SH+4,0)]),     # soft footsteps under the boy walking (the earlier ones)
 'walk_opt_C':(-42.4,'',[(0,0),(MS-1,0),(MS+1.5,.5),(SH+1,.5),(SH+5,1.2),(SE-1,1.2),(SE+1.5,0)]),     # the big walk: many separate walkers layered, mostly the brush of grass, no beat and no single walker. Kept very low (9 dB under the level it was auditioned at)
 'field3':(-28,'highpass=f=220,',[(0,0),(MS-1,0),(MS+1.5,.3),(SH+1,.3),(SH+5,.7),(SE-1,.7),(SE+2,.3),(BS,.3),(BS+4,0)]),            # and their torches (low rumble removed and 3 dB down: stacked on the near torches it made a roar)
 'birds2':(-38,'',[(0,0),(FP,0),(LE,.4),(SR,.8),(TA,1.0),(TOTAL,1.8)]),
 # 22 Dec (the user): "right now the bird sounds climax and fade out before the fade to color. I'd rather have the bird sounds climax at the peak of the fade to color."
 # Measured: the bird recording is a 27.9 s loop whose song is busy for about 12 s and nearly silent for 9 s; its busy stretch fell 9 to 4 s before the color and the silent
 # stretch on the color itself. This second copy of the same birds runs out of step with the first, so the loudest song of the loop (25.0 s into it) lands exactly on the
 # full color (TOTAL, the end of the last shot). It swells over the last 8 s of the film, peaks there about 5 dB over any birdsong before it, and dies away as the credits come up.
 'birds_peak':(-38,'highpass=f=1500,',[(0,0),(TOTAL-8,0),(TOTAL-5,1.7),(TOTAL-1.5,2.4),(TOTAL,3.0),(TOTAL+2,1.5),(TOTAL+4,.5),(TOTAL+6,0)],'birds2',25.0),
}
# 21 Dec, the one-take mother-and-march shot: the family is inside the crowd from its first frame, so the soft footsteps ('march') carry on under them until the camera rises (they used to
# stop at the mother shot), the quiet crowd walk and the field's torches are there from the start, low, and come up to their old level as the camera reaches the wide view (5 s into shot 6).
# The old mother shot's own sync sound (her breath, close) is gone with its picture: this shot is in the crowd, and no crowd sound is taken from the renders.
ins=[]; fc=[]; mix=[]; k=0
for name,(tg,flt,pts,*more) in LAY.items():
    src=f"{SND}/{more[0] if more else name}.mp3"; d0=dur(src); g=tg-vol(src); lp=f'{T}/{name}.wav'; one=f'{T}/{name}_loop.wav'
    # a seamless loop: the end of the clip is crossfaded into its own first 2 seconds, then the loop is repeated to the film's length
    e=d0-0.1; xf=min(2.0,d0/5); F="aresample=48000,aformat=channel_layouts=stereo"
    sh(['-i',src,'-i',src,'-i',src,'-filter_complex',f"[0:a]{F},atrim={xf}:{e-xf},asetpts=PTS-STARTPTS[body];[1:a]{F},atrim={e-xf}:{e},asetpts=PTS-STARTPTS,afade=t=out:st=0:d={xf}[tl];[2:a]{F},atrim=0:{xf},asetpts=PTS-STARTPTS,afade=t=in:st=0:d={xf}[hd];[tl][hd]amix=inputs=2:normalize=0[x];[body][x]concat=n=2:v=0:a=1[o]",'-map','[o]',one])
    n=int(TOTAL/(e-xf))+3; open(f'{T}/{name}.txt','w').write(f"file '{one}'\n"*n)
    # more[1]: the place in the loop that must fall on TOTAL (the end of the last shot); the layer then starts that much out of step
    ph=((more[1]-TOTAL)%dur(one)) if len(more)>1 else 0
    sh(['-f','concat','-safe','0','-i',f'{T}/{name}.txt','-t',str(TOTAL+CARD),'-af',f"atrim=start={ph:.3f},asetpts=PTS-STARTPTS,{flt}volume={g:.1f}dB,volume='{env(pts)}':eval=frame",lp])
    ins+=['-i',lp]; mix.append(f'[{k}:a]'); k+=1
ins+=['-i',f'{SND}/quench.mp3']; fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume=-5dB,afade=t=out:st=2.6:d=1.4,adelay={int(DUNK*1000)}:all=1[q]"); mix.append('[q]'); k+=1
# 23 Dec (the user): "2:54 during this shot of the father's hand on the boy's shoulder, we hear heavy breathing from the walking section, remove this heavy breathing, we should only hear wind".
# It was the sync sound of the OLD shot 14 (clips/kling_l/shot14.mp4), still laid under the new picture: 'His family in the sun' is out of this list, so that shot has wind and the dawn birds only.
CLOSE={'The boy wakes':-27,'Out the door after his father':-27,'The village sets off':-27,'He senses it':-29,'Cold stone':-29,'Father points':-30,'Light in his eyes':-31,'His father':-31}   # sync sound from the shots, target mean dB (not the crowd shots; mother's breath kept low)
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
