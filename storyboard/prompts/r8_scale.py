# A to-scale layout of Stonehenge as built (about 2500 BC), drawn in true perspective, so stills can be held to the real proportions.
# Real sizes (English Heritage): sarsen circle uprights about 4.1 m above ground, 2.1 m wide, 1.1 m thick; lintels 0.8 m thick, so the ring tops out near 4.9 m.
# Trilithons 6.1 to 7.3 m high in a horseshoe open to the north-east. Heel Stone about 4.7 m, 77 m from the centre. People: about 1.65 m.
# Usage: python3 r8_scale.py <name> cx cy cz pitch_deg hfov_deg [arms] [number of people] [nopeople] [rugged]   -> stills/r8/layout_<name>.png      (y axis = the solstice axis, toward the sunrise)
import math,random,sys
from PIL import Image,ImageDraw,ImageFilter
W,H=1920,1080
GTS=1.5   # the Great Trilithon (the tallest, 7.3 m to the top of its lintel): half the distance between its uprights' centres (1.5 = a 0.6 m gap)
GTH,GTL=6.5,0.8   # the Great Trilithon: height of its uprights and thickness of its lintel in metres (round 9, shot 15: the user asked for a lintel twice as thick)
RUG=0     # 0: plain boxes. 1: every stone a little different, as natural sarsen boulders are (same average height, width and gaps), with rough outlines. 2: rougher still
def scene():
    B=[]  # boxes: (cx,cy,angle,width,thick,z0,z1,taper,kind)
    R=15.6; rr=random.Random(11); K={0:0,1:1.0,2:1.9}[RUG]
    U=[(2.1*(1+rr.uniform(-0.11,0.11)*min(K,1.3)),4.1+rr.uniform(-0.07,0.07)*K,rr.uniform(0.80,0.95)) if RUG else (2.1,4.1,0.88) for k in range(30)]
    for k in range(30):
        a=math.radians((k+0.5)*12); x,y=R*math.sin(a),R*math.cos(a); w,h,tp=U[k]
        B.append((x,y,-a,w,1.1,0,h,tp,'stone'))
        a2=math.radians(k*12)+math.radians(12); x2,y2=R*math.sin(a2),R*math.cos(a2)
        ln,th=(3.25*(1+rr.uniform(-0.06,0.03)*K),0.8+rr.uniform(-0.16,0.16)*min(K,1.5)) if RUG else (3.25,0.8)
        z0=(U[k][1]+U[(k+1)%30][1])/2          # a lintel rests on the two uprights under it
        B.append((x2,y2,-a2,ln,1.0,z0,z0+th,1.0,'lintel'))
    for ang,r,h in [(57,7.2,5.3),(-57,7.2,5.3),(118,7.0,5.8),(-118,7.0,5.8),(180,7.2,6.5)]:   # five trilithons, uprights then lintel
        a=math.radians(ang); x,y=r*math.sin(a),r*math.cos(a); tx,ty=math.cos(a),-math.sin(a)
        hs=GTS if ang==180 else 1.5          # half the distance between the centres of the two uprights
        if ang==180: h=GTH
        for s in (-hs,hs): B.append((x+s*tx,y+s*ty,-a,2.4,1.2,0,h,0.85,'stone'))
        B.append((x,y,-a,2*hs+2.0,1.2,h,h+(GTL if ang==180 else 0.8),1.0,'lintel'))
    B.append((2.6,77.0,0.15,2.4,1.6,0,4.7,0.55,'stone'))    # Heel Stone, just right of the sunrise line
    return B
def corners(b):
    x,y,a,w,t,z0,z1,tp,_=b; c,s=math.cos(a),math.sin(a); P=[]
    for z,k in ((z0,1.0),(z1,tp)):
        for dx,dy in ((-w/2,-t/2),(w/2,-t/2),(w/2,t/2),(-w/2,t/2)):
            P.append((x+(dx*c-dy*s)*k,y+(dx*s+dy*c)*k,z))
    return P
def rough(pts,seed,kind):
    # outline of a stone as a natural boulder: the box's silhouette with rounded corners and an uneven, lumpy edge
    pts=sorted(set((round(x,2),round(y,2)) for x,y in pts))
    def half(P):
        H=[]
        for q in P:
            while len(H)>=2 and (H[-1][0]-H[-2][0])*(q[1]-H[-2][1])-(H[-1][1]-H[-2][1])*(q[0]-H[-2][0])<=0: H.pop()
            H.append(q)
        return H[:-1]
    hull=half(pts)+half(pts[::-1])
    per=[math.dist(hull[i],hull[(i+1)%len(hull)]) for i in range(len(hull))]; tot=sum(per); N=140; out=[]
    for j in range(N):                       # walk round the outline in equal steps
        d=tot*j/N; i=0
        while d>per[i]: d-=per[i]; i+=1
        a,b2=hull[i],hull[(i+1)%len(hull)]; t=d/per[i] if per[i] else 0; out.append((a[0]+(b2[0]-a[0])*t,a[1]+(b2[1]-a[1])*t))
    k=4                                      # round the corners a little
    sm=[(sum(out[(j+o)%N][0] for o in range(-k,k+1))/(2*k+1),sum(out[(j+o)%N][1] for o in range(-k,k+1))/(2*k+1)) for j in range(N)]
    hx=[q[0] for q in hull]; hy=[q[1] for q in hull]; size=min(max(hx)-min(hx),max(hy)-min(hy))
    rr=random.Random(seed*7+3); amp=size*(0.13 if kind=='lintel' else 0.04)*(1.7 if RUG==2 else 1)
    comp=[(amp/m*rr.uniform(0.5,1.0),rr.uniform(0,6.283),m) for m in (2,3,4,5,7,9)]
    cx,cy=sum(q[0] for q in sm)/N,sum(q[1] for q in sm)/N; res=[]
    for j,(x,y) in enumerate(sm):            # push the edge in and out along a smooth random wave
        dsp=sum(a*math.sin(6.283*m*j/N+ph) for a,ph,m in comp); r=math.hypot(x-cx,y-cy) or 1
        res.append((x+(x-cx)/r*dsp,y+(y-cy)/r*dsp))
    # keep the stone's true size: stretch the rough outline back to exactly the width and height of the box it came from
    rx=[q[0] for q in res]; ry=[q[1] for q in res]
    fx=(max(hx)-min(hx))/(max(rx)-min(rx)); fy=(max(hy)-min(hy))/(max(ry)-min(ry))
    res=[(min(hx)+(x-min(rx))*fx,min(hy)+(y-min(ry))*fy) for x,y in res]
    if kind=='stone':                        # an upright stands in the ground: its foot stays straight and square
        base=max(hy)-0.07*(max(hy)-min(hy)); res=[out[j] if out[j][1]>base else res[j] for j in range(N)]
    return res
FACES=[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def render(name,cx,cy,cz,pitch,hfov,arms=True,seed=4,people=None):
    f=(W/2)/math.tan(math.radians(hfov)/2); ph=math.radians(pitch); cp,sp=math.cos(ph),math.sin(ph)
    def proj(p):
        dx,dy,dz=p[0]-cx,p[1]-cy,p[2]-cz; yy=dy*cp+dz*sp; zz=-dy*sp+dz*cp
        if yy<0.3: return None
        return (W/2+f*dx/yy,H/2-f*zz/yy,yy)
    hy=H/2+f*math.tan(ph)        # horizon line
    img=Image.new('RGB',(W,H)); d=ImageDraw.Draw(img)
    for y in range(H):           # sky: deep blue falling to orange at the horizon; ground: dark grass
        if y<hy:
            k=max(0,min(1,(hy-y)/(H*0.55))); c=(int(235-205*k**0.6),int(120-80*k**0.5),int(60+40*k**0.4))
        else:
            k=min(1,(y-hy)/(H-hy+1)); c=(int(60-30*k),int(62-22*k),int(34-12*k))
        d.line([(0,y),(W,y)],fill=c)
    sx=W/2+f*math.tan(math.radians(-0.4)); sy=hy-f*math.tan(math.radians(0.9))
    glow=Image.new('RGB',(W,H),(0,0,0)); g=ImageDraw.Draw(glow)
    for r,c in ((260,(70,30,8)),(150,(120,55,14)),(80,(200,110,30))): g.ellipse([sx-r,sy-r*0.6,sx+r,sy+r*0.6],fill=c)
    img=Image.blend(img,Image.composite(Image.new('RGB',(W,H),(255,170,60)),img,glow.convert('L').filter(ImageFilter.GaussianBlur(60))),1.0); d=ImageDraw.Draw(img)
    d.ellipse([sx-16,sy-16,sx+16,sy+16],fill=(255,236,170))
    items=[]
    for bi,b in enumerate(scene()):
        P=corners(b)
        if RUG:
            q=[proj(pp) for pp in P]
            if all(v is not None for v in q):      # the whole stone is in front of the camera: draw its outline as one rough, lumpy shape
                items.append((sum(v[2] for v in q)/8,'poly',rough([(v[0],v[1]) for v in q],bi,b[8]),'side',b[8])); continue
        for fc in FACES:
            pts=[proj(P[i]) for i in fc]
            if any(p is None for p in pts): continue
            dist=sum(p[2] for p in pts)/4
            n='top' if fc==(4,5,6,7) else 'side'
            items.append((dist,'poly',[(p[0],p[1]) for p in pts],n,b[8]))
    random.seed(seed); ppl=people or []
    for (px,py,hh) in ppl:
        a=proj((px,py,0)); t=proj((px,py,hh))
        if a is None or t is None: continue
        items.append((a[2],'man',(a,t,hh),None,None))
    items.sort(key=lambda t:-t[0])
    for dist,kind,dat,n,k in items:
        if kind=='poly':
            fog=min(1,dist/90); base=(44,46,58) if n=='side' else (70,66,66)
            c=tuple(int(base[i]*(1-fog)+(150,90,60)[i]*fog*0.6) for i in range(3)); d.polygon(dat,fill=c,outline=(18,18,24))
        else:
            a,t,hh=dat; h=a[1]-t[1]; x=a[0]; w=h*0.26; col=(16,13,12)
            d.rectangle([x-w*0.42,a[1]-h*0.47,x-w*0.06,a[1]],fill=col); d.rectangle([x+w*0.06,a[1]-h*0.47,x+w*0.42,a[1]],fill=col)   # legs
            d.rounded_rectangle([x-w/2,t[1]+h*0.16,x+w/2,a[1]-h*0.42],radius=w*0.2,fill=col)                                          # body
            d.ellipse([x-h*0.07,t[1],x+h*0.07,t[1]+h*0.15],fill=col)                                                                  # head
            if arms:
                for sgn in (-1,1): d.line([(x+sgn*w*0.42,t[1]+h*0.2),(x+sgn*w*0.75,t[1]-h*0.27)],fill=col,width=max(2,int(h*0.055)))
            else:
                for sgn in (-1,1): d.line([(x+sgn*w*0.5,t[1]+h*0.2),(x+sgn*w*0.6,t[1]+h*0.55)],fill=col,width=max(2,int(h*0.055)))
    img.save(f'/home/user/misc/storyboard/stills/r8/layout_{name}.png'); return hy
def crowd(cy,n,seed):
    random.seed(seed); P=[]
    while len(P)<n:
        x=random.uniform(-7.5,7.5); y=random.uniform(cy+1.6,13.6)
        if abs(x)>3.4 and 1.5<y<6.5: continue          # keep clear of the two front trilithons
        if abs(x)<0.9 and y>cy+5: continue             # a clear lane to the sun
        if math.hypot(x,y)>14.4: continue
        if any(math.hypot(x-a,y-b)<0.75 for a,b,_ in P): continue
        P.append((x,y,random.uniform(1.5,1.78)))
    for x in (-5.6,-3.4,-2.2,2.2,3.5,5.8): P.append((x,math.sqrt(14.6**2-x*x),1.68))      # people right at the foot of the ring, for scale
    return P
if __name__=='__main__':
    if 'rugged' in sys.argv: RUG=1
    if 'rugged2' in sys.argv: RUG=2
    n=sys.argv[1]; a=[float(v) for v in sys.argv[2:7]]; arms=(len(sys.argv)>7 and sys.argv[7]=='arms')
    ppl=[] if 'nopeople' in sys.argv else crowd(a[1],int(sys.argv[8]) if len(sys.argv)>8 else 45,7)      # 'nopeople': stones only
    print('horizon y',round(render(n,*a,arms=arms,people=ppl)))
