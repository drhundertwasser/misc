# Round 8 option sheets (a 2x2 grid of labelled stills). Usage: python3 r8_sheets.py
from PIL import Image,ImageDraw,ImageFont
import glob
B='/home/user/misc/storyboard'; R=B+'/stills/r8'
ff=[p for p in glob.glob(B+'/fonts/*.ttf') if 'Cormorant' in p] or glob.glob(B+'/fonts/*.ttf'); F=ImageFont.truetype(ff[0],84)
SHEETS={
 'sheet_points':[('Now','shot11_frame0'),('A','p1'),('B','p2'),('C','p3')],
 'sheet_points_dawn':[('B (sunset-like)','p2'),('B1','p2a'),('B2','p2b'),('B3','p2c')],
 'sheet_points_fix':[('B3 before','p2c'),('B3 fixed: light on the horizon','p2e'),('before, close up','p2c_close'),('fixed, close up','p2e_close')],
 'sheet_sunrise':[('Now','shot13_frame0'),('A','s1'),('B','s2'),('C','s3')],
 'sheet_sunrise_true':[('B: real height, gaps as before','s2'),('Real height and real gaps','s2true2'),('The to-scale plan it follows','layout_sunrise_b'),('The ring alone, built from the plan','s2ring')],
 'sheet_sunrise_rugged':[('Uniform (the one you saw)','s2true2'),('Rugged 1','s2rdark'),('Rugged 2: more uneven','s2xtruec'),('Before: wide gaps, for comparison','s2')],
 'sheet_sunrise_low':[('Before: the picture the draft used','s2rdark'),('A: sun half up, red sky','s2low2'),('B: sun half up, clear dawn sky','s2low4'),('C: whole sun, clear dawn sky','s2low5')],
 'sheet_sunrise_rays':[('A as it is','s2low2'),('Rays 1: low over the grass','s2Ag1'),('Rays 2: strong, in haze','s2Ag2b'),('Rays 3: faint, up into the sky','s2Ag3b')],
 'sheet_sunrise_flare':[('A as it is','s2low2'),('Flare 1: faint spots','s2Af1'),('Flare 2: a streak','s2Af2'),('Flare 3: a star','s2Af3b')],
 'sheet_sunrise_grow':[('First frame','s2dawn_first'),('Last frame','s2dawn_last'),('First frame, close','s2dawn_first_zoom'),('Last frame, close','s2dawn_last_zoom')],
 'sheet_family':[('Now','shot14_frame0'),('A','f3'),('B','f2'),None],
 'sheet_hands':[('Now','shot15_frame_late'),('A: real spot','t5'),('C: stepped back','t7'),('To-scale drawing for C','layout_hands15d')],     # third round: the arrangement of the film's shot, great trilithon at its real height (earlier rounds: t3, t4)
 'sheet_mother':[('Now','shot05_frame'),('D','m6d'),('E','m6a'),('F','m6c')],     # third round: C's feeling, but plainly walking in the column (second round: m3b, m4c, m5c; first: m1, m2)
 'sheet_father':[('The father in the family shot','shot14_frame_end'),('A','l1'),('B','l2'),('C','l3')],
}
for name,tiles in SHEETS.items():
    S=Image.new('RGB',(2560,1440 if len(tiles)>2 else 720),(0,0,0)); d=ImageDraw.Draw(S)
    for i,t in enumerate(tiles):
        if not t: continue
        x,y=(i%2)*1280,(i//2)*720; lab,fn=t
        import os
        p=f'{R}/{fn}.jpg' if os.path.exists(f'{R}/{fn}.jpg') else f'{R}/{fn}.png'
        S.paste(Image.open(p).convert('RGB').resize((1280,720),Image.LANCZOS),(x,y))
        d.text((x+27,y+17),lab,font=F,fill=(0,0,0)); d.text((x+24,y+14),lab,font=F,fill=(246,222,150))
    S.save(f'{R}/{name}.jpg',quality=90); print(name)
