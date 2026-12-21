#!/usr/bin/env python3
"""Round 9: changes made in code, free (no model is called). Each writes a new clip beside the one in the film.

  python3 prompts/r9_grades.py dawn [0.5]     shot 11, father points: the dawn light on the horizon at half its brightness
  python3 prompts/r9_grades.py people [1.0]   shot 13, sunrise: the people in front brought back out of the dark
  python3 prompts/r9_grades.py band [0.22]    shot 12, light in his eyes: the band goes on brightening to the end (superseded by spread)
  python3 prompts/r9_grades.py spread [0.85]  shot 12, light in his eyes: the band of sun spreads across the whole face
  python3 prompts/r9_grades.py spread2 [0.85] shot 12, the same, and the patches of sun on the people behind him widen into bands too
  python3 prompts/r9_grades.py moon           shot 13, sunrise: nine stills with a hint of moonlight on the people and stones (to choose the look)
  python3 prompts/r9_grades.py moonmove h16   shot 13, sunrise: the chosen moonlight on the whole moving shot (look g, h or i; strength 08, 16 or 30)
"""
import subprocess, sys, numpy as np, cv2
B='/home/user/misc/storyboard'; C=B+'/clips/kling_l'
ACC='accurate_rnd+full_chroma_int+full_chroma_inp'    # exact colour conversion: without it ffmpeg's quick conversion darkens the whole picture by about 1.4 levels on the way in and out
def probe(path): return [int(x) for x in subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',path],capture_output=True,text=True).stdout.strip().split(',')[:2]]
def reader(path,vf=''):     # frames one at a time, 8-bit BGR, colours read as bt709
    w,h=probe(path); p=subprocess.Popen(['ffmpeg','-loglevel','error','-i',path,'-vf',(vf+',' if vf else '')+'scale=in_color_matrix=bt709:in_range=tv:flags='+ACC,'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    while True:
        raw=p.stdout.read(w*h*3)
        if len(raw)<w*h*3: break
        yield np.frombuffer(raw,np.uint8).reshape(h,w,3)
def writer(path,w,h,fps=24):
    return subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r',str(fps),'-i','-',
        '-vf','scale=out_color_matrix=bt709:out_range=tv:flags='+ACC,'-c:v','libx264','-crf','13','-pix_fmt','yuv420p',
        '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-movflags','+faststart',path],stdin=subprocess.PIPE)
def lin(v): return np.where(v<=0.04045,v/12.92,((v+0.055)/1.055)**2.4)
def srgb(v): v=np.clip(v,0,1); return np.where(v<=0.0031308,v*12.92,1.055*v**(1/2.4)-0.055)
def step(x): x=np.clip(x,0,1); return x*x*(3-2*x)

# ---------- shot 11: the dawn light at a fraction of its brightness ----------
def dawn_parts(f):
    v=f.astype(np.float32)/255.0; b,g,r=v[...,0],v[...,1],v[...,2]; mx=np.max(v,2)
    warm=step((r-b)/0.14)*step((mx-0.10)/0.16)                             # the glow is the only warm thing in this blue night shot
    q=cv2.resize((warm>0.5).astype(np.float32),(f.shape[1]//4,f.shape[0]//4),interpolation=cv2.INTER_AREA)
    q=cv2.GaussianBlur(cv2.dilate(q,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(31,31))),(0,0),11)      # its wide neighbourhood, fading out softly
    near=cv2.resize(q,(f.shape[1],f.shape[0]),interpolation=cv2.INTER_LINEAR)
    lit=np.maximum(step((r-b+0.02)/0.10)*step((mx-0.10)/0.16),step((b-0.18)/0.12))   # sky, glow, and things the glow lights; not the dark stones and figures
    return v,warm,(near*lit)[...,None],lin(v),near
def dawn_measure(f):        # four numbers for a frame: the night sky's own share of red and of green, the blue of the sky by the glow, red-to-green in the glow
    v,warm,gate,L,near=dawn_parts(f); b,g,r=v[...,0],v[...,1],v[...,2]
    sky=(near<0.02)&(b>0.16)&(b>r+0.04)                             # plain night sky away from the glow
    rr=float(np.median(L[...,2][sky]/L[...,0][sky])); rg=float(np.median(L[...,1][sky]/L[...,0][sky]))
    halo=(warm>0.1)&(warm<0.5); cap=float(np.percentile(L[...,0][halo],80)) if halo.sum()>500 else 0.25
    ring=(r>0.75)&(r<0.9)&(warm>0.9); a=float(np.median(L[...,2][ring]/np.maximum(L[...,1][ring],1e-3))) if ring.sum()>200 else 3.0
    return [rr,rg,cap,a]
def dawn_frame(f,k=0.5,q=None):
    """Every point near the glow is split into the night sky that would be there anyway and the light the dawn adds to it.
    Only the added light is multiplied by k, in real (linear) light, so the dawn is truly k times as bright: the pink in
    the sky fades by that much, the halo shrinks and the white-hot core cools to orange. The sky itself is never darkened."""
    rr,rg,cap,a=q if q is not None else dawn_measure(f)
    v,warm,gate,L,near=dawn_parts(f); b,g,r=v[...,0],v[...,1],v[...,2]
    # the red was clipped in the core (it was really brighter than the picture could hold). The green was not, so it shows how bright:
    # red is rebuilt from the green, using the red-to-green share measured just outside the clipped part. No edge is made.
    L[...,2]=L[...,2]+step((r-0.85)/0.14)*np.maximum(np.minimum(a*L[...,1],2.5)-L[...,2],0)
    L[...,1]=L[...,1]*(1+0.35*step((g-0.80)/0.19))
    bb=np.minimum(L[...,0],cap); base=np.stack([bb,rg*bb,rr*bb],-1)        # the night sky under the glow, from the blue the glow hardly touches
    add=np.maximum(L-base,0); out=srgb(np.minimum(L,base)+k*add)
    out=v+(out-v)*gate
    return (np.clip(out,0,1)*255+0.5).astype(np.uint8)
def smooth(a,sig):
    a=np.asarray(a,np.float64); r=int(3*sig); kk=np.exp(-0.5*(np.arange(-r,r+1)/sig)**2); kk/=kk.sum()
    return np.stack([np.convolve(np.pad(a[:,j],r,mode='edge'),kk,mode='valid') for j in range(a.shape[1])],1)
def dawn(k=0.5,src=C+'/shot11_k4edit2.mp4',out=None):
    out=out or C+f'/shot11_k4edit2_dim{int(k*100)}.mp4'; w,h=probe(src)
    Q=smooth([dawn_measure(f) for f in reader(src)],8)                     # measured on every frame, then smoothed over time so nothing flickers
    ff=writer(out,w,h); n=0
    for f in reader(src): ff.stdin.write(dawn_frame(f,k,Q[n]).tobytes()); n+=1
    ff.stdin.close(); ff.wait(); print('wrote',out,n,'frames; sky red share %.3f..%.3f, glow red-to-green %.2f..%.2f'%(Q[:,0].min(),Q[:,0].max(),Q[:,3].min(),Q[:,3].max()))

# ---------- shot 13: the people in front brought back out of the dark ----------
def horizon_of(f):
    """The row of the horizon: beside the sun's place, the row where the bright glow stops and the dark land starts."""
    l=0.114*f[...,0].astype(np.float32)+0.587*f[...,1]+0.299*f[...,2]; rb=f[...,2].astype(np.float32)-f[...,0]; h,w=l.shape
    sx=int(np.argmax(cv2.GaussianBlur(rb[int(.28*h):int(.75*h),int(.3*w):int(.7*w)].sum(0)[None],(0,0),15)))+int(.3*w)
    band=l[:,max(0,sx-70):sx-25].mean(1); d=cv2.GaussianBlur((band[:-1]-band[1:])[None],(0,0),2)[0]; y0=int(.33*h)
    return y0+int(np.argmax(d[y0:int(.75*h)]))
def sky_of(f,hz):
    """Open sky (1) against everything in front of it and below it (0), at half size. Sky has colour (blue, or warm and bright), lies above
    the horizon, and comes in big pieces: the band above the lintels and the gaps between the stones, which start right under the lintels.
    A bluish patch on a stone is nearly grey and starts lower down; sunlit hair is small and low. Neither is sky."""
    h,w=f.shape[:2]; v=cv2.resize(f,(w//2,h//2),interpolation=cv2.INTER_AREA).astype(np.float32); b=cv2.GaussianBlur(v,(0,0),1.2); B,Gc,R=b[...,0],b[...,1],b[...,2]
    chroma=b.max(2)-b.min(2); lum=0.114*B+0.587*Gc+0.299*R
    m=((chroma>6)&((B-R>-2)|(lum>40))).astype(np.uint8); m[int(hz/2):]=0
    n,lab,st,_=cv2.connectedComponentsWithStats(m,connectivity=4); keep=np.zeros(n,bool)
    for k in range(1,n):
        if st[k,cv2.CC_STAT_AREA]>1500 and st[k,cv2.CC_STAT_TOP]<0.27*(h//2): keep[k]=np.median(chroma[lab==k])>=10.5
    m=keep[lab].astype(np.uint8)
    inv=(1-m).astype(np.uint8); inv[int(hz/2):]=0; n2,lab2,st2,_=cv2.connectedComponentsWithStats(inv,connectivity=4)   # small holes wholly inside the sky (a thin grey cloud) are sky
    for k in range(1,n2):
        if st2[k,cv2.CC_STAT_AREA]<1200 and st2[k,cv2.CC_STAT_TOP]>0 and st2[k,cv2.CC_STAT_LEFT]>0 and st2[k,cv2.CC_STAT_LEFT]+st2[k,cv2.CC_STAT_WIDTH]<w//2:
            ring=cv2.dilate((lab2==k).astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)&(lab2!=k)
            if m[ring].mean()>0.9: m[lab2==k]=1
    return m
def people_level(f,sky):
    """How bright the people and the ground are: the mean of everything in the lower part of the frame that is not sky and not a sunlit rim."""
    h=f.shape[0]; l=0.114*f[...,0].astype(np.float32)+0.587*f[...,1]+0.299*f[...,2]; low=l[int(.56*h):]; return float(low[low<90].mean())
def people_frame(f,sky,gain=1.5,seed=0):
    """Everything that is not open sky (the people, the stones, the grass) is exposed up, the way a camera would if it were set for the
    shadows: dark parts are multiplied by gain, brighter parts (the sunlit rims of hair, the lit grass) by less, so nothing burns out.
    The sky, the sun and its glow are returned exactly as they were."""
    if gain<=1.001: return f
    h,w=f.shape[:2]; sk=cv2.GaussianBlur(cv2.resize(sky.astype(np.float32),(w,h),interpolation=cv2.INTER_LINEAR),(0,0),2.0)
    wt=np.clip(1-2.2*sk,0,1)[...,None]                                                                      # the lift stops short of the sky: it never spills into it
    v=f.astype(np.float32)/255.0; mx=v.max(2,keepdims=True)
    g=1+(gain-1)*(1-step((mx-0.16)/0.5))                                                                   # full lift in the dark, easing off by mid-grey
    out=v*g
    rng=np.random.default_rng(seed); out=out+rng.normal(0,0.0022*(g-1),out.shape).astype(np.float32)        # a breath of grain where it was lifted, so the dark does not band
    out=v+(out-v)*wt
    return (np.clip(out,0,1)*255+0.5).astype(np.uint8)
def people(amount=1.0,src=C+'/shot13_glow09.mp4',out=None):
    """The people get brighter through the shot as the day comes (about one and a half times from first frame to last). amount=1 holds them
    all the way through at the brightness they reach at the end; amount=0.5 goes half way. The end of the shot is not changed at all."""
    out=out or C+f'/shot13_glow09_people{int(round(amount*100))}.mp4'; w,h=probe(src)
    S=[]; M=[]; HZ=[]
    for f in reader(src): HZ.append(horizon_of(f)); S.append(sky_of(f,HZ[-1])); M.append(people_level(f,S[-1]))
    S=np.array(S,np.float32); r=3; kk=np.exp(-0.5*(np.arange(-r,r+1)/1.2)**2); kk/=kk.sum(); P=np.pad(S,((r,r),(0,0),(0,0)),mode='edge')
    S=sum(kk[d]*P[d:d+len(S)] for d in range(2*r+1))                                                        # the sky's edge steadied over neighbouring frames
    M=smooth(np.array(M,np.float32)[:,None],8)[:,0]; gain=1+amount*np.maximum(M[-12:].mean()/M-1,0)
    print('horizon %d..%d; people level %.1f -> %.1f; lift x%.2f -> x%.2f'%(min(HZ),max(HZ),M[0],M[-1],gain[0],gain[-1]),flush=True)
    ff=writer(out,w,h); n=0
    for f in reader(src): ff.stdin.write(people_frame(f,S[n],float(gain[n]),n).tobytes()); n+=1
    ff.stdin.close(); ff.wait(); print('wrote',out,n,'frames')

# ---------- shot 12: the band of sun on the boy's face keeps growing ----------
def band_mask(f):
    """The sunlit skin, found the same way as in the film's own grade (assemble_n.py): warm and bright, on a small copy, softened."""
    s=cv2.resize(f,(480,270),interpolation=cv2.INTER_AREA).astype(np.float32); r,b=s[...,2],s[...,0]
    m=np.clip((r-b-22)/40,0,1)*np.clip((r-80)/60,0,1); m=cv2.GaussianBlur(m,(0,0),5)
    return m
def band_frame(f,T,extra=0.22,spill=0.20):
    """The film's grade holds the sunlit skin back at first and lets it come up to full by 9.5 s; after that nothing changed. Here the same
    happens, and then the light goes on growing to the end of the shot: the band ends brighter by `extra`, and a little warm light spreads
    onto the skin beside it (`spill`), as it would with the sun climbing. Nothing else in the picture is touched."""
    ms=band_mask(f); h,w=f.shape[:2]; up=lambda a: cv2.resize(a,(w,h),interpolation=cv2.INTER_LINEAR)[...,None]
    m=up(ms); wide=up(np.clip(cv2.GaussianBlur(ms,(0,0),16)*2.2,0,1))                                      # the band, and the skin around it
    v=f.astype(np.float32)/255.0; f1=float(np.clip((T-0.5)/9,0,1))**1.5; f2=float(step(np.float32((T-7.0)/8.0)))
    lit=v*(f1+(1-f1)*np.array([0.30,0.24,0.22],np.float32))*(1+extra*f2)                                   # as in the film, then on past it
    k=0.80; lit=np.where(lit>k,k+(1-k)*np.tanh((lit-k)/(1-k)),lit)                                         # bright skin rolls off, it does not burn out
    out=v+(lit-v)*m
    warm=np.array([0.55,0.95,1.25],np.float32); skin=step((v[...,2:3]-v[...,0:1]+0.01)/0.06)               # the spill only warms what is skin-coloured, not the blue behind
    out=out*(1+spill*f2*f1*wide*(1-m)*skin*warm)
    return (np.clip(out,0,1)*255+0.5).astype(np.uint8)
def band(extra=0.22,src=C+'/shot12.mp4',out=None):
    out=out or C+'/shot12_band2.mp4'; w,h=probe(src); ff=writer(out,1920,1080); n=0
    for f in reader(src,'scale=1920:1080,fps=24'):
        if n>=360: break
        ff.stdin.write(band_frame(f,n/24.0,extra).tobytes()); n+=1
    ff.stdin.close(); ff.wait(); print('wrote',out,n,'frames')

# ---------- shot 12: the band of sun spreads across the whole face ----------
# The newly lit skin is not the dark footage turned up (that looks blotchy). It comes from a still of the shot's last frame with the band already
# right across the face (stills/r9/b12c.jpg, prompts/r9_stills.py), added to each frame as light. Where the frame is already lit, and in the eyes,
# the frame keeps its own detail and only gets a smooth gain. The light follows the face with a motion measured on every frame.
SP_REF=348; SP_BOX=(440,1480,250,680)            # the frame the still was made from; the part of the picture that can change at all (x0,x1,y0,y1)
SP_DATA=B+'/stills/r9/shot12_spread_data.npz'    # the face's motion on every frame, and the outline of the eyes on the reference frame
def sp_gray(f): return cv2.GaussianBlur(np.sqrt(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32)/255.0),(0,0),1.2)
def sp_register(src,ref,eyes):
    """How the face moves against the reference frame, as a small affine motion per frame. The eyes are left out: lids and gaze move on their own."""
    y0,y1,x0,x1=300,860,600,1320; g0=sp_gray(ref)[y0:y1,x0:x1]; mask=np.full((1080,1920),255,np.uint8)
    for e in eyes: cv2.fillPoly(mask,[cv2.convexHull(e.astype(np.int32))],0)
    mask=cv2.erode(mask,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41)))[y0:y1,x0:x1]; Ms=[]
    for f in reader(src,'scale=1920:1080,fps=24'):
        M=np.eye(2,3,dtype=np.float32)
        try: _,M=cv2.findTransformECC(g0,sp_gray(f)[y0:y1,x0:x1],M,cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,200,1e-7),mask,5)
        except cv2.error: pass
        Ms.append(M)
    Ms=np.array(Ms); o=np.array([x0,y0],np.float32); Ms[:,:,2]=Ms[:,:,2]+o-Ms[:,:,:2]@o; return Ms
def sp_setup(ref,still,eyes,amount=0.85,soft_sig=0.8):
    x0,x1,y0,y1=SP_BOX; rl=lin(ref.astype(np.float32)/255.0).astype(np.float32)
    st=cv2.GaussianBlur(cv2.resize(still,(1920,1080),interpolation=cv2.INTER_AREA).astype(np.float32)/255.0,(0,0),soft_sig)       # softened to the footage's sharpness
    sl=lin(st).astype(np.float32); sl=rl+(sl-rl)*amount
    win=np.zeros((1080,1920),np.float32); win[y0+40:y1-40,x0+40:x1-40]=1; win=cv2.GaussianBlur(win,(0,0),18)[...,None]              # only the boy's face and hair; the people behind stay dark
    D=(sl-rl)*win                                                                                                                # light to add where the frame is in shade
    b=lambda a: cv2.GaussianBlur(a,(0,0),5); gain=((b(sl)+0.004)/(b(rl)+0.004)-1)*win                                            # a smooth gain where the frame is already lit
    em=np.zeros((1080,1920),np.uint8)
    for e in eyes: cv2.fillPoly(em,[cv2.convexHull(e.astype(np.int32))],255)
    em=cv2.GaussianBlur(cv2.dilate(em,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13))).astype(np.float32)/255,(0,0),3)
    lum=cv2.GaussianBlur(rl@np.array([0.0722,0.7152,0.2126],np.float32),(0,0),3)
    q=np.maximum(step((lum-0.05)/0.10),em*step((lum-0.012)/0.02))[...,None]                                                      # 1 = keep the frame's own detail (lit skin, the eyes), 0 = take the lit skin from the still
    core=np.clip(cv2.resize(band_mask(ref),(1920,1080),interpolation=cv2.INTER_LINEAR)*1.6,0,1)                                  # where the band already is
    return np.concatenate([D,gain,q],2),core
def sp_weight(T,core):
    """The lit strip opens outward both ways: from where the band is now to the edges of his face by 12.5 s, then on into the hair at both temples by the end."""
    g1=float(step(np.float32((T-3.0)/9.5))); g2=float(step(np.float32((T-11.5)/3.0))); x=np.arange(1920,dtype=np.float32)[None,:]; soft=80.0
    a=760.0-160.0*g1-120.0*g2; b=900.0+420.0*g1+130.0*g2; sweep=step((x-a)/soft+0.5)*step((b-x)/soft+0.5)*min(1.0,g1*8)
    return (sweep*(1-core)+g1*core)[...,None]
# The people behind the boy (the user: "it's great on the boy but the same spread needs to appear on the people in the background"). They already carry small patches
# of sun. A still of the shot's last frame with those patches widened into bands (stills/r9/b12e.jpg) gives the change, on and closely around each face.
# They are out of focus and move less than a pixel in the whole shot, so the light needs no tracking. It opens outward from each patch in step with the boy's band.
SP_BGBOX=((150,760,0,480),(150,760,1470,1920))     # the two parts of the picture that hold the people behind him (y0,y1,x0,x1); the boy lies between them
def sp_bg_setup(ref,amount=0.85,reach=170.0):
    base=cv2.imread(B+'/stills/r9/ref_boy12_spread_end.jpg'); st=cv2.resize(cv2.imread(B+'/stills/r9/b12e.jpg'),(1920,1080),interpolation=cv2.INTER_AREA)
    b=lambda a,sg: cv2.GaussianBlur(a.astype(np.float32)/255.0,(0,0),sg)
    d=lin(b(st,2.5))-lin(b(base,2.5)); big=cv2.GaussianBlur(np.clip(d,0,None).mean(2),(0,0),8.0)                        # the difference, softened like the blurred people themselves
    band=(step((big-0.004)/0.010)>0.5).astype(np.uint8)                                                                  # where the still really added a band (not its pixel noise)
    near=np.clip(cv2.GaussianBlur(cv2.dilate(band,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(141,141))).astype(np.float32),(0,0),25.0),0,1)
    D=np.clip(d,0,None)*near[...,None]*amount                                                                           # the band itself: light, added
    shade=(np.clip((lin(b(st,6.0))+0.004)/(lin(b(base,6.0))+0.004),0.25,1.0)-1.0)*near[...,None]*amount                  # the shade above and below it, which makes it read as a band: a smooth dimming (it keeps the footage's own texture)
    win=np.zeros((1080,1920),np.float32)
    for y0,y1,x0,x1 in SP_BGBOX: win[y0+25:y1-25,(x0+25 if x0 else 0):(x1-25 if x1<1920 else 1920)]=1
    D=D*cv2.GaussianBlur(win,(0,0),12)[...,None]
    core=np.clip(cv2.resize(band_mask(ref),(1920,1080),interpolation=cv2.INTER_LINEAR)*1.6,0,1)                         # the patches of sun they already have
    dist=cv2.distanceTransform((core<0.3).astype(np.uint8),cv2.DIST_L2,5)                                                # how far each point is from one of those patches
    return np.concatenate([D,shade*cv2.GaussianBlur(win,(0,0),12)[...,None]],2).astype(np.float32),core,np.minimum(dist,reach*1.5).astype(np.float32),reach
def sp_bg_weight(T,core,dist,reach):
    g1=float(step(np.float32((T-3.0)/9.5))); soft=45.0
    return (step((g1*reach-dist)/soft+0.5)*min(1.0,g1*8)*(1-core)+g1*core)[...,None]
def sp_frame(f,T,P,core,M,seed=0,BG=None):
    x0,x1,y0,y1=SP_BOX; w=sp_weight(T,core)[y0:y1,x0:x1]; Pw=cv2.warpAffine(P,M,(1920,1080),flags=cv2.INTER_LINEAR)[y0:y1,x0:x1]
    D,gain,q=Pw[...,0:3],Pw[...,3:6],Pw[...,6:7]; v0=lin(f[y0:y1,x0:x1].astype(np.float32)/255.0); v=v0+w*((1-q)*D+q*v0*gain)
    rs=np.random.RandomState(seed); lum=np.clip((w*(1-q)*D).mean(2,keepdims=True),0,1)
    n=cv2.GaussianBlur(rs.randn(y1-y0,x1-x0).astype(np.float32),(0,0),0.7)[...,None]*0.035*np.sqrt(lum)                           # a little grain on the light that came from the still, so it sits in the footage
    vs=srgb(np.clip(v*(1+n),0,None)); k=0.86; vs=np.where(vs>k,np.maximum(k+(1-k)*np.tanh((vs-k)/(1-k)),f[y0:y1,x0:x1].astype(np.float32)/255.0),vs)   # the brightest points (the white of an eye) roll off, they never burn out
    out=f.copy(); out[y0:y1,x0:x1]=(vs*255+0.5).astype(np.uint8)
    if BG is not None:                                                                                                           # the people behind him
        Db,cb,dist,reach=BG; wb=sp_bg_weight(T,cb,dist,reach)
        for b0,b1,a0,a1 in SP_BGBOX:
            ww=wb[b0:b1,a0:a1]; vb=lin(out[b0:b1,a0:a1].astype(np.float32)/255.0)*(1+ww*Db[b0:b1,a0:a1,3:6])+ww*Db[b0:b1,a0:a1,0:3]; vb=srgb(vb); vb=np.where(vb>k,k+(1-k)*np.tanh((vb-k)/(1-k)),vb)
            out[b0:b1,a0:a1]=(np.clip(vb,0,1)*255+0.5).astype(np.uint8)
    return band_frame(out,T,0.0,0.0)                                                                                             # then the film's own grade, as before
def spread(amount=0.85,src=C+'/shot12.mp4',out=None,behind=None):
    """behind: None = the boy only (shot12_spread.mp4); a number = also the people behind him, at that strength (shot12_spread2.mp4)."""
    out=out or C+('/shot12_spread.mp4' if behind is None else '/shot12_spread2.mp4'); d=np.load(SP_DATA); eyes=[d['eye_a'],d['eye_b']]
    for n,f in enumerate(reader(src,'scale=1920:1080,fps=24')):
        if n==SP_REF: ref=f.copy(); break
    Ms=d['motion'] if 'motion' in d else sp_register(src,ref,eyes)
    k=np.exp(-0.5*(np.arange(-8,9)/2.0)**2); k/=k.sum(); p=np.concatenate([np.repeat(Ms[:1],8,0),Ms,np.repeat(Ms[-1:],8,0)]); Mt=np.stack([np.tensordot(k,p[i:i+17],axes=(0,0)) for i in range(len(Ms))])   # steadied over time
    P,core=sp_setup(ref,cv2.imread(B+'/stills/r9/b12c.jpg'),eyes,amount); BG=None if behind is None else sp_bg_setup(ref,behind); ff=writer(out,1920,1080); n=0
    for f in reader(src,'scale=1920:1080,fps=24'):
        if n>=360: break
        ff.stdin.write(sp_frame(f,n/24.0,P,core,Mt[n].astype(np.float32),n,BG).tobytes()); n+=1
    ff.stdin.close(); ff.wait(); print('wrote',out,n,'frames')

# ---------- shot 13: a hint of moonlight on the people and the stones (stills, to choose the look) ----------
# A still of the frame with moonlight on it (stills/r9/n13g/h/i.jpg, prompts/r9_stills.py) is far too strong on its own. Only the light it ADDS is
# taken (never darker, never in the sky), and laid onto the film's own frame at a chosen strength. The sky, the dawn and the sun are not touched.
MOON_LOOKS={'g':'edge light from the left','h':'soft, from behind us','i':'from above'}; MOON_STRENGTHS=((0.08,'barely there'),(0.16,'a hint'),(0.30,'a little more'))
def moon_to_film(f): return cv2.resize(f,(1920,1090),interpolation=cv2.INTER_LANCZOS4)[5:1085]     # as the film shows this 1888x1072 clip: filled to 1920 wide, 5 rows cropped top and bottom
def moon_edges(f): g=cv2.GaussianBlur(np.sqrt(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32)/255.0),(0,0),1.5); return cv2.GaussianBlur(np.hypot(cv2.Sobel(g,cv2.CV_32F,1,0,ksize=3),cv2.Sobel(g,cv2.CV_32F,0,1,ksize=3)),(0,0),2)
def moon_light(ref,still,sky):
    """The light the moonlit still adds to the frame, in linear light. The still is first brought exactly onto the frame (the model may shift it by a pixel)."""
    v=cv2.resize(still,(1920,1080),interpolation=cv2.INTER_AREA); M=np.eye(2,3,dtype=np.float32)
    try: _,M=cv2.findTransformECC(moon_edges(ref),moon_edges(v),M,cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,300,1e-7),None,5)
    except cv2.error: pass
    v=cv2.warpAffine(v,M,(1920,1080),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    wt=np.clip(1-2.2*cv2.GaussianBlur(sky,(0,0),2.0),0,1)[...,None]; b=lambda a: cv2.GaussianBlur(a,(0,0),0.8).astype(np.float32)/255.0
    return (np.clip(lin(b(v))-lin(b(ref)),0,None)*wt).astype(np.float32)
def moon(t=7.0):
    """Nine stills of the frame at t seconds: three kinds of moonlight, each at three strengths -> stills/r9/moon13_<look><strength>.jpg, and moon13_now.jpg (the film as it is)."""
    R=B+'/stills/r9'
    for n,f in enumerate(reader(C+'/shot13_glow09.mp4')):
        if n==int(t*24): ref=moon_to_film(f); break
    sky=cv2.resize(sky_of(ref,horizon_of(ref)).astype(np.float32),(1920,1080),interpolation=cv2.INTER_LINEAR)
    cv2.imwrite(R+'/moon13_now.jpg',ref,[cv2.IMWRITE_JPEG_QUALITY,95]); rl=lin(ref.astype(np.float32)/255.0)
    for look in MOON_LOOKS:
        D=moon_light(ref,cv2.imread(f'{R}/n13{look}.jpg'),sky)
        for k,_ in MOON_STRENGTHS:
            o=(srgb(rl+k*D)*255+0.5).astype(np.uint8); cv2.imwrite(f'{R}/moon13_{look}{int(round(k*100)):02d}.jpg',o,[cv2.IMWRITE_JPEG_QUALITY,95])
            d=o.astype(np.float32)-ref; print(look,k,'change outside the sky %+.2f levels, in the sky %+.3f'%(d[sky<0.5].mean(),d[sky>=0.5].mean()))

# ---- shot 13, the moonlight on the MOVING shot. The light from the 7-second still is carried onto every frame in two layers:
# the stones and the grass follow the camera's slow push (one motion per frame); the people follow the camera and their own sway
# (flow measured inside the people outline on a brightened view, smoothed in space and time). People hide the stone light behind them.
MV_REF=168; MV_DATA=B+'/stills/r9/shot13_moon_data.npz'; MV_PEOPLE=B+'/stills/r9/moon13_people.png'      # the camera's motion on every frame; the people outline on the 7-second frame
MV_CACHE='/tmp/claude-0/s/493982551386/scratchpad/r9c/fp.npy'                                              # the people's sway: worked out again when this file is missing (about two minutes)
def mv_lift(f): return cv2.GaussianBlur(np.sqrt(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32)/255.0),(0,0),2.0)
def mv_camera(fr):
    """One affine per frame, from the reference frame to that frame, measured on outlines and smoothed over time."""
    import os
    if os.path.exists(MV_DATA): return np.load(MV_DATA)['motion']
    N=len(fr); re=moon_edges(fr[MV_REF]); Ms=[None]*N; Ms[MV_REF]=np.eye(2,3,dtype=np.float32)
    for rng in (range(MV_REF+1,N),range(MV_REF-1,-1,-1)):
        M=np.eye(2,3,dtype=np.float32)
        for n in rng:
            try: _,M=cv2.findTransformECC(re,moon_edges(fr[n]),M.copy(),cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,100,1e-6),None,5)
            except cv2.error: pass
            Ms[n]=M.copy()
    Ms=smooth(np.stack(Ms).reshape(N,6),2.0).reshape(N,2,3).astype(np.float32); np.savez_compressed(MV_DATA,motion=Ms); return Ms
def mv_sway(fr,Ms,Mb):
    """The people's own movement on every frame (quarter size, in full-size pixels), after the camera's motion is taken out."""
    import os
    if os.path.exists(MV_CACHE): return np.load(MV_CACHE).astype(np.float32)
    N=len(fr); ref=fr[MV_REF]; g=mv_lift(ref); la8=(g*255).astype(np.uint8); dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    rel=np.clip(cv2.GaussianBlur(np.hypot(cv2.Sobel(g,cv2.CV_32F,1,0,ksize=3),cv2.Sobel(g,cv2.CV_32F,0,1,ksize=3)),(0,0),3)/0.02,0.02,1.0)     # trust the flow where the picture has something to hold on to
    W=(Mb*rel).astype(np.float32); Wb=cv2.GaussianBlur(W,(0,0),30.0)+1e-6; FP=np.zeros((N,270,480,2),np.float32)
    for n in range(N):
        if n==MV_REF: continue
        back=cv2.warpAffine(fr[n],Ms[n],(1920,1080),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
        fl=dis.calc(la8,(mv_lift(back)*255).astype(np.uint8),None)
        FP[n]=cv2.resize(cv2.GaussianBlur(fl*W[...,None],(0,0),30.0)/Wb[...,None],(480,270),interpolation=cv2.INTER_AREA)
    kk=np.exp(-0.5*(np.arange(-6,7)/2.0)**2); kk/=kk.sum(); P=np.pad(FP,((6,6),(0,0),(0,0),(0,0)),mode='edge'); FP=sum(kk[i]*P[i:i+N] for i in range(13)).astype(np.float32)
    os.makedirs(os.path.dirname(MV_CACHE),exist_ok=True); np.save(MV_CACHE,FP.astype(np.float16)); return FP
MV_GUARD='/tmp/claude-0/s/493982551386/scratchpad/r9c/guard.npy'; MV_GX,MV_GY=96,56                        # the steady sky outline (worked out again when missing, about two minutes); its margin round the reference frame
def mv_guard(fr,Ms,sig=12.0):
    """Where the sky is on every frame, made steady. Found frame by frame, the outline of the sky flips on and off every few frames along the tops of the
    lintels (worst on the lintel in the top right), and the light on those edges flickered with it (the user: "fix the bad flickering on the lintels in the
    upper right"). So each frame's outline is brought back to the reference frame with the camera's motion, averaged there over about a second, and
    carried forward again. Half size, 0..255, on a canvas a little larger than the reference frame (the shot starts wider than it)."""
    import os
    if os.path.exists(MV_GUARD): return np.load(MV_GUARD)
    N=len(fr); cw,ch=1920+2*MV_GX,1080+2*MV_GY; A=np.zeros((N,ch//2,cw//2),np.float32); V=np.zeros((N,ch//2,cw//2),np.float32); one=np.ones((1080,1920),np.float32)
    for n in range(N):
        sk=cv2.resize(sky_of(fr[n],horizon_of(fr[n])).astype(np.float32),(1920,1080),interpolation=cv2.INTER_LINEAR)
        Mc=Ms[n].copy(); Mc[:,2]-=Ms[n][:,:2]@np.float32([MV_GX,MV_GY])       # the same motion, into the larger canvas
        w=lambda a: cv2.resize(cv2.warpAffine(a,Mc,(cw,ch),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT,borderValue=0),(cw//2,ch//2),interpolation=cv2.INTER_AREA)
        V[n]=w(one); A[n]=w(sk)                                                # V: what this frame sees of the canvas
    r=int(3*sig); k=(1,2*r+1); A=A.reshape(N,-1); V=V.reshape(N,-1); out=np.zeros(A.shape,np.uint8)
    for c in range(0,A.shape[1],30000):                                        # average over time, counting only the frames that see the point
        num=cv2.GaussianBlur(np.ascontiguousarray(A[:,c:c+30000]),k,0.1,sigmaY=sig,borderType=cv2.BORDER_REPLICATE); den=cv2.GaussianBlur(np.ascontiguousarray(V[:,c:c+30000]),k,0.1,sigmaY=sig,borderType=cv2.BORDER_REPLICATE)
        out[:,c:c+30000]=(np.clip(num/np.maximum(den,1e-3),0,1)*255+0.5).astype(np.uint8)
    out=out.reshape(N,ch//2,cw//2); os.makedirs(os.path.dirname(MV_GUARD),exist_ok=True); np.save(MV_GUARD,out); return out
def mv_fill(D,keep):
    """Carry the stone and grass light in under the people, so that there is light where a person moves aside."""
    out=D*keep[...,None]; have=keep.copy()
    for sig in (6,15,40,100):
        num=cv2.GaussianBlur(out,(0,0),sig); den=cv2.GaussianBlur(have,(0,0),sig); f=num/np.maximum(den,1e-4)[...,None]
        need=(have<0.999)&(den>0.05); out[need]=f[need]; have=np.where(need,1.0,have).astype(np.float32)
    return out
def mv_calm(D,ok,k=1.2,c=0.002,sig=10.0):
    """Thin, hard streaks of light on the stones (in the look from above: on the top corners of the lintels) read as white chalk marks, and they were what
    flickered. Hold the stone light to little more than what its surroundings get (at 1.5 times the marks still showed); broad light is not touched. ok: where light is allowed (not sky)."""
    Dm=D.mean(2); cur=Dm.copy(); den=np.maximum(cv2.GaussianBlur(ok,(0,0),sig),0.05)
    for _ in range(8): cur=np.minimum(Dm,k*cv2.GaussianBlur(cur,(0,0),sig)/den+c)
    return D*(cur/np.maximum(Dm,1e-6))[...,None]
def moonmove(picks,small=None):
    """picks: names like 'h16' (look, then strength in hundredths). Full size -> clips/kling_l/shot13_moon_<pick>.mp4; with small=<folder>, 854x480 copies for the board go there instead."""
    R=B+'/stills/r9'; fr=[moon_to_film(f) for f in reader(C+'/shot13_glow09.mp4')][:360]; N=len(fr); ref=fr[MV_REF]
    sky0=cv2.resize(sky_of(ref,horizon_of(ref)).astype(np.float32),(1920,1080),interpolation=cv2.INTER_LINEAR)
    Mb=(cv2.imread(MV_PEOPLE,cv2.IMREAD_GRAYSCALE)>127).astype(np.float32); Mp=cv2.GaussianBlur(Mb,(0,0),2.0)
    Ms=mv_camera(fr); FP=mv_sway(fr,Ms,Mb); SK=mv_guard(fr,Ms); keep=(1-cv2.dilate(Mb,np.ones((5,5),np.uint8))).astype(np.float32); L={}
    for look in sorted({p[0] for p in picks}):
        D=moon_light(ref,cv2.imread(f'{R}/n13{look}.jpg'),sky0); L[look]=(D,mv_calm(mv_fill(D,keep),np.clip(1-2.2*cv2.GaussianBlur(sky0,(0,0),2.0),0,1)))
    def out(p):
        if not small: return writer(f'{C}/shot13_moon_{p}.mp4',1920,1080)
        return subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','-','-vf','scale=854:480:out_color_matrix=bt709:out_range=tv:flags='+ACC,
            '-c:v','libx264','-crf','24','-preset','slow','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-movflags','+faststart',f'{small}/moon_{p}.mp4'],stdin=subprocess.PIPE)
    ws={p:out(p) for p in picks}; yy,xx=np.mgrid[0:1080,0:1920].astype(np.float32); BR=cv2.BORDER_REFLECT_101
    for n in range(N):
        Ai=cv2.invertAffineTransform(Ms[n]); rx=Ai[0,0]*xx+Ai[0,1]*yy+Ai[0,2]; ry=Ai[1,0]*xx+Ai[1,1]*yy+Ai[1,2]          # from frame n back to the reference frame, by the camera alone
        f2=cv2.resize(FP[n],(1920,1080),interpolation=cv2.INTER_LINEAR)
        px=rx-cv2.remap(f2[...,0],rx,ry,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); py=ry-cv2.remap(f2[...,1],rx,ry,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)   # the same, for a point on a person
        mp_n=cv2.remap(Mp,px,py,cv2.INTER_LINEAR,borderMode=BR)[...,None]                                                  # where the people are on this frame
        skyn=cv2.remap(SK[n].astype(np.float32)/255.0,(rx+MV_GX-0.5)/2,(ry+MV_GY-0.5)/2,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); wt=np.clip(1-2.2*cv2.GaussianBlur(skyn,(0,0),2.0),0,1)[...,None]
        base=lin(fr[n].astype(np.float32)/255.0); light={look:(cv2.remap(D,px,py,cv2.INTER_LINEAR,borderMode=BR)*mp_n+cv2.remap(Dbg,rx,ry,cv2.INTER_LINEAR,borderMode=BR)*(1-mp_n))*wt for look,(D,Dbg) in L.items()}
        for p,w in ws.items(): w.stdin.write((srgb(base+int(p[1:])/100.0*light[p[0]])*255+0.5).astype(np.uint8).tobytes())
    for w in ws.values(): w.stdin.close(); w.wait()
    print('wrote',list(ws))

if __name__=='__main__':
    a=sys.argv[1:]; k=float(a[1]) if len(a)>1 and a[0]!='moonmove' else None
    if a and a[0]=='dawn': dawn(k if k is not None else 0.5)
    if a and a[0]=='people': people(k if k is not None else 1.0)
    if a and a[0]=='band': band(k if k is not None else 0.22)
    if a and a[0]=='spread': spread(k if k is not None else 0.85)
    if a and a[0]=='spread2': spread(0.85,behind=k if k is not None else 0.85)
    if a and a[0]=='moon': moon()
    if a and a[0]=='moonmove':     # moonmove h16 g08 ...  (add small=<folder> for board-size copies)
        sm=[x[6:] for x in a[1:] if x.startswith('small=')]; moonmove([x for x in a[1:] if not x.startswith('small=')],small=sm[0] if sm else None)
