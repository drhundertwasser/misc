# "The torches go out" (stills/k/shot13): start frame for the dunking version. The crowd stands along a water-filled ditch, torches still burning, about to plunge them in.
import urllib.request,shutil,os,stills_h as H
K='/home/user/misc/storyboard/stills/k'
if not os.path.exists(f'{K}/shot13_grinding.jpg'): shutil.copy(f'{K}/shot13.jpg',f'{K}/shot13_grinding.jpg')
p=H.NIGHT+H.RAW+("SHOT: hand-held, very low, right at the surface of a long narrow ditch full of still black water, looking along it. Along the far bank, close, a row of people kneel and crouch shoulder to shoulder at the water's edge, men, women and a few children, each holding a burning stick-bundle torch out over the water with the flaming end pointing DOWN, a hand's width above the surface, all in the same pose, waiting for the same moment. Their grave faces are lit hard from below by their own flames; the flames and sparks are mirrored in the black water. The row runs away into the dark, torch after torch. Wet chalk mud on the bank. Everything beyond the torches is black."+H.NOSTONE)
open(f'{K}/shot13.txt','w').write(p)
r=H.post('bytedance/seedream/v5.5/text-to-image',{'prompt':p,'image_size':{'width':2560,'height':1440},'num_images':1,'output_format':'jpeg'})
urllib.request.urlretrieve(r['images'][0]['url'],f'{K}/shot13.jpg'); print('ok')
