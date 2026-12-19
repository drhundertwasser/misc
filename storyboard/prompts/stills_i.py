# Shot list I: 26 shots in play order, renumbered 1-26. The boy's point of view throughout; only the last shot leaves human eye level.
# Each entry: (seconds, title, source). source = ('h', old_id) reuses a still from stills/h, or ('new', cast, prompt).
import json,os,sys,shutil,urllib.request,concurrent.futures as cf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import stills_h as H
NIGHT,DAWN,RAW,EFFORT,NOSTONE=H.NIGHT,H.DAWN,H.RAW,H.EFFORT,H.NOSTONE
OUT='/home/user/misc/storyboard/stills/i'; S=H.S
HUSH="""One single 16:9 frame of raw documentary film, grainy 1970s 16mm, underexposed, no text, no equipment visible. Neolithic Britain, 2500 BC, the last dark minutes before midsummer dawn: sky deep blue-black with a faint paling in the east.
LIGHT: a few hand-held stick-bundle torches burning low and guttering, weak; everything else in cold blue gloom. No fill light.
AIR: bitter cold, breath and sweat steaming, thin smoke, ground mist, wind dropped.
PEOPLE: weathered, deeply lined, grimy, grave and unsmiling; lank matted hair; coats of sewn hide panels, hide leggings. Anyone not named is an anonymous stranger.
"""
L=[
(6,'Father wakes him',('h',1)),
(7,'The boy wakes',('h',3)),
(7,'Out the door after his father',('new',['father'],NIGHT+RAW+"SHOT: the boy's own eyes, hand-held, stepping out through the low doorway of the hut; the dark doorframe crowds both edges of the frame. Just outside, close, the father has stopped and half-turned to look back at us over his shoulder, waiting, torch held high, wind tearing the flame, breath steaming in the cold. Past him in the blackness, a few other small torches are moving the same way. Wet trodden grass."+NOSTONE)),
(10,'The village wakes',('h',11)),
(6,'The boy walks',('h',6)),
(10,'River of torches',('new',[],NIGHT+RAW+"SHOT: the boy's own eyes, hand-held, walking in a procession down a slope, long lens. Close in the foreground, dark and out of focus, the backs of heads and shoulders of the people ahead, one torch flame flaring at the frame edge. Beyond them the ground falls away and the line of walkers stretches on across the black plain: hundreds of small torch flames winding into the distance like a river of fire, smoke streaming off them in the wind. Stars above."+NOSTONE)),
(4,'He falls',('h',15)),
(5,'He hears it',('h',16)),
(10,'Black shapes',('new',[],NIGHT+RAW+EFFORT+"SHOT: the boy's own eyes, hand-held at a child's height, crushed between the dark backs and shoulders of a crowd, jostled. Ahead through bobbing torches and thick rolling smoke there is only a vast BLACKNESS where the stars are missing: a huge patch of sky with no stars, formless, no outline, no edges, no visible stone, no pillars, no doorway shape, no horizontal beam. Torch smoke glows orange low down and vanishes into the black. People near us have stopped dead, heads tipped back, afraid. Stars only at the far sides of the frame.")),
(3,'The rope',('h',7)),
(3,'The lever',('h',9)),
(3,'The hammerstone',('h',8)),
(8,'The master builder',('h',10)),
(5,'He sights the stone',('h',14)),
(9,'Between the pillars',('h',18)),
(3,'On the tower',('h',19)),
(3,'Socket onto knob',('new',[],NIGHT+RAW+EFFORT+"SHOT: hand-held, high up on a tower of stacked logs, among the crouched men. The frame is crowded and dark. Filling the whole TOP HALF of the frame, a gigantic rough grey stone beam, as thick as a man is tall, runs out of frame to the left and right; we see only part of its underside and one end, with a shallow round hollow cut in it. The beam LIES ON the stacked log tower and on thick tree-trunk levers wedged under it. Directly beneath its end, a hand's width below, the broad flat top of a massive stone pillar, wide as a table, with a low rounded bump carved in its centre. Men on the logs throw their whole weight on the levers, faces twisted, to shift the beam the last hand's width. One weak torch. Far below past the logs, tiny torch flames in the dark. No small blocks, no poles holding stone in the air, no ropes lifting: the beam's weight is on the logs.")),
(4,'Dust falls',('new',[],NIGHT+RAW+EFFORT+"SHOT: first-person view, the lens IS the eyes of a child looking straight UP, 12mm. No child is visible. High above, the rough underside and straight edge of a colossal grey STONE slab (rock, not timber) cuts across the stars, only its nearest corner catching dull firelight. A shower of golden stone dust and grit pours off its edge and rains DOWN toward the lens. Around the rim of the frame, seen from below: chins, beards and shoulders of strangers, women and men, and two torch flames. No buildings, no wooden beams.")),
(3,'Mother shields them',('h',21)),
(12,'The hush',('new',['master'],HUSH+RAW+"SHOT: the boy's own eyes, hand-held, low. The work has stopped. Close by, exhausted builders are slumped against the dark base of a huge stone: chests heaving, sweat steaming off them, bleeding hands hanging open, heads tipped back against the rock; a woman has slid down to sit in the mud. Nobody speaks. Beyond them people are turning, one after another, to face the same way, toward the pale edge of the sky. Apart from the others the master builder stands rigid, gripping his notched rod, staring east.")),
(7,'Father points',('new',[],"One single 16:9 frame of raw documentary film, grainy 1970s 16mm, heavily underexposed, no text. Neolithic Britain, 2500 BC, the last dark minutes before dawn; night is not over. SHOT: low, hand-held, from behind. A kneeling man and a small boy beside him, black shapes seen from the back; the man's arm is stretched out, pointing. They look out through a tall narrow gap between the black edges of two massive stone uprights that fill the frame left and right. In the gap: a sky still deep blue-black with stars, and only a thin dull red-grey line along the horizon, ground mist barely visible. Almost the whole frame is black. We cannot see what he points at. No sun, no glow, no bright sky. A wisp of smoke.")),
(15,'SUNRISE',('new',[],DAWN+"SHOT: extreme telephoto, held breath-still. The frame is bordered by the black inner edges of two massive stone uprights at left and right and a stone lintel across the top. Through this dark gateway, far across a misty plain, stands one single tall dark stone. Exactly beside it the SUN is half risen: an enormous blazing disc, as tall as the stone itself through the long lens, white-hot at its centre, shimmering, flare streaking the frame, mist glowing orange around it. Sky orange-gold at the horizon rising to pale blue. Along the bottom edge, the crowd seen strictly FROM BEHIND: only the backs of heads and shoulders, black silhouettes rimmed with gold, every one of them facing away from us toward the sun; no faces visible. Birds. No torches. Unmistakably the sun, not the moon.")),
(10,'Light in his eyes',('new',['boy'],DAWN+RAW+"SHOT: tight close-up, hand-held, of a small CHILD's whole face, forehead to chin: the boy from the reference image exactly, 10 years old, small round child's face, small soft nose, thin neck, no wrinkles, the same matted fair-brown fringe, the same blue-grey eyes, soot and dried mud and the scab on his cheek. 8 years old. Low raking sunrise light falls as a narrow warm strip across the SKIN around his eyes and the bridge of his nose, an ordinary patch of sun on a dirty face; the rest of his face in cold blue shadow. He SQUINTS hard against it, eyelids half closed, brow knotted, eyes dark and wet and ordinary: the eyes do NOT glow, no light rays, no beam, no lens flare, no pale or white irises. A tear cuts a clean line through the dirt. Mouth closed, not smiling. No torches.")),
(7,'The master builder weeps',('new',['master'],DAWN+RAW+"SHOT: the boy's own eyes, hand-held, close, looking UP at the master builder from a child's height. The first sunlight strikes the old man's face: his eyes are closed, tears cut clean lines through the soot, his mouth is open on a shaking breath, his shoulders have dropped. He got it right. His notched rod hangs forgotten in his hand. Behind him, out of focus, strangers lit gold. No torches.")),
(6,'His family in the sun',('new',['boy'],DAWN+RAW+"SHOT: hand-held, close on the small boy in profile, only the boy's face in focus; NO other face in the foreground. The sun, a red-orange disc, sits right on the horizon behind him at the frame edge, half hidden by mist: hard orange light rims his cheek, nose, lashes and matted hair, the shadow side of his face deep blue. He squints, mouth closed, breath steaming orange in the light, dirt and soot on his skin. A rough adult hand rests on his shoulder, the arm leaving frame at the bottom. Behind, small and out of focus, the dark shapes of a woman and a little girl rimmed in orange, smoke drifting, long shadows on the grass. No torches. No stones in frame.")),
(14,'The whole circle',('new',[],"One single 16:9 frame of raw documentary film, grainy 1970s 16mm, no text, no equipment visible. Neolithic Britain, 2500 BC, the first minute of midsummer sunrise. SHOT: from high above and behind, looking toward the sun low on the horizon. Stonehenge complete and newly built, exactly as archaeologists reconstruct it: an outer circle of thirty tall pale sarsen uprights carrying one continuous unbroken ring of lintels; inside it a HORSESHOE of five much taller free-standing trilithons (each two uprights and one lintel), the horseshoe open toward the sun, the tallest trilithon at its closed end; a ring of small dark bluestones between; the centre otherwise open grass. Outside the circle toward the sun, one lone rough leaning stone, and a low circular bank and ditch around everything. Nothing fallen, nothing ruined. Hundreds of people in hide coats stand inside and around, all facing the sun, lit orange, very long shadows streaming toward us. Around it only open wild rough grassland and scrub to the horizon: no farm fields, no field boundaries, no hedges, no roads, no tracks, no buildings. No fires and no flames anywhere. Ground mist, thin grey smoke, birds wheeling. Sky still dark blue overhead.")),
]
def run(n):
    d,title,src=L[n-1]
    if src[0]=='h':
        shutil.copy(f'{H.OUT}/shot{src[1]:02d}.jpg',f'{OUT}/shot{n:02d}.jpg'); shutil.copy(f'{H.OUT}/shot{src[1]:02d}.txt',f'{OUT}/shot{n:02d}.txt'); return n,'copied'
    c,p=src[1],src[2]; size={'width':2560,'height':1440}; err=''
    if c: p+="\nCAST (essential): "+"; ".join(f"reference image {k+1} is {H.NAME[x]}" for k,x in enumerate(c))+". Keep each face, hair, age and wrinkles exactly; only pose, framing and setting change. Each appears once only; do not reuse their faces or clothes on anyone else."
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
