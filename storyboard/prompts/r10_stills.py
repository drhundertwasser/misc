# Round 10 stills (Seedream 5.5 edit, a few cents each) -> stills/r10/<name>.jpg.   Usage: python3 -B prompts/r10_stills.py <job> [<job> ...]
# 23 Dec, the user: (1) "in the two shots we have of the sun rising in the arch, the sun isn't right against the Heel Stone ... Let's fix it." / "don't change the symmetry and
# composition of the shots. simply place the heel stone in the shot where it needs to be"; (2) "in the shot at 0:39, the mom doesn't appear to be wearing the backpack with baby".
import sys,urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'/home/user/misc/storyboard/prompts')
import r8_stills as S8
B=S8.B; R9=B+'/stills/r9'; R=B+'/stills/r10'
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
