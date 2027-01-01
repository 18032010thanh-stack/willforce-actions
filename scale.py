"""Words and actions. Coordinates in quarter-resolution screen units."""
from math import sin,cos,pi,sqrt,exp,radians
import subprocess,random
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
COUNT=197
S=8
W='#eeeeee'
goldwire='#ffcf77'
ink='#050505'
G='#ffbb43'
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
          (-9,-2,-12,20),(-5,-3,-14,10),(-3,-2,-12,18),(-2,2,5,23),
          (-1,5,16,1),(0,6,16,-18),(1,6,18,-17),(2,4,28,-4),(5,0,6,27),
          (34,0,6,27),(38,1,27,-4),(43,5,10,-26),(50,4,6,-28),(57,4,6,-28)] if right else [
          (0,8,16,-18),(1,7,21,-15),(2,5,28,-1),(4,1,17,20),(6,0,6,27),
          (8,0,20,13),(10,0,22,9),(11,0,3,27),(12,-3,-19,13),
          (13,-3,-15,12),(14,0,3,25),(15,3,20,7),(16,8,16,-18)]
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
    import design as art
    out=art.sky(2).copy()
    im=out.crop((0,520,1080,1280)).resize((270*S,190*S))
    d=ImageDraw.Draw(im)
    light=Image.new('L',im.size)
    ld=ImageDraw.Draw(light)
    def p(q): return pt(np.array(q)-v(0,130))
    def box(q,w,h):return (*p(q-v(w,h)/2),*p(q+v(w,h)/2))
    def dot(q,r,c): d.ellipse(box(q,2*r,2*r),fill=c)
    def line(a,b,c,w):d.line([p(a),p(b)],fill=c,width=max(1,round(S*w)))
    def bone(a,b,c,w):
        line(a,b,c,w)
        for q in (a,b):dot(q,w/2,c)
    from metal import ingot
    def brick(q,angle=0,gold=False,size=1):
        ingot(d,ld,p,q,angle,gold,size)
    left,right=pans(i)
    mid=(left+right)/2
    line(v(135,129),mid,goldwire,.95)
    line(left,right,'#cecece',.82)
    dot(mid,3.1,goldwire)
    dot(mid,2.85,ink)
    dot(mid,2.6,'#a26a12')
    dot(mid-v(.3,.4),1.7,'#ffc54c')
    for j,a in enumerate([left,right]):
        q=a+v(0,37)
        for side in [-1,1]:line(a,q+v(side*23,0),'#99989b',.46)
        dot(a,1.25,'#b98321')
        d.ellipse(box(q,46,7),'#724311','#ffca56',3)
        dot(a,1.6,goldwire)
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
        art.helmet(d,p(sh+(sh-hip)*.48),8.45*S,c)
        bone(sh,elbow,c,4.35)
        bone(elbow,hand,c,4.35)
    for k,x in enumerate([-12,0,12,-12,0,12,-12]):
        release=16*k-4
        if i<release-4:continue
        end=left+v(x,34.7-4.46*(k//3))
        if i==release+10:end-=v(0,1.05)
        if i>=release+9:brick(end)
        elif i<=release:brick(pose(i,False)[2]-v(0,3.46),size=min(1,(i-release+5)/2))
        else:
            f=(i-release)/9
            start=pose(release,False)[2]-v(0,3.46)
            brick(start*(1-f)+end*f-v(0,4*(30+2*k)*f*(1-f)),2*pi*f)
    if i>=121:
        dest=right+v(0,32.65-(1.65 if i==156 else 0))
        if i<=140:brick(pose(i,True)[2]-v(0,6.05),0,True,min(1,(i-120)/2))
        elif i<155:
            f=(i-140)/15
            start=pose(140,True)[2]-v(0,6.05)
            brick(start*(1-f)+dest*f-v(0,210*f*(1-f)),-2*pi*f,True)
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

    out.paste(im.resize((1080,760),Image.Resampling.LANCZOS),(0,520))
    draw=ImageDraw.Draw(out)
    draw.line((540,0,540,520),fill='#d8d8d8',width=3)
    for a,title in [(left,'Your Words'),(right,'Your Actions')]:
        art.label(draw,4*(a[0]+(8 if title=="Your Words" else -11)),4*(a[1]+61),title,'#eeeeee',29)
    return out
