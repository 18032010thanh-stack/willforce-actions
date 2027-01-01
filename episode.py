from design import *
import subprocess,sys
bounds=[0,203,400,609,780,1014]
W='#f6f6f6'; G='#e9b454'; K='#060606'
def E(t):return .5-.5*cos(pi*max(0,min(1,t)))
def mix(a,b,t):return a+(b-a)*t
def rot(a):return v(sin(a),cos(a))
def poly(d,p,c):d.polygon([tuple(x) for x in p],c)
def title(d,s,y=350):label(d,540,y,s,W,43,4)
def floor(d,y,x=0,b=1080):
    d.rectangle((x,y,b,1920),'#161616')
    d.line((x,y,b,y),'#808080',3)
    for j in range(4):
        d.line((x,y+9+j*5,b,y+9+j*5),'#242424',1)
import hero
M='#858585'
def cap(d,txt,sub=''):
    title(d,txt,343)
    if sub:label(d,540,438,sub,'#bcbcbc',31,3)
def pulse(t,a,b,c):return E((t-a)/(b-a))-E((t-b)/(c-b))
def rays(d,p,r,u,n=9):
    for j in range(n):
        a=rot(j*2*pi/n)
        tube(d,[p+a*(r+u*30),p+a*(r+4+u*64)],6-4*u,W)
class View:
    def __init__(self,d,z,x,y):
        self.d=d;self.z=z;self.x=x;self.y=y
    def xy(self,p):
        return (self.x+p[0]*self.z,self.y+p[1]*self.z)
    def box(self,b):
        return self.xy(b[:2])+self.xy(b[2:])
    def w(self,n):return max(1,round(n*self.z))
    def line(self,p,c,width=1,joint=None):
        q=[self.xy(a) for a in p] if isinstance(p[0],(tuple,list,np.ndarray)) else self.box(p)
        self.d.line(q,c,self.w(width),joint)
    def polygon(self,p,c):self.d.polygon([self.xy(a) for a in p],c)
    def rectangle(self,p,c):self.d.rectangle(self.box(p),c)
    def ellipse(self,p,c,*a):self.d.ellipse(self.box(p),c,*a)
    def rounded_rectangle(self,p,r,c,o=None,w=1):self.d.rounded_rectangle(self.box(p),min(self.w(r),max(0,int(self.z*min(p[2]-p[0],p[3]-p[1])/2)-2)),c,o,self.w(w))
    def text(self,p,s,c,font,anchor):
        self.d.text(self.xy(p),s,c,font=globals()['font'](self.w(font.size)),anchor=anchor)
def gray(c):
    x=max(2,min(255,int(c)));return (x,x,x)
def warm(c):return tuple(int(c*f) for f in (1,.73,.34))
def halo(d,x,y,r,power):
    for k in range(32,0,-1):
        ball(d,v(x,y),r*k/32,warm(4+power*(1-k/32)**2))
def stars(d,i,amount=1):
    for j in range(123):
        x=(j*719.27)%1080;y=370+(j*663.71-i*.06)%900
        ball(d,v(x,y),1+j%2,gray(amount*(67+46*sin(j+i*.05))))
def ridge(d,y,amp,phase,c):
    poly(d,[(0,1920)]+[(x,y+amp*(.59*sin(x*.011+phase)+.31*cos(x*.032+phase)+.1*sin(.131*x))) for x in range(-10,1100,6)]+[(1100,1920)],c)
def header(d,txt,y=306):
    if txt:label(d,540,y,txt,W,43,4)
def torch(i):
    u=E((i-48)/28)
    a=20-34*cos(i*.128)*(1-u)+27*u
    h=hero.stance(0,0,1,.24+.08*sin(.1*i),9,1,8+.54*a,(-24,10),(45-.41*a,119-.46*a))
    return h,hero.axis(90-a)
def bridge(d,i):
    t=E((i-54)/112);r=E((i-89)/72)
    z=2.81*exp(-1.86*t)
    x=218+59*t;y=1480-202*t
    def path(a,side=0):
        f=1/(1+max(0,a)*.036*t)
        return v(x+z*(a*82*f+side*67*t*f),y+z*((-74*t*a+157*t*sin(pi*a/39))*f+side*55*t*f))
    # Project each slat independently as the view rises over the gorge.
    peak=path(39);px,py=peak
    if t>.01:
        halo(d,px,py-48,381,89*r)
        stars(d,i,r)
        for k in range(3):
            ridge(d,py+203+k*116,163+k*57,k+1+t*.35,gray((16+8*k)*r))
        poly(d,[(-2,py+178), (125,py+368),(161,py+626),(249,py+709),(271,1920),(-2,1920)],'#101010')
        poly(d,[(px-44,py),(px+47,py),(px+131,py+165),(px+216,py+231),(px+271,py+402),(1500,1920),(px-323,1920),(px-154,py+418),(px-135,py+191)],'#121212')
        poly(d,[(px-44,py),(px+47,py),(px+131,py+165),(px+20,py+78),(px-25,py+134),(px-33,py+71),(px-94,py+121)],'#999999')
        tube(d,[peak,peak-v(0,123)],5,W)
        poly(d,[peak+v(0,-123),peak+v(90,-94+7*sin(i*.18)),peak+v(0,-68)],G)
        poly(d,[(0,y-187*t),(x-64,y-29),(x+34,y+72),(x+106,y+217),(x+88,1920),(0,1920)],'#252525')
        for m in range(28):
            xx=(m*137+3*i)%1300-110; yy=1440+m%8*66+34*sin(i*.02+m)
            d.line((xx,yy,xx+92+m*3,yy),gray(20+12*sin(m)),2)
    h,b=torch(i);h.origin=v(x,y);h.scale=z
    q=h.hand()+38*z*b;n=v(-b[1],b[0])
    for s in [-1,1]:
        tube(d,[path(a,s) for a in range(-4,40)],max(2,z*5),M)
    for j in reversed(range(-5,39)):
        p=path(j);lit=E((i-44)/32) if 1<=j<=4 else 0
        if i<67:lit=max(0,1-abs(np.dot(p-q,n))/(z*87)) if np.dot(p-q,b)>0 and j<7 else 0
        pts=[path(j+a,s) for a,s in [(-.43,-1),(.43,-1),(.43,1),(-.43,1)]]
        pts[2:]=[p+v(0,11*z) for p in pts[2:]]
        poly(d,pts,G if lit>.6 else gray(26+70*t+100*lit))
        d.line([tuple(p) for p in pts[:2]],gray(50+95*t+101*lit),max(1,round(z*3)))
    for s in [-1,1]:
        for a in range(0,36,6):
            def post(j):return path(j,s)-v(0,100*z*t/(1+.036*t*j))
            tube(d,[path(a,s),post(a)],max(1,6*t*z),M)
            tube(d,[post(a+l/4)+v(0,22*z*t*sin(pi*l/24)) for l in range(25)],max(1,3*z*t),M)
    target=path(3)
    steady=E((i-45)/30)
    angle=mix(atan2(b[1],b[0]),atan2(*(target-h.hand())[::-1]),steady)
    b=v(cos(angle),sin(angle));n=v(-b[1],b[0]);q=h.hand()+38*z*b
    end=q+b*mix(z*min(640,abs((y-q[1])/max(.01,b[1]))),hypot(*(target-q)),steady)
    for j in range(8):
        w=z*(53-6*j)
        poly(d,[q+n*z*10,q-n*z*10,end-n*w,end+n*w],warm(38+13*j))
    h.paint(d)
    tube(d,[h.hand()-18*z*b,q],16*z,M)
    poly(d,[q-17*z*n,q+17*z*n,q-24*z*b],W)
    tube(d,[q-14*z*n,q+14*z*n],4*z,G);ball(d,h.hand(),9.5*z,W)
    if i>=94:header(d,'JUST THE NEXT STEP.')
def track(j,s):
    # arc-length coordinates: straight, easement, straight
    a=min(max(0,s)/640,.52)
    return v(158 if j else -158-640*(1-cos(a))-max(0,s-332.8)*sin(a),
             -s if j else -min(0,s)-640*sin(a)-max(0,s-332.8)*cos(a))
def rail(d,i):
    u=E((i-60)/104);z=2.14*exp(-1.50*u)
    front=i*7-478
    origin=v(540+193*u,900+z*front+182*u)
    def P(j,s):return origin+z*track(j,s)
    a,b=P(0,1450)
    edge=P(1,1040)
    if u>.1:
        halo(d,a,b-106,410,104)
        for j in range(27):
            x=a+((j*163)%408)-218;y=b+58-(j*113)%92
            ht=58+(j*71)%116;w=17+j%5*6
            d.rectangle((x-w,y-ht,x+w,y),'#222222','#777777',2)
            for k in range(4):
                for l in range(int(ht//14)):
                    if (k*7+l*13+j)%5<3:
                        d.rectangle((x-w+5+k*w*.45,y-ht+5+l*14,x-w+11+k*w*.45,y-ht+11+l*14),G)
        poly(d,[(0,b),(a+230,b),(a+269,b+96),(a+119,b+98),(a+55,b+172),(0,b+248)],'#262626')
        for m in range(30):
            x=607+(m*109)%451;y=edge[1]+(i*3+m*41)%700-510
            d.line((x,y,x+22,y+63),'#222222',2)
    # Near objects streak past the tracking camera, then recede into the gorge.
    for m in range(48):
        x=540+((m*97)%1320-660)*z/2.14
        y=(m*277+front*3.6)%1900
        if abs(x-540)<95 or abs(x-540)>532:
            d.line((x,y,x,y+z*55),gray(4+(1-u)*54),max(1,int(z*1.5)))
    for j in range(2):
        for start,stop in ([(-1500,1450)] if j==0 else [(-1500,1040),(1440,2100)]):
            pts=[P(j,s) for s in range(start,stop+1,10)]
            tube(d,pts,z*128,'#262626');tube(d,pts,z*114,'#111111')
            for s in range(start,stop,29):
                p=P(j,s);n=hero.axis(90 if j else 90+degrees(min(.52,max(0,s)/640)))
                if -100<p[1]<2020:tube(d,[p-48*z*n,p+48*z*n],12*z,'#626262')
            for sign in [-1,1]:
                tube(d,[p+sign*32*z*hero.axis(90 if j else 90+degrees(min(.52,max(0,start+k*10)/640))) for k,p in enumerate(pts)],7*z,'#aaaaaa')
    # Unselected siding and the moving switch
    o=P(0,0)
    for f in [-1,1]:
        tube(d,[o+v(f*32*z,0),o+v(f*32*z,-400*z)],5*z,'#414141')
    lever=o+v(92*z,0)
    ball(d,lever,19*z,M)
    tip=lever+hero.axis(142-104*E((i-45)/12))*61*z
    tube(d,[lever,tip],8*z,W);ball(d,tip,14*z,G)
    if u>.6:
        for f in [-1,1]:
            for s in [1040,1440]:
                p=P(1,s)+v(31*f*z,0)
                tube(d,[p,p+v(f*11,17*(1 if s>1200 else -1))],5,M)
        c=P(1,1240)
        for s in [-1,1]:tube(d,[c+v(-22,s*22),c+v(22,-s*22)],8,'#e67456')
    for j in range(2):
        for k in reversed(range(5)):
            s=front-k*157
            p=P(j,s);b=P(j,s-143)
            direction=(p-b)/hypot(*(p-b));n=v(-direction[1],direction[0])
            def C(x,y):return p+z*(x*n-y*direction)
            if k==0:
                poly(d,[C(-24,5),C(24,5),C(73,-175),C(-73,-175)],'#292215')
            tube(d,[C(0,34),C(0,110)],69*z,W)
            tube(d,[C(-26,67),C(-26,109)],7*z,M)
            tube(d,[C(26,67),C(26,109)],7*z,M)
            for m in range(3):tube(d,[C(-14,75+m*10),C(14,75+m*10)],4*z,'#575757')
            tube(d,[C(-19,42),C(19,42)],16*z,'#1b1b1b')
            if not k:
                for l in [-1,1]:ball(d,C(l*13,9),7*z,G)

hits=[20,59,158]
def hammer(i):
    u=sum(pulse(i,t-14,t,t+25) for t in hits)
    a=sum(pulse(i,t-34,t-14,t) for t in hits)
    h=hero.stance(257,1350,1.88,.28+.55*u,4+17*u-10*a,9*u-6*a,14+9*u,(-21-45*u,10-37*u),(30+42*u-12*a,118-23*u+22*a))
    b=hero.axis(161-51*u+10*a)
    rest=pulse(i,84,95,124)
    if rest:
        h=hero.stance(257,1350,1.88,.28+.48*rest,4+17*rest,0,14+38*rest,(-21,10),(30-18*rest,118-78*rest))
        b=hero.axis(161-112*rest)
    return h,b,h.hand()+195*b
def face(i):
    h,b,p=hammer(i)
    return p[0]+39*b[0]-63*b[1]
wall=face(20)
def valley(d,i):
    u=pulse(i,79,106,137)
    fly=E((i-161)/35)
    shake=sum(11*sin((i-t)*1.9)*max(0,1-abs(i-t-3)/5) for t in hits)
    z=1.15+.24*u+.59*fly
    cam=494+382*u+722*fly
    V=View(d,z,540-z*cam+shake,1010-z*955+44*fly)
    y0=hammer(20)[2][1];h,b,p=hammer(i);n=v(-b[1],b[0])
    # Landscape moves more slowly than the stone in the foreground.
    sx=1590-659*u-965*fly
    sy=918-149*fly
    halo(d,sx,sy,583,136)
    ball(d,v(sx,sy),96+70*fly,G)
    for j in range(4):
        ridge(d,sy+138+j*95,104+22*j,2*j+u*(.8+j*.19)+fly*(1+j*.6),['#513821','#30281f','#1e1c19','#0f0f0f'][j])
    for m in range(70):
        yy=sy+392+m*10
        xx=sx+89*sin(m*.14+fly*3)-2*m
        d.line((xx-12-2*m,yy,xx+12+2*m,yy),warm(173-m*2),6)
    # Cutaway: the lit side comes within 15 units of the hammer.
    reveal=E((i-76)/21)-E((i-115)/20)
    cut=wall+mix(555,15,reveal)
    opened=E((i-158)/25)
    if i>=158:cut=wall+15
    for s in [-1,1]:
        edge=[(wall+15+min(410,k**1.32*5)+7*sin(k*4),y0+s*(k*24+opened*701)) for k in range(31)]
        if i<158:edge=[(cut+(x-wall-15)*reveal,y) for x,y in edge]
        top=y0+s*1660
        poly(V,[(wall,y0+s*opened*701)]+edge+[(edge[-1][0],top),(wall,top)],'#303030')
        tube(V,edge,4,'#898989')
        for k in range(1,13):
            x,y=edge[2*k]
            V.line((wall,y,x-6,y),'#252525',3)
    V.rectangle((-900,-600,wall,2000),'#020202')
    floor(V,1350,-900,wall)
    for j,t in enumerate(hits):
        if i<t:continue
        for s in [-1,1]:
            pts=[v(wall,y0)]
            for m in range(1,10):
                f=min(1,(i-t+1)*1.3/m)
                pts.append(v(wall+f*(m*(12+6*j)+12*sin(4*m)),y0+s*f*(m*(11+9*j)+17*cos(4*m+j))))
            if i<159:tube(V,pts,6,G if i-t<5 or reveal>.38 else K)
        if i-t<21:
            f=(i-t)/26
            for m in range(23):
                ball(V,v(wall-8-(124+102*sin(m*11))*f,y0+(m-15)*26*f+366*f*f+f*71*cos(17*m)),1+7*(1-f)**2,G if m%3 else W)
    if i>=158:
        f=(i-158)/26
        for j in range(42):
            a=2.4*j
            center=v(wall+37+f*(295+248*cos(a)+143*sin(31*j)),y0+f*(674+220*cos(j*9))*sin(a)+346*f*f)
            poly(V,[center+rot(a+f*6+k*1.57)*(13+j%7*4) for k in range(4)],gray(45+j%8*9))
    h.paint(V);tube(V,[p-246*b,p],20,'#bbbbbb')
    poly(V,[p+s*39*b+r*63*n for s,r in [(-1,-1),(1,-1),(1,1),(-1,1)]],W)
    tube(V,[p-42*n,p+42*n],41,'#888888');ball(V,h.hand(),19,W)
    if 158<=i<167:
        for j in range(13):
            a=rot(j*2*pi/13)
            tube(d,[v(*V.xy((wall,y0)))+a*r for r in (8,70+(i-158)*48)],8,G)
lip=v(790,993)
drop=114
def pull(i):
    u=E((i-drop)/25)
    f=(.5-.5*cos(i*pi/18))*(1-E((i-40)/16))
    h=hero.stance(344,1000,1.66,.1+(.68+.19*f)*(1-u),-22-7*f+24*u,(-11-4*f)*(1-u),-12+49*E((i-79)/29)-43*u,(25-56*u,79-74*u),(49-44*u+9*f,89-63*u+6*f))
    return h
def cable(i):
    h=pull(min(i,drop));p=h.hand()
    a=hypot(*(p-lip))
    travel=max(0,i-drop)**2*1.36
    start=p+(lip-p)*min(1,travel/a)+v(0,max(0,travel-a))
    end=lip+v(0,1030-a+travel)
    def link(s):
        t=s+travel
        return p+(lip-p)*(t/a) if t<a else lip+v(0,t-a)
    return start,end,link
def weight(d,i):
    down=pulse(i,21,57,102);wide=E((i-97)/38)
    z=1.36-.43*down-.76*wide+.42*pulse(i,84,101,122)
    center=v(424+364*down+259*wide+105*pulse(i,85,105,125),710+1141*down+286*wide)
    V=View(d,z,540-z*center[0],1010-z*center[1])
    h=pull(i);p,end,link=cable(i)
    for j in range(4):
        ridge(d,1260-330*down+183*j,208,j*2+down*.56,gray(9+j*5))
    poly(V,[(-900,1000),(790,1000),(737,1094),(591,1250),(489,1410),(450,1583),(427,1983),(377,2140),(312,3000),(-900,3000)],'#1c1c1c')
    for j in range(7):
        V.line((775-j*31,1014,590-j*71,1187+101*j),'#323232',3)
    V.line((-900,1000,790,1000),M,5)
    C=end+v(0,286)
    tube(V,[end,end+v(0,58)],29,M)
    for r,c in [(267,'#888888'),(259,'#161616'),(245,'#292929'),(235,'#212121')]:ball(V,C,r,c)
    for j in range(12):ball(V,C+224*rot(j*pi/6),6,M)
    label(V,*C,'THE PAST',W,64,2)
    for j in range(51):
        a=link(j*20);b=link(j*20+26)
        t=(b-a)/hypot(*(b-a));n=v(-t[1],t[0])
        if j%2:tube(V,[a,b],9,M)
        else:tube(V,[(a+b)/2+16*t*cos(k*pi/8)+10*n*sin(k*pi/8) for k in range(17)],5,W)
    h.paint(V)
    if 114<=i<=128:rays(V,pull(drop).hand(),21,(i-114)/14,7)
rows=list(range(30,10,-2))
count=sum(rows)
dx=460
def builder(t):
    a=E((t-1)/18);up=E((t-22)/23)
    w=a-.96*up
    h=hero.stance(0,0,1,.15+.85*w,13+36*w,6*w,29+23*w,(35-55*w,88-80*w),(41-29*w-50*up,91-54*w-76*up))
    return h
touch=builder(19).hand()
dy=-touch[1]-9
def crown(i):
    u=E((i-179)/27)
    return hero.stance(0,0,6.5,.14-.1*u,8-9*u,0,17-27*u,(-14-26*u,15-30*u),(24+107*u,18+137*u))
def site(j):
    start=0
    for row,N in enumerate(rows):
        if j<start+N:
            f=1-2*(row%2)
            return v((j-start-N*.5+.5)*dx*f,-j*dy),f,row
        start+=N
sites=[site(j) for j in range(count)]
def phase(i,j):
    return i-(5-j)*44 if j in (4,5) else i-63-(j*37)%67
def bricks(i,j):
    t=phase(i,j);h=builder(t)
    origin,f,row=sites[j]
    h.origin=origin;h.facing=f
    p=h.hand() if t<19 else h.world(touch)
    return h,p+v(-40*f,9)
def camera(i):
    # Smooth exponential dolly with a final drift toward the summit.
    zoom=3.8*exp(-.70*E((i-8)/44)-.63*E((i-41)/38)-1.68*E((i-67)/51)-1.375*E((i-105)/54)+1.14*E((i-186)/37))
    aim=sites[5][0]+v(107,-101)
    aim+=v(-110,-35)*E((i-17)/38)
    aim+=v(-235,0)*pulse(i,32,63,91)
    aim[0]*=1-E((i-91)/49)
    aim[1]=mix(aim[1],-dy*count*.54,E((i-88)/57))
    aim[1]=mix(aim[1],-count*dy+1000,E((i-186)/37))
    return zoom,aim
def stairs(d,i):
    z,aim=camera(i)
    V=View(d,z,540-z*aim[0],1055-z*aim[1])
    top=v(0,-count*dy)
    sx,sy=V.xy(top)
    rise=E((i-149)/52)
    if i>100:
        halo(d,sx,sy+101-227*rise,550,160*rise)
        stars(d,i,E((i-123)/57))
        ball(d,v(sx,sy+101-227*rise),123+52*rise+52*E((i-186)/37),G)
        for j in range(3):
            ridge(d,sy+353+190*j,181+j*35,2+j*3+.004*i,gray(17+9*j))
        for s in [-1,1]:
            for k in range(4):
                y=sy+280+k*193
                x=540+s*(310+k*32)
                poly(d,[(x-185,y+342),(x,y),(x+47,y+109),(x+104,y+162),(x+227,y+410)],gray(24+4*k))
                poly(d,[(x-55,y+102),(x,y),(x+47,y+109),(x-7,y+47),(x-12,y+76)],'#565656')
    for s in [-1,1]:
        profile=[(0,top[1]),(s*2250,top[1])]
        for j in range(1,51):
            y=top[1]+j*dy*count/50
            profile.append((s*(2360+j*116+520*sin(j*3.7+s)),y))
        poly(V,profile+[(s*9000,14500),(0,14500)],'#191919')
        for j in range(17):
            x=s*(2900+231*j);y=top[1]+j*dy*12
            poly(V,[(x,y),(x+s*1140,y+5800),(x-s*330,y+3720)],'#242424')
    wave=count*E((i-151)/39)
    for j,(o,f,row) in enumerate(sites):
        x,y=V.xy(o)
        if x < -550*z or x>1080+550*z or y<-400*z or y>1920+400*z:continue
        h,p=bricks(i,j)
        t=phase(i,j)
        hot=E((wave-j)/5)
        c=G if hot else gray(246-137*E((i-99)/50))
        def slab(a,b,y,H,color):
            if a>b:a,b=b,a
            V.rectangle((a,y,b,y+H),color)
        L=o[0]-f*(dx-touch[0]+40)
        R=o[0]+f*(touch[0]-40)
        # Leave a true socket for the brick carried by the previous builder.
        A=L+172*f if j and sites[j-1][2]==row else L
        slab(L,R,o[1]+dy,dy,'#282828')
        slab(A,R,o[1],dy,'#303030')
        slab(A,R,o[1],max(8,1.7/z),G if hot else gray(163-81*E((i-100)/51)))
        if not j or sites[j-1][2]!=row:
            slab(L,R,o[1],9,M)
        if i<194:
            alpha=1-E((i-157-19*j/count)/18)
            if alpha>0:h.paint(V,gray(25+230*alpha),gray(25+147*alpha))
        slab(p[0],p[0]+172*f,p[1],dy,c)
        if 19<=t<30 and z>.19:
            for k in range(5):
                dt=(t-19)/11
                ball(V,p+v(f*(5+k*41),-sin(pi*dt)*(11+5*(k%2))),3*(1-dt),G)
        if j and sites[j-1][2]!=row:
            last=sites[j-1][0][0]-f*(touch[0]-40)
            slab(last,L,o[1],max(8,1.7/z),G if hot else M)
        if 0<wave-j<8:
            for m in range(3):
                a=(wave-j)/8
                ball(d,v(x+16*sin(m*3+j),y-a*(19+22*m)),(1-a)*5+1,G)
            ball(d,v(x,y),6,W)
    if sy>-500:
        last=sites[-1][0][0]-touch[0]-132
        V.line((last,top[1],2280,top[1]),M,44)
        if i>=189:
            arrival=E((i-189)/6)
            V.line((last,top[1],last*(1-arrival),top[1]),G,72)
            if i<205:
                ball(d,v(sx+last*(1-arrival)*z,sy),7+9*pulse(i,189,195,205),W)
        h=crown(i);h.origin=top
        for k in range(8):
            h.origin=top+rot(k*pi/4)*max(22,2.4/z)
            h.paint(V,K,K)
        h.origin=top;h.paint(V)
        if 195<=i<220:
            u=(i-195)/25
            for m in range(25):
                a=rot(m*2*pi/25)
                tube(d,[v(sx,sy-124)+a*(211+u*57+r*(1-u)) for r in (0,20+21*(m%3))],3-2*u,G)
    if i>103:
        for k in range(5):
            for s in [-1,1]:
                x=540+s*(294+55*sin(i*.017+k));y=sy+210+143*k
                for n in range(8):
                    xx=x+s*37*n;yy=y+13*sin(n*8+k)
                    rr=15+29*abs(sin(n+3*k))
                    d.ellipse((xx-72,yy-rr,xx+72,yy+rr),gray(42+12*sin(k+n)))
@cache(1)
def shade():
    a=Image.new('L',(1,1920))
    a.putdata([int(255*E((y-331)/170)) for y in range(1920)])
    return a.resize((1080,1920))
def image(k,i):
    im=sky(1).copy();d=ImageDraw.Draw(im)
    [bridge,rail,valley,weight,stairs][k](d,i)
    if k and (k!=4 or i>=25):
        mask=shade() if k!=4 or i>=37 else shade().point([round(255+(x-255)*E((i-25)/12)) for x in range(256)])
        im=Image.composite(im,sky(1),mask);d=ImageDraw.Draw(im)
        if k==1:header(d,'SPEED?' if i<99 else 'DIRECTION.')
        if k==2:
            if i<87:header(d,'NOTHING IS CHANGING.')
            if 122<=i<171:header(d,'ONE MORE.')
        if k==3 and i>=107:header(d,'LET GO.')
        if k==4:
            if 37<=i<95:header(d,'JUST ANOTHER DAY.')
            if i>=158:
                label(d,540,260,'BUILT BY EVERY',W,38,6)
                label(d,540,339,'YESTERDAY.',G,68,5)
    n=bounds[k+1]-bounds[k]
    fade=min(1,(i+1)/[1,14,14,14,8][k],(n-i-(k!=4))/[10,15,13,15,14][k])
    return im if fade==1 else im.point([int(x*fade) for x in range(256)]*3)
def qa():
    assert int(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=duration_ts','-of','csv=p=0','full.flac']))==1014*1470
    print('soundtrack duration passed')
    def check(h):
        assert abs(hypot(*(h.hip-h.shoulder))-89)<1e-6
        assert abs(hypot(*(h.head-h.shoulder))-43.5)<1e-6
        for (e,w),(_,a),x in zip(h.arms,h.legs,[-48,37]):
            assert abs(hypot(*(e-h.shoulder))-54)<1e-6 and abs(hypot(*(w-e))-54)<1e-6
            assert tuple(a)==(x,-10)
    for i in range(203):
        h,b=torch(i);check(h)
        assert abs(hypot(*b)-1)<1e-7
    for j in [0,1]:
        for i in range(197):
            s=i*7-478
            assert abs(hypot(*(track(j,s)-track(j,s-7)))-7)<.001
            assert s<1040 and (s<0 or i>57)
    for i in range(209):
        h,b,p=hammer(i);check(h)
        assert p[0]+39*abs(b[0])+63*abs(b[1])<=wall+1e-6
        assert (abs(face(i)-wall)<1e-6)==(i in hits)
        assert hypot(*(p-h.world(h.head)))>120
        assert abs(hypot(*(p-h.hand()))-195)<1e-6
    for i in range(171):
        h=pull(i);check(h)
        p,end,link=cable(i)
        assert hypot(*(link(1030)-end))<1e-5
        if i<=drop:
            assert hypot(*(h.hand()-p))<1e-5
            assert abs(hypot(*(p-lip))+end[1]-lip[1]-1030)<1e-5
        else:assert end[1]>cable(i-1)[1][1]
    for i in range(234):
        check(crown(i));check(builder(i))
        if i==195:assert E((i-189)/6)==1 and E((i-151)/39)==1
        for j in range(count):
            h,p=bricks(i,j);t=phase(i,j)
            if t<=19:assert hypot(*(p-h.hand()))<42
            assert p[1]+dy<=h.origin[1]+.0001
            if t>=19:assert abs(p[1]+dy-h.origin[1])<.001
    print('Bridge, train speed, impacts, chain and 210 brick placements passed')
