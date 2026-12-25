#!/usr/bin/env python3
"""The film in 4K (3840x2160). The user's pick, 22 Dec: "let's go with Proteus. Starlight looks too sharp, proteus is higher res but still feels filmic. Do the whole film".

Every shot is upscaled 2x with Topaz Precision, model Proteus (the settings of the test he chose from), from the shot's picture exactly as the film shows it:

  FL_HQ=<scratch>/m4k/hq python3 -B prompts/assemble_n.py     1. the film's shots, nearly lossless, 1920x1080 (free; the film is not touched)
  python3 -B prompts/master_4k.py up                          2. Topaz Proteus on each shot (PAID: $0.50 per 10 s at 4K, about $10 to $11 for the film; never paid twice)
  python3 -B prompts/master_4k.py join                        3. black lead + shots + the dip and the credits card drawn at 4K, with the film's own sound mix -> First_Light_4K_Proteus.mp4
  python3 -B prompts/master_4k.py check                       4. the 4K against the film, frame by frame

Shots 5 and 6 are one continuous take in the film, so they go to Topaz as one clip (no seam inside the take).
Proteus lowers every brightness level by about 1.5 of 255, evenly (measured on the tests: slope 0.999, offset -1.5). Step 3 puts that back, so the 4K has the film's own levels.
"""
import os, sys, json, time, subprocess, urllib.request
B='/home/user/misc/storyboard'; S='/tmp/claude-0/s/493982551386/scratchpad'; M=S+'/m4k'; HQ=M+'/hq'; T=S+'/asm'; K=os.environ.get('FAL_KEY','')
# 22 Dec, later (the user): "also render a copy of the full film in Starlight so I can compare and show to AIC as a lesson".
#   FL_WAY=starlight python3 -B prompts/master_4k.py up | join | check     the same film through Topaz Generative, model Starlight 2.7 (PAID: $2.60 per 10 s at 4K, about $52)
# Starlight keeps the source's brightness (measured on the tests), so nothing is put back there.
WAYS={'proteus':dict(ep='topaz/upscale/video/precision',model='Proteus',pre='p_',lift=0,out='First_Light_4K_Proteus.mp4',state='state.json'),
      'starlight':dict(ep='topaz/upscale/video/generative',model='Starlight 2.7',pre='s_',lift=0,out='First_Light_4K_Starlight.mp4',state='state_starlight.json')}
WAY=WAYS[os.environ.get('FL_WAY','proteus')]; PRE=WAY['pre']
OUT=B+'/'+WAY['out']
ORDER=['01','02','03','04','0506','07','08','09','10','11','12','13','14','15','16']     # film order (22 Dec: the swap of 12 and 13 is undone, so the light in his eyes plays before the sunrise again)
SECS={'01':10,'02':11,'03':13,'04':12,'0506':23,'07':11,'08':11,'09':20,'10':10,'11':13,'12':12.75,'13':14,'14':12,'15':15,'16':10}
HEAD={}     # 24 Dec: shots 12 and 13 are new takes, upscaled at the film's own length (head cuts already made). Before (the old takes, upscaled whole): HEAD={'13':24,'12':54}
#     # frames cut off the head of an upscaled shot. 22 Dec (the user): "Cut one second off the head of the wide shot sunrise shot". The upscaled clip is the whole 15 s.
# 23 Dec (the user): the frozen start of the close-up at 2:20 is cut: 54 frames (2.25 s) off the head of shot 12, which then runs 12.75 s. In the film since 23 Dec; here from the next join.
# 23 Dec, 4:04 PM EST, his pick on card I (the ring round the boy's lower eye in the Starlight version of shot 1), verified: owner, from the page:
# "Eye ring: use the whole Proteus shot for shot 1 in the 4K film. Free."  So the Starlight film takes shot 1 from the Proteus upscale.
PICK={'starlight':{'01':'p_'}}.get(os.environ.get('FL_WAY','proteus'),{})
def upf(n): return f"{M}/{PICK.get(n,PRE)}{n}.mp4"      # the upscaled clip the join uses for shot n
LEAD=5.0; ENDCOL='ecb984'; DIP=1.0; HOLD=1.0; CARD=11.6     # as in assemble_n.py: 5 s of black, then the shots, 1 s of the sunlight color, the card (1 s up from the color, 9 s held, 1.6 s fade out)
# The file is H.265 (tagged hvc1, so QuickTime plays it), crf 17, preset fast. As H.264 it came to 538 MiB (crf 17) and 462 MiB (crf 18.3), and the chat refused both
# (its limit for a file was 500 MiB, then 400 MiB). On a 3 s sample of the last shot H.265 crf 18 measured slightly closer to the source than H.264 crf 18.3
# (PSNR 43.57 against 43.46, SSIM 0.9894 against 0.9884) at about half the size (9.4 against 17.7 Mbps).
ENC=['-c:v','libx265','-preset',os.environ.get('FL_PRESET','fast'),'-crf',os.environ.get('FL_CRF','17'),'-pix_fmt','yuv420p','-tag:v','hvc1','-x265-params','log-level=error']
if os.environ.get('FL_H264'): ENC=['-c:v','libx264','-preset',os.environ.get('FL_PRESET','medium'),'-crf',os.environ.get('FL_CRF','18.3'),'-pix_fmt','yuv420p','-profile:v','high']
LIFT=WAY['lift']     # 0 for both: the upscaler's picture is used exactly as it comes.
# (First the Proteus picture was lifted by +1.5 of 255 to match the film. Dropped: Proteus keeps pure black at black and darkens only above it (17.4 -> 16.8, 20.9 -> 19.9,
#  -1.5 from about 26 up), so an even lift raised the blacks, and a lift of half a level needs dithering, which left a fixed pixel pattern in the file: its fine detail
#  measured 0.57 where Proteus's own is 0.29. The darkening is about 0.6% of the range, the same as in the tests the user chose from.)
def run(a): subprocess.run(a,check=True)
def nframes(f): return int(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip().strip(','))
def req(url,d=None):
    r=urllib.request.Request(url,data=json.dumps(d).encode() if d is not None else None,headers={'Authorization':'Key '+K,'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(r,timeout=120))
def up(path,ctype='video/mp4'):
    r=req('https://rest.alpha.fal.ai/storage/upload/initiate?storage_type=fal-cdn-v3',{'file_name':os.path.basename(path),'content_type':ctype})
    urllib.request.urlopen(urllib.request.Request(r['upload_url'],data=open(path,'rb').read(),method='PUT',headers={'Content-Type':ctype}),timeout=900)
    return r['file_url']
def src(n):
    if n!='0506': return f'{HQ}/v{n}.mp4'
    o=f'{HQ}/v0506.mp4'
    if not os.path.exists(o):
        open(f'{HQ}/l0506.txt','w').write(f"file '{HQ}/v05.mp4'\nfile '{HQ}/v06.mp4'\n"); run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',f'{HQ}/l0506.txt','-c','copy',o])
    return o
cmd=sys.argv[1] if len(sys.argv)>1 else ''
if os.environ.get('FL_TAIL'): ORDER=['16']; LEAD=0.04; OUT=M+'/t/tail.mp4'     # a quick test of the ending only (the last shot, the color, the card)
if cmd=='up':
    sf=M+'/'+WAY['state']; st=json.load(open(sf)) if os.path.exists(sf) else {}
    if os.path.exists(M+'/state.json'):     # the shots are uploaded once: reuse the uploads of the first run
        for k,v in json.load(open(M+'/state.json')).items():
            if k.startswith('url_'): st.setdefault(k,v)
    for n in ORDER:
        f=src(n); assert nframes(f)==SECS[n]*24+HEAD.get(n,0),(n,nframes(f))
        if n in st and st[n]['done'] in (False,True): continue      # never pay for the same shot twice
        url=st.get('url_'+n) or up(f); st['url_'+n]=url; json.dump(st,open(sf,'w'))
        r=req('https://queue.fal.run/'+WAY['ep'],{'video_url':url,'model':WAY['model'],'upscale_factor':2})
        st[n]={'status_url':r['status_url'],'response_url':r['response_url'],'done':False}; json.dump(st,open(sf,'w')); print('submitted',n,flush=True)
    while any(st[n]['done'] is False for n in ORDER):
        for n in ORDER:
            if st[n]['done'] is not False: continue
            try:
                s=req(st[n]['status_url'])['status']
                if s=='COMPLETED':
                    r=req(st[n]['response_url'])
                    if 'video' not in r: print('failed',n,json.dumps(r)[:600],flush=True); st[n]['done']='error'; json.dump(st,open(sf,'w')); continue
                    urllib.request.urlretrieve(r['video']['url'],f'{M}/{PRE}{n}.mp4'); st[n]['done']=True; json.dump(st,open(sf,'w')); print('done',n,nframes(f'{M}/{PRE}{n}.mp4'),'frames',flush=True)
            except urllib.error.HTTPError as e:
                body=e.read().decode(errors='ignore')[:600]; print('error',n,e.code,body,flush=True)
                if e.code in (400,404,422): st[n]['done']='error'; json.dump(st,open(sf,'w'))
            except Exception as e: print('wait',n,repr(e)[:200],flush=True)
        time.sleep(20)
    print('ALL DONE',{n:st[n]['done'] for n in ORDER})
if cmd=='redo':
    # A shot that has changed in the film since the first run goes through again:   FL_WAY=starlight python3 -B prompts/master_4k.py redo 04 11      (PAID: the same price by the second)
    # First write its new source:  FL_HQ=<scratch>/m4k/hq python3 -B prompts/assemble_n.py 4 11   (free). Each run is keyed by the source file's own fingerprint, so the same picture is never paid for twice.
    # 24 Dec, 7:57 PM EST (and again 8:01 PM: one render), the user's click on card H, verified (owner, from the page):
    # "Yes, run Topaz Starlight at 4K on shot 4 (the boy walks, 12 seconds, $3.12) and shot 11 (his father points, 13 seconds, $3.38), $6.50 in all."
    import hashlib, shutil
    sf=M+'/'+WAY['state']; st=json.load(open(sf)); todo=sys.argv[2:]; assert todo and all(n in ORDER for n in todo),todo
    keys={}
    for n in todo:
        f=src(n); assert nframes(f)==SECS[n]*24+HEAD.get(n,0),(n,nframes(f))
        k=f"redo_{n}_{hashlib.md5(open(f,'rb').read()).hexdigest()[:10]}"; keys[n]=k
        if k in st: continue      # this very picture has been sent before: never pay twice
        url=up(f); r=req('https://queue.fal.run/'+WAY['ep'],{'video_url':url,'model':WAY['model'],'upscale_factor':2})
        st[k]={'url':url,'status_url':r['status_url'],'response_url':r['response_url'],'done':False}; json.dump(st,open(sf,'w')); print('submitted',n,k,flush=True)
    while any(st[k]['done'] is False for k in keys.values()):
        for n,k in keys.items():
            if st[k]['done'] is not False: continue
            try:
                if req(st[k]['status_url'])['status']=='COMPLETED':
                    r=req(st[k]['response_url'])
                    if 'video' not in r: print('failed',n,json.dumps(r)[:600],flush=True); st[k]['done']='error'; json.dump(st,open(sf,'w')); continue
                    new=f'{M}/{PRE}{n}_new.mp4'; urllib.request.urlretrieve(r['video']['url'],new); assert nframes(new)==SECS[n]*24+HEAD.get(n,0),(n,nframes(new))
                    old=f'{M}/{PRE}{n}.mp4'
                    if os.path.exists(old): shutil.move(old,f'{M}/{PRE}{n}_before_{k[-10:]}.mp4')      # the earlier upscale is kept beside it
                    shutil.move(new,old); st[k]['done']=True; json.dump(st,open(sf,'w')); print('done',n,nframes(old),'frames',flush=True)
            except urllib.error.HTTPError as e:
                body=e.read().decode(errors='ignore')[:600]; print('error',n,e.code,body,flush=True)
                if e.code in (400,404,422): st[k]['done']='error'; json.dump(st,open(sf,'w'))
            except AssertionError: raise
            except Exception as e: print('wait',n,repr(e)[:200],flush=True)
        if any(st[k]['done'] is False for k in keys.values()): time.sleep(20)
    print('ALL DONE',{n:st[k]['done'] for n,k in keys.items()})
if cmd=='join':
    for n in ORDER: assert nframes(upf(n))==SECS[n]*24+HEAD.get(n,0),(n,nframes(upf(n)))
    ins=['-f','lavfi','-i',f'color=black:s=3840x2160:r=24:d={LEAD}']; fc=['[0:v]setsar=1,format=yuv420p[l]']; lab=['[l]']
    for i,n in enumerate(ORDER,1):
        ins+=['-i',upf(n)]; fc.append(f"[{i}:v]"+(f"trim=start_frame={HEAD[n]},setpts=PTS-STARTPTS," if n in HEAD else '')+"scale=3840:2160:flags=lanczos,fps=24,setsar=1,format=yuv420p"+(f",lutyuv=y='min(val+{LIFT},254)'" if LIFT else '')+f"[p{i}]"); lab.append(f'[p{i}]')
    h=len(ORDER)+1
    ins+=['-f','lavfi','-i',f'color=c=0x{ENDCOL}:s=3840x2160:r=24:d={HOLD}','-loop','1','-t',str(CARD),'-i',B+'/title_card_4k.png','-i',T+'/mix_lead.wav']
    fc.append(f'[{h}:v]setsar=1,format=yuv420p[h]'); lab.append('[h]')
    fc.append(f'[{h+1}:v]scale=3840:2160,fps=24,setsar=1,fade=t=in:st=0:d={DIP}:color=0x{ENDCOL},fade=t=out:st={CARD-1.6}:d=1.6,format=yuv420p[c]'); lab.append('[c]')
    fc.append(''.join(lab)+f'concat=n={len(lab)}:v=1,format=yuv420p[o]')
    total=LEAD+sum(SECS[n] for n in ORDER)+HOLD+CARD
    run(['ffmpeg','-y','-loglevel','error','-stats']+ins+['-filter_complex',';'.join(fc),'-map','[o]','-map',f'{h+2}:a',*ENC,
         '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-c:a','aac','-b:a','320k','-t',str(total),'-movflags','+faststart',OUT])
    print('made',OUT,nframes(OUT),'frames',round(os.path.getsize(OUT)/1e6),'MB')
if cmd=='check':
    import numpy as np
    FILM=B+'/First_Light.mp4'; W,H=320,180; fs=W*H*3//2
    def info(f): return subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_name,profile,width,height,r_frame_rate,pix_fmt,color_space,color_range,duration,sample_rate,channels,bit_rate','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip().replace('\n',' | ')
    print('4K  :',info(OUT),'|',nframes(OUT),'frames',round(os.path.getsize(OUT)/1e6),'MB'); print('film:',info(FILM),'|',nframes(FILM),'frames')
    def yuv(p):
        raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-vf',f'scale={W}:{H}:flags=area','-f','rawvideo','-pix_fmt','yuv420p','-'],capture_output=True).stdout
        k=len(raw)//fs; return np.frombuffer(raw,np.uint8)[:fs*k].reshape(k,fs)
    a=yuv(OUT); b=yuv(FILM); n=min(len(a),len(b)); print('frames read:',len(a),len(b))
    Y=slice(0,W*H); U=slice(W*H,W*H+W*H//4); V=slice(W*H+W*H//4,fs)
    def d(i,j,pl=Y): return float(np.abs(a[i,pl].astype(np.int16)-b[j,pl].astype(np.int16)).mean())
    dy=np.array([d(i,i) for i in range(n)]); du=np.array([d(i,i,U) for i in range(n)]); dv=np.array([d(i,i,V) for i in range(n)])
    ma=np.array([a[i,Y].mean() for i in range(n)]); mb=np.array([b[i,Y].mean() for i in range(n)])
    print('whole film, 4K against the film, frame by frame: Y mean %.2f max %.2f (frame %d) | U mean %.2f max %.2f | V mean %.2f max %.2f'%(dy.mean(),dy.max(),dy.argmax(),du.mean(),du.max(),dv.mean(),dv.max()))
    print('brightness: 4K %.2f, film %.2f, difference %.2f (largest in any frame %.2f)'%(ma.mean(),mb.mean(),(ma-mb).mean(),np.abs(ma-mb).max()))
    # cuts: the frame-to-frame change must jump at the same frames in both
    ca=np.array([0]+[float(np.abs(a[i,Y].astype(np.int16)-a[i-1,Y].astype(np.int16)).mean()) for i in range(1,n)]); cb=np.array([0]+[float(np.abs(b[i,Y].astype(np.int16)-b[i-1,Y].astype(np.int16)).mean()) for i in range(1,n)])
    print('cuts (change over 12): 4K',[int(i) for i in np.where(ca>12)[0]]); print('                       film',[int(i) for i in np.where(cb>12)[0]])
    # every shot: is the 4K in step with the film (not a frame early or late), and how close is it
    t=int(LEAD*24); print('shot    frames       diff Y   one frame early / late   brightness 4K - film')
    for sn in ORDER:
        k=int(round(SECS[sn]*24)); i0,i1=t,t+k; ii=range(i0+1,i1-1)
        # with the overall brightness difference taken out first, so a small even offset (Proteus is a hair darker) cannot hide which frame matches
        def dz(i,j): x=a[i,Y].astype(np.float32)-b[j,Y].astype(np.float32); return float(np.abs(x-x.mean()).mean())
        m0=np.mean([dz(i,i) for i in ii]); me=np.mean([dz(i,i-1) for i in ii]); ml=np.mean([dz(i,i+1) for i in ii])
        print(f'{sn:5s} {i0:5d}-{i1-1:5d}   {m0:6.2f}   {me:6.2f} / {ml:6.2f} {"  IN STEP" if m0<=min(me,ml) else "  OUT OF STEP?"}   {(ma[i0:i1]-mb[i0:i1]).mean():+.2f}'); t=i1
    print(f'end   {t:5d}-{n-1:5d}   {dy[t:].mean():6.2f}   (the color and the credits)   {(ma[t:]-mb[t:]).mean():+.2f}')
    # sound: both against the mix they were made from
    def pcm(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-vn','-ac','2','-ar','48000','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)
    w=pcm(T+'/mix_lead.wav'); x=pcm(OUT); y=pcm(FILM); m=min(len(w),len(x),len(y)); w,x,y=w[:m],x[:m],y[:m]
    c=lambda p,q: float(np.corrcoef(p[::7],q[::7])[0,1])
    print('sound: length mix %.2f s, 4K %.2f s, film %.2f s | 4K against the mix: correlation %.5f | film against the mix: %.5f | 4K against the film: %.5f'%(len(w)/96000,len(x)/96000,len(y)/96000,c(x,w),c(y,w),c(x,y)))
