# The torch shot as two natural renders: A = torches go into the water and die (lit still -> dark still), B = the dark that follows (from the dark still).
import json,os,sys,time,base64,subprocess,urllib.request
K=os.environ['FAL_KEY']; B='/home/user/misc/storyboard'; S='/tmp/claude-0/s/493982551386/scratchpad'; EP='fal-ai/kling-video/v3/pro/image-to-video'
ST=(" STYLE: documentary footage on grainy 16mm. The camera is completely static and locked off: no pan, no tilt, no zoom, no drift. Real-time natural motion, no slow motion. Neolithic Britain 2500 BC, night. "
"The gigantic standing stones behind the people are pure flat black silhouettes against a sky full of stars; they never move or change and no light ever reaches them. People are weathered, grave, unsmiling, reverent; nobody looks at the camera; nobody speaks. SOUND: natural only, no music, no voices.")
NEG="slow motion, moving stones, camera move, zoom, tilt, relighting, new flames, glowing embers, smiling, talking, music, text, modern objects, electric light, frozen people, statues"
J={'a':("For the first moments the people hold their burning torches just above the black water. Then, all together in one single shared movement, they lower the torches head-first into the water and hold them under. The fire goes out the way real fire does in water: the flames shrink and vanish as they go under, with a burst of steam and grey smoke, and the orange light on the faces and the water dies away until only faint blue starlight is left. Realistic, natural, physical. The people stay crouched at the water, alive and calm, breathing, looking at the dark water.",'7',B+'/stills/k/shot13.jpg',B+'/stills/k/shot13_dark.jpg'),
   'b':("Deep night, just after the torches were put out: there is no fire, no flame, no ember and no glow anywhere, and nothing relights. Only faint blue starlight. The villagers are natural and alive, not frozen: for a few moments they stay crouched at the water, breathing, looking up at the stars. Then, one after another, unhurried, they let go of the dead torches, rise to their feet, turn away from us and begin to walk slowly away from the camera toward the great black standing stones, dark figures moving in among the stones; a mother takes a child's hand as they go. They are hushed and reverent: they have put out their fire on purpose, to meet the raw night unprotected. Thin grey smoke and steam drift up from the water and slowly thin away. The camera never moves: it is locked off for the entire shot.",'15',B+'/stills/k/shot13_dark.jpg',None)}
def req(url,d=None):
    r=urllib.request.Request(url,data=json.dumps(d).encode() if d is not None else None,headers={'Authorization':'Key '+K,'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(r,timeout=120))
def uri(p,tag):
    t=f'{S}/t2_{tag}.jpg'; subprocess.run(['ffmpeg','-y','-loglevel','error','-i',p,'-vf','scale=1920:1080','-q:v','3',t],check=True)
    return 'data:image/jpeg;base64,'+base64.b64encode(open(t,'rb').read()).decode()
sf=S+'/torch2_req.json'; st=json.load(open(sf)) if os.path.exists(sf) else {}
for k in sys.argv[1:] or list(J):
    if k in st and st[k].get('done') is not True and 'redo' not in sys.argv: continue
    p,dur,a,b=J[k]; d={'prompt':p+ST,'start_image_url':uri(a,k+'s'),'negative_prompt':NEG,'duration':dur,'generate_audio':True}
    if b: d['end_image_url']=uri(b,k+'e')
    r=req('https://queue.fal.run/'+EP,d); st[k]={'status_url':r['status_url'],'response_url':r['response_url'],'done':False}; json.dump(st,open(sf,'w')); print('submitted',k,flush=True)
while any(st[k]['done'] is False for k in st):
    for k in st:
        if st[k]['done'] is not False: continue
        try:
            if req(st[k]['status_url'])['status']=='COMPLETED':
                r=req(st[k]['response_url']); urllib.request.urlretrieve(r['video']['url'],f"{B}/clips/kling_l/shot09{k}.mp4"); st[k]['done']=True; json.dump(st,open(sf,'w')); print('done',k,flush=True)
        except Exception as e: print('err',k,str(e)[:200],flush=True); st[k]['done']='error'; json.dump(st,open(sf,'w'))
    time.sleep(20)
print('ALL DONE',flush=True)
