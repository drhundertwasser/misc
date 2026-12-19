# Darken the daytime backgrounds of the two sunrise reaction close-ups in stills/k (19 the boy, 20 the old man), keeping the person exactly.
import base64,urllib.request,shutil,os,concurrent.futures as cf,stills_h as H
K='/home/user/misc/storyboard/stills/k'; os.makedirs(K+'/bright_bg',exist_ok=True)
P={19:"the same boy, the same face, expression, hair, dirt, tear, framing and the same narrow strip of warm low sunlight across his eyes",
   20:"the same old man, the same face, closed eyes, tears, open mouth, hair, clothes, rod and framing, with low orange sunlight on one side of his face"}
def run(n):
    src=f'{K}/shot{n:02d}.jpg'; shutil.copy(src,f'{K}/bright_bg/shot{n:02d}.jpg')
    uri='data:image/jpeg;base64,'+base64.b64encode(open(src,'rb').read()).decode()
    p=(f"Keep this photograph exactly: {P[n]}. Change ONLY the background behind him: it is the first minute of sunrise, so the sky is still DARK deep blue, not daytime. The out-of-focus people behind him are dim near-black shapes in cold blue shadow with only a thin orange rim on one edge; grey smoke and ground mist hang between them. No bright sky, no white or pale sky, no green sunlit grass or hills. The sunlight on his face is the brightest thing in the frame. Grainy underexposed 16mm documentary film.")
    r=H.post('bytedance/seedream/v5.5/edit',{'prompt':p,'image_urls':[uri],'image_size':{'width':2560,'height':1440},'num_images':1,'output_format':'jpeg'})
    urllib.request.urlretrieve(r['images'][0]['url'],src); return n
with cf.ThreadPoolExecutor(2) as ex: print(list(ex.map(run,[19,20])))
