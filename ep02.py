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
def flag(d,x,y,i,h=242):
    tube(d,[(x,y),(x,y-h)],6,'#a8a8a8')
    ball(d,(x,y-h),6,W)
    edge=[(x+j,y-h+9+sin(j/23-i*.15)*j*.09) for j in range(0,116,3)]
    poly(d,edge+[(a,b+66-.25*(a-x)) for a,b in edge[::-1]],W)
def limb(d,a,b,l,side,w,c):
    m=ik(a,b,l,side)
    assert abs(hypot(*(m-a))-l)<.001 and abs(hypot(*(m-b))-l)<.001
    tube(d,[a,m,b],w+6,K);tube(d,[a,m,b],w,c)
def actor(d,i,p,tilt,feet,arms,s=1,face=1,front=False):
    # Coordinates relative to pelvis. Far side occluded by torso.
    def P(u):return p+u*v(s*face,s)
    sh=-rot(-tilt)*121
    head=sh+v(6+18*tilt,-58)
    for j in [0,1]:
        c=W if j else '#a8a8a8'
        side=2*j-1
        if j:
            tube(d,[p,P(sh)],43*s+5,K);tube(d,[p,P(sh)],43*s,W)
            if front:tube(d,[P(sh-v(29,0)),P(sh+v(29,0))],31*s,W)
        foot=feet[j]
        end=P(foot)
        limb(d,p,end,102*s,-side if front else -1,29*s,c)
        toe=end+v((side if front else face)*26*s,3*s)
        tube(d,[end+v(-3*s,3*s),toe],21*s,c)
        a=sh+v(side*29 if front else 0,0)
        arm=arms[j]
        if isinstance(arm,tuple):
            elbow=a+rot(arm[0])*80
            hand=elbow+rot(arm[1])*80
            pts=[P(a),P(elbow),P(hand)]
            tube(d,pts,30*s,K);tube(d,pts,24*s,c)
        else:
            hand=arm
            limb(d,P(a),P(hand),80*s,side if front else 1,24*s,c)
        ball(d,P(hand),15*s,c)
    h=P(head)
    if not front:
        for n in [0,1]:
            tail=[h+v(-face*(32+t),6+n*10+.19*t+t*.17*sin(t*.068-i*.23+n))*s for t in range(0,60-n*13,4)]
            tube(d,tail,7*s,'#bcbcbc')
    helmet(d,h,43*s,W)
    tube(d,[h+v(-41,0)*s,h+v(41,-5*face)*s],8*s,K)
M='#858585'
def cap(d,txt,sub=''):
    title(d,txt,343)
    if sub:label(d,540,438,sub,'#bcbcbc',31,3)
def pulse(t,a,b,c):return E((t-a)/(b-a))-E((t-b)/(c-b))
def rays(d,p,r,u,n=9):
    for j in range(n):
        a=rot(j*2*pi/n)
        tube(d,[p+a*(r+u*30),p+a*(r+4+u*64)],6-4*u,W)
def pose(d,i,x,s,bend,tilt,hands,y=1340):
    hip=v(x+28*bend,y-s*(196-15*bend))
    sh=hip+v(sin(tilt),-cos(tilt))*121*s
    feet=[(v(x+a*s,y-14*s)-hip)/s for a in (54,-61)]
    arms=[(h-hip)/s for h in hands]
    actor(d,i,hip,tilt,feet,arms,s)
    return sh
def boxing(d,i):
    hits=[9,20,31,45,56,67,81,92,103,115,126,137,151]
    d.rectangle((-1600,1340,2800,3000),"#161616")
    d.line((-1600,1340,2800,1340),M,4)
    opponent(d,i)
    floor(d,1340)
    j=min(hits,key=lambda h:abs(h-i))
    u=pulse(i,j-4,j,j+5)
    prep=pulse(i,j-5,j-4,j)
    z=sum((1.65 if h==151 else 1)*max(0,sin((i-h)*pi/(21 if h==151 else 10)))*exp(-(i-h)*.043) for h in hits if 0<=i-h<(21 if h==151 else 10))
    x=694+67*z
    for a in [-64,64]:
        tube(d,[(694,490),(x+a,692)],9,M)
    tube(d,[(614,453),(774,453)],11,M)
    tube(d,[(694,453),(694,489)],8,M)
    ball(d,(694,489),16,M)
    d.rounded_rectangle((x-104,675,x+104,1160),56,'#242424','#bcbcbc',5)
    for a in [698,1108]:d.rounded_rectangle((x-93,a,x+93,a+28),12,'#555555')
    for a in range(750,1090,19):d.line((x+78,a,x+78,a+9),M,3)
    if i<151:
        label(d,x,922,'DOUBT',W,37)
        for n in range(sum(i>=a for a in hits)//2):
            p=v(x-68+25*n,923)
            e=v((-1)**n*12,(-1)**(n+1)*25)
            tube(d,[p-e,p+v(9,0),p+e,p+e*1.5-v(8,0)],5,K)
    else:
        rng=random.Random(31)
        t=i-151
        for n in range(68):
            p=v(694,922)+rot(rng.random()*6.28)*(rng.uniform(5,14)*t+30)+v(0,t*t*.44)
            if p[1]<1330:ball(d,p,max(.1,7-t*.21),W)
    bend=.42+.51*u+.19*prep
    tilt=.10+.23*u-.11*prep
    gloves=[v(477,845),v(434,899)]
    which=hits.index(j)%2
    gloves[which]=mix(gloves[which]-v(28,0)*prep,v(550,894),u)
    pose(d,i,276,1.54,bend,tilt,gloves)
    for a,h in enumerate(gloves):
        c=W if a else '#adadad'
        d.rounded_rectangle((*tuple(h-v(43,0)),*tuple(h+v(6,36))),10,c,K,4)
        ball(d,h,42,K);ball(d,h,40,c)
        tube(d,[h+v(-18,15),h+v(3,19)],4,M)
    if 0<=i-j<8:
        assert i!=j or abs(x-104-gloves[which][0]-40)<1
        for a in [-.46,0,.46]:
            r=rot(a)
            for side in [-1,1]:
                p=v(590,894)+side*r*(55+(i-j)*10)
                tube(d,[p,p+side*r*(34-4*(i-j))],5,W)
def sprout(d,i):

    floor(d,1020)
    for j in range(3):
        t=i-8-14*j
        x=540+39*(j-1)
        if 0<=t<13:
            y=590+424*(t/13)**2
            ball(d,(x,y),18,'#65bbeb')
            poly(d,[(x-16,y-7),(x,y-42),(x+16,y-7)],'#65bbeb')
        if 13<=t<22:
            for a in [-1,-.4,.4,1]:
                u=t-13
                ball(d,(x+u*9*a,1012-16*u+1.85*u*u),7-u*.65,'#65bbeb')
    rng=random.Random(2)
    for _ in range(400):
        ball(d,(rng.randrange(1080),rng.randrange(1040,1900)),rng.randrange(1,5),'#353535')
    def grow(p,a,l,w,t,k):
        b=p+rot(a)*l
        u=E(t/11)
        if u>0:tube(d,[p,mix(p,b,u)],w,'#c3c3c3')
        if k and t>9:
            grow(b,a*.58+.21*sin(l),l*.84,w*.78,t-9,k-1)
            grow(b,a+(.88 if k%2 else -.88),l*.7,w*.69,t-11,k-1)
    for a in [-1,0,1]:grow(v(540,1084),a,107,14,i-24-abs(a)*11,6)
    g=E((i-93)/55)
    stem=lambda t:v(540+26*sin(t*5)*g,1084-t*467)
    if g:tube(d,[stem(t) for t in np.linspace(0,g,50)],15,"#3e945c")
    for j in range(5):
        t=.27+j*.165
        f=E((g-t)*6)
        if f:
            p=stem(t)
            side=(-1)**j
            e=v(side*(180-13*j),-98+8*sin(i*.19+j))*f
            poly(d,[p+e*u+v(28*side,48)*sin(pi*u)*s*f for s in [1,-1] for u in np.linspace((1-s)/2,(1+s)/2,26)],["#64ba66","#88cd69"][j%2])
            tube(d,[p,p+e*.8],4,'#39734a')
    d.ellipse((498,1064,582,1108),'#888888',W,3)
    if i>145:
        r=E((i-145)/24)
        p=stem(1)
        for a in range(10):ball(d,p+rot(a*pi/5)*50*r,24*r,"#ffda67")
        ball(d,p,34*r,"#ca821f")
def basket(d,i):
    history(d)
    shots=[22,76,130]
    j=min(shots,key=lambda n:abs(i-n))
    # Use previous shot for the entire flight
    j=22 if i<63 else 76 if i<119 else 130
    t=i-j
    tube(d,[(994,1330),(994,558),(920,558)],22,'#585858')
    tube(d,[(921,473),(921,748)],14,W)
    for k in range(7):
        x=757+25*k
        for a in [-1,1]:
            tube(d,[(x,702),(832+(x-832)*.65+a*17,759),(832+(x-832)*.64,808+15*pulse(i,154,158,165))],3,M)
    u=E((t+7)/7)-E((t-8)/14)
    b=pulse(t,-11,-7,1)
    p=mix(v(463,868+48*b),v(458,690),u)
    hands=[p+v(-38,-6),p+v(-9,38)]
    pose(d,i,282,1.52,.18+.78*b,.16+.04*u,hands)
    if t>=0:
        end=[704,970,832][shots.index(j)]
        a=t/22
        p=v(458+(end-458)*a,690+12*a-730*a*(1-a))
        if j!=130:
            hit=22 if j==22 else 18
            rebound=41 if j==22 else 43
            wall=v(704,702) if j==22 else v(877,591)
            if t>=hit:
                z=(t-hit)/(34-hit)
                p=mix(wall,v(570,1297),z)-v(0,205*z*(1-z))
            if t>=34:
                z=(t-34)/(rebound-34)
                p=mix(v(570,1297),v(463,868),z)-v(0,285*z*(1-z))
            if t==hit:assert abs(p[0]-(749 if j==22 else 921))<=45
        elif t>=34:
            z=t-34
            p=v(1036+16*z,1297-31*z+1.5*z*z)
    if p[0]<1130:
        ball(d,p,45,K);ball(d,p,42,'#ed8c40')
        for j2 in range(2):
            e=rot(i*.125+j2*pi/2)
            tube(d,[p-e*41,p+e*41],4,K)
            for s in [-1,1]:
                if not j2:tube(d,[p+e*x+v(-e[1],e[0])*s*(20+.012*x*x) for x in range(-26,27)],3,K)
    tube(d,[(749,702),(919,702)],11,"#d35742")
    if 157<=i<170:rays(d,v(831,766),103,(i-157)/13)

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
def opponent(d,i):
    rng=random.Random(37)
    if i<151:
        if i<57:return
        c=(2+round(55*E((i-57)/36)),)*3
        tube(d,[(1100,1250),(1030,864),(1030,551)],136,c)
        for a in [-1,1]:
            tube(d,[(1030,901),(1030+a*140,1110),(1030+a*185,1330)],100,c)
            tube(d,[(1030,560),(1030+a*185,778),(1030+a*239,534)],81,c)
            ball(d,(1030+a*241,509),71,c)
        ball(d,(1030,367),139,c)
        tube(d,[(887,357),(1171,374)],22,K)
        tube(d,[(1148,371),(1279,395),(1334,376)],18,c)
    else:
        t=i-151
        for _ in range(760):
            x,y=rng.gauss(1030,136),rng.uniform(270,1320)
            x+=t*(x-1030)*.061
            y-=rng.uniform(0,12)*t
            if t<37:ball(d,(x,y),rng.uniform(3,19)*(1-t/37),'#484848')
    d.rectangle((-1600,1340,2800,3000),'#161616')
    d.line((-1600,1340,2800,1340),M,4)
def history(d):
    d.rectangle((-2900,1340,3200,3800),'#161616')
    d.line((-2900,1340,3200,1340),M,5)
    if d.z>.94:return
    rng=random.Random(71)
    for side in [-1,1]:
        for row in range(15):
            for j in range(16-row):
                x=(-90 if side<0 else 1190)+side*(j*87+row*46)
                y=1297-row*75
                c=rng.choice(['#c16a32','#a8542a','#d77b37'])
                ball(d,(x,y),44,K);ball(d,(x,y),41,c)
                a=rot(rng.random()*pi)
                for e in (a,v(-a[1],a[0])):tube(d,[v(x,y)-40*e,v(x,y)+40*e],5,K)
                d.line((x-21,y-32,x+19,y+33),K,3)
def books(d,i):
    g=E((i-28)/108)
    cap(d,'SAME 24 HOURS' if i<96 else 'DIFFERENT RESULTS')
    floor(d,1450)
    # Clock, moving terminator and passing stars
    c=v(540,524)
    ball(d,c,85,M);ball(d,c,79,'#151515')
    for n in range(12):
        a=rot(n*pi/6)
        tube(d,[c+a*66,c+a*73],4,W)
    for t,r in [(i*.085,39),(i*1.02,59)]:tube(d,[c,c-rot(-t)*r],7,W)
    ball(d,c,8,G)
    for j in range(2):
        x=252+576*j
        day=.5+.5*cos(i*.085)
        shade=int(13+day*22)
        ball(d,(x,540),43,(shade,)*3)
        if day>.5:
            ball(d,(x,540),29,G)
            for m in range(8):
                a=rot(pi*m/4)
                tube(d,[v(x,540)+38*a,v(x,540)+48*a],4,G)
        else:
            ball(d,(x,540),32,W);ball(d,(x+13,529),30,'#101010')
        rise=480*g if j else 0
        # Two locked seated poses, a platform growing a spine at a time
        y=1450-rise
        if j:
            for n in range(16):
                b=y+30*n
                if b>=1450:break
                l=x-146+8*sin(n*4)
                d.rectangle((l,b,l+299,min(1450,b+29)),['#888888','#414141','#aaaaaa'][n%3])
                d.line((l+21,b+3,l+21,min(b+25,1450)),K,4)
                if b<1436:d.line((l+65,b+13,l+215,b+13),K,3)
        a=1-2*j
        def P(r,h):return v(x+a*r,y-h)
        tube(d,[P(-81,12),P(-81,280)],15,'#797979')
        tube(d,[P(17,10),P(17,132),P(-91,132)],19,'#797979')
        p=P(-38,160)
        shoulder=P(-21 if j else 11,279 if j else 269)
        head=shoulder+v(a*(14 if j else 32),-56+3*sin(.14*i))
        tube(d,[p,P(67,156),P(89,12),P(117,12)],26,W)
        tube(d,[p,shoulder],42,W)
        helmet(d,head,43,W)
        tube(d,[head+v(-a*41,-10),head+v(a*41,9)],7,K)
        tube(d,[head+v(-a*40,-10),head+v(-a*89,-5)],6,M)
        if j:
            for n in [-1,1]:
                h=P(93+n*48,222)
                limb(d,shoulder,h,90,n,20,W)
            mid=P(93,210)
            for n in [-1,1]:
                poly(d,[mid,P(93+n*58,232),P(93+n*58,280),P(93,258)],'#dedede' if n<0 else W)
                tube(d,[mid,P(93+n*58,232)],8,'#797979')
            turn=cos(pi*(i%15)/15)
            tube(d,[P(93,258),P(93+57*turn,284+19*(1-abs(turn)))],5,'#bcbcbc')
        else:
            h=P(118,233+6*sin(i*.25))
            limb(d,shoulder,h,74,1,22,W)
            b=h+v(4,-28)
            d.rounded_rectangle((*tuple(b-v(21,36)),*tuple(b+v(21,36))),8,'#333333',W,4)
            for n in range(3):
                yy=b[1]-22+(n*15+i*3)%45
                tube(d,[(b[0]-11,yy),(b[0]+11,yy)],4,'#aaaabb')
            ball(d,b+v(-17,12+11*sin(i*.5)),9,W)
            for n in range(3):
                f=(i*.024+n/3)%1
                q=b+v(63+15*sin(f*5),-155*f)
                if f<.84:label(d,*q,'♥',(int(179*(1-f)),)*3,25)
def skyline(d,i,base):
    reveal=E((i-136)/58)
    if reveal==0:return
    rng=random.Random(219)
    for k in range(105):
        x,y=rng.randrange(1080),rng.randrange(430,1120)
        ball(d,(x,y),rng.uniform(.7,2.4),(int(115*reveal),)*3)
    for layer in range(3):
        x=-40
        while x<1100:
            w=rng.randint(47,97)+layer*15
            h=rng.randint(223,565)+220-layer*155
            if 390<x<580 and not layer:h+=206
            top=base-h*reveal
            shade=round((40-12*layer)*reveal)
            d.rectangle((x,top,x+w,base),(shade,)*3)
            if rng.random()<.6:
                tube(d,[(x+w/2,top),(x+w/2,top-68*reveal)],3,(shade,)*3)
                d.rectangle((x+w*.25,top-21*reveal,x+w*.75,top),(shade,)*3)
            for row in range(h//19):
                for col in range((w-7)//14):
                    xx=x+7+col*14; yy=top+(10+row*19)*reveal
                    delay=abs(xx-830)*.029+row*.29+layer*2+rng.random()*6
                    c=rng.choice(['#ffcd60','#fff0af','#d99033','#f3bd53'])
                    if rng.random()>.15 and i>=165+delay:
                        d.rectangle((xx,yy,xx+7,yy+10*reveal),c)
            x+=w+6
def chain(d,i):
    heights=[209*1.32**n for n in range(16)]
    X=[394]
    for h in heights[:-1]:X.append(X[-1]+.58*h)
    # Solve from the last falling tile back to the first. Each corner
    # remains on the next tile's rear face as its angle changes.
    q=[0.]*16
    start=[26,39,51,62,72,81,90,98,106,113,120,127,133,139,145,151]
    press=E((i-164)/7)
    q[-1]=1.276*E((i-151)/13)+.135*press
    for n in reversed(range(15)):
        a=q[n+1]; f=E((i-start[n])/(start[n+1]-start[n]))
        q[n]=a+asin(.58*cos(a)-.172*1.32)*f
        if f==1:assert abs(sin(q[n]-a)-.58*cos(a)+.172*1.32)<1e-6
    H=heights[-1];end=X[-1]+H*1.06
    # Logarithmic dolly with a follow pan, then wide aerial reveal
    b=E((i-150)/49)
    step=np.interp(i,start,range(16))
    active=209*1.32**step
    z=mix(1.78,1.3,E((i-10)/34))*209/active
    z=mix(z,820/end,b)
    left=mix(657-z*(394+.58*(active-209)/.32),117,b)
    base=1360+167*b+11*sin((i-164)*1.78)*pulse(i,163,165,174)
    skyline(d,i,base-10)
    floor(d,base)
    view=View(d,z,left,base-1330*z)
    u=pulse(i,12,26,43)
    if z>.083:
        pose(view,i,154,1.15,.26+.69*u,.09+.34*u,[v(224,1068),v(258+84*u,1105+39*u)],1330)
    else:
        x=left+154*z
        tube(d,[(x,base-370*z),(x,base-5*z)],max(1,46*z),W)
        ball(d,(x,base-426*z),max(1,54*z),W)
    if i==26:assert abs(342+15*1.15-(394-.172*209))<2
    sx=left+z*(X[-1]+H*.84);r=H*z
    if sx<1450:
        top=base-r*.84/tan(max(1.276,q[-1]))
        if i>=164:assert abs((base-top)*tan(q[-1])-r*.84)<1e-4
        d.rounded_rectangle((sx-.1*r,top,sx+.1*r,base),max(1,r*.034),G if press else M)
        d.rectangle((sx-.19*r,base-.082*r,sx+.19*r,base),'#616161')
        if i>=164:
            for j in range(2):
                tube(d,[(sx,base+9+j*7),(sx-(i-164)*34,base+9+j*7)],3,G)
        if 164<=i<178:rays(d,v(sx,top),55,(i-164)/14)
    for n in reversed(range(16)):
        h=heights[n]*z;x=X[n]*z+left
        if x-.18*h>1080 or x+h<0:continue
        a=q[n];e=v(sin(a),-cos(a));w=v(cos(a),sin(a));p=v(x,base)
        pts=[p,p-w*.172*h,p-w*.172*h+e*h,p+e*h]
        poly(d,pts,W)
        d.line([tuple(t) for t in pts+[p]],K,max(1,round(h*.006)))
        for m in [.19,.32,.68,.81]:ball(d,p-w*h*.086+e*h*m,h*.024,K)
        tube(d,[p-w*h*.156+e*h*.5,p-w*h*.016+e*h*.5],max(1,h*.012),K)
    if i>=165:
        rng=random.Random(173)
        for n in range(49):
            t=i-165
            xx=sx+rng.uniform(-11,11)*t
            yy=base-27-rng.uniform(4,17)*t+t*t*.32
            if yy<base and t<44:ball(d,(xx,yy),max(1,4-t*.1),G)
        if i>=178:
            glow=d._image
            small=glow.resize((270,480))
            mask=ImageChops.subtract(small.getchannel(0),small.getchannel(2))
            mask=mask.filter(ImageFilter.GaussianBlur(4))
            light=Image.merge('RGB',(mask,mask.point(lambda x:x*.65),mask.point(lambda x:x*.2)))
            glow.paste(ImageChops.add(glow,light.resize(glow.size)))
    if i<78:title(d,'ONE SMALL PUSH')
    if i>=181:
        label(d,540,304,'SMALL ACTIONS.',W,50,5)
        if i>=194:label(d,540,386,'BIG IMPACT.',G,63,5)
def image(k,i):
    im=sky(1).copy();d=ImageDraw.Draw(im)
    if k==0:
        t=E((i-57)/80)
        z=mix(1.23,.71,t)
        boxing(View(d,z,540-z*(485+194*t),1320-1340*z+37*t),i)
        title(d,'SELF-DOUBT' if i<151 else 'BEAT YOUR DOUBT',289)
    elif k==1:
        down=E((i-42)/34);up=E((i-93)/45)
        z=1.57-.49*down+.13*up
        y=1320-721*down+549*up
        sprout(View(d,z,540-z*540,y-z*1020),i)
        title(d,'NO RESULTS?' if i<68 else 'GROWTH STARTS BELOW' if i<128 else 'GIVE IT TIME')
    elif k==2:
        z=1-.704*E((i-153)/25)
        basket(View(d,z,540-540*z,1320-1340*z),i)
        title(d,'TAKE THE SHOT' if i<44 else 'MISS.' if i<70 else 'ADJUST.' if i<122 else 'TRY AGAIN.' if i<162 else 'THEY ONLY SEE THE WIN')
    elif k==3:books(d,i)
    else:chain(d,i)
    n=bounds[k+1]-bounds[k]
    fade=min(1,(i+1)/[1,14,14,14,8][k],(n-i-(k!=4))/[10,15,13,15,14][k])
    return im if fade==1 else im.point([int(x*fade) for x in range(256)]*3)
def qa():
    assert int(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=duration_ts','-of','csv=p=0','full.flac']))==1014*1470
    print('soundtrack duration passed')
if __name__=='__main__':
    qa()
    if sys.argv[1]=='proof':
        for k,times in enumerate([[0,42,91,140,165,190],[16,60,100,141,156,168],[3,39,62,105,151,190],[21,63,85,103,126,150],[13,66,117,162,192,222]]):
            sheet=Image.new('RGB',(1080,1280))
            for j,i in enumerate(times):
                sheet.paste(image(k,i).resize((360,640),Image.Resampling.LANCZOS),(360*(j%3),640*(j//3)))
            sheet.save(f'check{k}.jpg',quality=94)
    elif sys.argv[1]=='master':
        cmd=['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i','full.flac','-c:v','libx264','-crf','15','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart','Full-HD.mp4']
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as p:
            for k in range(5):
                for i in range(bounds[k+1]-bounds[k]):p.stdin.write(image(k,i).tobytes())
            p.stdin.close()
            assert p.wait()==0
