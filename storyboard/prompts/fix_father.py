# Make the father in "Out the door" (stills/k/shot03) match the locked father: same head, hair and beard as the reference portrait.
import base64,urllib.request,shutil,os,stills_h as H
K='/home/user/misc/storyboard/stills/k'
b=f'{K}/shot03_lighthair.jpg'
if not os.path.exists(b): shutil.copy(f'{K}/shot03.jpg',b)
p=("Image 1 is a night scene; image 2 is a portrait of the father. Keep image 1 exactly: the same doorway framing, the same pose of the man standing outside half turned back with his torch raised, the same clothes, the same torches in the distance, the same darkness and light. Change ONLY the man's head so that he is unmistakably the father from image 2: the same face, the same lank, matted, greasy dark grey-brown hair hanging to his jaw (not blond, not fluffy, not white), the same full grizzled grey-brown beard, the same heavy brow and lined skin, the same lean build. He is grave and unsmiling.")
r=H.post('bytedance/seedream/v5.5/edit',{'prompt':p,'image_urls':['data:image/jpeg;base64,'+base64.b64encode(open(b,'rb').read()).decode(),H.REF['father']],'image_size':{'width':2560,'height':1440},'num_images':1,'output_format':'jpeg'})
urllib.request.urlretrieve(r['images'][0]['url'],f'{K}/shot03.jpg'); print('ok')
