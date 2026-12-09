# Alternate last shot: straight-on close-up of the father, dawn sunlight on his face. Still -> stills/k/shot23_front.jpg, clip -> clips/kling_l/shot16_front.mp4
import os,json,time,base64,subprocess,urllib.request,stills_h as H
K='/home/user/misc/storyboard/stills/k'; C='/home/user/misc/storyboard/clips/kling_l'; S='/tmp/claude-0/s/493982551386/scratchpad'
# (still already made: stills/k/shot23_front.jpg is the sunlit version; shot23_front_v1.jpg the first)
import importlib.util
src=open('/home/user/misc/storyboard/prompts/run_kling_l.py').read()
STYLE=src[src.index('STYLE=('):src.index('NEG=')]; exec(STYLE); exec(src[src.index('NEG='):src.index('M={')])
vp=("A held, straight-on close-up of the father's face in full warm dawn sunlight, looking ahead at the sunrise behind the camera. Almost at once, within the first two seconds, the faintest hint of a smile comes: the corners of his closed mouth lift by the smallest amount and his eyes soften. That is all. It stays that small for the whole shot and never grows: a hint of joy and hope, not a smile anyone would notice at a glance. His lips stay closed, his cheeks barely move, no teeth, no grin, no laugh, no nod, no speaking. He breathes slowly, breath steaming; he blinks once. Thin smoke drifts behind him. The sunlight on his face stays bright and steady. The camera is almost still, a slight hand-held breathing. Sound: wind, distant birds, one long breath out."+STYLE)
t=f'{S}/father_front.jpg'; subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{K}/shot23_front.jpg','-vf','scale=1920:1080','-q:v','3',t],check=True)
def req(url,d=None):
    q=urllib.request.Request(url,data=json.dumps(d).encode() if d is not None else None,headers={'Authorization':'Key '+os.environ['FAL_KEY'],'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(q,timeout=120))
j=req('https://queue.fal.run/fal-ai/kling-video/v3/pro/image-to-video',{'prompt':vp,'start_image_url':'data:image/jpeg;base64,'+base64.b64encode(open(t,'rb').read()).decode(),'negative_prompt':NEG+', grin, broad smile, teeth, laughing, raised cheeks','duration':'10','generate_audio':True})
json.dump(j,open(S+'/father_req.json','w')); print('submitted',flush=True)
while True:
    time.sleep(15)
    try:
        if req(j['status_url'])['status']=='COMPLETED': break
    except Exception as e: print('status err',str(e)[:100],flush=True)
urllib.request.urlretrieve(req(j['response_url'])['video']['url'],f'{C}/shot16_front2.mp4'); print('clip ok',flush=True)
