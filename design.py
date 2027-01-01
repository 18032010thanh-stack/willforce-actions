from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
from math import *
import numpy as np,random,functools
from scale import v,ik,curve
from focus import ease
ice='#d7efff'
gold='#ffbf56'
ink='#060e1b'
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
    y,x=np.mgrid[0:480,0:270]
    b=np.zeros((480,270,3))+[4,9,19]
    for cx,cy,sx,sy,c in [(67,229,92,131,[11,34,54]),(210,221,78,114,[48,29,14]),(135,90,142,25,[5,11,16])]:
        b+=np.exp(-((x-cx)/sx)**2-((y-cy)/sy)**2)[:,:,None]*c
    im=Image.fromarray(b.astype('uint8')).resize((1080,1920))
    r=random.Random(234+n)
    d=ImageDraw.Draw(im,'RGBA')
    for _ in range(530):
        x,y=r.uniform(0,1080),r.uniform(80,1770)
        a=r.choice([1,1,1,2,3])
        d.ellipse((x-a,y-a,x+a,y+a),(197,220,255,r.randint(15,90)))
    if n in (2,3):
        h=1210 if n==2 else 1354
        for j in range(-10,11):
            d.line((540+j*75,h-38,540+j*240,h+240),(143,195,232,18),2)
        for j in (0,18,45,85,145,235):
            d.line((0,h-38+j,1080,h-38+j),(168,198,224,24),2)
    return im
def header(im,n):
    d=ImageDraw.Draw(im)
    a,b=[('MULTITASKING','FOCUS'),('YOUR WORDS','YOUR ACTIONS'),('MOTIVATED','DISCIPLINED'),('EASY NOW','HARDER LATER'),('THE POWER OF CONSISTENCY','')][n-1]
    y=314 if n!=4 else 204
    if b:
        label(d,279,y,a,ice,44,2)
        label(d,801,y,b,gold,44,2)
        d.polygon([(540,y-8),(548,y),(540,y+8),(532,y)],gold)
    else:label(d,540,y,a,ice,49,3)
    for x,c in [(280,'#577e99'),(800,'#bc8641')]:d.line((x-99,y+57,x+99,y+57),c,3)
    for k in range(5):
        x=460+40*k
        d.rounded_rectangle((x-14,1650,x+14,1655),2,gold if k==n-1 else '#304156')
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
    x,y=q
    d.rounded_rectangle((x-r*.86,y-r*.21,x+r*.87,y+r*.23),r*.19,ink)
    d.line((x-r*.52,y-r*.08,x+r*.23,y-r*.08),'#83cfe9' if c==ice else '#ffdc8b',max(1,int(.09*r)))
def gym(i):
    im=sky(3).copy()
    d=ImageDraw.Draw(im)
    import datetime
    day=round(curve(i,[(0,1),(70,1),(80,2),(90,7),(100,10),(110,13),(120,18),(130,25),(140,61),(150,187),(160,338),(168,365)])[0])
    date=datetime.date(2025,1,1)+datetime.timedelta(days=day-1)
    d.rounded_rectangle((462,483,618,646),18,ice)
    d.rounded_rectangle((462,479,618,532),10,'#cd8231')
    label(d,540,505,date.strftime('%b').upper(),ink,28,5)
    label(d,540,585,str(date.day),ink,68)
    for x in [490,590]:tube(d,[(x,465),(x,486)],10,'#678097')
    for j,x in enumerate([271,809]):
        c=gold if j else ice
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
        hip=v(x,1076+104*rest)
        sh=hip-v(0,158-40*rest)
        for s in (-1,1):
            a=v(x+s*(62+5*growth),1327)
            knee=ik(hip,a,132,-s)
            tube(d,[hip,knee,a,a+v(s*19,0)],33+growth*14,c)
        tube(d,[hip,sh],48+growth*21,c)
        tube(d,[sh-v(31+growth*21,0),sh+v(31+growth*21,0)],37+growth*24,c)
        helmet(d,sh-v(0,65-21*rest),43,c)
        lift=(.5-.5*cos(i*pi/10)) if j else (.5+.5*cos(i*pi/12))*.38
        if j:lift=lift*(1-ease((i-178)/12))+ease((i-178)/12)
        y=920-190*lift*(1-rest)
        tube(d,[(x-225,y),(x+225,y)],10,'#c2d0d9')
        plates=1+int(3.99*growth) if j else 4
        for s in [-1,1]:
            for k in range(plates):
                a=x+s*(161+k*17)
                h=58+plates*12-5*k
                d.rounded_rectangle((a-8,y-h,a+8,y+h),6,'#293748',c,2)
            root=sh+v(s*(31+growth*21),0)
            hand=v(x+s*115,y)*(1-rest)+(hip+v(s*30,-7))*rest
            elbow=ik(root,hand,106,s)
            tube(d,[root,elbow,hand],37+growth*14,ink)
            tube(d,[root,elbow,hand],29+growth*14,c)
            ball(d,hand,19+growth*6,c)
            assert rest or hand[1]==y
    return im
@cache(12)
def stone(style):
    y,x=np.mgrid[-1:1:401j,-1:1:401j]
    z=np.sqrt(np.maximum(0,1-x*x-y*y))
    noise=np.zeros_like(x)
    rng=np.random.default_rng(433)
    for f,w in [(8,22),(20,13),(64,10),(140,8),(401,7)]:
        noise+=np.array(Image.fromarray(rng.normal(0,1,(f,f)).astype('f')).resize((401,401),Image.Resampling.BICUBIC))*w
    for _ in range(29):
        a,b=rng.uniform(-1,1,2)
        u=np.hypot(x-a,y-b)/rng.uniform(.025,.18)
        noise+=-29*np.exp(-u*u*2)+15*np.exp(-((u-1)*7)**2)
    diffuse=np.clip(.65*z-.68*y-.36*x,0,1)
    shade=29+diffuse**2*135+noise*(.39+.6*diffuse)
    rim=150*(1-z)**4
    rgb=shade[:,:,None]*([1,.82,.57] if style else [.68,.84,1])+rim[:,:,None]*[1,.97,.92]
    return Image.fromarray(np.dstack((rgb,255*(x*x+y*y<=1))).clip(0,255).astype('uint8'))
def rock(im,q,r,style):
    radius=round(r)
    tile=stone(style).resize((2*radius,2*radius),Image.Resampling.LANCZOS)
    im.paste(tile,tuple(round(a-radius) for a in q),tile)
def terrain(im,fn,base,c):
    d=ImageDraw.Draw(im)
    pts=[(x,fn(x)) for x in range(-8,1092,4)]
    d.polygon(pts+[(1090,base),(-8,base)],'#101d2b')
    for h in [16,38,68,112,170,248]:
        d.line([(x,min(y+h,base)) for x,y in pts],'#1c3042',2)
    d.line(pts,c,4)
    d.line([(x,y+6) for x,y in pts],'#39424c',3)
def climber(d,q,r,u,phase,c,walking=0):
    # Local coordinate frame follows slope. Both palms stay on the circle.
    n=v(u[1],-u[0])
    foot=q-r*n
    hip=foot-r*1.55*u+.62*r*n
    sh=hip+r*((.43-.35*walking)*u+(.42+.18*walking)*n)
    for s in [-1,1]:
        a=foot+u*r*(-1.55+.39*s*cos(phase))+n*r*(.21*max(0,s*sin(phase))+.055)
        b=ik(hip,a,.38*r,-1)
        tube(d,[hip,b,a,a+.14*r*u],.135*r,ink)
        tube(d,[hip,b,a,a+.14*r*u],.102*r,c if s>0 else '#9fb3c2')
    tube(d,[hip,sh],.19*r,ink)
    tube(d,[hip,sh],.146*r,c)
    for s in [-1,1]:
        ang=.05+.18*s
        target=q+r*(-cos(ang)*u+sin(ang)*n)
        if walking==0:assert abs(np.linalg.norm(target-q)-r)<1e-5
        wrist=target*(1-walking)+(sh+r*(s*.37*cos(phase)*u-.36*n))*walking
        root=sh+s*.07*r*n
        b=ik(root,wrist,.31*r,1)
        tube(d,[root,b,wrist],.123*r,ink)
        tube(d,[root,b,wrist],.088*r,c)
    head=sh+n*r*.28-u*r*.10
    ball(d,head,r*.192,ink)
    ball(d,head,r*.155,c)
def hills(i):
    im=sky(4).copy()
    d=ImageDraw.Draw(im)
    for j in [0,1]:
        c=gold if j else ice
        def fn(x):
            if j:return 1190+191*cos(pi*(x+68)/535)
            return 305+360*exp(-((x-565)/316)**2)
        terrain(im,fn,1550 if j else 810,c)
        x=curve(i,[(0,258),(50,333),(85,457),(102,566),(151,971),(170,1105)])[0] if j else curve(i,[(0,224),(59,525),(86,602),(117,542),(151,568),(170,565)])[0]
        def basis(x):
            u=v(1,(fn(x+1)-fn(x-1))/2)
            return u/np.linalg.norm(u)
        r=94
        u=basis(x)
        q=v(x,fn(x))+r*v(u[1],-u[0])
        rock(im,q,r,j)
        walk=ease((i-79)/14) if j else 0
        if walk:
            a=min(x,435+(i-80)*5.8)
            u=basis(a)
            q=v(a,fn(a))+r*v(u[1],-u[0])
        climber(d,q,r,u,i*.32,c,walk)
    label(d,257,1494,'HARD NOW',gold,42,2)
    label(d,815,1494,'EASY LATER',ice,42,2)
    return im
def summit(i):
    im=sky(5).copy()
    d=ImageDraw.Draw(im)
    progress=ease((i-120)/96)
    x=485+progress*220
    peak=1480-765*progress
    def fn(a):return 813+.48*(peak-a) if a<peak else 813+.34*(a-peak)
    sunrise=ease((i-153)/48)
    if sunrise:
        sun=Image.new('RGB',(270,480))
        sd=ImageDraw.Draw(sun)
        for k in range(120,0,-1):
            t=sunrise*(1-k/120)**2
            ball(sd,(181,196),k,tuple(int(t*a) for a in [255,157,70]))
        im=ImageChops.add(im,sun.resize(im.size))
        d=ImageDraw.Draw(im)
        ball(d,(725,788),206*sunrise,'#fff4ca')
    terrain(im,fn,1710,gold)
    for j,(time,msg) in enumerate([(17,'NO RESULTS'),(45,'TOO SLOW'),(67,'TIRED'),(92,'NO TIME'),(115,'TOO HARD'),(146,'NOT WORTH IT')]):
        r=67+j*5
        a=180+((j*289+266)%818)+min(i,time)*1.2-i*2.7
        h=fn(a)-100-(j%3)*135
        if a<-140:continue
        u=v(1,-.48)/hypot(1,.48)
        q=v(a,h)
        rock(im,q,r,False)
        abandon=ease((i-time)/14)
        climber(d,q-u*abandon*min(450,max(0,i-time)*3),r,u,i*.24,'#889eb2',abandon)
        if 0<=i-time<19:
            tx=max(160,min(907,a-112))
            d.rounded_rectangle((tx-150,h-r-65,tx+150,h-r-14),10,ink)
            label(d,tx,h-r-40,msg,ice,28)
    r=164+33*sin(pi*i/233)-65*progress
    angle=radians(-25.64+44.42*ease((i-189)/22))
    u=v(cos(angle),sin(angle))
    release=ease((i-194)/17)
    q=v(x,fn(x))+r*v(u[1],-u[0])
    rock(im,q+v(300,102)*release,r,True)
    climber(d,q,r,u,i*.22,gold,release)
    if i>=205:label(d,540,530,'THIS CLOSE',gold,47,6)
    return im
