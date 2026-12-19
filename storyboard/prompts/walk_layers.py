# Build crowd-walking sounds the way a sound editor does: many separate recordings of people walking on grass, stacked at different
# start points, speeds, loudness and left/right positions, so no single walker stands out and there is no marching beat.
# Sources: sound/walk_src/ (one*.mp3 = one walker, five*.mp3 = a small group, cloth*.mp3 = clothing rustle). Output: sound/walk_opt_<letter>.mp3
# Usage: python3 walk_layers.py            (builds all options)
import subprocess,random,os,re
B='/home/user/misc/storyboard'; SRC=B+'/sound/walk_src'; T='/tmp/claude-0/s/493982551386/scratchpad/walk'; os.makedirs(T,exist_ok=True); LEN=26.0
def run(a): subprocess.run(['ffmpeg','-y','-v','error']+a,check=True)
def dur(p): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout)
def vol(p):
    m=re.search(r'mean_volume: (-?[\d.]+) dB',subprocess.run(['ffmpeg','-hide_banner','-i',p,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr); return float(m.group(1))
def prep(name):
    # every source: mono, trimmed, faded at both ends (so repeating it leaves no click), brought to the same loudness
    o=f'{T}/{name}.wav'
    if not os.path.exists(o):
        s=f'{SRC}/{name}.mp3'; d=dur(s); tmp=f'{T}/{name}_t.wav'
        run(['-i',s,'-af',f'aresample=48000,pan=mono|c0=0.5*c0+0.5*c1,atrim=0.3:{d-0.3},asetpts=PTS-STARTPTS,afade=t=in:d=0.2,afade=t=out:st={d-0.8}:d=0.2','-ac','1',tmp])
        run(['-i',tmp,'-af',f'volume={-30-vol(tmp):.1f}dB',o])
    return o
def build(letter,layers,note,hp=150):
    # layers: list of (source name, gain dB, lowpass Hz or 0, how far left/right it may sit 0..1)
    rnd=random.Random(ord(letter)); ins=[]; fc=[]
    for i,(name,gain,lp,spread) in enumerate(layers):
        p=prep(name); d=dur(p); speed=rnd.uniform(0.86,1.16); off=rnd.uniform(0,d); pan=rnd.uniform(-spread,spread); l=min(1,1-pan); r=min(1,1+pan)
        ins+=['-stream_loop','-1','-i',p]
        f=f'[{i}:a]atrim={off:.2f}:{off+LEN*speed+1:.2f},asetpts=PTS-STARTPTS,asetrate={int(48000*speed)},aresample=48000,volume={gain+rnd.uniform(-1.5,1.5):.1f}dB,highpass=f={hp}'
        if lp: f+=f',lowpass=f={lp}'
        fc.append(f+f',pan=stereo|c0={l:.2f}*c0|c1={r:.2f}*c0[a{i}]')
    fc.append(''.join(f'[a{i}]' for i in range(len(layers)))+f'amix=inputs={len(layers)}:normalize=0,atrim=0:{LEN},afade=t=in:d=0.3,afade=t=out:st={LEN-0.3}:d=0.3[o]')
    tmp=f'{T}/opt_{letter}.wav'; run(ins+['-filter_complex',';'.join(fc),'-map','[o]','-t',str(LEN),tmp])
    out=f'{B}/sound/walk_opt_{letter}.mp3'; run(['-i',tmp,'-af',f'volume={-28-vol(tmp):.1f}dB,alimiter=limit=0.8','-b:a','192k',out])
    open(out[:-4]+'.txt','w').write(note+'\n'+'\n'.join(f'{n} {g} dB lowpass {lp} spread {s}' for n,g,lp,s in layers)); print(letter,len(layers),'layers:',note)
ONE=['one1','one2','one3','one4']; FIVE=['five1','five2','five3','five4']; CL=['cloth1','cloth2','cloth3','cloth4']
def many(names,n,gain,lp,spread,rnd): return [(rnd.choice(names),gain,lp,spread) for _ in range(n)]
r=random.Random(7)
# A: inside the crowd. A few people near us (none louder than the others, each at their own pace), more a little way off, many far off, plus clothing.
build('A', many(ONE,5,-3,0,0.7,r)+many(ONE+FIVE,12,-8,5000,1.0,r)+many(FIVE,18,-13,2800,1.0,r)+many(CL,4,-10,0,0.8,r), 'Inside the crowd: a few near walkers, many further off, clothing rustle')
# B: the crowd heard from a little way off: no near walkers at all, a soft even patter.
build('B', many(ONE+FIVE,14,-8,3500,1.0,r)+many(FIVE,26,-11,2400,1.0,r)+many(CL,3,-13,3000,0.8,r), 'A little way off: no near walkers, a soft even patter')
# C: mostly grass. Light, brushing, hardly any footfall thud.
build('C', many(FIVE,22,-8,0,1.0,r)+many(CL,3,-12,0,0.8,r), 'Mostly grass: light brushing, hardly any thud', hp=500)
# D: A with more weight: slowed, muffled footfalls underneath for the mass of people, still no beat.
build('D', many(ONE,5,-3,0,0.7,r)+many(ONE+FIVE,12,-8,5000,1.0,r)+many(FIVE,14,-13,2800,1.0,r)+many(CL,4,-10,0,0.8,r)+[(n,-6,450,0.9) for n in ['one4','one2','one1','one4','one3','one2']], 'Inside the crowd, with more weight underfoot', hp=70)
