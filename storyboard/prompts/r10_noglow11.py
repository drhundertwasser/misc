#!/usr/bin/env python3
"""Shot 11, the father points: the dawn glow on the horizon taken out altogether (free, no model is called).

NOT USED (23 Dec). Tried three ways and looked at on six frames each: where the glow or the red band was, there is no night sky underneath to bring back,
so each way left blotches (a pale streak and a purple fringe at the heart of the glow; dark patches under the red band). Not shown to the user.
What is on card M instead: the earlier shot as it was (shot11.mp4) and the same with the red at a quarter (r9_grades.py dawn 0.25 -> shot11_orig_dim25.mp4).

The user, 23 Dec, on card M: "simply remove the sun glow, let's go back to an earlier version of dad pointing where we didn't see what he's pointing at."

  python3 -B prompts/r10_noglow11.py test     six frames side by side (before / after), to look at
  python3 -B prompts/r10_noglow11.py          the whole shot -> clips/kling_l/shot11_noglow.mp4

The same shot as in the film (same performance, same camera move, same length): only the warm light is taken away. Nothing is added and nothing is painted:
near the glow, every point keeps its own blue and loses only the red and green that the glow put on top of it, so the sky there becomes the night sky
it already is everywhere else, and the warm rim on the mist, the far land, the stone's edge and the two figures goes with it.
"""
import sys, numpy as np, cv2
sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/misc/storyboard/prompts')
import r9_grades as G
B=G.B; C=G.C; SRC=C+'/shot11_k4edit2.mp4'; OUT=C+'/shot11_noglow.mp4'
def measure(f):
    """the night sky's own red and green share, and the blue of the sky beside the glow (all from r9_grades)"""
    rr,rg,cap,a=G.dawn_measure(f); return [rr,rg,cap]
DR,DG=0.82,0.88      # dark things in this shot away from the glow (stones, far land): red and green for their blue (measured: the middle half lies at 0.80 to 1.00 and 0.77 to 1.00)
GG,GB=0.31,0.15      # the glow's own colour, for 1 of red: green (measured in its halo, red-to-green 3.0 to 3.6) and blue
def frame(f,q):
    """The glow's light is SUBTRACTED, not painted over: at each point near the glow, as much orange-red light is taken away as it takes for the point to have
    the colour the night gives it (the night sky's colour for sky and mist; dark neutral for the far land and the lit rims). So lit mist and lit edges also get darker."""
    rr,rg,cap=q
    v=f.astype(np.float32)/255.0; b,g,r=v[...,0],v[...,1],v[...,2]; mx=np.max(v,2); L=G.lin(v)
    warm=G.step((r-b)/0.14)*G.step((mx-0.10)/0.16)                         # the glow: the only warm thing in this blue night shot
    h,w=f.shape[:2]
    s=cv2.resize((warm>0.5).astype(np.float32),(w//8,h//8),interpolation=cv2.INTER_AREA)
    s=cv2.GaussianBlur(cv2.dilate(s,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(71,71))),(0,0),16)   # everything the glow reaches, fading out very softly (about 280 px out, then a 130 px fade)
    near=np.clip(cv2.resize(s,(w,h),interpolation=cv2.INTER_LINEAR)*1.25,0,1)
    sky=G.step((b-0.09)/0.08)                                              # sky and mist (1) or dark things (0)
    lit=G.step((mx-0.07)/0.07)*G.step((r-b)/0.05)                          # dark things count only where the glow lights them (warm and not black): the figures and stones themselves are not touched
    tr=sky*rr+(1-sky)*DR; tg=sky*rg+(1-sky)*DG
    t=np.maximum(L[...,2]-tr*L[...,0],0)/(1-GB*tr)*(sky+(1-sky)*lit)       # how much glow light sits on this point
    ob=np.maximum(L[...,0]-GB*t,0)
    # the heart of the glow was brighter than the picture could hold, so subtracting is not enough there: the sky's blue is held to the blue beside the glow.
    # Around the heart this is done as a soft shape, so stars and grain stay; in the heart itself it is a plain limit.
    core=cv2.GaussianBlur(cv2.dilate((mx>0.55).astype(np.float32)*(warm>0.5),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41))),(0,0),8)
    soft=np.maximum(ob-np.maximum(cv2.GaussianBlur(ob,(0,0),9)-cap,0),0.25*ob); ob=np.where(sky>0,ob+(core*(np.minimum(ob,cap)-soft)+soft-ob)*sky,ob)
    og=np.clip(np.minimum(L[...,1]-GG*t,tg*ob+(1-sky)*(1-lit)*9),0,None); orr=np.clip(L[...,2]-t,0,None); orr=np.where(sky+(1-sky)*lit>0,np.minimum(orr,tr*ob+(1-sky)*(1-lit)*9),orr)
    out=np.stack([ob,og,orr],-1)
    out=v+(G.srgb(out)-v)*near[...,None]
    return (np.clip(out,0,1)*255+0.5).astype(np.uint8)
def run(src=SRC,out=OUT):
    w,h=G.probe(src); Q=G.smooth([measure(f) for f in G.reader(src)],8)
    ff=G.writer(out,w,h); n=0
    for f in G.reader(src): ff.stdin.write(frame(f,Q[n]).tobytes()); n+=1
    ff.stdin.close(); ff.wait(); print('wrote',out,n,'frames; sky red share %.3f..%.3f, blue beside the glow %.3f..%.3f'%(Q[:,0].min(),Q[:,0].max(),Q[:,2].min(),Q[:,2].max()))
def test(dst):
    fr=[f.copy() for i,f in enumerate(G.reader(SRC)) if i in (0,60,120,180,240,300)]; rows=[]
    for f in fr:
        o=frame(f,measure(f)); c=lambda x: x[330:870,700:1900]; rows.append(np.hstack([cv2.resize(f,(960,540)),cv2.resize(o,(960,540)),c(o),np.clip(c(o).astype(np.float32)*2.2,0,255).astype(np.uint8)]))
    cv2.imwrite(dst,np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,90]); print('wrote',dst)
if __name__=='__main__':
    a=sys.argv[1:]
    if a and a[0]=='test': test(a[1] if len(a)>1 else '/tmp/noglow_test.jpg')
    else: run()
