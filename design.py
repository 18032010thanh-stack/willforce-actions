from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
from math import *
import numpy as np,random,functools
from scale import v,ik,curve
from focus import ease
from rolling import ground,center,path,rock,stance
ice='#f3f3f3'
gold='#fafafa'
ink='#040404'
cache=functools.lru_cache
@cache(None)
def font(size):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',size)
def label(d,x,y,s,c,size,track=0):
    f=font(size)
    if not track:
        d.text((x,y),s,c,font=f,anchor='mm')
        return
    widths=[f.getlength(ch)+track for ch in s]
    x-=sum(widths)/2
    for ch,w in zip(s,widths):
        d.text((x,y),ch,c,font=f,anchor='lm')
        x+=w
@cache(6)
def sky(n):
    return Image.new('RGB',(1080,1920),(2,2,2))
def header(im,n):
    d=ImageDraw.Draw(im)
    if n==1 or n==3:
        for x,a in zip([278,802],['MULTITASKING','FOCUS'] if n==1 else ['MOTIVATED','DISCIPLINED']):
            label(d,x,341,a,ice,37,4)
    if n==5:label(d,540,277,'THE POWER OF CONSISTENCY',ice,35,1)
def bloom(im):
    small=im.resize((270,480))
    mask=small.point([max(0,x-145) for x in range(256)]*3)
    return ImageChops.add(im,ImageChops.add(mask.filter(ImageFilter.GaussianBlur(4)),mask.filter(ImageFilter.GaussianBlur(16))).resize(im.size))
def ball(d,q,r,c):
    x,y=q
    d.ellipse((x-r,y-r,x+r,y+r),c)
def tube(d,points,w,c):
    d.line([tuple(p) for p in points],c,round(w),joint='curve')
    for p in points:ball(d,p,w/2,c)
def helmet(d,q,r,c):
    ball(d,q,r+3,ink)
    ball(d,q,r,c)
def gym(i):
    im=sky(3).copy()
    d=ImageDraw.Draw(im)
    import datetime
    day=round(curve(i,[(0,1),(70,1),(80,2),(90,7),(100,10),(110,13),(120,18),(130,25),(140,61),(150,187),(160,338),(168,365)])[0])
    date=datetime.date(2025,1,1)+datetime.timedelta(days=day-1)
    d.rounded_rectangle((462,483,618,646),18,ice)
    d.rounded_rectangle((462,479,618,532),10,'#1d1d1d')
    label(d,540,505,date.strftime('%b').upper(),ice,28,5)
    label(d,540,585,str(date.day),ink,68)
    for x in [490,590]:tube(d,[(x,465),(x,486)],10,'#678097')
    if day>1:
        flap=abs(cos(pi*i/5)) if i<168 else 0
        if flap:
            h=int(16*flap)
            d.polygon([(463,531),(617,531),(611,531+h),(469,525+h)],'#b4b4b4')
            d.line((469,525+h,611,531+h),'#616161',2)
    for j,x in enumerate([271,809]):
        c=("#a0a0a0" if day<140 else ice) if j else ice
        rest=0 if j else curve(i,[(0,0),(46,0),(56,1),(91,1),(98,0),(104,0),(110,1),(115,1),(119,0),(123,0),(129,1),(137,1),(142,0),(148,1),(167,1),(172,0),(180,1)])[0]
        count=day if j else int(curve(i,[(0,1),(93,1),(99,2),(115,2),(120,3),(130,1),(146,1),(150,3),(165,1)])[0])
        label(d,x,421,'DAY  %03d'%count,c,35,3)
        if rest>.55:c='#7793ad'
        growth=ease((day-18)/310) if j else 0
        for s in [-1,1]:
            a=x+151*s
            tube(d,[(a,822),(a,1340)],17,'#344961')
            tube(d,[(a-22,1340),(a+22,1340)],10,'#627387')
            for y in range(838,1320,36):ball(d,(a,y),3,ink)
            tube(d,[(a,917),(a-20*s,917)],9,'#758a9d')
        d.rounded_rectangle((x-113,1198,x+113,1232),9,'#425368')
        for a in [x-94,x+94]:d.rectangle((a-9,1231,a+9,1338),'#293950')
        hip=v(x,1076+98*rest)
        sh=hip-v(0,158-40*rest)
        for s in (-1,1):
            a=v(x+s*(54+5*growth),1327)
            knee=ik(hip,a,130,-s)
            tube(d,[hip,knee,a,a+v(s*19,0)],33+growth*14,c)
        tube(d,[hip,sh],48+growth*21,c)
        tube(d,[sh-v(31+growth*21,0),sh+v(31+growth*21,0)],37+growth*24,c)
        head=sh-v(0,65-21*rest)
        helmet(d,head,43,c)
        if not j:tube(d,[head-v(43,9),head+v(43,-9)],9,ink)
        lift=(.5-.5*cos(i*pi/10)) if j else (.5+.5*cos(i*pi/12))*.23
        if j:lift=lift*(1-ease((i-178)/12))+ease((i-178)/12)
        y=920-190*lift*(1-rest)
        tube(d,[(x-225,y),(x+225,y)],10,'#c2d0d9')
        plates=1+int(3.99*growth) if j else 4
        for s in [-1,1]:
            for k in range(plates):
                a=x+s*(161+k*17)
                h=58+plates*12-5*k
                d.rounded_rectangle((a-8,y-h,a+8,y+h),6,'#232323','#838383',2)
                d.line((a-4,y-h+5,a-4,y+h-5),'#555555',3)
            tube(d,[(x+s*145,y-14),(x+s*145,y+14)],9,'#989898')
            root=sh+v(s*(31+growth*21),0)
            hand=v(x+s*115,y)*(1-rest)+(hip+v(s*67,-7))*rest
            elbow=ik(root,hand,106,s)
            if not j:
                # Rotate the elbow pole out of plane as the grip is released.
                elbow=elbow*(1-rest)+ik(root,hand,106,-s)*rest+v(30*s,58)*sin(pi*rest)
            tube(d,[root,elbow,hand],37+growth*14,ink)
            tube(d,[root,elbow,hand],29+growth*14,c)
            ball(d,hand,19+growth*6,c)
            assert rest or hand[1]==y
    return im
@cache(3)
def ramp(top):
    y,x=np.mgrid[0:480,0:270]
    intensity=9+33*np.exp(-((x-135)/148)**2-((y-(92 if top else 289))/96)**2)
    return Image.fromarray(intensity.astype('uint8')).resize((1080,1920)).convert('RGB')
def terrain(im,fn,base,c):
    d=ImageDraw.Draw(im)
    pts=[(x,fn(x)) for x in range(-8,1092,3)]
    if base==1920:
        mask=Image.new('L',im.size)
        ImageDraw.Draw(mask).polygon(pts+[(1090,base),(-8,base)],255)
        im.paste(ramp(False),mask=mask)
    else:d.polygon(pts+[(1090,base),(-8,base)],'#1b1b1b')
    d.line(pts,'#505050',3)
def climber(d,q,r,u,phase,c,fn,walking=0,cam=0):
    n=v(u[1],-u[0])
    foot=q-r*n
    # Anchor the stance in screen space on the actual curved terrain.
    x=foot[0]-1.65*r*u[0]
    base=v(x,fn(x))
    slope=(fn(x+1)-fn(x-1))/2
    tangent=v(1,slope)/hypot(1,slope)
    up=v(tangent[1],-tangent[0])
    hip=base+r*(.63*up+.13*tangent)
    hip[0]-=.24*r*ease((tangent[1]-.11)/.36)
    center=q-r*u
    direction=center-hip
    length=np.linalg.norm(direction)
    reach=direction/max(length,.01)
    sh=hip+reach*min(.62*r,max(.39*r,length-.37*r))
    sh[1]=min(sh[1],hip[1]-.34*r)
    sh=sh*(1-walking)+(hip+v(.05,-.63)*r)*walking
    for s in [-1,1]:
        ax,lift=stance(x,r,s,cam)
        ay=fn(ax)-.0515*r-lift
        a=v(ax,ay)
        b=ik(hip,a,max(.432*r,np.linalg.norm(a-hip)*.505),-1)
        toe=v(ax+.116*r,fn(ax+.116*r)+ay-fn(ax))
        tube(d,[hip,b,a,toe],.141*r,ink)
        tube(d,[hip,b,a,toe],.103*r,c if s>0 else '#aaaaaa')
    tube(d,[hip,sh],.19*r,ink)
    tube(d,[hip,sh],.146*r,c)
    arm=sh-q
    arm=arm/np.linalg.norm(arm)
    cross=v(arm[1],-arm[0])
    for s in [-1,1]:
        target=q+r*(cos(.16)*arm+s*sin(.16)*cross)
        if walking==0:assert abs(np.linalg.norm(target-q)-r)<1e-5
        wrist=target*(1-walking)+(sh+r*(s*.36*cos(phase)*u-.36*n))*walking
        root=sh+s*.06*r*n
        b=ik(root,wrist,max(.276*r,np.linalg.norm(wrist-root)*.505),1)
        tube(d,[root,b,wrist],.123*r,ink)
        tube(d,[root,b,wrist],.088*r,c)
    head=sh+v(0,-.266*r)
    diff=head-q
    if np.linalg.norm(diff)<1.2*r:head=q+diff*(1.2*r/np.linalg.norm(diff))
    ball(d,head,r*.192,ink)
    ball(d,head,r*.155,c)
def hills(i):
    im=sky(4).copy()
    d=ImageDraw.Draw(im)
    for j in [0,1]:
        fn=lambda a:ground(j,a)
        x,q,u,r,theta=path(j)[i]
        if j:
            terrain(im,fn,1920,ice)
        else:
            pts=[(a,fn(a)) for a in range(-4,1086,3)]
            mask=Image.new('L',im.size)
            ImageDraw.Draw(mask).polygon([(0,0),(1080,0)]+pts[::-1],255)
            im.paste(ramp(True),mask=mask)
            d.line(pts,'#4b4b4b',3)
        rock(im,q,r,j,theta)
        walk=ease((i-87)/12) if j else 0
        if walk:
            a=x*(1-walk)+min(x,472+(i-87)*4.95)*walk
            q,u=center(j,a,r)
        climber(d,q,r,u,i*.32,ice,fn,walk)
    for x,y,title in [(215,524,'Easy Now'),(827,668,'Harder Later'),(341,1290,'Hard Now'),(828,1414,'Easy Later')]:
        label(d,x,y,title,ice,36)
    return im
def summit(i):
    im=sky(5).copy()
    d=ImageDraw.Draw(im)
    world,bq,bu,r,theta=path(2)[i]
    peak=1470-4.18*min(175,i)-.89*max(0,i-175)
    cam=-peak
    def fn(a):return ground(2,a+cam)
    sunrise=ease((i-153)/48)
    if sunrise:
        sun=Image.new('RGB',(270,480))
        sd=ImageDraw.Draw(sun)
        for k in range(120,0,-1):
            t=sunrise*(1-k/120)**2
            ball(sd,(181,196),k,tuple(int(t*a) for a in [255,255,255]))
        im=ImageChops.add(im,sun.resize(im.size))
        d=ImageDraw.Draw(im)
        ball(d,(725,788),206*sunrise,'#fff4ca')
    fade=1-ease((i-158)/27)
    if fade:
        crowd=im.copy()
        pen=ImageDraw.Draw(crowd)
        for lane in (1,0):
            def track(a):return 1060-215*lane-.35*a
            terrain(crowd,track,1720,'#557897')
            for j,(time,msg) in enumerate([(17,'NO RESULTS'),(45,'TOO SLOW'),(67,'TIRED'),(92,'NO TIME'),(115,'TOO HARD'),(146,'NOT WORTH IT')]):
                if j%2!=lane:continue
                r=61 if lane else 74
                wx,_,u,r,spin=path(3+j)[i]
                a=wx-i*3.7
                if a<-140:continue
                u=v(1,-.35)/hypot(1,.35)
                q=v(a,track(a))+r*v(u[1],-u[0])
                rock(crowd,q,r,3+j,spin)
                abandon=ease((i-time)/14)
                climber(pen,q-u*abandon*min(450,max(0,i-time)*3),r,u,i*.24,'#889eb2',track,abandon,i*3.7)
                if 0<=i-time<19:
                    tx=540
                    h=477
                    pen.rounded_rectangle((tx-141,h-62,tx+141,h-14),10,ink)
                    label(pen,tx,h-39,msg,ice,27)
        im=Image.blend(im,crowd,fade*.84)
        d=ImageDraw.Draw(im)
    terrain(im,fn,1710,gold)
    r=path(2)[i][3]
    assert abs(hypot(*(bq-v(world,ground(2,world))))-r)<.001
    rock(im,bq-v(cam,0),r,2,theta)
    release=ease((i-204)/8)
    wx=world*(1-release)+min(247,world)*release
    q,u=center(2,wx,r)
    climber(d,q-v(cam,0),r,u,i*.22,ice,fn,release,cam)
    if i>=205:label(d,540,489,'THIS CLOSE',ice,35,3)
    return im
