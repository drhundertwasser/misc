# Shot list K: the temple is ALREADY BUILT. The film is the night journey to it; we do not see where they are going until near the end.
# Each entry: (seconds, title, source). source = ('j', old_number) reuses a still from stills/j, or ('new', cast, prompt).
import json,os,sys,shutil,urllib.request,concurrent.futures as cf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import stills_h as H, stills_i as I, stills_j as J
NIGHT,DAWN,RAW,NOSTONE,HUSH=H.NIGHT,H.DAWN,H.RAW,H.NOSTONE,I.HUSH
COLD=" Bitter cold: breath steaming, people hunched and aching, exhausted but driven on, grave, awe and fear of the gods in their eyes."
OUT='/home/user/misc/storyboard/stills/k'; os.makedirs(OUT,exist_ok=True)
L=[
(6,'Father wakes him',('j',1)),
(7,'The boy wakes',('j',2)),
(7,'Out the door after his father',('j',3)),
(10,'The village wakes',('j',4)),
(7,'The boy walks',('j',5)),
(6,'His mother and sister',('new',['mother','sister'],NIGHT+RAW+"SHOT: the boy's own eyes, hand-held, walking close behind and below his mother, looking UP. She carries the toddler sister on her back in a sling of hide; the little girl's sleeping face lolls on her mother's shoulder, very close to us, lit hard on one cheek by a torch out of frame, the rest black. The mother's head is turned half back, jaw set, hair blowing across her face. Stars and streaming sparks above."+COLD+NOSTONE)),
(10,'River of torches',('j',6)),
(8,'The ford',('new',['father'],NIGHT+RAW+"SHOT: hand-held, right at the surface of a black river, the lens half splashed, from a small child wading chest-deep. Close ahead the father wades thigh-deep, half turned back, gripping our small wrist in his big hand at the bottom of the frame, torch held high in his other hand; its flame and the flames of other wading people shatter into orange streaks on the black water. Steam rises off the water, spray, reeds, breath smoking."+COLD+NOSTONE)),
(6,'His grandmother',('new',['elder'],NIGHT+RAW+"SHOT: the boy's own eyes, hand-held, looking up a steep muddy bank from below. Above us the old grandmother climbs on hands and knees, bent double, one gnarled hand clawed into the wet chalk mud, the other reaching DOWN toward us, huge and close in the frame, fingers spread. Her face above it is half lit by a torch someone holds, half black, jaw clenched, hair plastered with sweat. Mud sliding, people's legs passing."+COLD+NOSTONE)),
(6,'Strangers',('new',[],NIGHT+RAW+"SHOT: the boy's own eyes, hand-held at a small child's height, squeezed in a crowd as two columns of walkers merge. Very close, a stranger woman leans her unlit bundle of sticks into another person's burning torch; the flame jumps across between them and lights two unknown wary weathered faces from below for an instant, eyes sliding down toward us. More strange faces pack the darkness behind, children carried on hips, an old man on a staff. Smoke pouring between them."+COLD+NOSTONE)),
(8,'On his fathers shoulders',('new',[],NIGHT+RAW+"SHOT: seen from just behind and above a small boy who rides on a man's shoulders; the back of the boy's matted head and his small shoulders are close and dark at the bottom centre of the frame, swaying. Past him, from this height, we look FORWARD over the BACKS of the heads of an immense crowd all walking AWAY from us in the same direction: nobody faces us, no faces at all. Thousands of small torch flames stretch ahead across a black plain and narrow to a point far off in the dark, smoke streaming flat in the wind, a vast field of stars above. No glow on the horizon."+COLD+NOSTONE)),
(5,'He senses it',('j',7)),
(6,'The torches go out',('new',[],NIGHT+RAW+"SHOT: hand-held, at ground level in trampled wet grass, very close. Rough hands and feet grind burning stick-bundle torches out against the mud: one is still flaring, others are already dead and pouring thick white smoke, a last burst of sparks. Bare muddy shoes of grass and hide all around. Beyond the dying light, everything is black. The darkness is closing in."+NOSTONE)),
(9,'Black shapes',('j',8)),
(6,'Cold stone',('new',[],"One single 16:9 frame of raw documentary film, grainy 1970s 16mm, heavily underexposed, no text. Neolithic Britain, 2500 BC, the last dark minutes before dawn. SHOT: extreme close-up, hand-held, the boy's own eyes looking at his own small dirty child's hand pressed flat against a wall of rough cold grey stone that fills the whole frame, running out of every edge. Dew beads on the stone, tool marks, his breath fogging against it. Only faint cold blue light; almost black. We cannot tell how big the stone is or what it is.")),
(10,'The hush',('new',[],"One single 16:9 frame of raw documentary film, grainy 1970s 16mm, heavily underexposed, no text. Neolithic Britain, 2500 BC, the last dark minutes before midsummer dawn. There is NO FIRE anywhere: no torches, no flames, no orange light at all. The only light is the faint cold blue of the sky before dawn. "+RAW.replace("HARSH light: one hard flame close by, blown-out highlights, crushed black shadows, no soft light, ","")+"SHOT: hand-held at a small child's height in the middle of a huge silent standing crowd, seen from behind: a forest of dark legs, hide coats and backs close around us, near-black shapes against deep blue, all facing the same way, nobody moving. Steam rises off them into the cold air; thin grey smoke from dead torches hangs low. Between two bodies ahead, only a strip of dim blue-grey sky and mist. A woman holds a small child on her hip; the child looks back over her shoulder at us, the one pale face. No sun yet. No stones visible.")),
(8,'Father points',('j',16)),
(15,'SUNRISE',('new',[],DAWN+"SHOT: hand-held from a small child's height, close behind a few standing people seen from the BACK: dark out-of-focus heads and hide-coated shoulders along the bottom and one side of the frame, no faces. No torches, no fire. Beyond them, upright and vertical, the lower parts of two colossal pillars of pale grey dressed stone stand a little right of centre, running up out of the top of the frame. In the gap between them, far away on the flat horizon, one lone dark leaning stone, and touching its left side the top half of the SUN, deep orange, just risen. Natural low sunlight only: it rims the inner edges of the pillars and the people's hair with orange, and lights the ground mist and thin smoke gold. Deep blue sky above with a few birds. Long shadows fall toward us. Real and plain, like a photograph: no lens flare streaks, no beams, no spotlight, no glowing stones.")),
(11,'Light in his eyes',('j',18)),
(7,'The old man weeps',('j',19)),
(7,'His family in the sun',('j',20)),
(15,'The whole circle',('j',21)),
]
def run(n):
    d,title,src=L[n-1]
    if src[0]=='j':
        for e in ('jpg','txt'): shutil.copy(f'{J.OUT}/shot{src[1]:02d}.{e}',f'{OUT}/shot{n:02d}.{e}')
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
