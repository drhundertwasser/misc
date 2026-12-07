# Kling v3 Pro image-to-video for shot list L. Start frame = stills/l/shotNN.jpg. Clips -> clips/kling_l/shotNN.mp4.
# Usage: python3 run_kling_l.py [shot numbers]   (state file lets it resume without resubmitting)
import json,os,sys,time,base64,subprocess,urllib.request
K=os.environ['FAL_KEY']; B='/home/user/misc/storyboard'; S='/tmp/claude-0/s/493982551386/scratchpad'
OUT=B+'/clips/kling_l'; os.makedirs(OUT,exist_ok=True)
EP='fal-ai/kling-video/v3/pro/image-to-video'
L=json.load(open(B+'/stills/l/shotlist.json'))
STYLE=(" STYLE: raw hand-held documentary footage on grainy 16mm, the camera shakes, breathes and drifts, never locked off. Real-time natural motion, no slow motion. "
"Neolithic Britain 2500 BC. Thick woodsmoke, sparks, wind in hair and flames, steaming breath in the cold. People are weathered, grave and unsmiling, exhausted but driven, in awe and fear of their gods; nobody looks at the camera; nobody speaks. Faces stay exactly as in the first frame. "
"SOUND: natural only: wind, crackling fire, footsteps in wet grass, breathing, distant birds. No music, no voices, no speech.")
NEG="moving stones, warping, bending or collapsing architecture, spinning camera, fast camera move, flames, smiling, laughing, talking, music, text, subtitles, logo, slow motion, modern objects, metal, electric light, face morphing, extra limbs, extra fingers, cartoon, smooth gimbal move, floodlight"
M={
'The boy wakes':"The flames in the foreground lick and flicker and spit sparks. Through them the small boy's eyes open slowly; he flinches from the heat, blinks, and lifts his head off the fur, looking up at someone above the camera. The hand-held camera pushes slowly in through the fire toward his face. Torchlight flickers unevenly; most of him stays in black shadow.",
'Out the door after his father':"Seen through the boy's eyes: we step out through the low doorway into the cold night. The father holds our look for a moment, then turns away and walks ahead into the darkness; the camera follows close behind him, bobbing with each step. His torch streams sparks in the wind. Other small torches drift across the dark, all moving the same way.",
'The village wakes':"The hand-held camera walks forward along the muddy path between the huts. People duck out of low doorways carrying unlit bundles of sticks, light them from a neighbour's torch, and fall in on the path, walking. The fire in the foreground gutters in the wind. The camera slowly zooms out to show more and more torches joining.",
'The boy walks':"The camera travels backwards low in the wet grass just ahead of the boy as he walks steadily toward us, his feet landing close to the lens. Tall adult legs stride past on both sides. Sparks stream sideways off the torch. The camera slowly tilts up from his feet to his face, which looks ahead into the dark, lit on one side only.",
'His mother and sister':"Seen through the boy's eyes, walking just behind his mother. She trudges on, glances back down at us once, then turns forward again. The sleeping toddler's head rocks on her shoulder with each step. Hair and sparks blow in the wind. The camera makes a quick rough zoom in to the sleeping child's face.",
'On his fathers shoulders':"We sway forward high above the crowd, riding on a man's shoulders, rocking with his steps. The boy's head in front of us turns slowly left and right, taking it in. Thousands of torches bob and flow ahead across the black plain, smoke streaming flat in the wind. The camera slowly zooms toward the far point where the line of fire vanishes.",
'He senses it':"The boy stops walking. People keep pushing past him, their dark shoulders crossing the frame. He slowly lifts his chin and looks up at something ahead and above, eyes widening, lips parting, breath steaming. Torchlight flickers across half his face. The camera pushes slowly in on his eyes.",
'Black shapes':"The crowd slows and stops dead. Heads tip back one after another. The hand-held camera tilts slowly up from the torchlit crowd into the vast starless blackness looming above them; smoke rolls up into it and vanishes. Nothing in the black can be made out. Torches waver in the wind.",
'The torches go out':"For the first two seconds the row of people hold their burning torches still, just above the black water, waiting. Then, all together in one single movement, every person plunges their torch head-first down into the water and holds it under. Every flame is drowned at the same instant with a loud hiss. The light is gone at once: the picture drops to near-total darkness, deep blue-black, the people only faint dark shapes. Huge clouds of grey-white smoke and steam boil up from the water all along the row and roll over them, dimly visible in the dark. No flame relights; no fire anywhere for the rest of the shot. Nobody strikes or beats a torch. The camera stays low at the water, drifting slightly.",
'Cold stone':"The small hand slides slowly across the rough cold stone, fingers tracing the tool marks and wiping a trail through the dew. Breath fogs against the stone and fades. The camera drifts slowly upward along the stone, which goes on and on; the faint blue light grows very slightly.",
'Father points':"The kneeling father slowly raises his arm and points out through the gap between the two great stones. The boy's head turns to follow his arm. Mist drifts across the ground. The thin red line on the horizon slowly brightens. The camera creeps forward and zooms slowly toward the gap. They hold still, waiting.",
'Light in his eyes':"The strip of low sunlight across the boy's eyes slowly brightens and widens. He squints harder against it but does not look away; a tear spills and runs down through the dirt on his cheek. His breath steams. Smoke drifts behind him. The camera pushes very slowly in until his eyes fill the frame.",
'SUNRISE':"The sun slowly climbs clear of the horizon beside the distant lone stone; its light spreads through the mist and smoke and creeps across the pale pillars. The crowd stands utterly still with their backs to us; a few slowly raise their arms. The hand-held camera edges forward between the shoulders, then zooms slowly toward the sun between the stones.",
'His family in the sun':"The barely risen sun, out of frame to the left, hits them: strong low orange-gold light rakes across the boy's face, his mother and little sister, and it slowly grows brighter and warmer through the shot. The boy stares into the light, breathing, his jaw working, eyes narrowed. Behind him his mother and sister gaze the same way. The hand on his shoulder tightens. Smoke drifts through the light and glows gold; birds cross the dark blue sky. The camera drifts gently and pushes in very slowly.",
'He takes it all in':"Seen from a small child's height, standing still inside the stone circle, facing the great central arch with the rising sun exactly in the middle of it. The colossal stones are solid, heavy and completely motionless: they never move, bend, tilt, slide or change shape. The framing stays centred and symmetrical for the whole shot. Only small things move: the sun slowly brightens, shafts of gold light spread through the drifting smoke and steaming breath, birds cross the sky, and the crowd with their backs to us slowly raise their arms and faces to the light. The hand-held camera barely moves: a gentle sway and a very slow push forward toward the sun. No fire, no flames.",
}
def req(url,d=None,method=None):
    r=urllib.request.Request(url,data=json.dumps(d).encode() if d is not None else None,headers={'Authorization':'Key '+K,'Content-Type':'application/json'},method=method)
    return json.load(urllib.request.urlopen(r,timeout=120))
def uri(n):
    t=f'{S}/kl_{n:02d}.jpg'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{B}/stills/l/shot{n:02d}.jpg','-vf','scale=1920:1080','-q:v','3',t],check=True)
    return 'data:image/jpeg;base64,'+base64.b64encode(open(t,'rb').read()).decode()
sf=S+'/kling_l_state.json'; st=json.load(open(sf)) if os.path.exists(sf) else {}
for x in L:
    assert x['title'] in M, x['title']; assert len(M[x['title']]+STYLE)<2500
for i in [int(a) for a in sys.argv[1:]] or range(1,len(L)+1):
    k=str(i); x=L[i-1]
    if k in st and st[k]['title']==x['title'] and st[k]['done'] in (False,True): continue
    p=M[x['title']]+STYLE; open(f'{OUT}/shot{i:02d}.txt','w').write(p)
    r=req('https://queue.fal.run/'+EP,{'prompt':p,'start_image_url':uri(i),'negative_prompt':NEG,'duration':str(max(3,min(15,x['seconds']))),'generate_audio':True})
    st[k]={'title':x['title'],'status_url':r['status_url'],'response_url':r['response_url'],'done':False}; json.dump(st,open(sf,'w')); print('submitted',i,flush=True)
while True:
    pend=[k for k in st if st[k]['done'] is False]
    if not pend: break
    for k in pend:
        try: s=req(st[k]['status_url'])['status']
        except Exception as e: print('status err',k,str(e)[:200],flush=True); continue
        if s=='COMPLETED':
            try: r=req(st[k]['response_url']); urllib.request.urlretrieve(r['video']['url'],f"{OUT}/shot{int(k):02d}.mp4"); st[k]['done']=True; print('done',k,flush=True)
            except Exception as e: print('result err',k,str(e)[:300],flush=True); st[k]['done']='error'
            json.dump(st,open(sf,'w'))
    time.sleep(20)
print('ALL DONE',{k:st[k]['done'] for k in st},flush=True)
