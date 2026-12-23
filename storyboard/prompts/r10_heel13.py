# Shot 13 (the sunrise wide shot): the Heel Stone moved so the sun comes up right against it. 23 Dec, the user: "in the two shots we have of the sun rising in the arch,
# the sun isn't right against the Heel Stone ... Let's fix it." and "don't change the symmetry and composition of the shots. simply place the heel stone in the shot where it needs to be".
# Seen from inside the circle the midsummer sun comes up just to the LEFT of the Heel Stone (English Heritage: "you would see the sun rise just to the left of the Heel Stone";
# BBC Sky at Night: it "emerges above the horizon somewhat to the left; and then passes well over the top of the Heel Stone"), so the stone goes immediately to the right of the sun.
# 23 Dec, the user: "it should be a little to the right of the sun".
# Nothing else in the picture is touched: the old stone (a small dark shape in the far distance, at the right edge of the middle gap) is painted out with the sky next to it,
# and the same stone shape is put back about 34 pixels to the left. No new light on anything.
import cv2, numpy as np, sys, os
B='/home/user/misc/storyboard'; HS=os.environ.get('S','/tmp')+'/hs'
SX=932            # the sun's x (the middle of the disc), full-size frame 1888x1072
def edges(g, hy, sx=SX):
    # for each row above the horizon: the left and right edge of the bright gap the sun rises in. The right edge is the Heel Stone low down, and the big upright above the stone's top
    out={}
    for y in range(hy-170, hy+1):
        row=cv2.GaussianBlur(g[y:y+1, sx-90:sx+150],(5,1),0).ravel(); mid=row[70:100].mean(); thr=(mid+22)/2 if mid>44 else 30
        xr=next((x for x in range(90,240) if row[x]<thr), 239); xl=next((x for x in range(90,0,-1) if row[x]<thr), 0)
        out[y]=(sx-90+xl, sx-90+xr)
    return out
def measure(im, hy):
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32); E=edges(g,hy)
    up=np.array([[y,E[y][1]] for y in range(hy-165,hy-115)]); a,b=np.polyfit(up[:,0],up[:,1],1)
    top=next(y for y in range(hy-130,hy) if E[y][1] < (a*y+b)-6)                # the stone's top: where the gap's right edge steps in from the upright
    upx=float(np.median([E[y][1] for y in range(top-24,top-6)]))                # the upright's left edge just above the stone: carried straight down behind it
    base=float(np.median([E[y][1] for y in range(hy-14,hy-4)]))                 # the stone's left edge just above the ground
    c=rim(g,upx,hy,top); a=RIM_SLOPE if c is None else float(c[0])
    return dict(E=E, upx=upx, top=top, base=base, g=g, a=a, b=upx-a*(top-15)+EDGE, rim=c is not None)   # a, b: the line of the upright's left edge (x = a*y + b) behind and below the stone
EDGE=2.0              # the measured edge sits this far left of where the upright's soft edge is half dark; without it the edge shows a small step at the old stone's top
RIM_SLOPE=-0.047      # the big upright's left edge leans this much (pixels sideways per row), measured on the late frames, where the low sun draws a thin bright rim down that edge
def rim(g, upx, hy, top):
    # the big upright's true left edge behind the old stone: a thin bright rim runs down it. Its slope, from the rows where the rim shows; None where it does not show (the dark early frames)
    ys=[];xs=[];ws=[]
    for y in range(int(top)+6, hy+75):
        x0=int(round(upx))-18; seg=cv2.GaussianBlur(g[y-1:y+2, x0-4:x0+30].mean(0).reshape(1,-1),(3,1),0).ravel()
        d=seg[4:-4]-0.5*(seg[1:-7]+seg[7:-1]); i=int(np.argmax(d))
        if d[i]>2.5: ys.append(y); xs.append(x0+i); ws.append(min(d[i],15))
    ys,xs,ws=map(np.array,(ys,xs,ws))
    if len(ys)<80: return None
    c=np.polyfit(ys,xs,1,w=ws)
    for _ in range(3):
        k=np.abs(np.polyval(c,ys)-xs)<2.5
        if k.sum()<60: return None
        c=np.polyfit(ys[k],xs[k],1,w=ws[k])
    return c
def stone_mask(shape, x0, hy, h, old_left):
    # the stone's silhouette at its new place: its left edge is the old stone's own left edge (moved), its right edge is drawn to match: a blunt unworked boulder, wider at the foot
    m=np.zeros(shape[:2],np.float32); w0=0.47*h                                 # the Heel Stone: 4.7 m tall, about 2.4 m wide
    rng=np.random.RandomState(7); wob=cv2.GaussianBlur(rng.randn(400,1).astype(np.float32),(0,0),sigmaX=0.1,sigmaY=30).ravel()*30.0
    xs=np.arange(shape[1])
    foot=int(0.5*h)                                                             # the eye is 1.6 m up, so a third of the 4.7 m stone stands below the horizon line
    for y in range(int(hy-h)-2, hy+foot):
        u=min(1.0,max(0.0,(hy-y)/h))                                           # 0 at the ground, 1 at the top
        left=x0+old_left(u)
        width=w0*(1-0.42*u**1.7)*(1.0 if u<0.90 else max(0.0,(1-u)/0.10)**0.55)   # tapering, with a rounded top
        right=left+width+wob[int(u*300)]*(0.012*h)*min(1.0,u/0.15)*min(1.0,max(0.0,(0.9-u)/0.1))
        if u>0.90: left=left+(w0*(1-0.42*u**1.7)-width)*0.45; right=left+width   # the top rounds in from both sides
        if right-left<1: continue
        m[y]=np.clip(xs-left+0.5,0,1)*np.clip(right-xs+0.5,0,1)*(1.0 if y<=hy+0.5*foot else max(0.0,1-(y-hy-0.5*foot)/(0.5*foot)))   # the foot fades into the dark ground
    return cv2.GaussianBlur(m,(0,0),0.8)
OVERLAP=float(os.environ.get('HEEL_OVERLAP','2'))   # how far the sun's right edge is tucked behind the stone, in pixels: 2 = the whole sun shows, with the stone right against it
def fix(im, hy=536, moved=None, overlap=OVERLAP, ov=None, seed=3):
    # ov: the stone's measurements smoothed over the whole take (top, base, the upright's edge line a and b, and the stone's left-edge profile 'prof'), so nothing trembles from frame to frame
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32)
    M=measure(im,hy) if ov is None else dict(ov, E=edges(g,hy))
    E,top,base=M['E'],M['top'],M['base']; h=hy-top; top=int(round(top)); src=im.astype(np.float32); out=src.copy()
    XE=lambda y: M['a']*y+M['b']                                                # the upright's left edge, carried on down behind the old stone along the upright's own lean
    # 1. paint the old stone out: each row of sky is carried on to the right from the sky just left of the stone, as far as the upright
    yb=hy+int(0.75*h); rows=[]
    for y in range(top-10, yb):                                                  # the sky rows, then the ground rows under the old stone's foot
        xe=int(round(XE(y)))
        if y<=hy and E[y][1]>=xe-(3 if y<top else 1): continue                  # above the stone's rounded top: the upright itself, nothing to paint out
        xs=(int(E[y][1]) if y<=hy else int(base))-3
        if xs>=xe: continue
        ref=out[y, xs-26:xs-2]; k=np.arange(len(ref)); f=[np.polyfit(k,ref[:,c],1) for c in range(3)]
        rows.append([y,xs,xe,np.array([ref[-6:,c].mean() for c in range(3)]),np.array([float(np.clip(f[c][0],-0.6,0.15)) for c in range(3)]),np.stack([ref[:,c]-np.polyval(f[c],k) for c in range(3)],1)])
    for part in (lambda y: y<=hy, lambda y: y>hy):                               # the level and slope of each row are evened out over the rows above and below (sky and ground apart), so no row shows as a streak
        idx=[i for i,r in enumerate(rows) if part(r[0])]
        if len(idx)<3: continue
        for q in (3,4):
            v=np.array([rows[i][q] for i in idx],np.float32); v=cv2.GaussianBlur(v,(1,0),sigmaX=0.1,sigmaY=2.5,borderType=cv2.BORDER_REPLICATE)
            for n,i in enumerate(idx): rows[i][q]=v[n]
    rngp=np.random.RandomState(seed+7)
    for y,xs,xe,v0,sl,res in rows:
        n=xe-xs; sh=rngp.randint(0,len(res))
        v=v0[None,:]+sl[None,:]*np.arange(n)[:,None]*0.7+np.resize(np.roll(res,sh,axis=0),(n,3))*0.8     # the same grain as the sky beside it
        fade=min(1.0,(yb-y)/10.0)                                               # the bottom of the painted ground melts into the ground below it
        out[y, xs:xe]=out[y, xs:xe]*(1-fade)+v*fade
        a=np.clip(np.arange(xe-3,xe+2)-(XE(y)-1.5)+0.5,0,1)[:,None]             # the upright's own edge: soft, and on its own line
        out[y, xe-3:xe+2]=out[y, xe-3:xe+2]*(1-a)+np.minimum(src[y, xe-3:xe+2], src[y, xe+4:xe+9].mean(0)+6)*a
    # 2. the sun's right edge on the horizon, and the stone's new place right against it
    row=cv2.GaussianBlur(g[hy-4:hy-1, SX-60:SX+60].mean(0).reshape(1,-1),(5,1),0).ravel(); pk=row.max(); half=np.where(row>0.92*pk)[0]
    sunr=float(SX-60+half.max())
    if moved is None: moved=base-(sunr-overlap)
    x0=base-moved
    ys=sorted(E); old_left=(lambda u: float(np.interp(hy-min(u,0.9)*h, ys, [E[y][1] for y in ys])-base)) if ov is None else (lambda u: float(np.interp(min(u,0.9), PU, ov['prof'])))
    m=stone_mask(im.shape, x0, hy, h, old_left)[...,None]
    # the stone itself: the old stone's own pixels, moved; where the old stone was hidden behind the upright, its own tone and grain
    tex=src[hy-40:hy-8, int(base)+10:int(base)+28].reshape(-1,3); tone=tex.mean(0)
    rng=np.random.RandomState(seed); grain=cv2.GaussianBlur(rng.randn(*im.shape[:2]).astype(np.float32),(0,0),0.7)[...,None]*float(tex.std(0).mean())*1.6
    moved_px=cv2.warpAffine(src, np.float32([[1,0,-moved],[0,1,0]]), (im.shape[1],im.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)   # the picture slid left (to a fraction of a pixel): the old stone lands on its new place
    xs=np.arange(im.shape[1])[None,:,None]; xer=XE(np.arange(im.shape[0],dtype=np.float32))[:,None,None]
    real=np.clip(((xer-9)-(xs+moved))/5.0,0,1).astype(np.float32)               # real pixels stop short of the upright's edge, feathered
    stone=moved_px*real+(tone+grain)*(1-real)
    out=out*(1-m)+stone*m
    return np.clip(out,0,255).astype(np.uint8), dict(top=top, h=h, base=base, x0=x0, sunr=sunr, moved=moved)
PU=np.linspace(0,0.9,46)          # heights up the stone (0 the ground, 1 the top) at which its left edge is recorded
def take(src=B+'/clips/kling_l/shot13_r9_draftV_full_glow.mp4', out=B+'/clips/kling_l/shot13_r10_heel.mp4', hy=536, crf='10'):
    # the whole take, frame by frame. Pass 1 measures the stone on every frame; the measurements are smoothed over time (the camera only pushes in slowly);
    # pass 2 moves the stone. Its place is set on the last frame (the sun's edge tucked 5 px behind it) and it keeps that place in the far landscape throughout.
    import subprocess
    cap=cv2.VideoCapture(src); M=[]; last=None
    while True:
        ok,im=cap.read()
        if not ok: break
        last=im
        try:
            m=measure(im,hy); E=m['E']; ys=sorted(E); h=hy-m['top']
            M.append([m['top'],m['base'],m['upx'],m['a'] if m['rim'] else np.nan,0.0]+[float(np.interp(hy-u*h, ys, [E[y][1] for y in ys])-m['base']) for u in PU])
        except Exception: M.append([np.nan]*(5+len(PU)))
    cap.release(); M=np.array(M,np.float64); n=len(M); t=np.arange(n)
    slope=float(np.nanmedian(M[:,3])) if np.isfinite(M[:,3]).sum()>20 else RIM_SLOPE; M[:,3]=slope; print('the upright leans',round(slope,4),flush=True)
    bad=int(np.isnan(M[:,0]).sum())
    for j in range(M.shape[1]):
        v=M[:,j]; ok=~np.isnan(v); v=np.interp(t,t[ok],v[ok])
        med=np.array([np.median(v[max(0,i-6):i+7]) for i in range(n)])          # no single frame's mismeasure gets through ...
        M[:,j]=np.polyval(np.polyfit(t,med,3),t) if j<5 else cv2.GaussianBlur(med.reshape(-1,1),(0,0),sigmaX=0.1,sigmaY=8).ravel()   # ... and what is left changes smoothly
    _,info=fix(last, hy); END=info['moved']/info['h']
    print('frames',n,'unmeasured',bad,'| stone top',M[0,0].round(1),'->',M[-1,0].round(1),'| left edge',M[0,1].round(1),'->',M[-1,1].round(1),'| moved left by',round(END*(hy-M[0,0]),1),'->',round(END*(hy-M[-1,0]),1),'px',flush=True)
    H,W=last.shape[:2]
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-preset','slow','-crf',crf,'-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
    cap=cv2.VideoCapture(src)
    for i in range(n):
        ok,im=cap.read(); ov=dict(top=M[i,0],base=M[i,1],upx=M[i,2],a=slope,b=M[i,2]-slope*(M[i,0]-15)+EDGE,prof=M[i,5:])
        o,_=fix(im, hy, moved=END*(hy-M[i,0]), ov=ov, seed=1000+i); ff.stdin.write(o.tobytes())
    ff.stdin.close(); ff.wait(); print('wrote',out)
if __name__=='__main__':
    if sys.argv[1:2]==['take']: take(*sys.argv[2:4]); sys.exit()      # python3 -B prompts/r10_heel13.py take [<clip with the sun> <clip to write>]
    END=None
    for t in ['14.9','7','1']:
        im=cv2.imread(f'{HS}/s13_{t}.png')
        if END is None: o,info=fix(im); END=info['moved']/info['h']            # the stone's place is set on the last frame (the sun's edge tucked 5 px behind it) ...
        else: o,info=fix(im, moved=END*measure(im,536)['top'].__rsub__(536))    # ... and it keeps that place in the far landscape on every other frame
        print(t, {k:(round(float(v),1)) for k,v in info.items()})
        cv2.imwrite(f'{HS}/s13_{t}_fixed.png', o)
        a=im[330:630, 760:1160]; b=o[330:630, 760:1160]; cv2.imwrite(f'{HS}/s13_{t}_pair.png', np.hstack([cv2.resize(a,None,fx=2,fy=2,interpolation=cv2.INTER_LANCZOS4), cv2.resize(b,None,fx=2,fy=2,interpolation=cv2.INTER_LANCZOS4)]))
