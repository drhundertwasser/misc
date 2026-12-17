# Round 8 stills (Seedream 5.5 edit). Options for review -> stills/r8/<name>.jpg.  Usage: python3 r8_stills.py <job> [<job> ...]
import base64,json,os,sys,urllib.request
from concurrent.futures import ThreadPoolExecutor
K=os.environ['FAL_KEY']; B='/home/user/misc/storyboard'; R=B+'/stills/r8'
def d(p): return 'data:image/jpeg;base64,'+base64.b64encode(open(p,'rb').read()).decode()
def post(ep,x):
    r=urllib.request.Request('https://fal.run/'+ep,data=json.dumps(x).encode(),headers={'Authorization':'Key '+K,'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(r,timeout=400))
KEEP11=("Keep this image exactly as it is: the same two huge dark standing stones at the left and right, the same kneeling man in black silhouette with his arm stretched out pointing to the right, the same small boy sitting beside him seen from behind, "
        "the same deep blue pre-dawn sky with a few stars, the same ground mist, the same framing and darkness. There is NO sun disc anywhere. Change ONLY where the red pre-dawn glow sits on the horizon: ")
KEEP13=("Keep this exact photograph: the same camera position, the same people in the foreground seen from behind in the same hide clothes, the same ring of great grey standing stones with lintel beams, the same lone distant stone seen through the middle gap, the same grass. "
        "The sun is a small orange disc that has only just cleared the horizon: it sits very low, touching the horizon, right beside the lone distant stone. ")
BREATH=("BREATH: remove the big cloud of white breath and smoke in front of the man standing in the middle. In its place there is only the faintest thin wisp of breath near his mouth, barely visible. No big plume or cloud of vapour anywhere near the people. ")
MAGIC=("LIGHT: true magic hour, strong contrast. We are looking toward the sun, so we see the shadow side of everything: the faces of the stones toward us are in deep cool blue-grey shadow, with a thin line of warm gold light along the edges that face the sun. "
       "The sky glows deep orange around the sun and fades up into dark blue. Long dark shadows of the stones and of the people stretch across the grass toward the camera, with strips of gold light between them. A little low golden haze hugs the ground far off by the stones. "
       "The people in the foreground are dark, with a warm gold rim on their hair and shoulders. Rich, deep, not hazy, not washed out. ")
SCALE=("SCALE (important): the stone circle is at its true size. Each upright stone stands about 4 metres above the grass, two and a half times the height of a grown man, and the lintel beams lying on top put the top of the ring about 5 metres up, three times the height of a man. ")
FATHER=("the FATHER: exactly the same man as in reference image 1 (the bearded man on the right there): the same long, narrow, weathered face, the same deep-set eyes under a heavy brow, the same nose, the same lank grey-brown hair hanging to his jaw, the same grizzled grey beard, the same dark brown stitched hide coat. Reference image 2 is the same man lit by fire; use it only to confirm his face. ")
BEHIND=("Behind him, far out of focus, other villagers stand with both arms raised high toward the sun, and the sky is the deep blue of dawn. The father's own arms are down. Unsmiling, grave, moved. Raw documentary frame, grainy 16mm, no text. ")
LIGHT14=("LIGHT exactly as in reference image 1: low, warm orange-gold magic-hour sunlight coming from frame LEFT, raking across his face; the side of his nose and cheek away from the sun (frame right) in deep shadow; strong contrast. ")
LAYOUT=("Reference image 1 is an exact, to-scale layout drawing of a real place. Turn it into a real photograph of exactly that view. "
        "Keep the position, the size, the height and the outline of every stone exactly as drawn, keep the horizon and the small low sun exactly where they are, and keep every human figure at exactly the size and place it is drawn: do NOT make the stones taller or bigger, do NOT make the people smaller, do not add or remove stones. "
        "The far ring of stones is low and modest, only three times the height of the people standing at its foot; the two great stone arches close to us at the left and right edges are much taller and run out of the top of the frame. "
        "Make it look like reference image 2: the same weathered grey sarsen stone with rough texture, the same magic-hour sunrise with deep contrast, the shadow sides of the stones dark with a thin gold rim, deep orange sky at the horizon rising to dark blue, long shadows across the grass toward the camera, a little thin smoke. "
        "The black figures become real Neolithic villagers seen from behind, in rough hide coats and leggings with matted hair, every one of them holding both arms raised high toward the sun with open hands, dark shapes with gold rim light on hair, shoulders and arms. "
        "Raw documentary photograph, grainy 16mm film, no text, no drawing lines, nothing flat or graphic.")
MOTHER=("The same night, the same place and the same harsh torch-only light as reference image 1: a raw documentary frame on grainy 16mm, deep night, most of the frame black, stars, sparks and woodsmoke blowing sideways in the wind. "
        "The MOTHER is exactly the woman in reference image 2: the same broad weathered face, the same eyes, nose and mouth, the same lank brown hair, the same scar on her neck, in the same hide and fur coat as in reference image 1. "
        "On her back, tied in a hide sling exactly as in reference image 1, sleeps her small blond daughter, the child from reference image 3, her head resting on her mother's shoulder. ")
MLOOK=("HER LOOK: serious, steady and proud. She is encouraging her son, who is nervous: her eyes are warm and sure, her chin slightly lifted, her mouth closed. She is not smiling, not sad, not worried, not speaking. ")
MREST=("One hand-held torch, a plain bundle of bound sticks, burns just out of frame to the right and lights her face from that side with hard orange light; the flame is blown sideways by the wind and her hair blows the same way. "
       "There is NO pole torch, no torch stuck in the ground, no glass, no metal, nothing modern anywhere. Two or three other villagers walk in the darkness beyond her, small and dim, carrying torches. Slight motion blur, imperfect off-centre framing, no text.")
J={
# father points: the glow moves to where he is pointing
'p1':([R+'/shot11_frame0.jpg'],KEEP11+"the glow is now on the RIGHT side of the picture. It lies low along the horizon between the boy's head and the right-hand stone, straight beyond the man's pointing finger, brightest just to the left of the right-hand stone. The horizon on the left, behind the man's back and arm, is plain dark blue with no red at all."),
'p2':([R+'/shot11_frame0.jpg'],KEEP11+"the glow is now at the far RIGHT. Most of it is hidden behind the right-hand stone: only its left end shows, a band of deep red and orange that spills out from behind the inner edge of the right-hand stone and fades away along the horizon before it reaches the boy's head. A very faint warm edge of light touches the inner side of the right-hand stone. The horizon on the left, behind the man, is plain dark blue with no red at all."),
'p3':([R+'/shot11_frame0.jpg'],KEEP11+"the glow is now one small concentrated patch of deep red-orange light low on the horizon exactly beyond the tip of the man's pointing finger, about halfway between the boy's head and the right-hand stone, a little brighter than before, as if the sun is about to come up at that exact spot. Everywhere else the horizon is dark blue with no red."),
# sunrise wide shot: less breath, magic-hour contrast, and the height of the stones
's1':([R+'/shot13_frame0.jpg'],KEEP13+"The stones keep exactly the same size and position as in the photograph. "+BREATH+MAGIC),
's2':([R+'/shot13_frame0.jpg'],KEEP13+SCALE+"So the stones are a little taller than in the photograph: the lintel beams now sit clearly higher in the frame, well above the heads of the people in the foreground, with some sky still visible above them. "+BREATH+MAGIC),
's3':([R+'/shot13_frame0.jpg'],KEEP13+SCALE+"So the stones are noticeably taller and heavier than in the photograph and also stand closer together: each gap between two uprights is narrower than the uprights themselves, except the middle gap that frames the sun. The lintel beams sit high in the frame, far above the heads of the people in the foreground, with a strip of sky above them. "+BREATH+MAGIC),
# family in the sun: the father a touch further back so the little sister shows
'f1':([R+'/shot14_frame0.jpg'],"Keep this photograph exactly: the same boy in profile at the left with the same face and hair, the same father at the right with the same face, hair, beard and coat, the same mother and blond toddler behind them, the same warm low sunlight from the left, the same dark blue sky, the same framing. "
      "Change ONLY this: the father stands half a step further back and a little further to the right, so there is a slightly wider gap between the boy's head and the father's head. In that gap the mother and the toddler on her hip are both fully visible; the father's head and shoulder do not cover any part of the toddler. The family still stands close together. "
      "The father's hand still rests on the boy's shoulder, and the hand and forearm catch a little of the warm light so they can be seen clearly, not lost in black."),
# the final shot: the same father as in the family shot, in the same light, with a sense of the boy
'l1':([R+'/shot14_frame_end.jpg',B+'/stills/casting/LOCKED/father.jpg'],"A new, tighter frame of the same moment and the same place as reference image 1, taken from the same side. A big close-up of "+FATHER+
      "His face fills the right two thirds of the frame, in three-quarter view, looking toward frame left at the low sun that is out of frame. "+LIGHT14+
      "At the lower left edge of the frame, close to the camera and soft, out of focus, is the back and side of the BOY's head and one shoulder (the same tousled reddish-brown hair as the boy in reference image 1), lit by the same sun, so we feel he is standing right in front of his father. The father's hand rests on the boy's shoulder at the bottom edge. "+BEHIND),
'l2':([R+'/shot14_frame_end.jpg',B+'/stills/casting/LOCKED/father.jpg'],"The same moment and place as reference image 1, now seen from the front. A big close-up of "+FATHER+
      "His face fills the centre of the frame, facing almost straight toward the camera but looking just past it to frame left, into the low sun that is out of frame. "+LIGHT14+
      "At the very bottom right corner of the frame, close to the camera and very soft, out of focus, is just the top and side of the BOY's head (the same tousled reddish-brown hair as the boy in reference image 1), rim-lit by the same sun: only an impression of him, small in the frame. "+BEHIND),
'l3':([R+'/shot14_frame_end.jpg',B+'/stills/casting/LOCKED/father.jpg'],"The same moment and place as reference image 1, taken from the same side, a little wider than a close-up: a two-shot that belongs to the father. "+FATHER.capitalize()+
      "He stands at the right, seen from the chest up, in three-quarter view, looking toward frame left at the low sun that is out of frame; he is sharp and he is the subject. "+LIGHT14+
      "In front of him at the lower left, a little out of focus, the BOY from reference image 1 stands in profile facing the same way, his head reaching only to his father's chest, lit by the same sun. The father's hand rests on the boy's shoulder. "+BEHIND),
# family, second try: a much smaller move
'f2':([R+'/shot14_frame0.jpg'],"Keep this photograph exactly, pixel for pixel wherever possible: the same boy in profile at the left, the same father at the right at exactly the same size, the same height in the frame and the same distance from the camera, the same mother and blond toddler behind them, the same light, sky and framing. "
      "Make ONE very small change: slide the father about a hand's width to the RIGHT, no more, so that his head no longer overlaps the toddler. The toddler's whole face and the mother's face are now visible in the gap between the boy's head and the father's head. Nobody else moves; nobody changes size. "
      "The father's hand still rests on the boy's shoulder in the same place; lift the shadows on that hand and forearm very slightly so they can just be made out."),
'f3':([R+'/shot14_frame0.jpg'],"Keep this photograph exactly: the same boy, the same father, the same light, sky and framing; the father stays exactly where he is, the same size. "
      "Make ONE small change to the two people behind them: the mother and the blond toddler on her hip stand a little further to the LEFT, so that both of their faces are fully visible in the gap between the boy's head and the father's head, and the father's head no longer covers any part of the toddler. They stay soft and slightly out of focus, the same size as before, lit by the same warm light. "
      "Lift the shadows on the father's hand and forearm on the boy's shoulder very slightly so they can just be made out."),
# everyone raises their hands: the same stones as the sunrise shot, at the same true size, seen from further back
't1':([R+'/s3.jpg'],"The same place, the same stones, the same sunrise light and the same magic-hour contrast as the reference photograph, but the camera has moved back about eight metres and uses a wider lens, at the eye height of a small child. "
      "Now we see the whole curve of this side of the great stone ring: the full height of every upright and lintel, with dark blue sky above them, and the sun low in the middle gap beside the lone distant stone, exactly in the centre of the frame. "
      "Between us and the stones stands a crowd of about fifty villagers in hide clothes, all seen from behind, all facing the sun, every one of them holding BOTH arms raised high above their head toward the sun, hands open. Some of them stand right at the foot of the stones. "
      "SCALE (important, the same as the reference): each upright is two and a half times the height of a man standing beside it, and the top of the lintels is three times the height of a man. The stones are massive but NOT gigantic: they do not tower into the sky. "
      "Long shadows of people and stones stretch toward the camera; gold rim light on raised arms, hair and shoulders; thin smoke drifting. Raw documentary frame, grainy 16mm, no text, nobody smiling."),
't2':([R+'/s3.jpg'],"The same place, the same stones, the same sunrise light and the same magic-hour contrast as the reference photograph. The camera is in the same spot but lower, at the eye height of a small child, looking slightly up, with a wider lens, perfectly centred on the middle gap. "
      "The sun sits low in the middle gap beside the lone distant stone, exactly in the centre of the frame. The full height of the stone arches is visible, with dark blue sky above the lintels. "
      "All around and ahead of us stand villagers in hide clothes, seen from behind, all facing the sun, every one of them holding BOTH arms raised high above their head toward the sun, hands open; their raised arms and heads are dark shapes with gold rim light, and several people stand right at the foot of the stones. "
      "SCALE (important, the same as the reference): each upright is two and a half times the height of a man standing beside it, and the top of the lintels is three times the height of a man. The stones are massive but NOT gigantic. "
      "Long shadows stretch toward the camera; thin smoke drifting. Raw documentary frame, grainy 16mm, no text, nobody smiling."),
# hands raised, built on the to-scale layout (r8_scale.py): image 1 fixes every size and position, image 2 gives the look
't3':([R+'/layout_hands.jpg',R+'/s1.jpg'],LAYOUT),
't4':([R+'/layout_hands_low.jpg',R+'/s1.jpg'],LAYOUT),
# hair test: the start picture itself now shows the wind in the hair, so the video has something to carry on
'h1':([B+'/stills/l/shot08.jpg'],"Keep this image exactly: the same crowd seen from behind, the same people in the same places, the same torches with their flames leaning to the right, the same pure black standing stones against the same starry sky, the same framing and darkness. "
      "Change ONLY the hair and fur: a firm, steady wind is blowing from the left. On every head the hair is caught by it: locks and loose strands lift off the shoulders and stream sideways to the RIGHT, the same way the flames lean, with thin flyaway strands catching the orange torchlight; the fur on collars and the loose edges of the hide coats ruffle to the right. "
      "It is a natural, moderate wind on an open plain, clearly visible but not a storm: nobody's hair stands straight out."),
# his mother: she stays close to the boy and looks back at him, serious but proud, encouraging (the idea from the notes; the film still has her walking on ahead)
'm1':([B+'/stills/l/shot05.jpg',B+'/stills/casting/LOCKED/mother.jpg',B+'/stills/casting/LOCKED/sister.jpg'],MOTHER+
      "FRAMING: a medium close-up from the eye height of a ten-year-old boy walking right behind her, looking slightly up at her. She is only one step ahead of us, close enough to touch, filling the left and centre of the frame from the waist up, caught in mid-stride walking away from us through wet grass, and she has turned her head back over her shoulder to look down at us. "+MLOOK+MREST),
'm2':([B+'/stills/l/shot05.jpg',B+'/stills/casting/LOCKED/mother.jpg',B+'/stills/casting/LOCKED/sister.jpg'],MOTHER+
      "FRAMING: a close shot from the eye height of a ten-year-old boy walking at her side, half a step behind her, looking up at her. She walks beside us, very close, her head and shoulders large in the right half of the frame, turned three-quarters toward us as she looks down at us while she keeps walking. Her free hand reaches a little way back toward us, low in the frame, as if to keep us close. "+MLOOK+MREST),
}
def run(n):
    imgs,p=J[n]; open(f'{R}/{n}.txt','w').write(p)
    for t in range(3):
        try:
            r=post('bytedance/seedream/v5.5/edit',{'prompt':p,'image_urls':[d(i) for i in imgs],'image_size':{'width':2560,'height':1440},'num_images':1,'output_format':'jpeg'})
            urllib.request.urlretrieve(r['images'][0]['url'],f'{R}/{n}.jpg'); return n,'ok'
        except Exception as e: err=str(e)[:200]
    return n,'ERR '+err
if __name__=='__main__':
    with ThreadPoolExecutor(8) as ex:
        for n,s in ex.map(run,sys.argv[1:] or list(J)): print(n,s,flush=True)
