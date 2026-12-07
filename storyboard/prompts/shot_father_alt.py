# Alternate last shot: straight-on close-up of the father, dawn sunlight on his face. Still -> stills/k/shot23_front.jpg, clip -> clips/kling_l/shot16_front.mp4
import os,json,time,base64,subprocess,urllib.request,stills_h as H
K='/home/user/misc/storyboard/stills/k'; C='/home/user/misc/storyboard/clips/kling_l'; S='/tmp/claude-0/s/493982551386/scratchpad'
p=H.DAWN+("SHOT: a straight-on close-up of the father, hand-held, at his eye level. His face is square to the camera and fills the frame from the top of his forehead to his beard, centred. He looks straight ahead, just past the lens, toward the rising sun which is BEHIND the camera: warm low orange-gold dawn sunlight falls full on his whole face, lighting every line, his pale eyes, his matted hair and beard, with small bright points of sun in his eyes. His mouth is CLOSED and level; he is grave, tired, completely unsmiling. Breath steams. Behind him, out of focus, a dark blue sky, thin drifting smoke and the dim shapes of people. Grainy raw 16mm documentary film, natural colour, nothing glossy. No torches, no stones in frame.")
p+="\nCAST (essential): reference image 1 is "+H.NAME['father']+". Keep his face, hair, beard, age and wrinkles exactly; only pose, framing, lighting and setting change."
open(f'{K}/shot23_front.txt','w').write(p)
r=H.post('bytedance/seedream/v5.5/edit',{'prompt':p,'image_urls':[H.REF['father']],'image_size':{'width':2560,'height':1440},'num_images':1,'output_format':'jpeg'})
urllib.request.urlretrieve(r['images'][0]['url'],f'{K}/shot23_front.jpg'); print('still ok',flush=True)
import importlib.util
src=open('/home/user/misc/storyboard/prompts/run_kling_l.py').read()
STYLE=src[src.index('STYLE=('):src.index('NEG=')]; exec(STYLE); exec(src[src.index('NEG='):src.index('M={')])
vp=("A held, straight-on close-up of the father's face in warm dawn sunlight. For the first half of the shot he is grave and completely still, mouth closed and level, eyes fixed ahead on the sunrise behind the camera, breath steaming. Then, very slowly and only slightly, the corners of his mouth begin to lift and the lines around his eyes soften: the barest beginning of a faint closed-mouth smile, hardly there, held to the end. He does not grin, laugh, speak, nod or show teeth, and he keeps looking ahead. The sunlight on his face warms very slightly; thin smoke drifts behind him. The camera is almost still, a slight hand-held breathing. Sound: wind, distant birds, one long breath out."+STYLE)
t=f'{S}/father_front.jpg'; subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{K}/shot23_front.jpg','-vf','scale=1920:1080','-q:v','3',t],check=True)
def req(url,d=None):
    q=urllib.request.Request(url,data=json.dumps(d).encode() if d is not None else None,headers={'Authorization':'Key '+os.environ['FAL_KEY'],'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(q,timeout=120))
j=req('https://queue.fal.run/fal-ai/kling-video/v3/pro/image-to-video',{'prompt':vp,'start_image_url':'data:image/jpeg;base64,'+base64.b64encode(open(t,'rb').read()).decode(),'negative_prompt':NEG+', grin, teeth, laughing','duration':'10','generate_audio':True})
print('submitted',flush=True)
while True:
    time.sleep(15)
    try:
        if req(j['status_url'])['status']=='COMPLETED': break
    except Exception as e: print('status err',str(e)[:100],flush=True)
urllib.request.urlretrieve(req(j['response_url'])['video']['url'],f'{C}/shot16_front.mp4'); print('clip ok',flush=True)
