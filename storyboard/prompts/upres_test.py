#!/usr/bin/env python3
"""4K upscale tests. The user, 22 Dec: "might there be any benefit to upres-ing to 4k" ... "show me a couple of tests, as you suggest, so we can see if it's worth it."

Two 5-second excerpts of the film's own full-quality renders, each taken 2x to 3840x2160 three ways:
  plain     ffmpeg Lanczos: adds no detail (free). What a 4K upload to YouTube needs for its better bitrate.
  proteus   Topaz Precision, model Proteus: sharpens but stays faithful to the picture. $0.50 per 10 s at 4K.
  starlight Topaz Generative, model Starlight 2.7: rebuilds detail that is not in the source. $2.60 per 10 s at 4K.
The four Topaz runs together: about $3.10 (the prices are fal's, quoted at 30 fps; these clips are 24 fps).

  python3 -B prompts/upres_test.py          -> the excerpts and the plain upscales (free)
  python3 -B prompts/upres_test.py run      -> the paid Topaz runs (state in the scratch folder: a run is never paid twice)
Results: clips/up/<clip>_<way>_4k.mp4
"""
import os, sys, json, time, subprocess, urllib.request
B='/home/user/misc/storyboard'; S='/tmp/claude-0/s/493982551386/scratchpad'; U=B+'/clips/up'; K=os.environ.get('FAL_KEY','')
CLIPS={'crowd':(B+'/clips/kling_l/shot05_r9_draftZM1_full.mp4',16.5),     # the march from above: hundreds of small torches and people in the dark (the hardest thing in the film for an upscaler)
       'face': (B+'/clips/kling_l/shot16_mc_v2_film.mp4',4.0)}            # his father's close-up in the sun: skin, beard, eyes
WAYS={'proteus':('topaz/upscale/video/precision',{'model':'Proteus','upscale_factor':2}),
      'starlight':('topaz/upscale/video/generative',{'model':'Starlight 2.7','upscale_factor':2})}
def sh(a): subprocess.run(['ffmpeg','-y','-loglevel','error']+a,check=True)
def req(url,d=None):
    r=urllib.request.Request(url,data=json.dumps(d).encode() if d is not None else None,headers={'Authorization':'Key '+K,'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(r,timeout=120))
def up(path,ctype='video/mp4'):
    r=req('https://rest.alpha.fal.ai/storage/upload/initiate?storage_type=fal-cdn-v3',{'file_name':os.path.basename(path),'content_type':ctype})
    urllib.request.urlopen(urllib.request.Request(r['upload_url'],data=open(path,'rb').read(),method='PUT',headers={'Content-Type':ctype}),timeout=600)
    return r['file_url']
for c,(src,ss) in CLIPS.items():
    o=f'{U}/{c}_1080.mp4'
    if not os.path.exists(o):      # the excerpt exactly as the film shows it (1920x1080, 24 fps), nearly lossless, no sound
        sh(['-ss',str(ss),'-i',src,'-t','5','-an','-vf','scale=1920:-2:flags=lanczos,crop=1920:1080,fps=24,setsar=1','-c:v','libx264','-crf','8','-preset','slow','-pix_fmt','yuv420p',o])
    p=f'{U}/{c}_plain_4k.mp4'
    if not os.path.exists(p): sh(['-i',o,'-vf','scale=3840:2160:flags=lanczos','-c:v','libx264','-crf','14','-preset','medium','-pix_fmt','yuv420p',p])
    print('ready',c,flush=True)
if sys.argv[1:2]!=['run']: sys.exit()
sf=S+'/upres_state.json'; st=json.load(open(sf)) if os.path.exists(sf) else {}
for c in CLIPS:
    for w,(ep,args) in WAYS.items():
        k=f'{c}_{w}'
        if k in st and st[k]['done'] in (False,True): continue      # never pay for the same run twice
        url=st.get('url_'+c) or up(f'{U}/{c}_1080.mp4'); st['url_'+c]=url
        r=req('https://queue.fal.run/'+ep,dict(args,video_url=url)); st[k]={'status_url':r['status_url'],'response_url':r['response_url'],'done':False}; json.dump(st,open(sf,'w')); print('submitted',k,flush=True)
todo=[f'{c}_{w}' for c in CLIPS for w in WAYS]
while any(st[k]['done'] is False for k in todo):
    for k in todo:
        if st[k]['done'] is not False: continue
        try:
            s=req(st[k]['status_url'])['status']
            if s=='COMPLETED':
                r=req(st[k]['response_url'])
                if 'video' not in r: print('failed',k,json.dumps(r)[:600],flush=True); st[k]['done']='error'; json.dump(st,open(sf,'w')); continue
                urllib.request.urlretrieve(r['video']['url'],f'{U}/{k}_4k.mp4'); st[k]['done']=True; json.dump(st,open(sf,'w')); print('done',k,flush=True)
        except urllib.error.HTTPError as e:
            body=e.read().decode(errors='ignore')[:600]; print('error',k,e.code,body,flush=True)
            if e.code in (400,404,422): st[k]['done']='error'; json.dump(st,open(sf,'w'))
        except Exception as e: print('wait',k,repr(e)[:200],flush=True)
    time.sleep(8)
print('ALL DONE',{k:st[k]['done'] for k in todo})
