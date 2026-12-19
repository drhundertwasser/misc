# "His family in the sun" (stills/k/shot21): the sun is OUT of frame, in the direction they all face; nobody has the sun behind them.
import urllib.request,shutil,os,stills_h as H
K='/home/user/misc/storyboard/stills/k'
if not os.path.exists(f'{K}/shot21_sun_behind.jpg'): shutil.copy(f'{K}/shot21.jpg',f'{K}/shot21_sun_behind.jpg')
c=['boy','mother','sister']
p=H.DAWN+H.RAW.replace("HARSH light: one hard flame close by,","HARSH low sunlight from one side,")+("SHOT: hand-held, close beside the small boy, his face in profile looking toward frame LEFT. The sun itself is NOT in the picture: it is out of frame to the left, in the direction he is looking, just risen and very low. Its deep orange light strikes him full in the face from the left: forehead, nose, lips and chin lit warm orange, the back of his head and his neck in cold blue shadow. He squints into it, mouth closed, breath steaming, dirt and soot on his skin. Just behind him and a little out of focus, his mother with the toddler sister on her hip stand facing the SAME way, toward frame left, their faces lit by the same orange light from the left, eyes narrowed against it. A rough adult hand rests on the boy's shoulder, the arm leaving frame at the bottom. Behind them all, to the right, the sky is still dark blue (the west), with mist on the ground, drifting grey smoke and long shadows stretching away to the right. No sun disc anywhere in frame, no bright sky, no torches, no stones in frame.")
p+="\nCAST (essential): "+"; ".join(f"reference image {k+1} is {H.NAME[x]}" for k,x in enumerate(c))+". Keep each face, hair, age and wrinkles exactly; only pose, framing, lighting and setting change. Each appears once only."
open(f'{K}/shot21.txt','w').write(p)
r=H.post('bytedance/seedream/v5.5/edit',{'prompt':p,'image_urls':[H.REF[x] for x in c],'image_size':{'width':2560,'height':1440},'num_images':1,'output_format':'jpeg'})
urllib.request.urlretrieve(r['images'][0]['url'],f'{K}/shot21.jpg'); print('ok')
