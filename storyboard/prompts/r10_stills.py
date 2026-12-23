# Round 10 stills (Seedream 5.5 edit, a few cents each) -> stills/r10/<name>.jpg.   Usage: python3 -B prompts/r10_stills.py <job> [<job> ...]
# 23 Dec, the user: (1) "in the two shots we have of the sun rising in the arch, the sun isn't right against the Heel Stone ... Let's fix it." / "don't change the symmetry and
# composition of the shots. simply place the heel stone in the shot where it needs to be"; (2) "in the shot at 0:39, the mom doesn't appear to be wearing the backpack with baby".
import sys,urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'/home/user/misc/storyboard/prompts')
import r8_stills as S8
B=S8.B; R8=B+'/stills/r8'; R9=B+'/stills/r9'; R=B+'/stills/r10'
# ---- shot 4 (0:39, the boy walks between his parents): his mother carries the child on her back in the next shot, so here, from the front, we must see the sling's fastening.
S4KEEP=("Keep image 1 exactly as it is: the same very low camera looking up, the same ten-year-old boy in the centre with the burning torch of bound sticks in his left hand, the same man at the left in the plain brown hide tunic, "
        "the same woman at the right in the long tan hide coat tied at the waist, the same starry night sky, the same dim villagers with torches far behind, the same framing, the same colours, torchlight, film grain, smoke and sparks. "
        "Both adults are cut off by the top of the frame exactly as in image 1: no adult's face is shown. "
        "Change ONE thing only: THE WOMAN at the right is carrying her small daughter on her back, in the hide sling of image 2. (Image 2 shows the same woman from behind, a minute later: "
        "a big sling of pale stitched hide hangs on her back from her shoulders, and her blond two-year-old daughter sleeps in it.) In image 1 we see her from the FRONT, so here we see how the sling is fastened: ")
S4BAND=("a broad band of the same pale hide, as wide as a hand and whip-stitched along both edges with a leather thong, crosses her chest diagonally, from her left shoulder at the top of the frame down to her right hip, "
        "pulled taut by the weight on her back and tied in a heavy knot at her hip. It lies over her coat and its belt. ")
S4END=(" Nothing else changes: the boy, the man, the torch, the sky and the people behind stay exactly as they are. No baby is held in anybody's arms. Nothing modern.")
J={
 's4s_a':([R9+'/s5g_s_3.jpg',R+'/ref_sling.jpg'],S4KEEP+S4BAND+"Behind her, past her side at the right edge of the picture, we see the rounded, bulging bottom of the sling hanging on her back, and one small leg of the sleeping child, wrapped in hide, hangs out of it beside her hip."+S4END),
 's4s_b':([R9+'/s5g_s_3.jpg',R+'/ref_sling.jpg'],S4KEEP+S4BAND+"At the very top of the frame the sleeping child's small blond head rests on her mother's left shoulder, eyes closed, and one small hand lies on her mother's collar. Behind her, past her side, we see the bulging bottom of the sling on her back."+S4END),
 's4e_a':([R9+'/s5g_e_1.jpg',R+'/ref_sling.jpg'],S4KEEP+S4BAND+"Behind her arm, at the right edge of the picture, we see the rounded bulk of the sling hanging on her back."+S4END),
 's4e_b':([R9+'/s5g_e_1.jpg',R+'/ref_sling.jpg'],S4KEEP+S4BAND+"Behind her arm, at the right edge of the picture, we see the rounded bulk of the sling hanging on her back, with one small leg of the sleeping child, wrapped in hide, hanging out of it beside her hip."+S4END),
}
# ---- shot 15 (hands raised): the Heel Stone under the sun. A minute after it comes up beside the stone, the midsummer sun has climbed up and to the right and stands on the stone's tip.
S15KEEP=("Keep this photograph exactly as it is: the same people seen from behind in the same hide clothes, the same great stone arch, the same low sun burning in the middle of the gap, the same golden haze and smoke, "
         "the same low stones along the bottom of the gap, the same framing, colours and film grain. Change ONE thing only: add the Heel Stone. Far away in the distance beyond the arch, a hundred metres off, "
         "exactly below the sun, stands ONE lone rough unworked standing stone, small in the picture: a blunt, slightly leaning boulder about twice as tall as it is wide, with a rounded top. "
         "It is a soft, hazy silhouette, warm brown and much paler than the people, veiled by the glare and the smoke like the other far stones; its foot is hidden behind the low stones at the bottom of the gap. ")
J.update({
 's15h_a':([R+'/s15_now.jpg'],S15KEEP+"Its top just touches the lower edge of the sun, so the sun sits on the tip of the stone like a ball balanced on a pillar. Nothing else changes; no other new stones, no new people."),
 's15h_b':([R+'/s15_now.jpg'],S15KEEP+"Its top rises a little way into the lower part of the sun's glare, so the sun stands half behind the tip of the stone, the glare wrapping round the tip. Nothing else changes; no other new stones, no new people."),
})
# The same for the pictures the shot is rendered from (its start picture, arms down, and its end picture, arms raised), in two sizes for the user to choose between.
# (A code-drawn stone laid into the existing take was tried first and looked false, like a cut-out; it is not offered.)
S15SMALL=("Keep this photograph exactly as it is: the same people seen from behind in the same hide clothes, the same great stone arch, the same low sun burning in the middle of the gap, the same golden haze and smoke, "
          "the same low stones along the bottom of the gap, the same framing, colours and film grain. Change ONE thing only: add the Heel Stone. Far away in the distance beyond the arch, a hundred metres off, BEHIND the low stones "
          "at the bottom of the gap (which stay exactly as they are), exactly below the sun, stands ONE lone rough unworked standing stone. It is SMALL in the picture, because it is far away: no wider than the sun's bright core, "
          "and about twice as tall as it is wide: a blunt, slightly leaning boulder with a rounded top. Only its upper part shows above the low stones. It is a soft, hazy silhouette, warm brown and much paler than the people, "
          "veiled by the glare and the smoke like the other far stones. Its top just reaches the lower edge of the sun's glare, so the sun stands right on the tip of the stone. Nothing else changes; no other new stones, no new people.")
S15SAME=("Keep image 1 exactly as it is: the same people seen from behind with both arms raised high in a wide V, the same great stone arch, the same low sun, the same golden haze, the same faint shafts of shadow in the haze, "
         "the same framing, colours and film grain. Change ONE thing only: add the lone far standing stone of image 2, the Heel Stone, in exactly the same place, the same size, the same shape and the same pale hazy look as in image 2: "
         "far away beyond the arch, exactly below the sun, the sun standing on its tip. Nothing else changes; no other new stones, no new people.")
J.update({
 's15s_a':([R9+'/t15n3_start.jpg'],S15SMALL),
 's15s_b':([R9+'/t15n3_start.jpg'],S15KEEP+"Its top rises a little way into the lower part of the sun's glare, so the sun stands half behind the tip of the stone, the glare wrapping round the tip. Nothing else changes; no other new stones, no new people."),
 's15e_a':([R9+'/t15n3_vol.jpg',R+'/s15s_a.jpg'],S15SAME),
 's15e_b':([R9+'/t15n3_vol.jpg',R+'/s15s_b.jpg'],S15SAME),
})
# 23 Dec, the user, of the same shot: "0:39 - 0:47 -- weird dust is flying up from the ground all around the boy's feet as he walks". The take throws crumbs of earth and embers up
# round the feet, and its start picture already has specks in the air there. The start picture with the sling, with the air near the ground cleaned:
J['s4s_c']=([R+'/s4s_a.jpg'],"Keep this picture exactly as it is: the same boy with his torch, the same man at the left, the same woman at the right with the pale hide sling across her chest and the sleeping child at her shoulder, "
            "the same starry sky, the same dim villagers and small fires far behind, the same grass, framing, colours and film grain. Change ONE thing only: the air near the ground is clean. Remove every flying speck, "
            "crumb of earth, bit of debris, spark and ember from the air around their legs and feet and just above the grass. No dust and no dirt hangs or flies in the air. The grass is damp and undisturbed. "
            "The torch in the boy's hand keeps its flame, and a few sparks drift from the flame itself, high up, level with his hand. Nothing else changes.")
# 23 Dec, the user, before seeing these: "it looks like you might be putting the heel stone dead center, which is wrong, it should be a little to the right of the sun. look up
# pictures of it with the sun rising next to it." He is right (English Heritage: from the middle of the circle "you would see the sun rise just to the left of the Heel Stone").
# The pictures above (the stone under the sun) are not shown. The same again with the stone a little to the RIGHT of the sun:
RIGHT15=("It stands a little to the RIGHT of the sun, NOT under it: the sun itself stays exactly where it is, in the middle of the gap, and the stone stands just right of the middle, "
         "so that the stone's left side touches the right side of the sun's glare and the sun stands at the stone's upper left shoulder. The top of the stone is level with the lower half of the sun. ")
_keep15=("Keep this photograph exactly as it is: the same people seen from behind in the same hide clothes, the same great stone arch, the same low sun burning in the middle of the gap, the same golden haze and smoke, "
         "the same low stones along the bottom of the gap, the same framing, colours and film grain. Change ONE thing only: add the Heel Stone. Far away in the distance beyond the arch, a hundred metres off, "
         "stands ONE lone rough unworked standing stone: a blunt, slightly leaning boulder about twice as tall as it is wide, with a rounded top. ")
_look15=("It is a soft, hazy silhouette, warm brown and much paler than the people, veiled by the glare and the smoke like the other far stones; its foot is hidden behind the low stones and the smoke at the bottom of the gap. "
         "Nothing else changes; no other new stones, no new people.")
S15SAMER=S15SAME.replace("exactly below the sun, the sun standing on its tip","a little to the RIGHT of the sun, its left side touching the sun's glare, the sun at its upper left shoulder")
assert S15SAMER!=S15SAME
J.update({
 's15r_a':([R9+'/t15n3_start.jpg'],_keep15+"It is SMALL in the picture, because it is far away: no wider than the sun's bright core. "+RIGHT15+_look15),
 's15r_b':([R9+'/t15n3_start.jpg'],_keep15+"It is about one and a half times as wide as the sun's bright core. "+RIGHT15+_look15),
 's15q_a':([R9+'/t15n3_vol.jpg',R+'/s15r_a.jpg'],S15SAMER),
 's15q_b':([R9+'/t15n3_vol.jpg',R+'/s15r_b.jpg'],S15SAMER),
})
# 23 Dec, 3:50 PM EST, the user on card J, about s4s_c / s4e_b: "That sling isn't anything like what she wears elsewhere. Be more careful. Study in depth all the other shots. Make no mistakes."
# He is right: those put a hammock sling across her FRONT with the child at her chest. Studied frame by frame (the mother take, 0:51 to 1:04; the family shot, 2:46):
#   - the child rides on her BACK, in a big SACK of pale grey-tan hide pieced from large panels, the seams whip-stitched with dark thong in long straight lines that cross in a diamond pattern;
#   - the sack hangs from her RIGHT shoulder, where its mouth is bunched and knotted on top of the shoulder, and lies diagonally across her whole back down to her LEFT hip, where its rounded
#     bottom bulges out past her side;
#   - the child (blond curls, about two, asleep, a rim of dark brown fleece under her chin) shows only as a head at the top of the sack, against the back of her mother's LEFT shoulder;
#   - nothing of it is in front of her except the band that must carry it: from her right shoulder across her chest to her left hip. No knot at the hip, no bundle in front.
# Seen from the front (shot 4), her right is the picture's left. Her coat in shot 4 (tan, wrap-over front, fleece edging, thin leather belt) stays as it is.
S4T=("Keep image 1 exactly as it is: the same very low camera looking up, the same ten-year-old boy in the centre with the burning torch of bound sticks in his left hand, the same man at the left in the plain brown hide tunic, "
     "the same woman at the right in the long tan hide coat with the fleece edging and the thin leather belt, the same starry night sky, the same dim villagers with torches far behind, the same framing, colours, torchlight, film grain and smoke. "
     "Both adults are cut off by the top of the frame exactly as in image 1: no adult's face is shown. "
     "Change ONE thing only. THE WOMAN at the right carries her small daughter ON HER BACK, in the hide sack shown in images 2 and 3. (Images 2 and 3 show this same woman from BEHIND a minute later: a big sack of pale grey-tan hide, "
     "pieced from large panels joined by dark whip-stitched thong seams, hangs on her back from her right shoulder, and her blond two-year-old daughter sleeps in it, only her head showing.) "
     "In image 1 we see the woman from the FRONT, so the sack and the child are BEHIND her, hidden by her own body. From the front only this shows: ")
S4T1=("THE BAND: the sack hangs from her RIGHT shoulder, which is on the LEFT side of her in the picture, the side nearer the boy and his torch. On top of that shoulder the pale hide is bunched together. From there one broad, soft, creased band "
      "of the same pale grey-tan hide, a hand and a half wide, with a seam of dark thong whip-stitching running along it, comes down diagonally across her chest, over her coat and over its belt, to her LEFT hip, "
      "which is on the RIGHT side of her in the picture; there it passes under her left arm and goes round her side to her back. It is pulled taut by the weight behind her. ")
S4T2=("THE BOTTOM OF THE SACK: behind her left hip, at the right-hand edge of her body in the picture, below her left elbow, the rounded lower end of the sack bulges out a little past her side: the same pale grey-tan hide panels "
      "with dark whip-stitched seams, heavy and full. ")
S4T3=("THE CHILD, only a glimpse: just behind her left shoulder, at the top right of her, mostly hidden behind her shoulder and upper arm, the top of the sack and the small blond curly head of her sleeping daughter "
      "resting against the back of her mother's shoulder, eyes closed. ")
S4TEND=("The child is NOT in front of her: not on her chest, not at her side, not on her hip, not in her arms. There is NO knot and NO bundle at her chest, waist or hip: in front there is only the one flat diagonal band. "
        "Her coat, its fleece edging, its belt, her arms, her hands and her legs stay exactly as they are. Nothing else changes: the boy, the man, the torch, the sky and the people behind stay exactly as they are. Nothing modern.")
_refs=[R+'/ref_sack_a.jpg',R+'/ref_sack_b.jpg']
J.update({
 's4t_a':([R9+'/s5g_s_3.jpg']+_refs,S4T+S4T1+S4T2+S4TEND),
 's4t_b':([R9+'/s5g_s_3.jpg']+_refs,S4T+S4T1+S4T2+S4T3+S4TEND),
 's4t_c':([R9+'/s5g_s_3.jpg']+_refs,S4T+S4T1+S4TEND+" Apart from the band, nothing of the sack or of the child can be seen from here."),
})
# s4t_a drew a satchel at her side and s4t_b the sack in front again: both wrong. s4t_c is right: only the band, from the bunched knot on her right shoulder across her chest to her left hip.
# From this low camera in front, the child (behind her shoulder blade) is hidden by her body; the one other part that can show is the sack's bottom, which in the take bulges past her left hip.
S4U=("Keep image 1 exactly as it is: the boy with his torch, the man at the left, the woman at the right in her tan coat, and the broad band of pale stitched hide that crosses her chest from the bunched knot on her shoulder "
     "(left side of her in the picture) down to her hip (right side of her in the picture). The same framing, colours, torchlight, grain. Add ONE thing only. That band carries a big sack of the same pale grey-tan hide on her BACK, "
     "shown in image 2 (the same woman from behind): large hide panels joined by dark whip-stitched thong seams. From the front nearly all of the sack is hidden behind her body. ")
S4UEND=(" Her arm and hand stay exactly as they are, in FRONT of it. The band runs round her side into it. No child is visible from here, no bag or bundle hangs in front of her, and nothing else in the picture changes.")
J.update({
 's4u_a':([R+'/s4t_c.jpg',R+'/ref_sack_a.jpg'],S4U+"Show only this: at her hip on the right side of the picture, BEHIND her hanging left arm, the rounded bottom of the sack shows a hand's width past the outline of her body, "
          "a soft rounded bulge of pale grey-tan hide with one dark whip-stitched seam, warm where the torchlight reaches it and dark against the night sky."+S4UEND),
 's4u_b':([R+'/s4t_c.jpg',R+'/ref_sack_a.jpg'],S4U+"Show only this: BEHIND her left arm, from her elbow down to her hip on the right side of the picture, the full rounded side of the sack on her back shows past the outline of her body, "
          "two hands wide: soft pale grey-tan hide panels with dark whip-stitched seams crossing it, heavy with the weight of the sleeping child inside, warm where the torchlight reaches it."+S4UEND),
 # the end picture: she is at the right edge, only her right arm, her belt and part of her coat in frame. The band crosses what we see of her.
 's4v_a':([R9+'/s5g_e_1.jpg',R+'/s4t_c.jpg'],"Keep image 1 exactly as it is: the same low camera looking up, the same boy in the centre with his burning torch, the same man at the left, the same woman's coat, arm and hand at the right edge, the same starry sky, "
          "framing, colours, torchlight and grain. Change ONE thing only: the woman at the right edge wears the same broad band of pale grey-tan stitched hide as in image 2 (the same woman a few seconds earlier). In image 1 only a part of her is in frame, "
          "so we see only a part of the band: it comes down from the top of the frame, from her shoulder, and crosses her chest and her belt diagonally, running down and to the RIGHT, out of the right edge of the picture. "
          "It is a hand and a half wide, soft and creased, with a seam of dark thong whip-stitching along it, lying flat over her coat. No sack, no bundle and no child are in frame. Nothing else changes."),
})
# s4u_a / s4u_b drew the sack hanging low at her side like a satchel: not what the take shows (there it sits on her back, shoulders to hip). Left out. The start picture is s4t_c (the band only),
# with the air near the ground cleaned (his note on the dust, 0:39 to 0:47); the end picture is s4v_a.
J['s4w_a']=([R+'/s4t_c.jpg'],"Keep this picture exactly as it is: the same boy with his torch, the same man at the left, the same woman at the right in her tan coat with the broad band of pale stitched hide crossing her chest "
            "from the bunched knot on her shoulder down to her hip, the same starry sky, the same dim villagers and small fires far behind, the same grass, framing, colours and film grain. Change ONE thing only: the air near the ground is clean. "
            "Remove every flying speck, crumb of earth, bit of debris, spark and ember from the air around their legs and feet and just above the grass. No dust and no dirt hangs or flies in the air. The grass is damp and undisturbed. "
            "The torch in the boy's hand keeps its flame, and the far fires behind stay as they are. Nothing else changes.")
# 23 Dec, about 4:20 PM EST, the user in the chat: the film is the WINTER solstice sunrise; the Heel Stone "is not involved"; "we need to reconceive the 'after the boy's eyes' shot. And remove the
# heelstone from all shots." The sun should come up in the great trilithon, as shot 15 (hands raised) already shows. (Fact, told to him: at the real Stonehenge the great trilithon frames the
# midwinter sunSET; the midwinter sunrise is in the south-east. English Heritage.) Concept pictures for a new shot 13, the boy's point of view. Nothing is rendered from them without his yes.
G13=("Make a new picture in exactly the photographic style, light and mood of image 1: the first moment of sunrise, the sky above still night-blue with a band of deep orange low on the horizon, deep blacks, "
     "strong contrast, 16mm film grain, people in hide and fur clothes seen from behind as dark shapes with a thin warm rim of light on their hair and shoulders. As in image 1, we stand in the crowd: "
     "the same kind of people stand close in front of us with their backs to us, out of focus at the bottom and sides of the frame, and we look past their heads and shoulders. "
     "But here they face THE GREAT TRILITHON, the same one as in image 2: the tallest structure of the temple, two enormous rough grey sarsen uprights with one massive lintel across their tops, "
     "seen straight on from the front, exactly in the middle of the frame, towering over the people. Its faces toward us are in shadow, dark blue-grey, rough and pitted. "
     "Through the tall gap between its two uprights we see the far flat horizon, and THE SUN HAS JUST RISEN THERE: a small, sharp, round white-gold disc, its whole disc just clear of the horizon, "
     "exactly in the middle of the gap, with a soft orange glow in the sky round it. Its light comes through the gap toward us and lies as a long narrow band on the dark grass. "
     "Left and right of the great trilithon, further off, the lower lintelled stones of the temple stand dark against the sky. ")
G13END=(" Nothing stands in the gap but the sun: no lone standing stone on the horizon, no people in the gap. No lens flare, no streak of light across the picture, no drawn rays. "
        "Nobody raises their arms, nobody turns round, no faces are seen. No torches, no fire. Nothing modern.")
J.update({
 's13g_a':([R8+'/s2dawn_last.jpg',R9+'/t15n3_start.jpg'],G13+"FRAMING: the camera is at the eye height of a ten-year-old boy, level. The great trilithon fills the middle of the frame from the grass to near the top edge."+G13END),
 's13g_b':([R8+'/s2dawn_last.jpg',R9+'/t15n3_start.jpg'],G13+"FRAMING: a long lens, close: the gap between the two uprights and the sun in it fill the middle of the frame, the lintel just inside the top edge; "
           "the dark shoulders and heads of two adults close to us frame the left and right edges, so that we look between them, from the eye height of a ten-year-old boy."+G13END),
 's13g_c':([R8+'/s2dawn_last.jpg',R9+'/t15n3_start.jpg'],G13+"FRAMING: the camera is low, at the eye height of a ten-year-old boy, and tilted up a little: the great trilithon looms very tall above us, its lintel high in the frame, "
           "the sun low in the gap; the adults in front of us are tall dark shapes, seen from the waist up, at the sides of the frame."+G13END),
 's13g_d':([R8+'/s2dawn_last.jpg',R9+'/t15n3_start.jpg'],G13+"FRAMING: wide and symmetrical, as in image 1: the heads and shoulders of the crowd run across the bottom of the frame, the great trilithon stands in the exact centre a little further off, "
           "about half the height of the frame, with the lower lintelled stones spreading left and right behind it like wings."+G13END),
})
# s13g_b and s13g_d came back with another stone standing inside the gap beside the sun (it would read as a Heel Stone): redone with the gap empty.
G13OPEN=(" THE GAP IS EMPTY AND OPEN from the grass to the lintel: inside it we see only the bare far horizon, the sky and the sun. No other stone, pillar or trilithon is visible inside the gap or behind it.")
J.update({
 's13g_b2':([R8+'/s2dawn_last.jpg',R9+'/t15n3_start.jpg'],G13+"FRAMING: a long lens, close: the gap between the two uprights and the sun in it fill the middle of the frame, the lintel just inside the top edge; "
           "the dark shoulders and heads of two adults close to us frame the left and right edges, so that we look between them, from the eye height of a ten-year-old boy."+G13OPEN+G13END),
 's13g_d2':([R8+'/s2dawn_last.jpg',R9+'/t15n3_start.jpg'],G13+"FRAMING: wide and symmetrical, as in image 1: the heads and shoulders of the crowd run across the bottom of the frame, the great trilithon stands in the exact centre a little further off, "
           "about half the height of the frame, with the lower lintelled stones spreading left and right behind it like wings."+G13OPEN+G13END),
})
def run(n):
    imgs,p=J[n]; open(f'{R}/{n}.txt','w').write(p)
    for t in range(3):
        try:
            r=S8.post('bytedance/seedream/v5.5/edit',{'prompt':p,'image_urls':[S8.d(i) for i in imgs],'image_size':{'width':2560,'height':1440},'num_images':1,'output_format':'jpeg'})
            urllib.request.urlretrieve(r['images'][0]['url'],f'{R}/{n}.jpg'); return n,'ok'
        except Exception as e: err=str(e)[:200]
    return n,'ERR '+err
if __name__=='__main__':
    with ThreadPoolExecutor(8) as ex:
        for n,s in ex.map(run,sys.argv[1:] or list(J)): print(n,s,flush=True)
