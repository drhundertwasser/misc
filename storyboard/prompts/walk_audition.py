# Audition the crowd-walking options in the film itself: the march shot (with two seconds either side) played once per option,
# each with the film's other sound layers underneath and a label in the corner. Output: tests/walk_options.mp4
# It reuses the per-layer sound files the last run of assemble_n.py left behind, so run that first if the film changed.
import subprocess,re,os,sys
from PIL import Image,ImageDraw,ImageFont
B='/home/user/misc/storyboard'; T='/tmp/claude-0/s/493982551386/scratchpad/asm'; W='/tmp/claude-0/s/493982551386/scratchpad/walk'; os.makedirs(W,exist_ok=True)
LEAD=5.0; SH=56.0; SE=69.0                 # the march shot in the sound mix's own time (film time minus the 5 s black lead)
A0=SH-2; D=SE-SH+4                         # the excerpt: two seconds before the shot to two seconds after
def run(a): subprocess.run(['ffmpeg','-y','-v','error']+a,check=True)
def lufs(p,a,d):
    e=subprocess.run(['ffmpeg','-hide_banner','-ss',str(a),'-t',str(d),'-i',p,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1])
def env(pts): # straight-line volume envelope through (time, level) points, as an ffmpeg expression
    ex=str(pts[-1][1])
    for (t0,v0),(t1,v1) in reversed(list(zip(pts,pts[1:]))): ex=f"if(lt(t,{t1}),{v0}+({v1}-{v0})*(t-{t0})/({t1}-{t0}),{ex})"
    return ex
ENV=[(0,0),(SH-1.5,0),(SH+1.5,1.2),(SE-1,1.2),(SE+1.5,0)]
OPTS=[('now','Now',None,0),('A','A: inside the crowd','walk_opt_A',-1),('B','B: a little way off','walk_opt_B',-2),('C','C: mostly grass','walk_opt_C',-2),('D','D: heavier underfoot','walk_opt_D',-1)]
ref=lufs(f'{T}/walk_a.wav',SH+2,9)       # how loud the walking layer is in the film now (loudness as the ear hears it)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',54); parts=[]
for key,label,src,rel in OPTS:
    bed=['wind3','crickets2','torches2','march','birds2']; ins=[]; fc=[]; mix=[]
    for i,n in enumerate(bed): ins+=['-i',f'{T}/{n}.wav']; mix.append(f'[{i}:a]')
    k=len(bed)
    if src is None:   # the film as it is
        ins+=['-i',f'{T}/field3.wav','-i',f'{T}/walk_a.wav']; mix+=[f'[{k}:a]',f'[{k+1}:a]']; k+=2
    else:
        # the torch-field layer loses its low rumble and drops 3 dB for this shot (stacked on the near torches it made a roar louder than the walking),
        # and the new walking layer goes in at a matched loudness, a touch quieter
        lay=f'{W}/lay_{key}.wav'
        run(['-i',f'{B}/sound/{src}.mp3','-af',f"aresample=48000,aformat=channel_layouts=stereo,adelay={int((SH-2)*1000)}:all=1,apad=whole_dur={SE+10},volume='{env(ENV)}':eval=frame",lay])
        g=ref+rel-lufs(lay,SH+2,9)
        ins+=['-i',f'{T}/field3.wav','-i',lay]; fc+=[f'[{k}:a]highpass=f=220,volume=-3dB[f]',f'[{k+1}:a]volume={g:.1f}dB[w]']; mix+=['[f]','[w]']; k+=2
        open(f'{W}/gain_{key}.txt','w').write(f'{g:.1f}')
    for n,tg,st,d in [(5,-34,46.0,10.0),(7,-29,69.0,11.0)]:   # the shots before and after keep their own sound, as in the film
        raw=f'{T}/c{n:02d}.wav'
        m=re.search(r'mean_volume: (-?[\d.]+) dB',subprocess.run(['ffmpeg','-hide_banner','-i',raw,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr)
        ins+=['-i',raw]; fc.append(f"[{k}:a]volume={min(12,tg-float(m.group(1))):.1f}dB,afade=t=in:st=0:d=0.8,afade=t=out:st={d-1.2}:d=1.2,adelay={int(st*1000)}:all=1[c{k}]"); mix.append(f'[c{k}]'); k+=1
    fc.append(''.join(mix)+f"amix=inputs={len(mix)}:normalize=0:duration=longest,volume=6dB,alimiter=limit=0.9,atrim={A0}:{A0+D},asetpts=PTS-STARTPTS,afade=t=in:d=0.4,afade=t=out:st={D-0.6}:d=0.6[o]")
    wav=f'{W}/aud_{key}.wav'; run(ins+['-filter_complex',';'.join(fc),'-map','[o]',wav])
    im=Image.new('RGBA',(1920,1080),(0,0,0,0)); d=ImageDraw.Draw(im); w=d.textlength(label,font=font)
    d.rounded_rectangle((50,50,50+w+60,150),18,fill=(0,0,0,170)); d.text((80,66),label,font=font,fill=(255,255,255,255)); im.save(f'{W}/lab_{key}.png')
    out=f'{W}/part_{key}.mp4'
    run(['-ss',str(A0+LEAD),'-t',str(D),'-i',B+'/First_Light.mp4','-i',f'{W}/lab_{key}.png','-i',wav,'-filter_complex',f'[0:v][1:v]overlay,scale=1280:720,fade=t=in:d=0.4,fade=t=out:st={D-0.6}:d=0.6,format=yuv420p[v]','-map','[v]','-map','2:a','-c:v','libx264','-crf','23','-preset','medium','-c:a','aac','-b:a','192k','-ar','48000','-t',str(D),out])
    parts.append(out); print(key,label)
open(f'{W}/list.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
run(['-f','concat','-safe','0','-i',f'{W}/list.txt','-c','copy','-movflags','+faststart',B+'/tests/walk_options.mp4']); print('wrote tests/walk_options.mp4')
