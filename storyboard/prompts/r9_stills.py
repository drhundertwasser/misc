# Round 9 stills (Seedream 5.5 edit, a few cents each). Options for review -> stills/r9/<name>.jpg.  Usage: python3 prompts/r9_stills.py <job> [<job> ...]
import sys,urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'/home/user/misc/storyboard/prompts')
import r8_stills as S8
B=S8.B; R8=S8.R; R=B+'/stills/r9'; CAST=B+'/stills/casting/LOCKED'
# ---- shot 5, the mother, rethought (the user: "she feels too cold and distant. I think we need to rethink the shot / moment").
# In the film she is seen from a distance and from behind, and all the feeling hangs on one glance. Here the warmth is in what she DOES, close to the lens.
MREFS=[R+'/ref_mother_film.jpg',CAST+'/mother.jpg',R+'/ref_boy_film.jpg',CAST+'/boy.jpg',CAST+'/sister.jpg']
MWHO=("A new photograph from the same night and the same film as reference image 1: a raw documentary frame on grainy 16mm film, deep night on open grassland, black sky with a few stars, torchlight only, a little woodsmoke and a few sparks drifting sideways in the wind. Neolithic Britain, 2500 BC. "
      "THE MOTHER is exactly the woman in reference image 1, and reference image 2 is her face in close-up: the same broad, weathered face, the same eyes, nose and mouth, the same lank brown hair, the same hide and fur coat. "
      "On her back, tied in the same hide sling as in reference image 1, sleeps her small blond daughter (the child of reference image 5), her head resting on her mother's shoulder. "
      "THE BOY is exactly the ten-year-old in reference image 3, and reference image 4 is his face in close-up: the same tousled brown hair, the same freckled face, the same pale hide tunic tied with a cord. ")
MFEEL=("She is a reserved, stoic woman and she does NOT smile: her mouth is closed. But she is his mother and it shows: she is close to him, her touch is firm and tender, and her eyes are soft, warm and steady. She is giving him the courage for the solemn rite ahead. ")
MEND=("LIGHT: the only light is warm orange torchlight; everything it does not reach is black. Every torch in the picture is a plain bundle of bound sticks held in somebody's hand: there is NO pole torch, NO torch standing in the ground, no campfire, no glass, no metal, nothing modern. "
      "Far behind them, small and out of focus, other villagers walk with torches: a few dim figures and a line of small flames. Shallow depth of field, slight motion blur, imperfect hand-held framing, no text.")
M5={
 'm5a':("THE MOMENT: the night procession is walking and the two of them walk side by side toward the camera, in mid-stride. She has put her arm round her son's shoulders and drawn him in against her side; her hand is closed firmly on his far shoulder and his head is against her ribs. She looks down at him as they walk, and he looks up at her. "
        +MFEEL+"FRAMING: a medium close two-shot from the front and a little below, at the height of the boy's eyes: she fills the left and the middle of the frame from the hips up, her face in the upper part of the frame, the boy pressed against her on the right, his face turned up to hers. "
        "He carries a small torch in his outer hand, low at the right edge of the frame; its flame, blown sideways, lights both their faces from below and from the right. "),
 'm5b':("THE MOMENT: the procession has paused for a breath. She has gone down on one knee in front of her son, so that her face is level with his and very close to it. With both hands she is pulling his hide tunic closed at his throat and tying its cord against the cold, the way she has done every winter of his life. Her eyes are on his eyes; he looks back at her. Their foreheads are a hand's width apart. "
        +MFEEL+"FRAMING: a close two-shot in profile: her face on the left, facing right; his face on the right, facing left; her hands at his throat between them, low in the frame; the sleeping child's blond head on her shoulder at the left edge. "
        "The boy holds his torch down at his side, out of frame at the bottom right: its light comes up from below and from the right, warm on both faces. "),
 'm5c':("THE MOMENT: as they walk, she has reached down and closed her big, work-worn hand over her son's small hand where it grips his torch, steadying it and lifting it a little higher: you carry the fire now. She leans down toward him, her face near his. She looks at him; he looks at the flame, grave and proud. "
        +MFEEL+"FRAMING: a close shot from the front at the height of the boy's face: the two hands on the torch shaft are in the lower middle of the frame, the flame just above them, blown sideways to the right; the boy's face is on the right, lit gold by the flame; his mother's face is on the left and a little higher, bent toward him, lit by the same flame. The sleeping child's blond head rests on her far shoulder. "),
 'm5d':("THE MOMENT: she has stopped walking and pulled her son against her with both arms, holding him tight: his face is pressed into the fur of her coat, so that he cannot see her face, and her cheek rests on the top of his head. Over his head she stares out at the black horizon ahead, and for this one moment, where he cannot see it, her own fear shows: "
        "the sun may not come back. Her brows are drawn together, her eyes are wide and wet and fixed on the dark, her lips are pressed tight to keep them steady. She does not cry. She is NOT smiling. Her arms round him are strong and sure. "
        "FRAMING: a close-up from the front: her face fills the upper half of the frame; below it, the top and the back of the boy's tousled head and his shoulders, wrapped in her arms; we do NOT see his face. Her hand is spread on the back of his head. The sleeping child's blond head rests on her far shoulder at the edge of the frame. "
        "The warm light of a torch held by someone out of frame to the right falls on her face from the side. "),
}
# ---- shot 15, hands raised (the user: "in the shot with the giant trilithon the people seem comically small, so I think in spite of our measurements it looks wrong").
# To-scale drawings with the PEOPLE drawn larger than life (PEOPLE=1.4 and 1.75 in r8_scale15.py), so the great arch stands about three times, or two and a half times, their height.
B12=("Keep this photograph exactly: the same boy in the same big close-up, the same face and grave expression, the same tousled hair, the same out-of-focus people behind him, the same cool blue light of dawn, the same framing, colours and film grain. "
     "Change ONLY the patch of warm sunlight on his face. It has widened into a band that runs right across the whole width of his face at the level of his eyes, from one temple to the other: "
     "both eyes, both eyelids, the bridge of his nose, both temples and the tops of both cheekbones are lit by the same low, warm, golden-orange sunlight as the patch between his eyes was. The light is brightest in the middle of his face and falls off gently toward its sides. "
     "The band is exactly as tall as the patch was: it reaches from his eyebrows down to the middle of his nose, with soft edges. Everything above it (his forehead and fringe) and everything below it (the tip of his nose, his cheeks, mouth and chin) stays in the same cool blue shadow as before. "
     "Both his eyes are bright and clear in the light, pale grey-green, each with a small point of light in it. His skin in the light is natural, with fine texture and freckles: not blown out, not smooth, not orange paint.")
def L15(times,way):
    return (S8.LAYOUT15.replace("about four times the height of the people standing at its foot",times+" the height of the people standing at its foot: it is big, but it is NOT gigantic")
            .replace("Its lintel is just inside the top of the frame with dark blue sky above it.","It stands in the middle of the frame with a band of dark blue sky above its lintel: it does NOT run out of the top of the frame.")
            .replace("reach a quarter of the way up it",way)
            +" The crowd is the subject of the picture as much as the stones: the people are big in the frame, many of them close to the camera, and the people standing right at the foot of the great arch are as large as drawn.")
KEEPB=("Keep this photograph exactly: the same woman on the left in profile with the same face, the same sleeping blond child on her back, the same boy on the right in profile with the same face and the same pale tunic, the same out-of-focus villagers with two torches far behind, the same night, the same warm light from below on both faces, the same framing, colours and film grain. There is no torch, no stick, no flame and no fire anywhere in the foreground. ")
KEEPD=("Keep this photograph exactly: the same woman with the same face, the same hide and fur coat, the same sleeping blond child on her shoulder at the left, the same boy held against her with his tousled brown hair, the same out-of-focus villagers with torches far behind on the right, the same night, the same warm torchlight from the right, the same framing, colours and film grain. ")
MOON13=("Reference image 1 is a frame from a film: people seen from behind in the dark, watching the first light of dawn through a ring of great standing stones. Keep it exactly: every person, every stone and lintel, the dark blue sky, the band of red and orange dawn on the horizon with the first sliver of the sun, the framing, the colours and the film grain. It is still night and the picture stays as dark as it is: do NOT brighten the picture, do NOT brighten the sky, do NOT add haze or fog, do NOT change the dawn. "
        "Change ONLY this: add moonlight. {} The moon itself is not in the picture. The moonlight is cool, blue-silver and soft, the same kind of moonlight as in reference image 2 (use reference image 2 only for the colour and softness of its moonlight, nothing else). It gives the dark people and the dark stones some roundness and shape, so that they are no longer flat black cut-outs; where it does not reach, they stay black. Nothing else changes.")
MOONS={
 'a':"It is barely there: a very, very faint sheen from a moon high behind the camera on the left. It just touches the tops of the people's heads and shoulders and the folds of their hide clothes, and makes the left faces of the standing stones a shade lighter than their right faces. You have to look for it.",
 'b':"It is subtle: a faint light from a moon high behind the camera on the left. It lies softly on the people's hair, shoulders and backs, so that the folds of their hide clothes can just be read, and it makes the left faces of the standing stones a little lighter than their right faces.",
 'c':"It is subtle: a faint light from a moon high behind the camera on the right. It lies softly on the people's hair, shoulders and backs, so that the folds of their hide clothes can just be read, and it makes the right faces of the standing stones a little lighter than their left faces.",
 'd':"It is subtle and comes from straight overhead, like the glow of a moonlit sky: the tops of the people's heads and shoulders and the tops of the lintels and stones catch a faint cool light, and everything below them falls away into black.",
 'e':"It is a thin edge of light from a moon low on the left, out of frame: a fine, faint, cool rim runs down the left edge of every person (hair, shoulder, arm) and down the left edge of every standing stone. The rest of each person and stone stays black.",
 'f':"It is gentle but clear, like reference image 2: a soft moonlight from high behind the camera on the left lies on the people's hair, shoulders and backs and on the faces of the stones, so that their forms are plainly rounded, while it is still unmistakably night.",
}
MOON13K=("Keep this photograph exactly, pixel for pixel: every person and every stone stays exactly where it is, with exactly the same outline and the same size; the dark blue sky, the band of red and orange dawn on the horizon and the first sliver of the sun stay exactly as they are; the same framing, the same colours, the same film grain. It is night and the picture stays as dark as it is. "
         "Change ONLY the light that lies on the people and on the stones: add a faint, cool, blue-silver moonlight. {} "
         "There is NO moon in the picture, no glow, no beam, no haze and no new light anywhere in the sky. The grass stays as dark as it is and gets no new shadows. Where the moonlight does not reach, the people and the stones stay as dark as they are. Nothing else changes.")
MOONSK={
 'g':"It comes from low on the left, out of frame: a fine cool rim of light runs down the left edge of every person (hair, shoulder, arm, side) and down the left edge of every standing stone and along the top edge of the lintels.",
 'h':"It comes from high behind the camera, on the left: it lies softly on the backs of the people (their hair, shoulders and the folds of their hide clothes) and on the faces of the standing stones that look toward the camera, a little more on the left side of each than on the right, so that each person and each stone looks round and solid.",
 'i':"It comes from straight above, like the glow of a moonlit sky: the tops of the people's heads, the tops of their shoulders and the upper folds of their clothes catch it, and so do the top edges of the lintels and the upper parts of the standing stones; lower down it fades away.",
 'j':"It comes from high behind the camera, on the right: it lies softly on the backs of the people (their hair, shoulders and the folds of their hide clothes) and on the faces of the standing stones that look toward the camera, a little more on the right side of each than on the left, so that each person and each stone looks round and solid.",
}
GAP15=" The gap between the two uprights of the great arch is a broad doorway of sky, about as wide as one of the uprights, exactly as drawn: keep the uprights exactly as wide as drawn and the gap exactly as wide as drawn. The sun is low in the gap."
DOWN15=("Keep this photograph exactly, pixel for pixel: the same stones in the same places and at the same size, the same low sun in the same place, the same sky, smoke and light, the same crowd seen from behind, every person in the same place and at the same size, the same framing, colours and film grain. "
        "Change ONLY the people's arms: every person now stands still with both arms hanging down at their sides, hands low by their hips. Nobody raises an arm or a hand; there is no hand or arm anywhere above shoulder height, including at the edges of the frame and in the foreground. "
        "Their heads are tipped up toward the light. Where a raised arm used to hide the sky, the stones or the people beyond, show what was behind it. Nothing else changes.")
BG12=("Keep this photograph exactly, pixel for pixel: the same boy in the same big close-up in sharp focus, his face, his eyes, the band of warm sunlight across his eyes, his hair, his clothes, all exactly as they are; the same framing, the same blue dawn sky and smoke, the same colours and film grain. "
      "Change ONLY the out-of-focus people standing behind him: the bearded man on the left, the woman on the right, and the smaller, more distant faces beside and behind them. Each of them already has a small patch of warm sunlight on the face. "
      "On every one of those faces that patch has widened into a band of the same low, warm, golden-orange sunlight that runs right across the whole width of the face at the level of the eyes, from one temple to the other, exactly like the band on the boy: "
      "both eyes, the bridge of the nose, both temples and the tops of both cheekbones are lit; the forehead above the band and the nose tip, cheeks, mouth, beard and chin below it stay in the same cool blue shadow as before. "
      "The band has soft edges and is a little dimmer on the more distant faces. The people behind stay EXACTLY as blurred and out of focus as they are now, in exactly the same places, the same size, with the same faces, hair and clothes: they do not get sharper. "
      "Nothing else changes: no new light on the boy, on the clothes, on the hair or on the sky.")
J={**{k:(MREFS,MWHO+v+MEND) for k,v in M5.items()},
 # picture B as the first frame of a draft: the bundle of sticks and the flame at the bottom edge taken out, so no torch is near the lens (torches near the lens went wrong in every earlier draft of this shot)
 'm5b2':([R+'/m5b.jpg'],"Keep this photograph exactly: the same woman on the left in profile with the same face and expression, the same sleeping blond child on her back, the same boy on the right in profile with the same face, her two hands tying the cord at his throat in exactly the same place, "
         "the same out-of-focus villagers with two torches far behind, the same night, the same warm light from below on both faces, the same framing, colours and film grain. "
         "Change ONLY the bottom edge of the picture, between and below them: remove the bundle of thin sticks under her forearm and remove the bright flame and its glare at the very bottom edge. In their place there is only the dark lower part of her sleeve, the front of his tunic and the dark grass behind. "
         "There is no torch, no stick, no flame and no fire anywhere in the foreground. Nothing else changes."),
 # shot 12 (the user: "The band of light should spread to cover the width of their face"): the last frame of the shot with the band of sun right across his face, as a target for the light
 'b12a':([R+'/ref_boy12_end.jpg'],B12),
 'b12b':([R+'/ref_boy12_end.jpg'],B12+" The band is a clean, even strip of light with soft upper and lower edges, like sunlight coming through a gap between two stones."),
 # the band in b12a stops short of the temple on the right of the picture; these carry it to the edge of his face on both sides
 'b12c':([R+'/b12a.jpg'],"Keep this photograph exactly: the same boy, the same face, eyes and expression, the same hair, the same people behind him, the same framing, colours and film grain, and the same band of warm sunlight across his eyes. "
     "Change ONLY this: on the right-hand side of the picture the band of sunlight stops just past the outer corner of his eye. Carry it on to the very edge of his face on that side. The skin beyond the outer corner of that eye, his temple and the top of that cheekbone, right up to his hairline, are now lit by the same warm golden-orange sunlight, as bright as the skin beside his other eye on the left-hand side of the picture, and the strands of hair that hang beside that temple catch the light exactly as the strands on the left-hand side do. "
     "The band keeps the same height and the same soft upper and lower edges. The band is now the same brightness on both sides of his face. The skin is natural, with fine texture: not blown out, not smooth. Nothing else changes."),
 'b12d':([R+'/ref_boy12_end.jpg'],B12+" The band goes from the very edge of his face on one side to the very edge on the other, equally bright at both ends: the skin beside the outer corner of each eye and each temple right up to the hairline is fully lit, and the strands of hair hanging beside both temples catch the light."),
 # shot 12 (the user: "it's great on the boy but the same spread needs to appear on the people in the background"): from the last frame of the version with the boy's band spread,
 # the patches of sun on the blurred people behind him widened into bands the same way. Two tries of the same wording.
 **{'b12'+k:([R+'/ref_boy12_spread_end.jpg'],BG12) for k in 'ef'},
 # shot 5, a storyboard for B and D (the user: "Show me a storyboard that begins with the end of the shot before and ends with the start of the shot that follows"): the middle and the end of each
 'm5b_mid':([R+'/m5b2.jpg'],KEEPB+"Change ONLY her hands and their eyes. It is a few seconds later in the same moment: the cord at his throat is now tied in a small neat knot. Her hand nearer the camera has left the cord and lies flat against his cheek, cupping the side of his face, her fingers toward his ear. Her other hand rests flat on his chest, over the knot. She has lifted her eyes to his and holds his gaze; he looks straight back at her. Neither of them smiles: both mouths are closed. Nothing else changes."),
 'm5b_end':([R+'/m5b2.jpg'],KEEPB+"Change ONLY her hands and their two heads. It is the end of the same moment: the cord at his throat is tied in a small neat knot. Her hand nearer the camera lies flat against his cheek, cupping the side of his face. Her other hand grips his shoulder. She has dipped her head in one small nod: her chin is lowered a little and her eyes look up at him from under her brows, steady and sure. The boy has straightened: his chin is lifted, his shoulders are squared, and his face is grave and braver than before. Neither of them smiles: both mouths are closed. Nothing else changes."),
 'm5d_mid':([R+'/m5d.jpg'],KEEPD+"Change ONLY her face. It is a few seconds later: she has closed her eyes and lowered her face, so that her cheek and the corner of her mouth are pressed against the top of the boy's head. Her brows are still a little drawn, but her face is beginning to ease as she breathes in. She is not crying and she is NOT smiling: her mouth is closed. Her arms and her hand on his head stay exactly where they are. Nothing else changes."),
 'm5d_end':([R+'/m5d.jpg'],KEEPD+"Change ONLY the two of them, at the end of the same moment: her fear is put away. She has loosened her arms and drawn her head back a little, and the boy has lifted his face out of her coat and turned it up to her: we now see his face from the side, low in the frame, looking up at her, grave and calmer. She looks down into his eyes: her face is calm, steady and warm, her brow smooth, her eyes soft. She is NOT smiling: her mouth is closed. Her hand still rests on the back of his head. Nothing else changes."),
 # shot 15 (the user: "Show me B but with the gap as wide as what is in the film now"): the same people, the gap between the uprights 2.8 m instead of 0.9 m
 't15c':([R8+'/layout_hands15p17w.jpg',R8+'/shot15_frame_late.jpg'],L15("only about two and a half times","reach nearly half way up it")+GAP15),      # drawn with a 2.15 m gap: the model widens gaps by about a third
 't15d':([R8+'/layout_hands15p17x.jpg',R8+'/shot15_frame_late.jpg'],L15("only about two and a half times","reach nearly half way up it")+GAP15),      # drawn with a 2.5 m gap
 # shot 13 (the user: "the people and stones in shadow feel so flat ... just a hint (very very subtle) [of moonlight] might help give some shape to the dark people? Show me a range of variations")
 **{'n13'+k:([R+'/ref_sunrise13_mid.jpg',R+'/ref_moon9.jpg'],MOON13.format(v)) for k,v in MOONS.items()},     # a to f: far too strong, and they redrew the picture (not shown)
 **{'n13'+k:([R+'/ref_sunrise13_mid.jpg'],MOON13K.format(v)) for k,v in MOONSK.items()},     # g to j: from the exact frame, kept pixel for pixel, only the light added
 # shot 15, a first frame for a draft of each picture: the same picture with every arm down (in the film the arms rise during the first seconds and then stay up)
 **{f't15{k}_down':([R+f'/t15{k}.jpg'],DOWN15) for k in 'abd'},
 't15a':([R8+'/layout_hands15p14.jpg',R8+'/shot15_frame_late.jpg'],L15("only about three times","reach a third of the way up it")),
 't15b':([R8+'/layout_hands15p17.jpg',R8+'/shot15_frame_late.jpg'],L15("only about two and a half times","reach nearly half way up it")),
}
def run(n):
    imgs,p=J[n]; open(f'{R}/{n}.txt','w').write(p)
    for t in range(3):
        try:
            r=S8.post('bytedance/seedream/v5.5/edit',{'prompt':p,'image_urls':[S8.d(i) for i in imgs],'image_size':{'width':2560,'height':1440},'num_images':1,'output_format':'jpeg'})
            urllib.request.urlretrieve(r['images'][0]['url'],f'{R}/{n}.jpg'); return n,'ok'
        except Exception as e: err=str(e)[:200]
    return n,'ERR '+err
def starts15(zoom=1.06):
    # first frames for the shot 15 drafts: each arms-down picture, 6 percent closer, so that the shot eases back a little as the arms rise (as it does in the film)
    from PIL import Image
    for k in 'abd':
        im=Image.open(f'{R}/t15{k}_down.jpg').convert('RGB'); w,h=im.size; cw,ch=round(w/zoom/2)*2,round(h/zoom/2)*2
        im.crop(((w-cw)//2,(h-ch)//2,(w+cw)//2,(h+ch)//2)).resize((w,h),Image.LANCZOS).save(f'{R}/t15{k}_start.jpg',quality=95); print(f't15{k}_start ok')
if __name__=='__main__':
    if sys.argv[1:]==['starts15']: starts15(); sys.exit()
    with ThreadPoolExecutor(8) as ex:
        for n,s in ex.map(run,sys.argv[1:] or list(J)): print(n,s,flush=True)
