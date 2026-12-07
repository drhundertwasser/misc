# Kling v3 Pro image-to-video for shot list L. Start frame = stills/l/shotNN.jpg. Clips -> clips/kling_l/shotNN.mp4.
# Usage: python3 run_kling_l.py [shot numbers]   (state file lets it resume without resubmitting)
import json,os,sys,time,base64,subprocess,urllib.request
K=os.environ['FAL_KEY']; B='/home/user/misc/storyboard'; S='/tmp/claude-0/s/493982551386/scratchpad'
OUT=B+'/clips/kling_l'; os.makedirs(OUT,exist_ok=True)
EP='fal-ai/kling-video/v3/pro/image-to-video'
L=json.load(open(B+'/stills/l/shotlist.json'))
STYLE=(" STYLE: raw hand-held documentary footage on grainy 16mm, the camera shakes, breathes and drifts, never locked off. Real-time natural motion, no slow motion. "
"Neolithic Britain 2500 BC. Thick woodsmoke, sparks, wind in hair and flames, steaming breath in the cold. People are weathered, grave and unsmiling, exhausted but driven, in awe and fear of their gods; nobody looks at the camera; nobody speaks. Crowds are hushed and reverent: no shouting, no chatter, no cheering, no grunting. Faces stay exactly as in the first frame. "
"SOUND: natural only: wind, crackling fire, footsteps in wet grass, breathing, distant birds. No music, no voices, no speech.")
NEG="shouting, crowd chatter, cheering, moving stones, warping, bending or collapsing architecture, spinning camera, fast camera move, flames, smiling, laughing, talking, music, text, subtitles, logo, slow motion, modern objects, metal, electric light, face morphing, extra limbs, extra fingers, cartoon, smooth gimbal move, floodlight"
M={
'The boy wakes':"The flames in the foreground lick and flicker and spit sparks. Through them the small boy's eyes open slowly; he flinches from the heat, blinks, and lifts his head off the fur, looking up at someone above the camera. The hand-held camera pushes slowly in through the fire toward his face. Torchlight flickers unevenly; most of him stays in black shadow.",
'Out the door after his father':"Seen through the boy's eyes: we hurry out through the low doorway and run lightly across the wet grass to the father, who waits with his torch raised. He looks exactly as in the first frame for the whole shot: lank, matted dark grey-brown hair and a full grizzled beard, lean, grave, unsmiling. A small boy's hand reaches up and takes his big free hand; his fingers close around it. He gives one grave nod, turns, and walks on into the dark with the boy close at his side, the camera bobbing with quick steps. Sure-footed: nobody stumbles or falls. Other small torches drift the same way across the dark. Sound: quick light footsteps in grass, the torch fluttering, wind.",
'The village sets off':"The small boy and his father walk hand in hand away from us down the path, and the hand-held camera follows close behind them. Ahead, the whole village is setting off together: neighbours step out of the dark hut doorways with torches and fall into one line, everyone walking the same way, away from us, into the night. A man lights his torch from a neighbour's as they walk. Nobody stands still, nobody turns back, nobody wanders. They are hushed and purposeful. Sound: many soft footsteps in mud, torches fluttering, wind; no voices.",
'The boy walks':"The camera travels backwards low in the wet grass just ahead of the boy as he walks steadily toward us, his feet landing close to the lens. Tall adult legs stride past on both sides. Sparks stream sideways off the torch. The camera slowly tilts up from his feet to his face, which looks ahead into the dark, lit on one side only.",
'His mother and sister':"Seen through the boy's eyes, walking just behind his mother. She trudges on, glances back down at us once, then turns forward again. The sleeping toddler's head rocks on her shoulder with each step. Hair and sparks blow in the wind. The camera makes a quick rough zoom in to the sleeping child's face.",
'On his fathers shoulders':"We sway forward high above the crowd, riding on a man's shoulders, rocking with his steps. The boy's head in front of us turns slowly left and right, taking it in. Thousands of torches bob and flow ahead across the black plain, smoke streaming flat in the wind. The camera slowly zooms toward the far point where the line of fire vanishes.",
'He senses it':"The boy stops walking. People keep pushing past him, their dark shoulders crossing the frame. He slowly lifts his chin and looks up at something ahead and above, eyes widening, lips parting, breath steaming. Torchlight flickers across half his face. The camera pushes slowly in on his eyes.",
'Black shapes':"The crowd, backs to us, slows and stops dead. Heads tip back one after another. The hand-held camera tilts slowly up from the torchlit backs of the crowd to the black silhouettes of the standing stones against the stars. The stones stay completely unlit, flat black and motionless, visible only because they block the stars; no light ever falls on them. Everyone is an ordinary human height. Torches waver in the wind; thin smoke drifts. Sound: soft footsteps stopping, torches fluttering, wind; hushed, no voices.",
'The torches go out':"At the very start of the shot, within the first second, every person in the row plunges their burning torch head-first deep into the black water at exactly the same instant, in one single shared movement, and holds it under. All the flames are drowned together. The light is gone at once: the people and the water drop into near-total darkness and stay dark for the whole rest of the shot. Thick grey smoke and steam rise slowly from the water and drift across the dark, motionless shapes of the people. Above them the night sky full of stars and the black silhouettes of the standing stones remain, unchanged and unlit. No flame, ember or glow remains; nothing relights; nobody moves or makes a sound. The camera is almost still and tilts very slowly up toward the stars. Sound: one single loud hiss, then deep silence and faint wind.",
'Cold stone':"The small hand is already resting flat on the dry rough stone and stays exactly where it is for the whole shot: it does not slide, wipe, rub or lift. Only the fingertips press and relax very slightly. The stone is dry, matt and unchanging: no water, no wet marks, no streaks, no smearing, nothing appears on it. A faint cloud of breath drifts across and fades. The camera drifts very slowly, a slight hand-held breathing; the faint blue light grows a little. Sound: hushed silence, faint wind, one slow breath.",
'Father points':"The kneeling father slowly raises his arm and points out through the gap between the two great stones. The boy's head turns to follow his arm. Mist drifts across the ground. The thin red line on the horizon slowly brightens. The camera creeps forward and zooms slowly toward the gap. They hold still, waiting.",
'Light in his eyes':"The boy stares straight ahead into the light without moving his head. The strip of sunlight across his eyes stays exactly where it is, steady and unchanged in shape and position for the whole shot. He squints slightly but does not look away; his eyes slowly fill and one tear spills down through the dirt on his cheek. His breath steams. Thin smoke drifts behind him. Nobody raises an arm. The camera is almost still, pushing in very slowly. Sound: hushed silence, a faint breath, wind, the first distant birds.",
'SUNRISE':"The sun slowly climbs clear of the horizon beside the distant lone stone, seen through the stone doorway; its light spreads through the mist and smoke and creeps onto the pale stones. The crowd stands utterly still with their backs to us, hushed. The stones are solid and motionless and keep their modest real size. The hand-held camera edges very slowly forward between the shoulders. No fire, no flames, nobody throws their arms wide. Sound: wind, a few birds, hushed awe; no voices.",
'His family in the sun':"The barely risen sun, out of frame to the left, hits them: strong low orange-gold light rakes across the boy's face, his mother and little sister, and it slowly grows brighter and warmer through the shot. The boy stares into the light, breathing, his jaw working, eyes narrowed. Behind him his mother and sister gaze the same way. The hand on his shoulder tightens. Smoke drifts through the light and glows gold; birds cross the dark blue sky. The camera drifts gently and pushes in very slowly.",
'He takes it all in':"Seen from a small child's height at the back of a hushed crowd inside the stone circle, facing the central stone doorway with the rising sun exactly in the middle of it. The camera is almost still: it drifts backward only a hand's width over the whole shot, barely noticeable; the framing stays centred and symmetrical and the crowd stays the same size in frame. The stones are only about twice the height of the people, solid, heavy and completely motionless: they never grow, move, bend, tilt or change shape. Everyone in the crowd is the same ordinary human height. Only small things move: the sun slowly brightens, shafts of gold spread through drifting smoke and breath, a few birds cross the sky, and the crowd with their backs to us slowly raise their arms to the light. No fire, no flames. Sound: wind, birds, a hushed crowd breathing in awe, slowly swelling; no talking, no shouting.",
'His father':"A held close-up of the father's face in the first low sunlight, looking away into the light. For the first half of the shot he is grave and completely still, mouth closed and level, only his eyes moving and his breath steaming. Then, very slowly and only slightly, the corners of his mouth begin to lift and the lines around his eyes soften: the very beginning of a faint, closed-mouth smile, barely there, held to the end. He does not grin, laugh, speak or show teeth. The orange light on his face warms slightly; smoke drifts behind him. The camera is almost still, with a very slow push in. Sound: wind, distant birds, one long breath out.",
}
def req(url,d=None,method=None):
    r=urllib.request.Request(url,data=json.dumps(d).encode() if d is not None else None,headers={'Authorization':'Key '+K,'Content-Type':'application/json'},method=method)
    return json.load(urllib.request.urlopen(r,timeout=120))
START={}   # start frame differs from the still: no sunlight yet
ENDF=set()                                # the still itself is used as the END frame
def uri(n,path=None):
    t=f'{S}/kl_{n:02d}_{1 if path else 0}.jpg'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',path or f'{B}/stills/l/shot{n:02d}.jpg','-vf','scale=1920:1080','-q:v','3',t],check=True)
    return 'data:image/jpeg;base64,'+base64.b64encode(open(t,'rb').read()).decode()
sf=S+'/kling_l_state.json'; st=json.load(open(sf)) if os.path.exists(sf) else {}
for x in L:
    assert x['title'] in M, x['title']; assert len(M[x['title']]+STYLE)<2500
for i in [int(a) for a in sys.argv[1:]] or range(1,len(L)+1):
    k=str(i); x=L[i-1]
    if k in st and st[k]['title']==x['title'] and st[k]['done'] in (False,True): continue
    p=M[x['title']]+STYLE; open(f'{OUT}/shot{i:02d}.txt','w').write(p)
    d={'prompt':p,'start_image_url':uri(i,START.get(x['title'])),'negative_prompt':NEG,'duration':str(max(3,min(15,x['seconds']))),'generate_audio':True}
    if x['title'] in ENDF: d['end_image_url']=uri(i)
    r=req('https://queue.fal.run/'+EP,d)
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
