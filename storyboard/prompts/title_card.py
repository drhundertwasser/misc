# End title card -> storyboard/title_card.png (1920x1080, black, gold serif letters). Fonts: Cinzel and Cormorant Garamond (open licence).
# python3 prompts/title_card.py 4k  -> the same card drawn at 3840x2160 for the 4K version of the film: storyboard/title_card_4k.png (every size and position doubled).
import sys
from PIL import Image,ImageDraw,ImageFont
K=2 if '4k' in sys.argv else 1
B='/home/user/misc/storyboard'; W,H=1920*K,1080*K
def font(name,size,wght):
    f=ImageFont.truetype(f'{B}/fonts/{name}[wght].ttf',size*K)
    try: f.set_variation_by_axes([wght])
    except Exception: pass
    return f
def width(t,f,sp): return sum(f.getlength(c) for c in t)+sp*(len(t)-1)
def line(mask,t,f,y,sp):
    y*=K; sp*=K; d=ImageDraw.Draw(mask); x=(W-width(t,f,sp))/2
    for c in t: d.text((x,y),c,font=f,fill=255); x+=f.getlength(c)+sp
mask=Image.new('L',(W,H),0); dim=Image.new('L',(W,H),0)
# Letter spacing kept tight (wide tracking looked too loose at this size). Sized to be read on a phone: at 390 px wide the smallest line is still about 12 px tall.
line(mask,'FIRST LIGHT',font('Cinzel',150,500),150,9)
line(mask,'by',font('CormorantGaramond',64,500),352,0)
line(mask,'PHILIP SHANE',font('Cinzel',88,500),448,6)
line(dim,'Tools',font('CormorantGaramond',66,700),678,1)
line(dim,'Claude Opus 5.5 & Fable 5.2  \u2022  Seedream 5.5',font('CormorantGaramond',60,600),778,0.5)
line(dim,'Kling 3.0, 4.0 & 4.5 Preview  \u2022  ElevenLabs Sound Effects v3',font('CormorantGaramond',60,600),862,0.5)     # every Kling version with a shot in the film (3.0: most shots and the father's close-up; 4.0: the father pointing; 4.5 Preview: the torches, the sunrise, the family)
# gold: a soft vertical gradient, lighter at the top of each line
gold=Image.new('RGB',(W,H)); px=gold.load()
for y in range(H):
    k=(y%(200*K))/(200.0*K); c=(int(232-34*k),int(196-40*k),int(120-44*k))
    for x in range(W): px[x,y]=c
img=Image.new('RGB',(W,H),(0,0,0)); img.paste(gold,(0,0),mask); img.paste(Image.new('RGB',(W,H),(176,146,88)),(0,0),dim)
img.save(f'{B}/title_card_4k.png' if K==2 else f'{B}/title_card.png'); print('ok')
