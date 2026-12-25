#!/usr/bin/env python3
"""Shot 5, the mother: a storyboard for each new version, from the end of the shot before to the start of the shot after
(the user: "Show me a storyboard that begins with the end of the shot before and ends with the start of the shot that follows, so we can see how this will work").
Free, made in code from the film and from stills. For each version it writes
  stills/r9/storyboard5_<V>.jpg         one sheet: the shot before, the three beats of the new shot, the shot after
  clips/kling_l/storyboard5_<V>.mp4     the same in time: 3 s of the film, the three stills for 10 s, 3 s of the film (no sound)
Usage: python3 prompts/r9_storyboard.py          (B and D, three beats each)
       python3 prompts/r9_storyboard.py walk     (E to H, the walking options, four beats each: the user: "4 storyboarded moments, like before, starting and
                                                  ending with the shots before and after, and 4 storyboard moments for each variation")"""
import subprocess, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
B='/home/user/misc/storyboard'; R=B+'/stills/r9'; FILM=B+'/First_Light.mp4'; FPS=24
FONT='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'; FONTR='/usr/share/fonts/opentype/inter/Inter-Regular.otf'
V={'B':dict(title='B: she kneels and ties his tunic',beats=[('m5b2','She kneels and ties his tunic'),('m5b_mid','Her hand on his cheek; she holds his eyes'),('m5b_end','One small nod; he stands straighter')]),
   'D':dict(title='D: she holds him; her fear shows where he can\u2019t see it',beats=[('m5d','She holds him; over his head her fear shows'),('m5d_mid','She shuts her eyes and steadies'),('m5d_end','Calm now, she looks down at him; he looks up')])}
# the walking options: four beats each. zoom: how much nearer each beat is seen (H: they walk toward us and come nearer); 1 = the still as it is
W={'E':dict(title='E: seen from behind, her arm round him',beats=[('m5e_1','They walk with the others; she is close beside him'),('m5e','Her arm comes round him; she looks down, he looks up'),('m5e_3','He faces forward, a little taller; she still watches him'),('m5e_4','She draws him close; they walk on toward the torches')]),
   'F':dict(title='F: a kiss on his hair in mid-stride',beats=[('m5f_1','Walking, she looks down at him, worried and tender'),('m5f2','Without breaking stride she kisses his hair'),('m5f_3','He looks up; she holds his eyes, steady and sure'),('m5f_4','Both look ahead and walk on, her arm round him')]),
   'G':dict(title='G: her fear shows where he can\u2019t see it',beats=[('m5g_1','Walking, her hand on his head; she looks down at him'),('m5g2','She looks to the dark ahead: her fear shows'),('m5g_3','He looks up; she has put the fear away'),('m5g_4','Both look ahead; he walks taller, she is calm')]),
   'H':dict(title='H: she takes his hand',zoom=(1.0,1.2,1.5,1.9),beats=[('m5h_1','They walk toward us; she reaches for his hand'),('m5h','Hand in hand: she looks down, he looks up'),('m5h_3','Nearer: he looks ahead, steadier; she still watches him'),('m5h_4','Nearer still: both look ahead, hand in hand')])}
# J: the user's new idea ("have E tighter behind the boy. The father is on the right. They are in the huge march, but the camera stays low ... the mother is coming over to the boy. She comforts the boy
# and she and the father share a look of connection. The camera RISES UP like a drone shot ... the view becomes that of the massive march into the distance that is already in the film ... Storyboard it first.")
# secs: how long each moment is held (15 seconds in all, 5 more than the shot in the film); the last dissolve is long, to stand for the rise
W['J']=dict(title='J: she comes to him in the march; the camera rises',secs=(3,4,3,5),beats=[('m5j_1','Low behind him, his father on his right; she comes over'),('m5j_d','She draws him to her side; he looks up at her'),('m5j_3b','She and his father share a look over his head'),('m5k_4b','The camera rises: the great march opens out')])
# K: J rebuilt from the cut (the user: "the camera should be lower at the start, similar to the way the shot that's currently in the film starts, but slightly wider. also please work hard to make these
# shots really work together, I don't feel like you're trying that hard to make a good continuity cut from the previous shot (boy walking with stars above) to the shot where the mother enters").
# The first moment is the reverse angle of the last frame of the shot before: the same stars, torch, smoke and tunic, and the boy's look up to his right is answered by his father's back there.
W['K']=dict(title='K: the reverse of the shot before; she comes to him; the camera rises',secs=(3,4,3,5),beats=[('m5k_1x','He looks up at his father; she looks back and comes over'),('m5k_2z','She draws him to her side; he looks up at her'),('m5k_3x','His father looks back: he and she share a look'),('m5k_4b','The camera rises: the great march opens out')])
# L: K reframed (the user: "the boy and the family should be perfectly centered, not off to the right side, and I think the camera should be closer to their backs so they fill the frame more. The low angle is nice.")
W['L']=dict(title='L: K with the family centred and the camera closer',secs=(3,4,3,5),beats=[('m5l_1d','He looks up at his father; she looks back and comes over'),('m5l_2x','She draws him to her side; he looks up at her'),('m5l_3b','His father looks back: he and she share a look'),('m5l_4','The camera rises: the great march opens out')])
# M = L tighter still, with a look ahead before the rise (the user: "we don't want all that empty space on the left, so the shot can be even tighter. also after mom & dad connect with a look, they should then look ahead.
# also remember *they are walking this whole time*. their look ahead is what motivates the rise in the drone shot"). Five moments, 15 seconds.
W['M']=dict(title='M: tighter, and they look ahead before the rise',secs=(3,3,3,2,4),beats=[('m5l_1d','Walking: he looks up at his father; she comes over'),('m5m_2a','Still walking: she draws him to her side'),('m5m_3x','Still walking: his father looks back; he and she share a look'),('m5m_4a','Both look ahead, and so does he'),('m5l_4','The camera rises to see what they see: the great march')])
# N = M opening on the boy's walking feet (the user: "start the shot on the boys walking feet and tilt up to reveal the mother is joining them"). Six moments, 15 seconds.
W['N']=dict(title='N: opens on his walking feet, tilts up to her',secs=(2,2,3,3,2,3),beats=[('m5n_1c','His walking feet, his father\u2019s beside them'),('m5l_1d','The camera tilts up: his mother is coming over'),('m5m_2a','Still walking: she draws him to her side'),('m5m_3x','Still walking: his father looks back; he and she share a look'),('m5m_4a','Both look ahead, and so does he'),('m5l_4','The camera rises to see what they see: the great march')])
# O = N with the mother's feet in the opening frame (the user: "The mother's feet obviously need to be present in the first shot of the feet on the ground.")
W['O']=dict(title='O: opens on three pairs of walking feet, tilts up to her',secs=(2,2,3,3,2,3),beats=[('m5o_2a','Walking feet: his mother\u2019s, his, his father\u2019s'),('m5l_1d','The camera tilts up: she is beside him, looking back'),('m5m_2a','Still walking: she draws him to her side'),('m5m_3x','Still walking: his father looks back; he and she share a look'),('m5m_4a','Both look ahead, and so does he'),('m5l_4','The camera rises to see what they see: the great march')])
BEFORE='Shot before ends: he walks with his torch'; AFTER='Shot after starts: on his father\u2019s shoulders'

def frames(ss,t,w=1280,h=720):
    p=subprocess.run(['ffmpeg','-loglevel','error','-ss',f'{ss:.4f}','-i',FILM,'-t',f'{t:.4f}','-vf',f'scale={w}:{h}','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    return np.frombuffer(p,np.uint8).reshape(-1,h,w,3)
def cut_near(sec):
    """The exact time of the cut nearest to sec: the biggest jump between two frames."""
    f=frames(sec-0.5,1.0,320,180).astype(np.float32); d=np.abs(f[1:]-f[:-1]).mean((1,2,3)); return sec-0.5+(int(d.argmax())+1)/FPS
def caption(im,num,text,size=None):
    """A numbered caption on a dark strip along the bottom of a panel."""
    im=Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGB)).convert('RGBA'); w,h=im.size; s=size or round(h*0.058); f=ImageFont.truetype(FONT,s); pad=round(s*0.55)
    o=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(o); d.rectangle([0,h-s-2*pad,w,h],fill=(0,0,0,150)); d.text((pad,h-s-pad-round(s*0.12)),f'{num}  {text}' if num else text,font=f,fill=(255,255,255,255))
    return cv2.cvtColor(np.array(Image.alpha_composite(im,o).convert('RGB')),cv2.COLOR_RGB2BGR)
def textcell(w,h,title,lines):
    im=Image.new('RGB',(w,h),(14,14,16)); d=ImageDraw.Draw(im); f1=ImageFont.truetype(FONT,round(h*0.075)); f2=ImageFont.truetype(FONTR,round(h*0.058)); y=round(h*0.16)
    for ln in wrap(d,title,f1,w-2*round(w*0.07)): d.text((round(w*0.07),y),ln,font=f1,fill=(240,236,228)); y+=round(h*0.10)
    y+=round(h*0.04)
    for para in lines:
        for ln in wrap(d,para,f2,w-2*round(w*0.07)): d.text((round(w*0.07),y),ln,font=f2,fill=(170,166,158)); y+=round(h*0.082)
        y+=round(h*0.03)
    return cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR)
def wrap(d,text,font,width):
    out=[]; cur=''
    for wd in text.split():
        t=(cur+' '+wd).strip()
        if d.textlength(t,font=font)<=width: cur=t
        else: out.append(cur); cur=wd
    return out+[cur]

def nearer(im,z,cx=0.49,top=0.04):
    """The still seen z times nearer: a part of it, the heads kept in the frame."""
    if z<=1: return im
    h,w=im.shape[:2]; cw,ch=int(w/z),int(h/z); x0=int(np.clip(cx*w-cw/2,0,w-cw)); y0=int(np.clip(top*h,0,h-ch)); return cv2.resize(im[y0:y0+ch,x0:x0+cw],(w,h),interpolation=cv2.INTER_CUBIC)
def titlebar(w,h,text,sub):
    im=Image.new('RGB',(w,h),(14,14,16)); d=ImageDraw.Draw(im); f1=ImageFont.truetype(FONT,round(h*0.50)); f2=ImageFont.truetype(FONTR,round(h*0.36)); x=round(h*0.35)
    d.text((x,round(h*0.22)),text,font=f1,fill=(240,236,228)); d.text((x+d.textlength(text,font=f1)+round(h*0.6),round(h*0.34)),sub,font=f2,fill=(170,166,158)); return cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR)
def walk(only=None):
    ca=cut_near(51.0); cb=cut_near(61.0); before=frames(ca-3.0,3.0); after=frames(cb,3.0); hi=lambda ss: frames(ss,0.05,1920,1080)[0]; fb=hi(ca-2.5/FPS); fa=hi(cb+0.5/FPS)
    for k,v in W.items():
        if only and k not in only: continue
        nb=len(v['beats']); secs=v.get('secs',(2.5,)*nb); T=sum(secs); ends=np.cumsum(secs); hw=[0.25]*(nb-2)+[0.75 if 'secs' in v else 0.25]
        zs=v.get('zoom',(1,)*nb); st=[nearer(cv2.imread(f'{R}/{n}.jpg'),z) for (n,_),z in zip(v['beats'],zs)]
        cell=lambda im,num,text: caption(cv2.resize(im,(800,450),interpolation=cv2.INTER_AREA),num,text,24)
        cells=[cell(fb,1,BEFORE)]+[cell(st[i],i+2,v['beats'][i][1]) for i in range(nb)]+[cell(fa,nb+2,AFTER)]; nc=3 if nb==4 else 4
        while len(cells)%nc: cells.append(np.full((450,800,3),14,np.uint8))
        grid=np.vstack([np.hstack(cells[r:r+nc]) for r in range(0,len(cells),nc)])
        for r in range(1,len(cells)//nc): grid[450*r-2:450*r+2]=0
        for c in range(1,nc): grid[:,800*c-2:800*c+2]=0
        sheet=np.vstack([titlebar(800*nc,64,v['title'],'Panels 2 to %d are the new shot, %g seconds. Panels 1 and %d are the film as it is.'%(nb+1,T,nb+2)),grid])
        cv2.imwrite(f'{R}/storyboard5_{k}.jpg',sheet,[cv2.IMWRITE_JPEG_QUALITY,90])
        # the same in time: the film, the four stills (2.5 seconds each, half-second dissolves), the film
        s=[caption(cv2.resize(im,(1280,720),interpolation=cv2.INTER_AREA),'',f'Storyboard {k} (still pictures): '+t,30).astype(np.float32) for im,(_,t) in zip(st,v['beats'])]
        out=f'{B}/clips/kling_l/storyboard5_{k}.mp4'
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r',str(FPS),'-i','-','-c:v','libx264','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
        for f in before: ff.stdin.write(f.tobytes())
        for n in range(int(T*FPS)):
            t=n/FPS; fr=s[0]
            for j in range(nb-1):      # a dissolve of 2*hw[j] seconds centred on the end of moment j
                a=float(np.clip((t-(ends[j]-hw[j]))/(2*hw[j]),0,1)); fr=fr*(1-a)+s[j+1]*a
            ff.stdin.write(fr.astype(np.uint8).tobytes())
        for f in after: ff.stdin.write(f.tobytes())
        ff.stdin.close(); ff.wait(); print('wrote',out,len(before)+int(T*FPS)+len(after),'frames')

if __name__=='__main__':
    if sys.argv[1:2]==['walk']: walk(sys.argv[2:]); sys.exit()      # python3 prompts/r9_storyboard.py walk J
    ca=cut_near(51.0); cb=cut_near(61.0); print('cuts at %.3f s and %.3f s'%(ca,cb))
    before=frames(ca-3.0,3.0); after=frames(cb,3.0); print('film frames',len(before),len(after))
    hi=lambda ss: frames(ss,0.05,1920,1080)[0]
    fb=hi(ca-2.5/FPS); fa=hi(cb+0.5/FPS); cv2.imwrite(R+'/sb5_before.jpg',fb,[cv2.IMWRITE_JPEG_QUALITY,92]); cv2.imwrite(R+'/sb5_after.jpg',fa,[cv2.IMWRITE_JPEG_QUALITY,92])
    for k,v in V.items():
        st=[cv2.imread(f'{R}/{n}.jpg') for n,_ in v['beats']]
        # the sheet: 3 x 2 panels of 800 x 450
        cell=lambda im,num,text: caption(cv2.resize(im,(800,450),interpolation=cv2.INTER_AREA),num,text)
        top=[cell(fb,1,BEFORE),cell(st[0],2,v['beats'][0][1]),cell(st[1],3,v['beats'][1][1])]
        bot=[cell(st[2],4,v['beats'][2][1]),cell(fa,5,AFTER),textcell(800,450,v['title'],['Panels 2 to 4 are the new shot, 10 seconds.','Panels 1 and 5 are the film as it is.'])]
        sheet=np.vstack([np.hstack(top),np.hstack(bot)]); sheet[448:452]=0; sheet[:,798:802]=0; sheet[:,1598:1602]=0
        cv2.imwrite(f'{R}/storyboard5_{k}.jpg',sheet,[cv2.IMWRITE_JPEG_QUALITY,90])
        # the same in time: the film, the three stills (half-second dissolves between them), the film
        s=[caption(cv2.resize(im,(1280,720),interpolation=cv2.INTER_AREA),'',f'Storyboard {k} (still pictures): '+t,30).astype(np.float32) for im,(_,t) in zip(st,v['beats'])]
        out=f'{B}/clips/kling_l/storyboard5_{k}.mp4'
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r',str(FPS),'-i','-','-c:v','libx264','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
        for f in before: ff.stdin.write(f.tobytes())
        for n in range(10*FPS):
            t=n/FPS; a=float(np.clip((t-3.25)/0.5,0,1)); b=float(np.clip((t-6.75)/0.5,0,1))
            ff.stdin.write((s[0]*(1-a)+s[1]*a*(1-b)+s[2]*b if b>0 else s[0]*(1-a)+s[1]*a).astype(np.uint8).tobytes())
        for f in after: ff.stdin.write(f.tobytes())
        ff.stdin.close(); ff.wait(); print('wrote',out,len(before)+10*FPS+len(after),'frames')
