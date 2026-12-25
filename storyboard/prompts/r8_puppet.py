#!/usr/bin/env python3
# The father shot (shot 16), built in code. The user: "you create the shot in code, making the exact gesture and movement we want.
# Being able to adjust in code is almost free. When that's done, it's given to a video model for real rendering."
#
# What this does (free, nothing is sent to a paid service):
#   1. measures the movement of smile draft 4 (clips/kling_l/shot16_k45_draftS4.mp4), frame by frame: where every point of the picture moves
#   2. applies that movement to the film's own side-lit start picture (stills/r8/n16h.jpg), so the light is the film's light
#   3. lets the movement be changed by the numbers in P below (how much smile, how much breath, the timing)
# The result is a plan of the movement ("previs"). It looks a little stiff: a video model renders it for real afterwards.
#
#   python3 prompts/r8_puppet.py measure            the movement of draft 4 (kept in the session scratch folder)
#   python3 prompts/r8_puppet.py make <name> [key=value ...]     writes clips/kling_l/shot16_puppet_<name>.mp4
#       keys: amount=1.0 smile=1.0 body=1.0 eyes=1.0 look=1.0 smoke=1.0 time=0:0,10:10
# Version 2 (the user: "the smile and the eyes and the slight whisp of smoke that goes by in the bg could all be better copied"):
# moving the picture cannot make anything new, so the creases of the smile, the change in the eyes, the growing light and the smoke were missing.
# Now the change in brightness and colour of every spot of draft 4 (what is left once its movement is taken out) is copied too.
import numpy as np, cv2, subprocess, sys, os, json, urllib.request
B='/home/user/misc/storyboard'; S='/tmp/claude-0/s/493982551386/scratchpad/pp'; os.makedirs(S,exist_ok=True)
MODEL=S+'/face_landmarker.task'; SEG=S+'/selfie_multiclass.tflite'; SEG_URL='https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite'; MODEL_URL='https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task'
DRAFT=B+'/clips/kling_l/shot16_k45_draftS4.mp4'; STILL=B+'/stills/r8/n16h.jpg'; W,H=1920,1080; FPS=24; N=240
# the numbers that can be changed for free
P=dict(amount=1.0,     # all movement: 1 = as in draft 4, 0.5 = half as much
       smile=1.0,      # the mouth and cheeks only (the smile, with its creases): 1 = as in draft 4, 0.7 = smaller, 1.3 = bigger
       eyes=1.0,       # the eyelids and brows only
       body=1.0,       # the shoulders and chest (the breath)
       look=1.0,       # how much of draft 4's change in brightness and colour is copied onto him (creases, the light growing): 0 = none (version 1)
       smoke=1.0,      # the same for the background (the wisp of smoke, the sky getting lighter)
       time='0:0,10:10')   # timing: 'second in the new clip : second in draft 4', straight lines in between. '0:0,5:6,10:10' = the breath comes a second earlier

def tracker():
    import mediapipe as mp
    from mediapipe.tasks import python as mpp
    from mediapipe.tasks.python import vision
    if not os.path.exists(MODEL): urllib.request.urlretrieve(MODEL_URL,MODEL)
    det=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=mpp.BaseOptions(model_asset_path=MODEL),output_face_blendshapes=True,num_faces=1))
    def face(bgr):
        r=det.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(bgr[...,::-1])))
        if not r.face_landmarks: return None,None
        h,w=bgr.shape[:2]
        return np.array([[p.x*w,p.y*h] for p in r.face_landmarks[0]],np.float32),{c.category_name:c.score for c in r.face_blendshapes[0]}
    return face
def frames(path):
    w,h=[int(x) for x in subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',path],capture_output=True,text=True).stdout.strip().split(',')]
    raw=subprocess.run(['ffmpeg','-loglevel','error','-i',path,'-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,h,w,3)
def tsmooth(a,sig):      # smooth along time (axis 0)
    r=int(3*sig+1); k=np.exp(-0.5*(np.arange(-r,r+1)/sig)**2); k/=k.sum(); out=np.zeros_like(a,dtype=np.float32)
    for j,wt in zip(range(-r,r+1),k): out+=wt*a[np.clip(np.arange(len(a))+j,0,len(a)-1)]
    return out
def still_img(): return cv2.resize(cv2.imread(STILL),(W,H),interpolation=cv2.INTER_AREA)
def person(bgr):      # how much each point belongs to the man in front (1) or to the background (0)
    import mediapipe as mp
    from mediapipe.tasks import python as mpp
    from mediapipe.tasks.python import vision
    if not os.path.exists(SEG): urllib.request.urlretrieve(SEG_URL,SEG)
    seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=mpp.BaseOptions(model_asset_path=SEG),output_confidence_masks=True))
    r=seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(bgr[...,::-1])))
    return (1-np.squeeze(r.confidence_masks[0].numpy_view())).astype(np.float32)

def measure():
    F=frames(DRAFT); n,h,w=F.shape[:3]; face=tracker()
    # the face in every frame (478 points) and the tracker's own reading of the expression
    L=[];BS=[]
    for f in F:
        l,b=face(cv2.resize(f,(w*2,h*2),interpolation=cv2.INTER_CUBIC))
        if l is None: l,b=L[-1]*2,BS[-1]
        L.append(l/2); BS.append(b)
    L=tsmooth(np.array(L),1.5)
    st=still_img(); ls,_=face(st); pm=person(st)
    # where every point of frame t was in frame 0 (dense, from the picture itself), measured at twice the size so that movements of a fraction of a pixel count
    cl=cv2.createCLAHE(2.0,(8,8)); G=[cl.apply(cv2.cvtColor(cv2.resize(f,(w*2,h*2),interpolation=cv2.INTER_CUBIC),cv2.COLOR_BGR2GRAY)) for f in F]
    dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setFinestScale(0)
    fl=np.zeros((n,h,w,2),np.float32); prev=None
    for t in range(1,n):
        prev=dis.calc(G[t],G[0],prev); fl[t]=cv2.resize(cv2.GaussianBlur(prev,(0,0),2.0),(w,h),interpolation=cv2.INTER_AREA)/2
    fl=tsmooth(fl,1.0)
    # what is left when the movement is taken out: the change in brightness and colour of each spot (creases, eyes, the light growing, the smoke)
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32); f0=F[0].astype(np.float32); ch=np.zeros((n,h,w,3),np.float32); err=[];base=[]
    edge=np.minimum(np.minimum(xx,w-1-xx)/(0.03*w),np.minimum(yy/(0.03*h),(h-1-yy)/(0.14*h))).clip(0,1)[...,None]     # fades out at the frame's edges, where the movement cannot be measured (shoulders entering from below)
    for t in range(1,n):
        pred=cv2.remap(f0,xx+fl[t][...,0],yy+fl[t][...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        ch[t]=np.clip(cv2.GaussianBlur(F[t].astype(np.float32)-pred,(0,0),1.2),-70,70)*edge
        if t in (60,144,192,216,240):
            m=(slice(h//6,5*h//6),slice(w//4,3*w//4)); err.append(round(float(np.abs(F[t][m].astype(np.float32)-pred[m]-ch[t][m]).mean()),2)); base.append(round(float(np.abs(F[t][m].astype(np.float32)-f0[m]).mean()),2))
    ch=tsmooth(ch,1.2)
    np.save(S+'/move_fl.npy',fl.astype(np.float16)); np.save(S+'/move_ch.npy',ch.astype(np.float16))
    np.savez(S+'/move.npz',L=L,ls=ls,size=(w,h),pm=pm,f0=F[0]); json.dump(BS,open(S+'/draft_bs.json','w'))
    print('measured',n,'frames | difference to the real frame, with movement and change applied',err,'| with nothing applied',base)

def tps(src,dst,lam):      # a smooth map that takes the points src to dst (thin-plate spline, kept a little loose by lam)
    s=1000.; a=src/s; n=len(a); d=np.linalg.norm(a[:,None]-a[None],axis=2); K=np.where(d>0,d*d*np.log(d+1e-12),0)
    Pm=np.hstack([np.ones((n,1)),a]); A=np.zeros((n+3,n+3)); A[:n,:n]=K+lam*np.eye(n); A[:n,n:]=Pm; A[n:,:n]=Pm.T
    Y=np.zeros((n+3,2)); Y[:n]=dst; co=np.linalg.solve(A,Y)
    def ev(p):
        q=p/s; d=np.linalg.norm(q[:,None]-a[None],axis=2); K=np.where(d>0,d*d*np.log(d+1e-12),0)
        return K@co[:n]+np.hstack([np.ones((len(q),1)),q])@co[n:]
    return ev
def blob(c,sx,sy):      # a soft patch around the point c of the picture, 1 in the middle, 0 far away
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); return np.exp(-0.5*(((xx-float(c[0]))/sx)**2+((yy-float(c[1]))/sy)**2)).astype(np.float32)

def make(name,p):
    z=np.load(S+'/move.npz'); L=z['L']; ls=z['ls']; w,h=[int(v) for v in z['size']]; pm=z['pm'][...,None]; f0=z['f0']
    fl=np.load(S+'/move_fl.npy',mmap_mode='r'); ch=np.load(S+'/move_ch.npy',mmap_mode='r'); n=len(fl)
    still=still_img(); stf=still.astype(np.float32)
    # which point of draft 4's first frame each point of the film's picture corresponds to: by the face points, and by plain scaling far from the face
    A,_=cv2.estimateAffinePartial2D(ls,L[0]); sc=float(np.hypot(A[0,0],A[1,0]))     # film picture -> draft, one size for everything
    use=np.arange(0,468,3); bx=np.array([[x,y] for x in np.linspace(0,W,7) for y in np.linspace(0,H,5) if x in (0,W) or y in (0,H)],np.float32)
    src=np.vstack([ls[use],bx]); dst=np.vstack([L[0][use],bx@A[:,:2].T+A[:,2]])
    ev=tps(src,dst,0.02); gy,gx=np.mgrid[0:H+1:8,0:W+1:8].astype(np.float32); m=ev(np.stack([gx.ravel(),gy.ravel()],1)).reshape(gy.shape+(2,)).astype(np.float32)
    mp_=cv2.resize(m,(W,H),interpolation=cv2.INTER_CUBIC); mapx,mapy=np.ascontiguousarray(mp_[...,0]),np.ascontiguousarray(mp_[...,1])
    # the parts of the picture each number acts on
    io=float(np.linalg.norm(ls[33]-ls[263])); mouth=(ls[13]+ls[14])/2; chin=ls[152]
    m_smile=blob(mouth,io*0.62,io*0.42)[...,None]
    m_eyes=np.maximum(blob((ls[33]+ls[133])/2-np.float32([0,io*0.07]),io*0.30,io*0.24),blob((ls[362]+ls[263])/2-np.float32([0,io*0.07]),io*0.30,io*0.24))[...,None]
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    m_body=np.clip((yy-float(chin[1]+io*0.25))/(io*0.5),0,1)[...,None]; m_body=(m_body*m_body*(3-2*m_body)).astype(np.float32)
    pm=cv2.GaussianBlur(pm,(0,0),6)[...,None]
    # draft 4 is lit from the front and the film picture from the side: a change measured in the draft is scaled by how bright the film picture is at that spot
    # compared with the draft (so a crease in his shadow side is a dark crease in the shadow, not a bright patch)
    lum=lambda a: a@np.float32([0.114,0.587,0.299])
    d0=cv2.remap(f0.astype(np.float32),mapx,mapy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    expo=np.clip(cv2.GaussianBlur(lum(stf),(0,0),26)/(cv2.GaussianBlur(lum(d0),(0,0),26)+4),0.2,1.5)[...,None]
    look=p['look']*pm*expo*(1+(p['smile']-1)*m_smile+(p['eyes']-1)*m_eyes)+p['smoke']*(1-pm)
    # the head as a whole (position, size, tilt) in each frame, from the steady points of the face
    rigid=[6,168,197,195,33,133,362,263,127,356,10,151,9,234,454,1,4]; R=[]
    for t in range(n):
        At,_=cv2.estimateAffinePartial2D(L[t][rigid],L[0][rigid]); R.append(At)       # frame t -> frame 0
    R=tsmooth(np.array(R,np.float32),1.5)
    dxy=np.stack([mapx,mapy],-1)       # each point of the film picture, in draft coordinates
    # timing
    pts=[tuple(float(v) for v in q.split(':')) for q in p['time'].split(',')]; to=[q[0] for q in pts]; ti=[q[1] for q in pts]
    out=f'{B}/clips/kling_l/shot16_puppet_{name}.mp4'
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','13','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for i in range(N):
        s=float(np.clip(np.interp(i/FPS,to,ti)*FPS,0,n-1)); a=int(np.floor(s)); b=min(a+1,n-1); u=s-a
        f=(1-u)*fl[a].astype(np.float32)+u*fl[b].astype(np.float32); c=(1-u)*ch[a].astype(np.float32)+u*ch[b].astype(np.float32); At=(1-u)*R[a]+u*R[b]
        d=cv2.remap(f,mapx,mapy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)       # the movement of draft 4 at each point of the film picture (draft pixels)
        rg=dxy@At[:,:2].T+At[:,2]-dxy                                                     # the part of it that is the whole head moving
        ex=d-rg                                                                           # the rest: the expression
        gain=1+(p['smile']-1)*m_smile+(p['eyes']-1)*m_eyes*(1-m_smile)
        d2=(1-m_body)*(rg+gain*ex)+m_body*p['body']*d
        d2*=p['amount']/sc                                                                # to the film picture's size
        fr=cv2.remap(stf,(xx+d2[...,0]).astype(np.float32),(yy+d2[...,1]).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
        fr+=cv2.remap(c,mapx,mapy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)*look   # the change in brightness and colour of draft 4 at each point
        ff.stdin.write(np.clip(fr,0,255).astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait(); print('wrote',out,p)

if __name__=='__main__':
    if sys.argv[1]=='measure': measure()
    elif sys.argv[1]=='make':
        p=dict(P)
        for kv in sys.argv[3:]:
            k,v=kv.split('='); p[k]=v if k=='time' else float(v)
        make(sys.argv[2],p)
