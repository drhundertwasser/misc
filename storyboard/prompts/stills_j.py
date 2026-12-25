# Shot list J: 21 shots in play order. The build is ONE simple process shown step by step from the boy's eyes:
# he arrives -> looks up the tower -> the signal -> the rope -> the levers -> the gap closes -> it seats -> silence -> father points -> sunrise -> reactions.
# Each entry: (seconds, title, source). source = ('i', old_number) reuses a still from stills/i, or ('new', cast, prompt).
import json,os,sys,shutil,urllib.request,concurrent.futures as cf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import stills_h as H, stills_i as I
NIGHT,DAWN,RAW,EFFORT,NOSTONE,HUSH=H.NIGHT,H.DAWN,H.RAW,H.EFFORT,H.NOSTONE,I.HUSH
OUT='/home/user/misc/storyboard/stills/j'; os.makedirs(OUT,exist_ok=True)
SITE="THE WORK (the same in every shot): two colossal rough grey stone pillars stand side by side, each as tall as four men. Against them rises a tower of stacked criss-crossed tree trunks, built up level with the pillar tops. On top of the tower lies ONE gigantic stone beam, which men are levering sideways, a hand's width at a time, onto the two pillar tops. The beam is never on the ground and never floats: its weight is on the logs. "
L=[
(6,'Father wakes him',('i',1)),
(7,'The boy wakes',('new',['boy'],NIGHT+"SHOT: extreme close-up. The face of a small CHILD, the 8-year-old boy from the reference image (round soft child's cheeks, small nose, smooth unlined skin under the dirt, NO wrinkles, not an adult), fills the frame from hairline to chin, lying on his side on a fur, eyes just opening and flinching. Between us and him, right against the lens, the ragged out-of-focus flames of a torch lick up across the lower third and one edge of the frame, with sparks and black smoke; we see his face THROUGH the fire and heat shimmer. The light on him is ugly and real: only a narrow slice of him is lit, one cheek, the tip of his nose and one eyelid, hot orange and overexposed; at least two thirds of his face, his other eye, his forehead and his hair are lost in pure BLACK shadow, with flickering uneven shadow. No even light, no soft light. Pitch-black hut behind."+NOSTONE)),
(7,'Out the door after his father',('i',3)),
(10,'The village wakes',('i',4)),
(7,'The boy walks',('new',['boy'],NIGHT+RAW+"SHOT: hand-held, right down in the wet grass at ankle height, moving backwards just ahead of the small boy, tilted steeply UP. His muddy grass-stuffed shoes and hide leggings stride huge and blurred at the bottom of the frame; far above, his small face is tipped down, lit from one side only by a torch somebody carries beside him, the other side black. Sparks stream sideways off the torch across a sky full of stars. Tall dark legs of adults pass on both sides. Flying mud and grass seed."+NOSTONE)),
(10,'River of torches',('i',6)),
(5,'He hears it',('i',8)),
(9,'Black shapes',('i',9)),
(10,'He looks up',('new',[],NIGHT+RAW+EFFORT+"SHOT: a view pointing VERTICALLY UP at the night sky, hand-held, from a small child standing with his back against the foot of a tower. The whole frame is one thing: a sheer wall of stacked criss-crossed tree trunks lashed with twisted hide rope, running from the bottom edge of the frame up and away to a vanishing point high above, like looking up a cliff. At the very top, tiny and far away, the dark square end of ONE enormous stone block sticks out over the edge of the logs, a scrap of it dull orange from a torch; two tiny men lean over beside it. Stars, sparks and smoke fill the rest of the sky. No pillars, no standing stones, no doorway shape visible: only the timber wall, the block's end and the sky. Mud dripping from the logs, a dark shoulder at one edge.")),
(6,'The signal',('new',['master'],NIGHT+RAW+EFFORT+"SHOT: the boy's own eyes, hand-held, from a small child's height looking steeply UP at the master builder, close. He stands with his head thrown back, staring up into the dark above, his notched wooden measuring rod thrust straight up at arm's length as a signal, mouth wide open shouting, neck corded, breath steaming. One torch lights him hard from below and one side; the rest black. Behind him the dark criss-crossed logs of a tower climb out of frame.")),
(7,'The rope',('new',[],NIGHT+RAW+EFFORT+"SHOT: the boy's own eyes, hand-held, looking along a thick rope of twisted hide that he is gripping: his two small dirty child's hands on the rope at the bottom of the frame, big cracked adult hands gripping it in front of and beside his. The rope runs away from us, taut and quivering, rising steeply up into the black sky toward something huge above. Ahead, the bent straining backs of men and women hauling on it, heels dug into churned mud, one torch flaring at the frame edge. Steam rising off them.")),
(7,'The levers',('new',[],NIGHT+RAW+EFFORT+"SHOT: a view pointing VERTICALLY DOWN, hand-held, from someone standing on top of a high tower of stacked tree trunks, looking past their own muddy grass-stuffed shoes on the top logs. Right below, close: three men crouch on the logs throwing their whole weight onto thick tree-trunk levers jammed under the rough edge of a gigantic stone block that fills one side of the frame; their upturned faces are twisted with effort, soaked in sweat, lit by one torch. Beyond the edge of the logs the tower falls away into blackness, and very far down a scatter of tiny torch flames and tiny upturned faces. Vertigo. We see only the block's edge, the logs, the men and the drop: no pillars, no doorway shape.")),
(7,'The gap closes',('i',17)),
(6,'It seats',('new',['boy'],NIGHT+RAW+"SHOT: hand-held, looking straight DOWN from above onto the small boy's upturned face, close. He stares up, mouth open. Stone dust, grit and chips of chalk rain down through the torchlight onto him like snow, on his lashes, in his matted hair, on his lips; he flinches, one eye screwing shut. One torch from the side: half his face hot orange, half black. Around him only dark shoulders. A thick tremor of blur in the frame as if the ground shook."+NOSTONE)),
(12,'The hush',('new',[],HUSH+RAW+"SHOT: the boy's own eyes, hand-held, from the ground looking steeply UP. Black against the deep blue paling sky: two colossal pillars now carrying the gigantic stone beam across their tops, finished, and beside them the log tower. On top, the tiny black figures of the men are slumped on the logs, motionless, levers dropped, steam rising off their bodies into the cold; ropes hang slack. Nobody moves. At the bottom edge, the backs of a few heads, all turned upward. One guttering torch. No sun yet.")),
(8,'Father points',('i',21)),
(15,'SUNRISE',('new',[],DAWN+RAW+"SHOT: the boy's own eyes, hand-held from a small child's height deep in a packed crowd, tilted, off-centre. EVERY person has their BACK to us and faces away toward the light: we see only the backs of matted heads, hide-coated shoulders and raised arms, black and out of focus, crowding the bottom and the whole left side of the frame. No faces. Through a gap between them: two colossal pillars of freshly worked PALE stone carrying their new stone beam, cut off by the top of the frame, with the rough log tower still standing against one pillar and ropes hanging. Between the pillars, far off on the horizon, one lone leaning stone, tall and dark and clear, and tight against its side the red-gold rim of the SUN just breaking over the land: a hard low blade of light that flares and smears across the frame and turns the drifting torch smoke and steaming breath into sheets of gold. Sky still dark blue above. Not symmetrical, not a postcard.")),
(11,'Light in his eyes',('i',23)),
(8,'The master builder weeps',('i',24)),
(7,'His family in the sun',('i',25)),
(15,'The whole circle',('i',26)),
]
def run(n):
    d,title,src=L[n-1]
    if src[0]=='i':
        for e in ('jpg','txt'): shutil.copy(f'{I.OUT}/shot{src[1]:02d}.{e}',f'{OUT}/shot{n:02d}.{e}')
        return n,'copied'
    c,p=src[1],src[2]; size={'width':2560,'height':1440}; err=''
    if c: p+="\nCAST (essential): "+"; ".join(f"reference image {k+1} is {H.NAME[x]}" for k,x in enumerate(c))+". Keep each face, hair, age and wrinkles exactly; only pose, framing, lighting and setting change. Each appears once only; do not reuse their faces or clothes on anyone else."
    open(f'{OUT}/shot{n:02d}.txt','w').write(p)
    for t in range(3):
        try:
            if c: r=H.post('bytedance/seedream/v5.5/edit',{'prompt':p,'image_urls':[H.REF[x] for x in c],'image_size':size,'num_images':1,'output_format':'jpeg'})
            else: r=H.post('bytedance/seedream/v5.5/text-to-image',{'prompt':p,'image_size':size,'num_images':1,'output_format':'jpeg'})
            urllib.request.urlretrieve(r['images'][0]['url'],f'{OUT}/shot{n:02d}.jpg'); return n,'new'
        except Exception as e: err=str(e)[:200]
    return n,'ERR '+err
if __name__=='__main__':
    assert sum(x[0] for x in L)==180, sum(x[0] for x in L)
    ids=[int(a) for a in sys.argv[1:]] or range(1,len(L)+1)
    with cf.ThreadPoolExecutor(8) as ex:
        for n,s in ex.map(run,ids): print(n,s,flush=True)
    json.dump([{'n':i+1,'seconds':x[0],'title':x[1]} for i,x in enumerate(L)],open(f'{OUT}/shotlist.json','w'),indent=1)
