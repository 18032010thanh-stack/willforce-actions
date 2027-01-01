"""Words and actions. Coordinates in quarter-resolution screen units."""
from math import sin,cos,pi,sqrt,exp,radians
import subprocess,random
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
COUNT=197
S=8
W='#f2f2f4'
G='#ffb510'
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',60)
def v(x,y): return np.array([x,y],float)
def pt(p): return tuple(np.rint(S*np.array(p)).astype(int))
def curve(t,keys):
    return np.array([np.interp(t,[k[0] for k in keys],values) for values in list(zip(*keys))[1:]])
def ik(a,b,l,side):
    d=b-a
    r=np.linalg.norm(d)
    assert 0<r<=2*l,(a,b,r)
    return (a+b)/2+side*v(-d[1],d[0])*sqrt(l*l-r*r/4)/r
def pose(i,right):
    sign=-1 if right else 1
    t=i-140 if right else (i+4)%16
    if not right and i>=98: t=6
    # shoulder lean, wrist horizontal and vertical displacement
    keys=[(-20,0,5,25),(-18,1,19,13),(-15,1,21,16),(-12,0,7,28),
          (-9,-3,-14,20),(-5,-5,-19,10),(-3,-4,-18,5),(-2,0,0,28),
          (-1,6,16,-6),(0,8,19,-18),(1,7,22,-17),(2,4,28,-4),(5,0,6,27),
          (34,0,6,27),(38,1,27,-4),(43,5,10,-26),(50,4,6,-28),(57,4,6,-28)] if right else [
          (0,8,16,-18),(1,7,21,-15),(2,5,28,-1),(4,1,17,20),(6,0,6,27),
          (8,0,20,13),(10,0,22,9),(11,0,3,27),(12,-3,-19,13),
          (13,-4,-18,5),(14,-3,-15,18),(15,3,21,8),(16,8,16,-18)]
    lean,x,y=curve(t,keys)
    hip=v(240.5 if right else 29,267)
    sh=hip+v(sign*lean,-26+lean**2/52)
    hand=sh+v(sign*x,y)
    elbow=ik(sh,hand,14.5,sign)
    back=hip+v(-sign*6,0)
    return hip,sh,hand,elbow,back,ik(sh,back,14.5,sign)
def pans(i):
    tilt=curve(i,[(0,0),(6,0),(9,3),(18,2.6),(21,2.6),(26,5.1),(37,5),(41,8),(53,7.8),(58,10.6),(69,10.5),(74,13.4),(85,13),(90,16),(101,15.8),(107,18),(155,18),(158,1),(161,-27),(164,-31),(170,-21),(175,-18),(182,-22),(190,-21),(196,-21)])[0]
    a=v(sqrt(57**2-tilt**2),-tilt)
    return [v(135,176.3)-a,v(135,176.3)+a]
def frame(i):
    im=Image.new('RGB',(270*S,175*S),(3,3,4))
    d=ImageDraw.Draw(im)
    light=Image.new('L',im.size)
    ld=ImageDraw.Draw(light)
    def p(q): return pt(np.array(q)-v(0,145))
    def box(q,w,h):return (*p(q-v(w,h)/2),*p(q+v(w,h)/2))
    def dot(q,r,c): d.ellipse(box(q,2*r,2*r),fill=c)
    def line(a,b,c,w):d.line([p(a),p(b)],fill=c,width=max(1,round(S*w)))
    def bone(a,b,c,w):
        line(a,b,c,w)
        for q in (a,b):dot(q,w/2,c)
    def brick(q,angle=0,gold=False,size=1):
        w,h=(21,11) if gold else (11,4.5)
        u=v(cos(angle),sin(angle))*w*size
        z=v(-sin(angle),cos(angle))*h*size
        def strip(a,b,c):
            points=[p(q+u*x+z*y) for x,y in [(-.49,a),(.49,a),(.49,b),(-.49,b)]]
            d.polygon(points,c)
            if gold:ld.polygon(points,210)
        strip(-.5,.5,'#bb6500' if gold else '#85858a')
        strip(-.48,.29,'#ffc019' if gold else '#dedee1')
        strip(-.45,-.28,'#fff695' if gold else '#ffffff')
    left,right=pans(i)
    mid=(left+right)/2
    line(v(135,144),mid,W,.95)
    line(left,right,'#cac9cd',.85)
    dot(mid,2.6,'#a26a12')
    dot(mid-v(.3,.4),1.7,'#ffc54c')
    for j,a in enumerate([left,right]):
        q=a+v(0,37)
        for side in [-1,1]:line(a,q+v(side*23,0),'#99989b',.46)
        dot(a,1.25,'#b98321')
        d.ellipse(box(q,46,7),'#724311','#ffca56',3)
        d.text(p(q+v(0,23)),['Your Words','Your Actions'][j],font=font,fill=W,anchor='mm')
    for j,c in enumerate([W,G]):
        hip,sh,hand,elbow,back,bend=pose(i,j)
        for s in [-1,1]:
            foot=v(hip[0]+s*7.4,300)
            knee=ik(hip,foot,17.05,1 if j else -1)
            bone(hip,knee,c,4.6)
            bone(knee,foot,c,4.2)
        bone(sh,bend,c,4.1)
        bone(bend,back,c,4.1)
        bone(hip,sh,c,6)
        dot(sh+(sh-hip)*.56,8.45,c)
        bone(sh,elbow,c,4.35)
        bone(elbow,hand,c,4.35)
    for k,x in enumerate([-12,0,12,-12,0,12,-12]):
        release=16*k-4
        if i<release-4:continue
        end=left+v(x,35-5*(k//3))
        if i>=release+9:brick(end)
        elif i<=release:brick(pose(i,False)[2]-v(0,3.2),size=min(1,(i-release+5)/2))
        else:
            f=(i-release)/9
            start=pose(release,False)[2]-v(0,3.2)
            brick(start*(1-f)+end*f-v(0,4*(30+2*k)*f*(1-f)),pi*f)
    if i>=121:
        dest=right+v(0,32)
        if i<=140:brick(pose(i,True)[2]-v(0,6),0,True,min(1,(i-120)/2))
        elif i<155:
            f=(i-140)/15
            start=pose(140,True)[2]-v(0,6)
            brick(start*(1-f)+dest*f-v(0,195*f*(1-f)),pi*f,True)
        else:
            brick(dest,0,True)
            rng=random.Random(63)
            t=i-155
            for n in range(42):
                q=dest+v(rng.uniform(-4,4)*t,-rng.uniform(2,9)*t+.27*t*t)
                r=rng.uniform(.3,1.3)*max(0,1-t/16)
                if r>.06:dot(q,r,'#ffe378')
    for a in [left,right]:
        q=a+v(0,37)
        for n in range(90):
            f=n/90
            width=23*sqrt(1-f*f)
            line(q+v(-width,10*f),q+v(width,10*f),(int(220-153*f),int(150-117*f),10),.32)
        d.arc(box(q,46,5),0,180,'#ffd866',6)
    if i>=121:
        for radius,gain in [(4,.48),(15,.21)]:
            mask=light.filter(ImageFilter.GaussianBlur(S*radius)).point(lambda x:x*gain)
            im=ImageChops.add(im,Image.merge('RGB',(mask,mask.point(lambda x:x*.58),mask.point(lambda x:x*.05))))
    out=Image.new('RGB',(1080,1920),(3,3,4))
    out.paste(im.resize((1080,700),Image.Resampling.LANCZOS),(0,580))
    ImageDraw.Draw(out).line((540,0,540,580),fill=W,width=4)
    fade=min(1,(i+1)/14,(196-i)/15)
    return out.point([round(3+(x-3)*fade) for x in range(256)]*3)
if __name__=='__main__':
    cmd=['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30',
         '-i','-','-i','scale.flac','-map','0:v','-map','1:a','-c:v','libx264','-crf','14',
         '-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart','Scale-IK.mp4']
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as encoder:
        for n in range(COUNT):
            encoder.stdin.write(frame(n).tobytes())
        encoder.stdin.close()
        assert encoder.wait()==0
