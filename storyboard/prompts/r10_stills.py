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
# 23 Dec, 5:25 PM EST, the user sent photos of the winter solstice sunrise at Stonehenge ("Here's some photos showing the winter solstice sunrise at Stonehenge", "Here's more. Great shots."):
# the sun in the gap of a trilithon (a tall narrow slit in some, a doorway in others), the long shadows of the uprights raking toward the camera with a lane of light between them, the crowd
# in silhouette facing the stones. New framings of shot 13 built on those looks. His photos are described in words here, not sent anywhere. Image 1 is the film's own frame of shot 15.
K13=("Image 1 is a frame from a film: prehistoric people in hide and fur clothes stand with their backs to us before the great trilithon of their temple at sunrise. Make a NEW frame of the SAME film: "
     "the same place, the same people, the same stones, the same photographic style (16mm film grain, deep blacks, strong contrast, natural colour). It is the shot that comes a moment BEFORE image 1: "
     "what a ten-year-old boy standing in this crowd sees. The camera is at his eye height, level, inside the crowd: adults stand close in front of him and beside him with their backs to us, "
     "their heads and shoulders higher than the camera, soft and out of focus at the edges of the frame, and he looks between them. Cold clear dawn: the sky deep blue overhead, paling to gold and orange low down "
     "near the sun. Green grass, no frost, no snow. ")
K13END=(" Nothing stands in the gap but the sun and the far flat horizon: no lone standing stone, no people in the gap. No lens flare streak across the frame, no star-shaped spikes on the sun, no drawn rays: "
        "only natural glare and softly glowing mist. Nobody raises their arms. Nobody turns to the camera, no faces are seen. No torches, no fire. Nothing modern.")
_k=[R+'/ref_s15_film.jpg',R8+'/s2dawn_last.jpg']
J.update({
 's13k_slit':(_k,K13+"WHAT HE SEES: the two enormous uprights of the great trilithon fill the middle of the frame, close and towering. From where he stands they are so near each other that the gap between them is only "
              "A TALL NARROW SLIT, about one fifth as wide as one upright. The lintel lies across their tops at the top edge of the frame. THE RISEN SUN stands inside the slit, low, its whole disc clear of the horizon: "
              "a blinding white-gold disc as wide as the slit, its glare spilling over both stone edges; the inner faces of the slit glow orange. The faces of the stones toward us are in blue-grey shadow, rough and pitted. "
              "A single narrow blade of gold light comes through the slit straight toward the camera, across the grass and the people it touches: a thin gold line on a shoulder, on hair, in the thin mist. "
              "Everyone else is in cool blue shadow with a faint warm rim."+K13END),
 's13k_lane':(_k,K13+"WHAT HE SEES: the great trilithon exactly as in image 1 (the same wide doorway gap between its two uprights, the same lintel), straight ahead in the exact middle of the frame, about 15 metres away, "
              "its lintel just inside the top edge. THE RISEN SUN stands low in the middle of the gap, its whole disc just clear of the horizon: a blinding white-gold disc with a warm glow in the thin mist round it, as in image 1. "
              "The two uprights cast long dark shadows straight toward us across the grass and across the crowd, and BETWEEN the two shadows A LANE OF GOLD SUNLIGHT runs from the gap straight to the camera: "
              "the people standing in the lane are edged with gold, their hair and shoulders glowing, and the thin mist glows in the lane; the people in the shadows left and right are dark blue shapes."+K13END),
 's13k_sil':(_k,K13+"WHAT HE SEES: the great trilithon as in image 1 (the same wide doorway gap), straight ahead in the middle of the frame, its lintel near the top edge. "
              "Everything is seen against the light: the stones and the people are near-black silhouettes, and the sky behind the trilithon is a great pale-gold glow round the sun, fading to deep blue at the top of the frame. "
              "THE RISEN SUN is a small blinding disc low in the gap, its whole disc just clear of the horizon. Thin gold rims run along the heads and shoulders nearest to us. The heads of the crowd fill the lower third of the frame."+K13END),
 's13k_wide':(_k,K13+"WHAT HE SEES, a wider view: the crowd fills the lower half of the frame, dozens of heads and backs, all facing away from us. The great trilithon as in image 1 (the same wide doorway gap) stands about 25 metres away "
              "in the exact centre, about half the height of the frame, with the lower lintelled stones of the temple to its left and right. THE RISEN SUN stands low in its gap, its whole disc just clear of the horizon, "
              "with a warm glow in the thin mist. A lane of gold sunlight runs from the gap through the crowd toward us, between the long shadows of the two uprights; the people in the lane are edged with gold, the others are dark."+K13END),
})
# The first four came back with a child standing in front of the camera (wrong: the camera IS the boy) and with other stones inside the gap or beside the sun (they would read as a Heel Stone).
# s13k_sil showed the lintelled circle with a lone stone by the sun: dropped. The other three are cleaned up here, keeping everything else.
KFIX=("Keep image 1 exactly as it is: the same framing, the same stones, the same adults, the same light, sky, grass, film grain and colour. Change only these things. "
      "ONE: remove the child who stands in the foreground at the bottom of the frame with the back of his head to us; where he stood we see the sunlit grass and the legs and backs of the adults beyond. "
      "Every person in the picture is an adult. ")
KEND=" Nothing else changes. No lens flare streak, no star-shaped spikes on the sun. No faces, nobody raises their arms, nothing modern."
J.update({
 's13k_slit2':([R+'/s13k_slit.jpg'],KFIX+"TWO: remove the single short standing stone that stands alone to the right of the great trilithon, between it and the big stone at the right edge; there we see open sky, the far horizon and people. "
               "THREE: the sun in the slit has no horizontal streak through it: it is a clean round blinding disc with a soft glow."+KEND),
 's13k_lane2':([R+'/s13k_lane.jpg'],KFIX+"TWO: the wide gap between the two uprights of the great trilithon is EMPTY: remove the small trilithon and the standing stones that are seen inside the gap and behind the sun. "
               "Inside the gap we see only the far flat horizon, the glowing sky and the sun, and the people standing in front."+KEND),
 's13k_wide2':([R+'/s13k_wide.jpg'],KFIX+"TWO: the wide gap between the two uprights of the great trilithon is EMPTY: remove the small trilithon and the standing stones that are seen inside the gap and behind the sun. "
               "Inside the gap we see only the far flat horizon, the glowing sky and the sun, and the crowd in front."+KEND),
})
# 23 Dec, about 5:30 PM EST, the user in the chat, on shot 11 (the father points, 2:06): "While we're at it, let's fix the father pointing shot. It bothers me that he's pointing to the side and that
# the sun appears already risen by just a bit. But I like seeing his fingers pointing. Thoughts?"  Ideas as stills: he points AT the great trilithon, where the sun will rise in the next shots;
# the dawn is only a dull red band with no bright spot. Image 1 is the film's own frame of the shot, image 2 the film's frame of the great trilithon (shot 15).
M11=("Image 1 is a frame from a film: the last of the night just before dawn. Two enormous dark standing stones frame the picture at the left and right edges, and between them a kneeling man and a seated boy "
     "are black silhouettes against the night sky; the man points. Make a NEW frame of the same film in exactly the same photographic style: the same night-blue sky with stars, the same black silhouettes, "
     "the same low camera down in the grass, the same 16mm film grain, deep blacks. ")
M11LIGHT=(" THE LIGHT: the very first hint of dawn and nothing more: a low thin band of dull deep red and violet lies along the far horizon, a touch stronger behind the gap of the great trilithon. "
          "There is NO bright spot, no orange, no yellow, no sun and no glare anywhere: the sun has not risen. The sky above is still full night, with stars. "
          "No lone standing stone on the horizon. No torches, no fire, no other people. Nothing modern.")
_m=[R+'/ref_s11_film.jpg',R+'/ref_s15_film.jpg']
J.update({
 's11m_a':(_m,M11+"THE VIEW: as in image 1 the two huge dark stones frame the picture left and right and the man and the boy are between them, the man kneeling on the left, the boy sitting close beside him. "
           "But now we see them from BEHIND AND TO THE LEFT, a three-quarter back view: they look away from us into the distance. Far out there, in the right-hand third of the frame, stands THE GREAT TRILITHON of image 2 "
           "(two tall uprights with one lintel across their tops, a doorway-wide gap between them): small in the distance, a black silhouette against the sky. The man's arm is stretched out toward it, raised a little: "
           "his arm, hand and pointing index finger are a clean black silhouette against the sky, and the fingertip points exactly at the gap of the trilithon. The boy's head is turned the same way."+M11LIGHT),
 's11m_b':(_m,M11+"THE VIEW: over the shoulder. The camera is close behind the kneeling man and the seated boy, at the height of the boy's head: at the left edge the man's dark shoulder and the back of his head, "
           "at the bottom right the back of the boy's tousled head, both soft and close. The man's arm reaches from his shoulder into the middle of the frame, large: his hand and pointing index finger are a clean black "
           "silhouette against the sky. Straight ahead, about thirty metres away, in the middle of the frame, stands THE GREAT TRILITHON of image 2 (two tall uprights with one lintel across their tops, a doorway-wide gap "
           "between them), a towering black silhouette against the sky, and the fingertip points exactly into its dark gap. The two huge dark stones of image 1 are not in this view."+M11LIGHT),
 's11m_c':([R+'/ref_s11_film.jpg',R+'/ref_s14_film.jpg'],M11+"THE VIEW: from the front. The camera is low in the grass a few steps in front of them. The man of image 2 (the father: long greying hair, greying beard, "
           "plain brown hide tunic) kneels close beside the boy of image 2 (ten years old, tousled brown hair, hide tunic), his face near the boy's. He stretches his arm out TOWARD US and a little past the camera, to the left of the lens, "
           "pointing at something behind us: his hand and pointing index finger are large and clear in the foreground. Both look where he points, past the camera, their eyes wide and grave, mouths closed, unsmiling. "
           "Behind them the two huge dark stones of image 1 and the starry night sky. They are lit only by the faint cold blue of the last of the night, and on their faces there is the faintest breath of dull red, "
           "almost nothing, from the horizon they are looking at. No bright light on them, no orange, no sun, no glare. No torches, no fire, no other people. Nothing modern."),
})
# 23 Dec, 6:00 PM EST, the user on card K: "In each sequence where you have 2 shots of the trilithon you have no consistency in the gap between the upright stones."
# Measured (scratch tool gap.py): the film's hands-raised shot has a gap 1.15 to 1.2 times as wide as one upright, with small distant stones seen through it; E had 0.27, and E, F and G all had the gap emptied.
# So the new sunrise frame is made FROM the film's own first frame of the hands-raised shot (stills/r10/ref_s15_start.jpg, 2:58), with every stone left exactly as it is.
KEEP15=("Keep image 1 exactly as it is: the same camera direction and framing, and above all THE SAME STONES. Every stone stays exactly where it is, with exactly the same shape and size: the two uprights of the great trilithon, "
        "the gap between them exactly as wide as it is now, the lintel across their tops, the small distant stones seen through the gap, and the other stones at the left and right of the frame. "
        "The same sky, the same sun in the same place in the gap, the same glowing mist, the same grass, the same film grain and colour. Do not move, reshape, add or remove any stone. ")
BOY15=("Change only the people nearest the camera: the camera is now at the eye height of a ten-year-old boy standing in this crowd, so the adults nearest to us are closer and larger. "
       "At the left edge and at the right edge of the frame an adult stands close to us with their back to us: a shoulder, an upper arm and the back of a head, large, dark, soft and out of focus, cut off by the edge of the frame, "
       "their heads higher than the camera. Between them we look through to the same people standing further ahead and to the same trilithon. Everybody has their arms down at their sides. "
       "There is no child in front of the camera. Nobody turns round, no faces are seen. Hide and fur clothes, nothing modern.")
LANE15=(" And one thing in the light: the two uprights of the great trilithon cast long dark shadows straight toward us across the grass and across the crowd, and BETWEEN the two shadows a lane of gold sunlight "
        "runs from the gap to the camera: the people standing in the lane are edged with gold on their hair and shoulders and the thin mist glows in the lane; the people in the two shadows are dark blue shapes. "
        "No lens flare streak, no star-shaped spikes on the sun.")
_n=[R+'/ref_s15_start.jpg']
J.update({'s13n_i':(_n,KEEP15+BOY15), 's13n_j':(_n,KEEP15+BOY15+LANE15), 's13n_j2':(_n,KEEP15+BOY15+LANE15+" The sun is a clean round blinding white-gold disc, its whole disc just clear of the far horizon.")})
# s13n_i kept the stones (gap 0.148 of the frame width against the film's 0.151) but put a fair-haired child in the crowd: taken out here. s13n_j2 came back with a blue haze over the people: dropped.
KEEPI=("Keep image 1 exactly as it is: the same framing, the same stones in the same places with the same shapes, the same gap between the two uprights, the same lintel, the same distant stones seen through the gap, "
       "the same two large adults close to us at the left and right edges, the same crowd, the same sun, sky, mist, grass, film grain and colour. Change only this: ")
NOCHILD=("remove the fair-haired child in the fur top who stands with their back to us in the right half of the picture, in front of the adult in the dark red tunic. Where the child stood we see the adult in the dark red tunic "
         "from head to foot, the grass and the glowing mist. Every person in the picture is an adult. Nobody raises their arms, nobody turns round.")
J.update({'s13n_i2':([R+'/s13n_i.jpg'],KEEPI+NOCHILD),
          's13n_i3':([R+'/s13n_i.jpg'],KEEPI+NOCHILD+" And one thing in the light: every person standing in the crowd casts a long dark shadow straight toward us across the grass, and the two uprights of the great trilithon "
                     "cast long dark shadows toward us too, with a lane of gold sunlight between them running from the gap to the camera. No lens flare streak, no star-shaped spikes on the sun.")})
# 23 Dec, 6:31 PM EST, the user on card K: "Show me 5 options for width of trilithon legs."
# Five widths of the two uprights on new frame 1 (the same view as the film's hands-raised shot). The lintel and the outer edges of the uprights stay; the inner edges move, so the gap changes with the legs.
# In the film now: each upright 0.126 of the frame width, the gap 0.149 (gap / upright 1.18). Every result is measured (scratch tool gap.py) before it is shown.
LEGKEEP=("Keep image 1 exactly as it is: the same framing and camera, the same people in the same places, the same sun in the same place on the horizon, the same sky, mist, grass, film grain and colour, "
         "the same lintel stone lying across the top (same place, same size, same shape), and the same other stones at the left and right edges. "
         "Change ONLY the two tall upright stones of the great trilithon, the two that carry the lintel: ")
LEGEND=(" The uprights are still rough, weathered, slightly uneven grey sarsen stones with the same surface and the same dawn light on them, not smooth pillars. "
        "The sun stays exactly in the middle of the gap, low on the horizon. No lens flare streak, no star-shaped spikes on the sun. Every person stays as in image 1.")
def _thin(frac,gap): return (LEGKEEP+"make both uprights more slender: each one is now "+frac+" as thick as it is in image 1. Each upright still stands under its own end of the lintel, with its OUTER edge exactly where it is now; "
        "only its INNER edge moves outward, away from the middle. So the open gap between the two uprights is wider than in image 1: "+gap+", and through the wider gap we see more open dawn sky and far horizon."+LEGEND)
def _thick(frac,gap): return (LEGKEEP+"make both uprights broader: each one is now "+frac+" as thick as it is in image 1. Each upright's OUTER edge stays exactly where it is now; "
        "only its INNER edge moves inward, toward the middle. So the open gap between the two uprights is narrower than in image 1: "+gap+"."+LEGEND)
_l=[R+'/s13n_i2.jpg']
J.update({'s13leg_1':(_l,_thin("only a little more than half","the gap is more than three times as wide as one upright")),
          's13leg_2':(_l,_thin("about four fifths","the gap is twice as wide as one upright")),
          's13leg_4':(_l,_thick("about one and a quarter times","the gap is only about half as wide as one upright, a tall doorway of bright sky")),
          's13leg_5':(_l,_thick("nearly one and a half times","the gap is a tall narrow slit of bright sky, only about a quarter as wide as one upright, just wide enough for the sun to shine through"))})
# Measured: s13leg_1 came out at 0.100 of the frame width per upright and s13leg_2 at 0.107 (too close to tell apart), and s13leg_1 lost the small distant stones in the gap.
# So s13leg_2 is the "a little slimmer" option and a clearly slimmer one is made here, with the distant stones kept.
def _thin2(frac,gap): return (LEGKEEP+"make both uprights much more slender: each one is now "+frac+" as thick as it is in image 1, a tall slim standing stone. Each upright still stands under its own end of the lintel, "
        "with its OUTER edge exactly where it is now; only its INNER edge moves outward, away from the middle. So the open gap between the two uprights is much wider than in image 1: "+gap+". "
        "Everything that image 1 shows inside the gap stays: the sun, the glowing mist, the small distant stones and the people standing there."+LEGEND)
J.update({'s13leg_0a':(_l,_thin2("only half","the gap is four times as wide as one upright")),
          's13leg_0b':(_l,_thin2("only two fifths","the gap is five times as wide as one upright"))})
# s13leg_0b (0.087 of the frame width per upright) is the slimmest option. s13leg_2 lost the distant stones in the gap, so the "a little slimmer" option is made again with them kept.
J['s13leg_2b']=(_l,LEGKEEP+"make both uprights a little more slender: each one is now about four fifths as thick as it is in image 1. Each upright still stands under its own end of the lintel, "
        "with its OUTER edge exactly where it is now; only its INNER edge moves outward a little, away from the middle. So the open gap between the two uprights is a little wider than in image 1: about one and a half times as wide as one upright. "
        "Everything that image 1 shows inside the gap stays: the sun, the glowing mist, the small distant stones and the people standing there."+LEGEND)
# 24 Dec, 7:49 PM EST, the user on card K: "Why are w repeating the hands shot so closely. The sun is supposed to be barely risen"
# The frames above (s13n_*) were the hands-raised frame over again with the sun fully up: withdrawn. The sunrise is remade from the film's OWN sunrise shot (stills/r10/ref_s13_film_end.jpg, 2:45:
# nearly night, the sun a sliver, the people's backs close to the camera) and only its stones change: the great trilithon of the hands-raised shot (image 2) instead of the row of uprights, and no Heel Stone.
P13KEEP=("Image 1 is the shot to keep: the same nearly-night light, the same dark indigo sky with the band of deep red and orange glow low on the horizon, the same dark grass, the same film grain, "
         "and the same people in the foreground, close to the camera, dark shapes seen from behind from the eye height of a boy standing among them. Do not brighten anything: it is the very first moment of sunrise and everything is still dark. "
         "Change only the stones. Remove the whole row of uprights with its long line of lintels, and remove the small lone stone that stands on the horizon beside the sun. ")
P13TRI=("In their place we face the stones of image 2, seen in the dark{far}: in the middle of the frame stands the great trilithon of image 2, with exactly the proportions it has in image 2: "
        "two massive rough uprights, the open gap between them a little wider than one upright, and one single huge lintel lying across the tops of just these two uprights. It is the tallest thing in the frame{size}; "
        "there is dark sky above its lintel and on both sides of it. To the left and to the right of it, lower and a little further off, stand the other stones of image 2: the lower trilithon on the left and the lower trilithon on the right, "
        "and more standing stones of the same monument beyond them. All the stones are near-black silhouettes against the dark sky, with only the faintest red light on the edges that face the gap. ")
P13SUN=("The sun is barely risen: only a thin sliver, the top edge of a deep red-orange disc, sits on the far flat horizon exactly in the middle of the gap of the great trilithon. Nothing else is in the gap: only the far horizon, "
        "the sliver of sun and the red glow. The long faint shadows of the two uprights fall toward us across the grass. No lens flare, no rays, no star-shaped spikes, no mist glow.")
_p=[R+'/ref_s13_film_end.jpg',R+'/ref_s15_start.jpg']
J.update({'s13p_a':(_p,P13KEEP+P13TRI.format(far='',size=', filling about two thirds of the height of the frame')+P13SUN),
          's13p_b':(_p,P13KEEP+P13TRI.format(far=' and from further back',size=', but it fills only about half of the height of the frame, so we see the monument around it')+P13SUN),
          's13p_c':(_p,P13KEEP+P13TRI.format(far='',size=', filling about two thirds of the height of the frame, and we see it between the dark backs of the people in the foreground')+P13SUN)})
# Measured: s13p_b has the film's trilithon (gap / upright 1.21 against the film's 1.19) and nothing in the gap. s13p_a and s13p_c came out with a narrower gap (0.9 to 0.97) and a small stone beside the sun: not shown as they are.
# s13p_c2: the closer view, mended. s13p_b_end / s13p_c2_end: how the shot ends, the sun at about half its disc (what he approved for this shot on 23 Dec), with the people slightly moved so the take is not frozen.
P13FIX=("Keep image 1 exactly as it is: the same framing, the same nearly-night light, sky, glow, grass and film grain, the same people in the foreground, the same stones. Change only two things. "
        "One: remove the small dark stone that stands inside the gap of the great trilithon, low down beside the sun; inside the gap there is now nothing but the far flat horizon, the sliver of sun and the red glow. "
        "Two: the two uprights of the great trilithon stand a little further apart: the open gap between them is now a little wider than one upright is thick. The lintel still lies across the tops of both. The sun stays exactly in the middle of the gap.")
P13END=("Keep image 1 exactly as it is: the same framing, the same stones in the same places with the same shapes, the same nearly-night sky, grass and film grain. Change only this: a little time has passed. "
        "The sun has risen a little: now about half of its deep red-orange disc stands above the far horizon, in the same place, exactly in the middle of the gap of the great trilithon. The glow around it on the horizon is a little stronger and warmer, "
        "and the edges of the stones that face the gap catch a little more red light. Everything else is still dark; the sky overhead is still night-dark. "
        "The people in the foreground are the same people in the same places, still seen from behind, but each has moved slightly as living people do: one has lifted their head a little, another has shifted their weight and turned their head slightly toward the sun, "
        "and their hair has moved in a breath of wind. Nobody raises their arms. No lens flare, no rays, no star-shaped spikes.")
J.update({'s13p_c2':([R+'/s13p_c.jpg'],P13FIX), 's13p_b_end':([R+'/s13p_b.jpg'],P13END)})
J['s13p_c2_end']=([R+'/s13p_c2.jpg'],P13END)
# 24 Dec, 7:52 to 7:55 PM EST, the user on card K, about the film's own sunrise shot: "The sun is supposed to be whatever it would be *after* the boy has it in his eyes. So probably more than a sliver
# on the horizon. But definitely not full blast as in the hands shot" / "Yes but this framing (people and arches as is)" / "Btw we don't need the great trilithon in this shot, I like saving that for the
# hands shot. These stones as is are good for this shot". So: the film's shot exactly (stills/r10/ref_s13_film_start.jpg, its first frame), the Heel Stone out (his 23 Dec decision), and the sun higher.
Q13=("Keep image 1 exactly as it is: the same framing and camera, the same people in the same places seen from behind, the same row of great uprights with the long line of lintels across their tops, "
     "every stone in the same place with the same shape and size, the same grass, the same film grain. Change only two things. "
     "ONE: remove the small lone stone that stands far off on the horizon inside the middle gap. Inside the middle gap there is now nothing but the far flat horizon, the sun and the sky. "
     "TWO: the sun has risen further. In the middle gap, exactly where the red glow on the horizon is brightest in image 1, ")
Q13END=(" It is a clean round disc with a sharp edge, cut off flat along the bottom by the horizon where it is still partly below it. No lens flare, no streak of light, no rays, no star-shaped spikes, no white glare. "
        "It is still the first minutes of dawn and NOT daylight: the sky overhead stays dark blue-violet, the stones and the people stay dark shapes, and only their edges that face the sun catch the warm light. "
        "The long shadows of the uprights fall toward us across the grass.")
def _q(disc,light): return Q13+disc+" "+light+Q13END
J.update({'s13q_1':([R+'/ref_s13_film_start.jpg'],_q("about a quarter of the sun's disc stands above the horizon: a low, deep red-orange cap.",
              "The glow round it is deep red and orange, low along the horizon, a little stronger than in image 1.")),
          's13q_2':([R+'/ref_s13_film_start.jpg'],_q("exactly half of the sun's disc stands above the horizon: a glowing orange half-circle sitting on the land.",
              "The glow round it is orange, warmer and a little wider than in image 1, and a thin warm rim lies on the people's hair and shoulders.")),
          's13q_3':([R+'/ref_s13_film_start.jpg'],_q("about three quarters of the sun's disc stands above the horizon: a bright orange-gold disc with only its lowest part still below the land.",
              "The glow round it is orange-gold and reaches a little way up the sky in the gap; a warm rim lies on the people's hair and shoulders and warm light touches the inner faces of the two uprights beside the gap.")),
          's13q_4':([R+'/ref_s13_film_start.jpg'],_q("the whole disc of the sun has just cleared the horizon: a bright gold disc whose lower edge just touches the land.",
              "The glow round it is gold, reaching up the sky in the gap; a warm gold rim lies on the people's hair and shoulders, warm light touches the inner faces of the two uprights beside the gap, and a strip of warm light lies on the grass in the gap."))})
# How each of the four ends: the film's own LAST frame of the shot (ref_s13_film_end.jpg: the people where they stand at the end, the camera a little closer), the Heel Stone out,
# and the sun about a quarter of its disc higher than where that option starts.
Q13E=Q13.replace("exactly where the red glow on the horizon is brightest in image 1, ","exactly where the sliver of sun sits on the horizon in image 1, ")
def _qe(disc,light): return Q13E+disc+" "+light+Q13END
J.update({'s13q_1e':([R+'/ref_s13_film_end.jpg'],_qe("exactly half of the sun's disc stands above the horizon: a glowing orange half-circle sitting on the land.",
              "The glow round it is orange, warm and low along the horizon, and a thin warm rim lies on the people's hair and shoulders.")),
          's13q_2e':([R+'/ref_s13_film_end.jpg'],_qe("about three quarters of the sun's disc stands above the horizon: a bright orange-gold disc with only its lowest part still below the land.",
              "The glow round it is orange-gold and reaches a little way up the sky in the gap; a warm rim lies on the people's hair and shoulders and warm light touches the inner faces of the two uprights beside the gap.")),
          's13q_3e':([R+'/ref_s13_film_end.jpg'],_qe("the whole disc of the sun has just cleared the horizon: a bright gold disc whose lower edge just touches the land.",
              "The glow round it is gold, reaching up the sky in the gap; a warm gold rim lies on the people's hair and shoulders, warm light touches the inner faces of the two uprights beside the gap, and a strip of warm light lies on the grass in the gap.")),
          's13q_4e':([R+'/ref_s13_film_end.jpg'],_qe("the whole disc of the sun stands a little above the horizon: a bright gold disc with a narrow strip of glowing sky between its lower edge and the land.",
              "The glow round it is gold, reaching up the sky in the gap; a warm gold rim lies on the people's hair and shoulders, warm light touches the inner faces of the two uprights beside the gap, and a strip of warm light lies on the grass in the gap."))})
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
