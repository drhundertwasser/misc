import json,time,urllib.request,os,sys
K=os.environ.get('FAL_KEY','');S='/tmp/claude-0/s/493982551386/scratchpad';OUT='/home/user/misc/storyboard/clips/kling'
EP='fal-ai/kling-video/v3/pro/text-to-video'
shots=json.load(open(S+'/shots.json'))
STYLE="""Raw documentary footage on grainy 1970s 16mm film, handheld, available light only. LIGHT: only hand-held torches (the sun at the end). Torchlight dies within 3 metres: most of the frame is black, small islands of flickering firelight on the nearest faces and hands, stones dark masses. No floodlight, no fill, no sky glow. Underexposed, grainy, blown flames. ATMOSPHERE everywhere: thick woodsmoke billowing, wind whipping hair and flames sideways, sparks, dust, ash, mud spattered on skin and clothes. Torches are bundles of bound sticks.
TONE: reverent, tender, awe-inspiring. The whole film is a journey from darkness into light, ending in joy and catharsis. Nothing menacing.
WORLD: Neolithic Britain about 2500 BC, Salisbury Plain, the night before the summer solstice sunrise. A real community of families: women, men, children and elders together.
PEOPLE: Neolithic Britons, tough, grave, never smiling; battered asymmetrical faces, scars, bad teeth, grime. All dark hair, brown eyes, weathered olive-tan skin, lank matted greasy hair. FATHER: gaunt, grey-streaked beard, scarred lip. MOTHER: wiry, crooked nose, burn-scarred neck. BOY 10: filthy, scabbed cheek, hacked hair. SISTER: toddler, wild fair hair. MASTER BUILDER: wiry, 55, grey hair tied back, notched measuring rod, grass cape. CLOTHES: sewn hide-panel coats, smoke-darkened, hide leggings, grass capes.
ATMOSPHERE (always): volumetric light. Torch smoke and haze catch the light in visible shafts and halos; low mist over the grass; wind moving hair, cloaks, grass and flames; drifting dust, ash and sparks; wet mud and dew underfoot; birds at dawn.
Horizon never centred."""
NEG="smiling, grinning, white eyes, milky eyes, ragged rags, fur costume, loincloth, floodlights, evenly lit background, fill light, soft even lighting, studio lighting, beauty lighting, rim light, glossy, polished, commercial look, HDR, eye-level shot, flat medium shot, straight-on angle, actor, model, handsome, beautiful, glamour, makeup, perfect skin, perfect teeth, clean hair, styled hair, clean new clothes, speech, talking, dialogue, voices, words, whispering, singing, music, narration, body paint, face paint, tattoos, chalk on skin, war paint, blood, weapons, violence, menace, horror, angry faces, lanterns, metal, modern objects, text, subtitles, watermark, black and white, cartoon, CGI, tilted horizon, blur, distortion, low quality"
SOUND={12:'Wind over the plain, the soft footsteps of many people on grass.',17:'Wind and the hush of the crowd.',24:'Wind and a single skylark; the crowd silent.',26:'Wind, a soft collective breath from the crowd, then silence.'}
O={
1:dict(w='The father',fe='Quiet, reverent anticipation. Today is the most important day of the year.',sz="Extreme close-up: the father's face fills the frame, forehead to chin, slightly off-centre",lens='85mm, nearly still, a gentle slow push in',a="Total black for the first second. Then a lit torch rises gently into frame from the left, and its warm light reveals the father's face. His eyes are steady, grave and full of purpose. The torch is the only light.",s='Silence, then the soft crackle of the torch flame.'),
2:dict(w='The father',fe='Tenderness. Everyone he loves, asleep in the warm dark.',sz='Inside the round thatched hut',a='Warm torchlight spreads slowly across the dark interior of the round hut: thatched roof beams, and on furs on the floor the mother, the little sister and the boy asleep, curled together. Peaceful.',s='Soft crackle of the torch, the family breathing in sleep, wind outside.'),
3:dict(a="He looks down at his sleeping boy in the foreground. The mother and little sister sleep softly behind. Warm firelight drifts across the boy's face. His eyes open and see his father; he is not afraid."),
4:dict(sz='Low angle from the boy, inside the dark hut by the doorway',fe='Excitement and a little nervousness about the adventure ahead.',a='The father stands by the hut doorway, torch raised, and beckons calmly to his son. The mother lifts the sleepy little sister.'),
7:dict(w='A hauler',a="Hands on a thick rope, pulling together with others, men and women side by side. Rope fibres strain, wet with dew, in warm torchlight."),
8:dict(w='A mason',a="Her hands swing a rounded hammerstone against the top of a great grey standing stone; chips fly in the torchlight. Careful, devoted work."),
9:dict(a="Bare feet planted in white chalk mud beside other workers' feet, men and women heaving together on a long timber lever that bends overhead."),
11:dict(fe='Wonder and belonging.',a='Doorways open as families step out of round thatched huts carrying torches: mothers, grandparents, children. Grave weathered faces turn to look at him. A dog trots across frame.',s='The village waking. Shuffling feet, a baby fussing, a dog, the crackle of torches.'),
12:dict(a="The camera rises gently from the boy and his family into the sky above the plain: a long river of torches, hundreds of families, winding across the dark land toward the horizon."),
14:dict(a='Deep night before dawn, lit only by torches. Over his shoulder: his arm and wooden staff aim at the distant Heel Stone, tiny and dark under the stars far across the plain. His lips move silently as he counts. Torch smoke drifts across the frame.'),
15:dict(fe='A moment of fright melting into safety.',a="He stumbles and sits down in the grass. Legs and torches pass around him under the stars, then his father's hand and his mother's hand reach down together and lift him up."),
16:dict(fe='Curiosity turning to awe. Something wonderful is ahead.'),
17:dict(a="Between the shoulders of the crowd: the great stone circle, black against a sky thick with stars, ringed by hundreds of torches held by families. A thin band of pale dawn on the eastern horizon."),
18:dict(sz='Low angle inside the stone circle, the boy looking straight up between two giant uprights at the night sky',a="Night. He slips between people into the circle and looks straight up: the giant stone trilithons tower over him, stars in the gaps, lit from below by wooden torches."),
19:dict(a="The great stone lintel settles its last few inches onto the upright. Many hands, men and women, ease the ropes."),
20:dict(fe='Awe.',a="The lintel settles home with a deep stone sound. A soft cloud of golden dust drifts down through the torchlight onto the crowd. Faces look up in wonder."),
21:dict(fe='Love and protection.',a="In full warm colour: the mother holds her daughter close against her chest and puts her arm around her son. They look up together, calm.",s='The deep echo fades. Dust settles. Breathing.'),
22:dict(a="The father kneels beside his son and points, without a word, between two great uprights. Far beyond, small and dark against the brightening dawn, stands the single Heel Stone."),
23:dict(fe='Love and pride.',a="The boy's face, full of wonder, cool blue dawn light on his cheek, eyes fixed on the horizon."),
24:dict(sz='The view of the gods: the sun rising beside the single Heel Stone, horizon in the lowest fifth of the frame',lens='Very long telephoto lens, locked off on a tripod, absolutely still',a="Stillness. A huge golden sun disc breaks the horizon just beside the tall dark Heel Stone, enormous through the long lens. Tiny silhouettes of the crowd along the horizon. The sky turns from blue to gold."),
25:dict(a="A band of golden sunlight sweeps across the grass, climbs his body and falls across his eyes. His pupils shrink. A tear forms. He breathes in, overwhelmed with joy."),
26:dict(sz='The view of the sun: rising up and away above the stone circle at sunrise',lens='35mm anamorphic, a smooth crane rising up and back',a="Full golden sunrise: warm sunlight floods the stone circle and hundreds of upturned faces, women, men, children and elders, all lit gold, some with tears of joy, all facing east. The father holds the boy; the mother holds the girl. The sky is bright gold and blue. It is morning: no moon, no night, no torches needed."),
}
CAM={
1:"Camera below the father's chin, tilted UP at his face; 85mm portrait lens; his face fills the frame from below",
2:"Camera high up in the roof beams of the hut, looking steeply DOWN on the sleeping family; 18mm wide lens",
3:"Camera at the father's eye line as he crouches, looking steeply DOWN at the boy's face in the foreground; 32mm lens",
4:"Camera on the floor at the boy's eye level as he lies down, looking steeply UP at the father towering in the doorway; 16mm ultra-wide lens, the thatch converging above",
5:"Camera low at a child's height behind the boy in the doorway, horizon very low in frame, enormous starry sky filling the upper two thirds; 24mm wide lens",
6:"Camera very low at a small child's height, looking UP at the mother's hand gripping hers and the brother's face above against the stars; 35mm lens",
7:"Camera low and very close, looking UP along the straining rope past the fists toward torchlight; 100mm macro lens, shallow focus",
8:"Camera low beside the great stone looking UP past its rough surface as the hammerstone comes down; 28mm wide lens",
9:"Camera high, looking straight DOWN at bare feet sliding in white chalk mud, the bending timber lever cutting across the top of frame; 35mm lens",
10:"Long telephoto lens 300mm, heavily compressed: the distant Heel Stone and three torches pulled close, heat shimmer; camera low near the grass, horizon in the lowest quarter of frame",
11:"Camera low at a 10-year-old's height, 21mm wide lens: adults and doorways loom ABOVE him, looking UP at faces and torches",
12:"Camera very high in the sky, crane rising, looking DOWN on a winding river of torches across the dark plain; 24mm wide lens, horizon at the very top of frame",
13:"Camera directly ABOVE the joint looking DOWN on the stone knob as the lintel's hole descends to meet it; 100mm macro lens",
14:"Over-the-shoulder from slightly below, long 135mm telephoto lens, the distant Heel Stone compressed and large; horizon low in frame",
15:"Camera lying on the ground looking straight UP: legs, torches and stars pass overhead, then two hands reach down into frame; 14mm ultra-wide lens",
16:"Camera slightly BELOW the boy's face looking up at him, long 135mm telephoto lens, out-of-focus torches as huge glowing discs behind him",
17:"Camera low behind the dark shoulders of the crowd, looking UP at the stone circle black against the stars; 50mm lens, horizon low",
18:"Camera on the ground looking straight UP between two towering uprights and their lintel into the stars; 14mm ultra-wide lens, extreme converging verticals",
19:"Camera high on the timber scaffold looking DOWN at hands on ropes and the lintel settling its last inches; 50mm lens",
20:"Camera at ground level looking steeply UP as the lintel lands overhead and golden dust falls toward the lens; 18mm wide lens",
21:"Camera at the mother's eye line looking DOWN at the children held against her; 50mm lens",
22:"Over the father's shoulder, long 200mm telephoto lens: the distant Heel Stone between two uprights, compressed and looming; horizon low",
23:"Camera ABOVE the boy looking DOWN at his upturned face; 100mm lens, shallow focus",
24:"Very long 600mm telephoto lens from far away, locked off, horizon in the lowest fifth of frame: the enormous sun disc beside the Heel Stone",
25:"Camera close and slightly BELOW his eyes; 100mm macro lens; extreme close-up of the eyes only",
26:"Crane rising high above the stone circle looking DOWN at hundreds of upturned faces lit gold; 24mm wide lens",
}
CAM9={
1:"Seen from just below his chin, very close, 24mm. MOVE: the torch swings in from the left; the view rises slowly up toward his face, like looking up at an idol.",
2:"Looking straight down from the smoke hole at the peak of the hut. MOVE: a slow descent toward the family asleep in a ring in one pool of torchlight.",
3:"Worm's-eye from the boy's pillow, 14mm, his closed eye huge in foreground. MOVE: tiny breathing sway; focus pulls up to the father towering above with the torch.",
4:"Fisheye on the dirt floor looking up through the low doorway. MOVE: slow push along the floor toward the doorway as the father, a giant silhouette against the stars, beckons.",
5:"12mm at a child's height in the doorway. MOVE: handheld step forward over the threshold; the sky opens enormous, horizon in the bottom eighth, one tiny torch far ahead.",
6:"Ankle height of a 5-year-old girl, 16mm. MOVE: walking and bouncing with her small muddy feet through wet grass, the mother's hand and cloak above.",
7:"Low on the ground at a taut rope looking along it up to the lintel on the log crib. MOVE: judders and jerks with each heave of the hauling line.",
8:"Macro on the rough grey stone surface. MOVE: slow slide across the crystalline texture; jolts on each impact as a round hammerstone pounds in from above, chips flying.",
9:"Straight down from above onto the top of the log crib. MOVE: slow rotation over braced muddy feet and a lever jammed under the lintel's edge, the drop below.",
10:"1200mm telephoto through the heat of two torch flames at the distant Heel Stone. MOVE: a slow creep forward; heat shimmer makes the stone waver.",
11:"16mm at a child's height. MOVE: handheld pushing forward through the village lane as weathered faces lean down into frame, a hand touches his head.",
12:"High above the plain looking down on a winding river of torches. MOVE: rising higher and higher, slowly tilting down.",
13:"Right at the top of an upright, the stone knob in foreground. MOVE: slow creep in as the lintel, its hollow socket carved in its UNDERSIDE, slides across from the crib toward the knob.",
14:"Over the master builder's dark shoulder from slightly below, 135mm. MOVE: handheld drift around his shoulder toward the distant Heel Stone his staff points at.",
15:"Fisheye on the ground looking straight up. MOVE: spinning as he falls; legs and torches stride overhead against the stars, then two hands reach down.",
16:"800mm telephoto from deep in the crowd. MOVE: slow push in, isolating the boy's sharp face between huge blurred dark heads.",
17:"Child's height between two dark backs. MOVE: creeping forward; the keyhole gap widens to reveal the whole stone circle ringed by torches under the stars.",
18:"On the ground looking straight up between two giant uprights and their lintel. MOVE: slow rotation; the stones lean in from every edge, stars in the gap.",
19:"On top of the log crib. MOVE: tracking along the length of the lintel as crews lever it off the crib onto the uprights.",
20:"From the ground at the foot of the uprights, 18mm. MOVE: fast tilt up as the lintel settles; a shudder; gold dust falls toward the lens.",
21:"High above the mother, 35mm. MOVE: slow crane down toward her as she wraps her children tight, faces turned up.",
22:"1000mm telephoto. MOVE: focus pulls from the father's huge blurred pointing hand to the Heel Stone between two uprights; a slow push.",
23:"Directly above the boy's upturned face, 50mm. MOVE: slow push down toward his eyes; blue dawn light on one cheek.",
24:"2000mm telephoto from far away. MOVE: an almost imperceptible push in as the gigantic sun rises beside the Heel Stone.",
25:"100mm macro on the boy's eyes. MOVE: slow drift as a blade of golden sunlight crosses his eyes; pupils contract.",
26:"High above the circle at sunrise. MOVE: rising up and back, accelerating, revealing hundreds of upturned faces lit gold, long shadows.",
}
CAM=CAM9
ADD={7: 'A line of men and women haul on a thick rope running up to the lintel. A log crib (square tower of stacked oak logs) stands beside two uprights, built to their tops; the lintel rests on the crib.', 9: "Bare feet braced on the crib logs, a long lever under the lintel's edge, heaving it sideways. A log crib (square tower of stacked oak logs) stands beside two uprights, built to their tops; the lintel rests on the crib.", 13: 'The lintel slides sideways off the crib; its socket, carved in its underside, comes to rest over the rounded knob on top of the upright. A log crib (square tower of stacked oak logs) stands beside two uprights, built to their tops; the lintel rests on the crib.', 19: 'Crews on the crib lever the lintel the last inches off the crib onto the uprights; ropes run taut to hauling teams below. A log crib (square tower of stacked oak logs) stands beside two uprights, built to their tops; the lintel rests on the crib.', 20: 'The lintel settles onto the uprights beside the crib with a deep thud; stone dust falls gold through the torchlight; faces look up in awe.'}
def prompt(i,x):
    x=dict(x);x.update(O.get(i,{}))
    if i in ADD: x['a']=ADD[i]
    cam=x['lens']
    kind='Smooth crane move.' if (x['mv']=='up' or 'rane' in cam) else ('Locked-off camera, absolutely still.' if 'locked off' in cam.lower() else '')
    return f"""VIEWPOINT (most important): {CAM[i]}. The camera is always moving. Never eye level, never flat.
{STYLE}
SHOT {i} of 26. WHOSE SHOT: {x['w']}. FEELING: {x['fe']}
FRAMING: {x['sz']}. LENS AND MOVE: {cam}. {kind}
ACTION: {x['a']}
SOUND: {SOUND.get(i,x['s'])} Ambient natural sound only: wind, crackling torches, footsteps in mud and grass, birds once dawn comes. Nobody speaks. No music."""
def req(url,data=None):
    r=urllib.request.Request(url,data=json.dumps(data).encode() if data is not None else None,headers={'Authorization':'Key '+K,'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(r,timeout=120))
sf=S+'/kling_state9.json';st=json.load(open(sf)) if os.path.exists(sf) else {}
GO='--go' in sys.argv
for i in [int(a) for a in sys.argv[1:] if a!='--go'] or range(1,27):
    if not GO:
        p=prompt(i,shots[i-1]);open(f'{S}/k9_{i:02d}.txt','w').write(p);print(i,len(p));continue
    k=str(i)
    if k in st: continue
    x=shots[i-1];p=prompt(i,x);open(f'{S}/k{i:02d}.txt','w').write(p)
    r=req('https://queue.fal.run/'+EP,{'prompt':p,'negative_prompt':NEG,'duration':str(max(3,min(15,x['d']))),'aspect_ratio':'16:9','generate_audio':True})
    st[k]={'status_url':r['status_url'],'response_url':r['response_url'],'done':False};json.dump(st,open(sf,'w'));print('submitted',i,flush=True)
if not GO: sys.exit(0)
while True:
    pend=[k for k in st if st[k]['done'] is False]
    if not pend:break
    for k in pend:
        try:s=req(st[k]['status_url'])['status']
        except Exception as e:print('status err',k,str(e)[:200],flush=True);continue
        if s=='COMPLETED':
            try:r=req(st[k]['response_url']);urllib.request.urlretrieve(r['video']['url'],f"{OUT}/shot{int(k):02d}g.mp4");st[k]['done']=True;print('done',k,flush=True)
            except Exception as e:print('result err',k,str(e)[:300],flush=True);st[k]['done']='error'
            json.dump(st,open(sf,'w'))
    time.sleep(20)
print('ALL DONE',flush=True)
