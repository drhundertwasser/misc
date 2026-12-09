# Three video tests of the Shot Finder take: plain Kling (start+end frames), Kling Omni (copies the previs video), Kling 4.0 (previs video + start/end frames).
import json,os,sys,time,base64,subprocess,urllib.request
K=os.environ['FAL_KEY']; B='/home/user/misc/storyboard'; S='/tmp/claude-0/s/493982551386/scratchpad'
def req(url,d=None,raw=None,ct='application/json',method=None):
    r=urllib.request.Request(url,data=raw if raw is not None else (json.dumps(d).encode() if d is not None else None),headers={'Authorization':'Key '+K,'Content-Type':ct},method=method)
    b=urllib.request.urlopen(r,timeout=300).read(); return json.loads(b) if b else {}
def up(p,ct):
    r=req('https://rest.alpha.fal.ai/storage/upload/initiate',{'file_name':os.path.basename(p),'content_type':ct})
    q=urllib.request.Request(r['upload_url'],data=open(p,'rb').read(),headers={'Content-Type':ct},method='PUT'); urllib.request.urlopen(q,timeout=300); return r['file_url']
def img(p,tag):
    t=f'{S}/tv_{tag}.jpg'; subprocess.run(['ffmpeg','-y','-loglevel','error','-i',p,'-vf','scale=1920:1080','-q:v','2',t],check=True); return up(t,'image/jpeg')
ACT=("Night, Neolithic Britain 2500 BC. A weathered, grave, unsmiling man in a sewn hide coat stands in darkness. For the first two seconds only a faint orange glow reaches him from below the frame. Then he slowly raises a burning torch, a bundle of bound sticks, from below the bottom left edge up into the left side of the frame, until the tall wind-torn flame stands beside his face; the hard firelight climbs his chest and face as it rises, sparks and smoke drift. He lowers his eyes toward the flame and holds still. He does not speak. "
"The camera is completely static, locked off, wide lens, slightly below his face: no pan, no zoom, no drift. Grainy 16mm documentary footage, pure black background, real-time motion. SOUND: crackling torch and wind only, no music, no voice.")
NEG="camera move, zoom, smiling, talking, speech, music, text, modern objects, electric light, second person, stones"
sf=S+'/take_video_req.json'; st=json.load(open(sf)) if os.path.exists(sf) else {}
want=sys.argv[1:] or ['kling','omni','k4']
if any(k not in st for k in want):
    s=img(B+'/previs/shot01_take_start.jpg','s'); e=img(B+'/previs/shot01_take_end.jpg','e'); v=up(B+'/previs/shot01_take.mp4','video/mp4')
    J={'kling':('fal-ai/kling-video/v3/pro/image-to-video',{'prompt':ACT,'start_image_url':s,'end_image_url':e,'negative_prompt':NEG,'duration':'7','generate_audio':True}),
       'omni':('fal-ai/kling-video/o3/pro/video-to-video/reference',{'prompt':"Follow @Video1 exactly for the camera (static, locked off), the framing, the timing and the path of the torch as it rises from the bottom left into frame. @Video1 is only a rough 3D previs: replace the dummy with the real man and real torch shown in @Image1 and @Image2, with their look, light and film grain. "+ACT,'video_url':v,'image_urls':[s,e],'duration':'7','aspect_ratio':'16:9','keep_audio':False}),
       'k4':('kling/v4/reference-to-video',{'prompt':"Follow @Video1 exactly for the camera (static, locked off), the framing, the timing and the path of the torch as it rises from the bottom left into frame. @Video1 is only a rough 3D previs; the look comes from the first and last frames. "+ACT,'video_urls':[v],'start_image_url':s,'end_image_url':e,'duration':7,'resolution':'1080p','aspect_ratio':'16:9'})}
    for k in want:
        if k in st: continue
        try: r=req('https://queue.fal.run/'+J[k][0],J[k][1]); st[k]={'status_url':r['status_url'],'response_url':r['response_url'],'done':False}; print('submitted',k,flush=True)
        except urllib.error.HTTPError as x: print('SUBMIT ERR',k,x.code,x.read()[:600],flush=True)
        json.dump(st,open(sf,'w'))
while any(st[k]['done'] is False for k in st):
    for k in st:
        if st[k]['done'] is not False: continue
        try:
            s_=req(st[k]['status_url'])['status']
            if s_=='COMPLETED':
                r=req(st[k]['response_url']); urllib.request.urlretrieve(r['video']['url'],f"{B}/previs/shot01_take_{k}.mp4"); st[k]['done']=True; print('done',k,flush=True)
            elif s_ not in('IN_QUEUE','IN_PROGRESS'): st[k]['done']='error:'+s_; print('fail',k,s_,flush=True)
        except urllib.error.HTTPError as x: st[k]['done']='error'; print('err',k,x.code,x.read()[:600],flush=True)
        except Exception as x: print('retry',k,str(x)[:100],flush=True)
        json.dump(st,open(sf,'w'))
    time.sleep(20)
print('ALL DONE',flush=True)
