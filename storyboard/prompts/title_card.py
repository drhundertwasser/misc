# End title card -> storyboard/title_card.png (1920x1080, black, gold serif letters). Fonts: Cinzel and Cormorant Garamond (open licence).
from PIL import Image,ImageDraw,ImageFont
B='/home/user/misc/storyboard'; W,H=1920,1080
def font(name,size,wght):
    f=ImageFont.truetype(f'{B}/fonts/{name}[wght].ttf',size)
    try: f.set_variation_by_axes([wght])
    except Exception: pass
    return f
def width(t,f,sp): return sum(f.getlength(c) for c in t)+sp*(len(t)-1)
def line(mask,t,f,y,sp):
    d=ImageDraw.Draw(mask); x=(W-width(t,f,sp))/2
    for c in t: d.text((x,y),c,font=f,fill=255); x+=f.getlength(c)+sp
mask=Image.new('L',(W,H),0); dim=Image.new('L',(W,H),0)
line(mask,'FIRST LIGHT',font('Cinzel',104,500),372,16)
line(mask,'by',font('CormorantGaramond',50,500),520,2)
line(mask,'PHILIP SHANE',font('Cinzel',62,500),608,12)
line(dim,'Tools',font('CormorantGaramond',46,700),880,3)
line(dim,'Claude Opus & Fable  \u2022  Seedream  \u2022  Kling  \u2022  ElevenLabs',font('CormorantGaramond',38,600),956,1.5)
# gold: a soft vertical gradient, lighter at the top of each line
gold=Image.new('RGB',(W,H)); px=gold.load()
for y in range(H):
    k=(y%140)/140.0; c=(int(232-34*k),int(196-40*k),int(120-44*k))
    for x in range(W): px[x,y]=c
img=Image.new('RGB',(W,H),(0,0,0)); img.paste(gold,(0,0),mask); img.paste(Image.new('RGB',(W,H),(176,146,88)),(0,0),dim)
img.save(f'{B}/title_card.png'); print('ok')
