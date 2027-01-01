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

def gray(value):
    value = round(min(255, max(0, value)))
    return (value,) * 3


def warm(value):
    return tuple(round(min(255, value * c)) for c in (1, .77, .43))


def unit(angle):
    return v(cos(angle), sin(angle))


def mark(d, text, y=310, c=W, size=44):
    label(d, 540, y, text, c, size, 4)


def hero_at(x, y, s, motion, start, finish, lean=10):
    near = tuple(mix(a, b, motion) for a, b in zip(start, finish))
    return hero.stance(x, y, s, .23 + .24 * motion, lean + 6 * motion, 0, 12 + 10 * motion, (-21, 8), near)


BIRD_WING = (
    ((18,10),(85,-42),(165,-112),(249,-158),(365,-209),(432,-260),(405,-198),(334,-145),(176,-91),(77,25)),
    ((48,39),(188,-69),(338,-124),(405,-169),(364,-99),(306,-65),(196,-36),(118,45)),
    ((72,55),(180,-9),(302,-47),(346,-69),(302,-11),(245,19),(167,59),(144,106),(112,131)),
)
BIRD_CENTER = (
    ((-65,30),(-37,-39),(-12,-61),(27,-58),(58,-29),(31,-35),(22,-8),(72,45),(43,91),(-33,90)),
    ((-55,111),(48,111),(88,223),(26,203),(4,240),(-22,209),(-83,229))
)


def scrap_pose(i):
    travel = E(i/26) - E((i-31)/27)
    return hero_at(-550, 448, 1.49, travel, (51,115), (70,92), 10)


def footprint(d, x, y, radius):
    d.ellipse((x-radius,y-radius*.16,x+radius,y+radius*.16),'#101010')


def scrap(d, i):
    u = E((i-47)/93)
    angle = (1-u)*1.02
    z = 1.16 - .23*u
    V=View(d,z,540+174*(1-u)+81*u,1055-47*u)
    c = 17 + 17*E((i-12)/110)
    for j in range(23):
        offset=(j-11)*133
        V.line((-660,j*31+438,660,j*31+438),gray(c*(1-j/33)),2)
        V.line((offset*.57,438,offset*1.99,1300),gray(c*.6),2)
    for j in range(5):
        V.line(((j-2)*340+125*(1-u),-675,(j-2)*340+125*(1-u),438),gray(18),6)
    h=scrap_pose(i)
    settled=scrap_pose(26).hand()
    base=settled
    moving=(h.hand()-settled)*(1-E((i-26)/2))
    positions=[]
    shards = [(side, k, np.array([(side*x,y) for x,y in outline]), depth)
              for side in (-1,1) for k,outline,depth in zip(range(3),BIRD_WING,(292,-214,124))]
    shards += [(0,k,np.array(outline),depth) for k,outline,depth in zip(range(2),BIRD_CENTER,(48,-321))]
    for side,k,outline,depth in sorted(shards,key=lambda p:p[3],reverse=True):
        offset_y=0
        if side==-1 and k==0:
            x0,y0=outline[0]
            depth=(base[0]-x0*cos(1.02))/sin(1.02)
            offset_y=(base[1]-y0)/sin(1.02)-(.18*depth+.12*x0)
        pts = [v(x*cos(angle)+(depth+side*k*58)*sin(angle),y+(.18*depth+.12*x+offset_y)*sin(angle)) for x,y in outline]
        if side==-1 and k==0:
            pts=[p+moving for p in pts]
            top=pts[0]-moving
            tube(V,[v(top[0],438),top],6,gray(mix(82,28,u)))
        else:
            q=pts[len(pts)//2]
            tube(V,[v(q[0],438),q],5,gray(47*(1-u)+19))
        color = gray(88+78*u+17*k if side else 99+86*u)
        poly(V,pts,color)
        tube(V,pts[:max(2,len(pts)//2)],3,gray(154+48*u))
        for q in pts[1:3]:
            ball(V,q,4,gray(188+46*u))
    footprint(V,-545,450,135)
    h.paint(V)
    if i<=28:ball(V,h.hand(),14,W)
    if i>=143:mark(d,'CHANGE YOUR VIEW.')


def potter(i):
    grip = E(i/14)
    adjust = E((i-95)/48)
    work = .035*sin(.27*i)*(1-adjust)
    h=hero.stance(70,487,1.62,.34+grip*.28,12+grip*12,grip*4,31,
                  (57,128+16*adjust),(mix(32,75+9*adjust,grip),mix(59,144-17*adjust,grip)+20*work))
    return h


def pot_geometry(i):
    h=potter(i)
    t=E((i-94)/63)
    wobble=sin(1.09*min(i,94)+.45*max(0,i-94))*(1-t)
    spread=E(i/94)
    ys=np.linspace(-178,0,35)
    radii=[(48+67*(sin(pi*max(0,min(1,(y+180)/219)))**.66))*(.57+.43*t)+33*(1-t) for y in ys]
    cx=potter(14).hand()[0]+93
    cy=146
    centers=[cx+wobble*(15+19*spread)*(-y/178)**.9 for y in ys]
    return h,v(cx,cy),ys,radii,centers,wobble


def pottery(d,i):
    dip=pulse(i,41,72,115)
    rise=E((i-114)/44)
    z=1.58+.78*dip
    V=View(d,z,540-z*mix(265,274,dip),977-z*mix(91,384,dip)-31*rise)
    h,c,ys,rs,xs,wobble=pot_geometry(i)
    for j in range(13):
        V.line((-420,486+j*30,1020,486+j*30),gray(21-j*.88),2)
    for x in (c[0]-108,c[0]+108):
        tube(V,[v(x,157),v(x-20,484)],15,'#686868')
    fixing=E((i-95)/62)
    disk=v(c[0],408)
    for a,b,c0 in ((138,25,'#202020'),(135,20,'#666666'),(119,13,'#292929')):
        V.ellipse((disk[0]-a,disk[1]-b,disk[0]+a,disk[1]+b),c0)
    t=max(0,i-94)
    u=min(42,t)
    spin=1.09*min(i,94)+1.09*u-.64*(u/2-21/pi*sin(pi*u/42))+.45*max(0,t-42)
    for j in range(8):
        a=spin+j*pi/4
        c0='#f1ce95' if j==0 else '#adadad'
        tube(V,[disk+v(cos(a)*47,sin(a)*8),disk+v(cos(a)*129,sin(a)*17)],4,c0)
    tube(V,[disk,disk-v(0,293)],17,'#8a8a8a')
    foot=h.world(h.legs[1][-1])+v(12*h.scale,-3)
    pedal=foot+v(104,12)
    tube(V,[pedal+v(0,16),pedal,foot+v(0,8+sin(spin)*5*(1-fixing))],12,'#b8b8b8')
    tube(V,[pedal,disk-v(78,0)],6,'#737373')
    V.ellipse((c[0]-154,130,c[0]+154,161),'#909090')
    V.ellipse((c[0]-154,124,c[0]+154,148),'#313131')
    V.ellipse((c[0]-125,128,c[0]+125,145),'#505050')
    h.paint(V)
    for j in range(15,0,-1):
        f=j/15
        pts=[v(x-r*f,c[1]+y) for x,r,y in zip(xs,rs,ys)]+[v(x+r*f,c[1]+y) for x,r,y in list(zip(xs,rs,ys))[::-1]]
        poly(V,pts,gray(137+101*(1-f)))
    x,r=xs[0],rs[0]
    V.ellipse((x-r,c[1]-197+wobble*4,x+r,c[1]-155+wobble*4),'#eeeeee')
    V.ellipse((x-r+10,c[1]-188+wobble*4,x+r-10,c[1]-161+wobble*4),'#303030')
    for j in range(3,35,4):
        x,r,y=xs[j],rs[j],ys[j]
        tube(V,[v(x+r*(l/25-.5)*1.92,c[1]+y+8*sin(pi*l/25)) for l in range(26)],1.8,'#aaaaaa')
    if i>=14:
        ball(V,h.hand(),14,W)
    if i>=157:mark(d,'CENTER FIRST.')


def violin_pose(i):
    a=E((i-1)/22)
    b=E((i-23)/142)
    return hero.stance(-346,365,1.39,.35,15,0,25,(37,93),(mix(32,83,a)-29*b,mix(51,120,a)-21*b))


@cache(1)
def grain_field():
    rng=np.random.default_rng(1904)
    cloud=rng.uniform(-.91,.91,(1600,2))
    paths=[]
    for radius in (.28,.66):
        a=np.linspace(0,2*pi,440)
        r=radius*(1+.37*np.cos(4*a))
        paths.extend(zip(r*np.cos(a),r*np.sin(a)))
    nodes=np.asarray(paths)
    target=nodes[np.argmin(np.sum((cloud[:,None]-nodes[None,:])**2,axis=2),axis=1)]
    return cloud,target,rng.uniform(0,2*pi,len(cloud))


def pattern(d,i):
    view=E((i-51)/76)
    z=1.57-.53*view
    tilt=.21+.72*view
    O=v(540-15*view,1005+28*view)
    V=View(d,z,*O)
    h=violin_pose(i)
    bg=gray(29+12*view)
    for j in range(11):
        V.line((-590,460+j*40,620,460+j*40),gray(15+j*.63),1)
    def P(x,y):
        return v(330*x+136*y*(1-view),320*y*tilt+22*x*(1-view))
    edges=[P(x,y) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
    for a in edges[2:]:
        tube(V,[a+v(0,10),a+v(0,155*(1-view)+42)],13,bg)
    poly(V,[edges[3],edges[2],edges[2]+v(0,18),edges[3]+v(0,18)],'#454545')
    poly(V,edges,'#242424')
    tube(V,edges+edges[:1],4,'#888888')
    for x,y in ((-.91,-.91),(.91,-.91),(.91,.91),(-.91,.91)):
        ball(V,P(x,y),7,'#a0a0a0')
    cloud,target,phase=grain_field()
    start=E((i-23)/128)
    shake=sin(pi*E((i-23)/142))*(1-.55*start)
    pos=cloud+(target-cloud)*start
    pos+=.035*shake*np.stack([np.sin(phase+i*.83),np.cos(5*phase+i*1.09)],1)
    grain_end=E((i-77)/73)
    for j,(x,y) in enumerate(pos):
        p=P(x,y)
        radius=1.3+.9*(j%4)/3
        ball(V,p,radius,G if grain_end>.73 and j%17==0 else gray(102+89*grain_end+j%6*10))
    if view<.98:
        h.paint(V,gray(mix(214,26,E((view-.62)/.36))),gray(mix(163,24,E((view-.62)/.36))))
        p=h.hand()
        target_point=P(-1,mix(-.75,.79,E((i-23)/142)))
        if i<23:target_point+=v(-88*(1-E(i/23)),0)
        a=(target_point-p)/max(hypot(*(target_point-p)),1)
        corners=[p-27*a+v(0,-9),target_point+v(0,-9),target_point,p-27*a]
        steel=gray(mix(230,33,E((view-.62)/.36)))
        poly(V,corners,steel)
        tube(V,[p-29*a,target_point],3,steel)
        ball(V,p,12,steel)


def artist(i):
    fatigued=E(i/12)
    resume=E((i-112)/17)
    h=hero.seated(100,280,1,True,0)
    h.scale=1.21
    h.arms=(
        hero.arm(h.shoulder,48,106),
        hero.arm(h.shoulder,40+11*fatigued+28*resume,105-14*fatigued+16*resume)
    )
    return h


def curvepage(t):
    return v(34+269*t,-16-86*sin(pi*.81*t)+17*sin(pi*2*t))


def pause(d,i):
    peek=pulse(i,47,80,113)
    morning=E((i-74)/16)
    scale=2.16-.91*peek+E((i-110)/40)*.17
    center=v(149+629*peek,42-141*peek)
    V=View(d,scale,540-scale*center[0],1087-scale*center[1])
    # Square support and window parallax share the same camera motion.
    V.rectangle((-1300,-1150,1900,920),gray(12+13*morning))
    V.rectangle((-1300,394,1900,919),'#101010')
    for j in range(13):
        V.line((-1200,397+j*35,1900,397+j*35),gray(18+j*.64),1)
    window=v(444,-490)
    p=window
    V.rectangle((p[0]-13,p[1]-13,p[0]+420,p[1]+358),gray(61+22*morning))
    V.rectangle((p[0],p[1],p[0]+407,p[1]+345),warm(5+76*morning))
    for j in range(35):
        x=p[0]+12+(j*101)%380
        y=p[1]+7+(j*97)%225
        if morning<.74:
            ball(V,v(x,y),1+j%2,gray((74+j%5*29)*(1-morning)))
    sun=p+v(314,249-83*morning)
    ball(V,sun,56,warm(105+105*morning) if morning>.4 else '#b4b4b4')
    if morning<=.4:
        ball(V,sun+v(-18,-17),50,warm(5+76*morning))
    for j in range(11):
        x=p[0]+j*38
        height=12+(j*13)%91
        V.rectangle((x,p[1]+345-height,x+33,p[1]+345),gray(24+31*morning))
    V.rectangle((p[0]+188,p[1],p[0]+206,p[1]+345),'#414141')
    V.rectangle((p[0],p[1]+161,p[0]+407,p[1]+173),'#414141')
    if morning:
        poly(V,[(520,-141),(809,-141),(420,394),(90,394)],warm(morning*31))
    clock=v(283,-396)
    ball(V,clock,48,'#5a5a5a')
    ball(V,clock,44,'#191919')
    for k in range(12):
        ball(V,clock+unit(k*pi/6)*36,1.9,'#898989')
    tube(V,[clock,clock+unit(-1.2+morning*4.5)*29],3,'#eeeeee')
    tube(V,[clock,clock+unit(4.2+morning*4.9)*22],5,'#c3c3c3')
    h=artist(i)
    tube(V,[v(-70,258),v(111,258)],23,'#575757')
    tube(V,[v(-47,253),v(-47,-16)],15,'#575757')
    h.paint(V)
    for x in (-69,304):
        tube(V,[v(x,125),v(x,392)],13,'#858585')
    poly(V,[(-95,48),(361,48),(400,117),(-141,117)],'#777777')
    V.rectangle((-141,113,400,139),'#414141')
    close=pulse(i,22,37,112)
    height=1-close
    poly(V,[(39,49),(321,49),(348,107),(20,107)],'#b9b9b9')
    if close<.96:
        poly(V,[(39,49),(321,49),(348,107-65*close),(20,107-65*close)],'#bdbdbd')
        def ink_tip(frame):
            return artist(frame).hand()+v(35,40)
        end=ink_tip(0)
        points=[v(38,88)+v((end[0]-38)*k/42,11*sin(pi*k/42)+(end[1]-88)*k/42) for k in range(43)]
        points.extend(ink_tip(j)+v(0,1.6*sin(j*1.81)) for j in range(1,min(13,i+1)))
        points.extend(ink_tip(j) for j in range(113,min(133,i+1)))
        tube(V,points,3.3,'#424242')
        if i<22 or i>=111:
            tip=ink_tip(i)
            tube(V,[tip,h.hand()-v(20,25)],7,'#d1a46e')
            tube(V,[tip,tip+v(-5,-9)],4,'#383838')
            ball(V,h.hand(),10,W)
    if close>.07:
        poly(V,[(39,40-39*sin(close*pi)),(322,40-39*sin(close*pi)),(348,mix(9,105,close)),(20,mix(9,105,close))],'#505050')
        tube(V,[v(20,mix(9,105,close)),v(348,mix(9,105,close))],4,'#dadada')
        tube(V,[v(226,111),v(291,107)],6,'#b99060')
    wipe=pulse(i,74,81,90)
    if wipe:
        x=-122+(i-74)/16*1350
        d.rectangle((x-337*wipe,0,x+337*wipe,1920),'#090909')
    if i>=134:mark(d,'REST. RETURN.',275)


CANOPY_GOLD='#e9bb71'
LEFT_EAVE=v(-1655,714)
RIGHT_EAVE=v(1655,858)
RIDGE=v(-130,303)
BACK_RIDGE=v(487,-535)
RIGHT_BACK=v(1861,113)
LEFT_BACK=v(-981,-108)
CHILD_X=1340
CHILD_Y=1337


def tailor(i):
    reach=E((i-2)/17)
    tighten=E((i-19)/35)
    rest=E((i-56)/30)
    h=hero.seated(1129,920,1,True,0)
    h.scale=1.07
    h.arms=(
        hero.arm(h.shoulder,61,129),
        hero.arm(h.shoulder,40+28*reach-25*tighten-12*rest,91+37*reach-45*tighten-14*rest)
    )
    return h


STITCH=tailor(19).hand()+v(16,-10)


def seam(i):
    closure=E((i-19)/35)
    return closure,v(0,8*(1-closure))


def child(i):
    calm=E((i-112)/27)
    return hero.stance(CHILD_X,CHILD_Y,.8,.71-.49*calm,21-15*calm,
                       4-4*calm,25-28*calm,
                       (90-108*calm,181-161*calm),(110-102*calm,196-178*calm))


def outlet(i):
    t=E((i-54)/42)
    edge=v(1670,869)
    if i<97:
        return STITCH+v(14,5)+(edge-STITCH-v(14,5))*t+v(0,-23*sin(pi*t))
    a=i-97
    return edge+v(.76*a,1.09*a*a)


def rain_camera(i):
    aim=STITCH+v(-20,12)
    a=E((i-28)/34)
    aim+=v(30,15)*a
    b=E((i-55)/42)
    aim=aim*(1-b)+(outlet(min(i,97))+v(-42,2))*b
    c=E((i-87)/36)
    aim=aim*(1-c)+v(1445,1151)*c
    d=E((i-140)/42)
    aim=aim*(1-d)+v(30,758)*d
    q=E((i-181)/37)
    aim+=v(19,73)*q
    z=7.4*exp(-.84*E((i-51)/41)-.47*E((i-89)/35)-2.016*E((i-137)/44)+.052*q)
    return aim,z


@cache(1)
def rain_positions():
    rng=np.random.default_rng(429)
    result=[]
    for depth,num in enumerate((258,197,427)):
        for _ in range(num):
            result.append((rng.uniform(-2560,2630),rng.uniform(0,2980),depth,rng.uniform(.65,1.43)))
    return result


def downpour(d,V,i,fore):
    for x,y,depth,length in rain_positions():
        if (depth==2)!=fore:continue
        x-=i*(depth*.25+.4)
        y=(y+i*(19+7*depth))%2980-1000
        if fore and (-1720<x<1649 and y>360):continue
        if depth==0 and y>1350:continue
        v0=V.xy((x,y))
        v1=V.xy((x-5*length,y+(38+26*depth)*length))
        if not (-100<v0[0]<1170 and -260<v0[1]<1930):continue
        c=48+22*depth+25*length
        d.line(v0+v1,(round(c*.87),round(c*.92),round(c)),max(1,min(4,V.w(4*length))))


def tailoring(d,i):
    aim,z=rain_camera(i)
    V=View(d,z,540-z*aim[0],1002-z*aim[1])
    mode=E((i-126)/58)
    for j in range(35):
        x=(j-17)*153+71*sin(j*6.2)
        y=-254-((j*199)%492)
        w=61+(j*29)%104
        V.rectangle((x-w,y,x+w,1268),gray(13+j%4*4))
        for k in range(4):
            for l in range(5):
                if (j*71+k*31+l*41)%6<2:
                    V.rectangle((x-w+14+k*29,y+92+l*91,x-w+20+k*29,y+108+l*91),gray(35+j%5*7))
    V.rectangle((-4500,1147,4500,3850),'#1d2024')
    for j in range(24):
        y=1160+j*45+(j*j)*1.5
        V.line((-4450,y,4450,y),gray(48+j*.75),3)
    for j in range(-22,23):
        x=j*211
        V.line((x,1147,x*1.58,3850),'#333333',2)
    for j in range(220):
        x=(j*289.41)%5100-2550
        y=(i*21+j*512.63)%1850+1196
        if -1649<x<1649 and y<1550:continue
        u=(i+j*7)%21/21
        r=9+39*u
        if y>2250:r*=1.6
        V.ellipse((x-r,y-.22*r,x+r,y+.22*r),None,'#747d85',2)
    downpour(d,V,i,False)
    poly(V,[(-1510,982),(1511,996),(1712,1526),(-1655,1526)],'#2a2521')
    poly(V,[(-1510,963),(1511,983),(1669,1430),(-1610,1430)],'#211d1b')
    tube(V,[v(-1655,1526),v(1712,1526)],4,'#737277')
    for j in range(48):
        x=1760+(j%9)*92+48*sin(j)
        y=1007+(j*291)%1782
        tube(V,[v(x-16,y),v(x+27+(j%7)*9,y+1)],5,gray(65+j%4*12))
    for x in (-1610,1597):
        tube(V,[v(x,771+(x+1610)*.025),v(x,1530)],32,'#999999')
        tube(V,[v(x-57,1527),v(x+56,1527)],22,'#757575')
    tube(V,[v(-1650,714),v(1650,858)],15,'#525252')
    for j in range(5):
        for k in range(13):
            rng=np.random.default_rng(j*53+k*79+200)
            x=-1450+k*233+(j%2)*57+rng.uniform(-72,72)
            y=1035+j*111+rng.uniform(-41,41)
            if x>1124:continue
            s=.61+j*.085+rng.uniform(-.08,.12)
            if j<2:s*=.90
            u=E((i-115-(j*4+k*2))/33)
            fixed=(k+j*3)%5!=0
            h=hero.stance(x,y,s,.35+.13*sin(k)-.19*u,11+13*cos(j+k)-7*u,0,24-12*u,
                          (-13,28),(34,124) if fixed else (mix(49,6,u),mix(169,16,u)))
            h.facing=-1 if k%3==0 else 1
            xx,yy=V.xy((x,y-142*s))
            if -190<xx<1220 and -210<yy<2120:
                footprint(V,x,y+2,41+s*11)
                h.paint(V,gray(94+16*j+27*u+4*k%15),gray(58+9*j+17*u))
    little=child(i)
    footprint(V,CHILD_X,CHILD_Y+2,46)
    little.paint(V,gray(213+32*E((i-111)/38)), '#a1a1a1')
    neighbor=hero.stance(1157,1405,1.09,.39,6-12*E((i-120)/23),-2,12,
                         (-22,11),(22,112))
    footprint(V,1157,1407,53)
    neighbor.paint(V,'#cccccc','#777777')
    # The geometry behind the patch stays in place as the lens travels around the eave.
    poly(V,[LEFT_EAVE,LEFT_BACK,BACK_RIDGE,RIDGE],'#222222')
    for j in range(22):
        a=j/22
        b=(j+1)/22
        poly(V,[RIDGE*(1-a)+RIGHT_EAVE*a,RIDGE*(1-b)+RIGHT_EAVE*b,
                BACK_RIDGE*(1-b)+RIGHT_BACK*b,BACK_RIDGE*(1-a)+RIGHT_BACK*a],
             gray(46+27*a+8*sin(j*.74)))
    poly(V,[LEFT_EAVE,RIDGE,RIGHT_EAVE],'#323131')
    for j in range(9):
        p=LEFT_EAVE+(RIGHT_EAVE-LEFT_EAVE)*(j+1)/10
        q=p*.92+RIDGE*.08
        poly(V,[RIDGE,q,p],gray(45+j%3*3))
    for j in range(1,13):
        t=j/13
        p=LEFT_EAVE*(1-t)+RIGHT_EAVE*t
        q=RIDGE*(1-t)+BACK_RIDGE*t
        tube(V,[p,RIDGE*.62+p*.38+v(0,41),q],2.1,'#666666')
    edges=[LEFT_EAVE,LEFT_BACK,BACK_RIDGE,RIGHT_BACK,RIGHT_EAVE,RIDGE,LEFT_EAVE]
    tube(V,edges,5,'#969696')
    tube(V,[LEFT_EAVE,RIGHT_EAVE],8,'#a5a5a5')
    for j in range(24):
        r=np.random.default_rng(191+j)
        x=r.uniform(-1280,1350)
        y=max(480,395+abs(x)*.23)+r.uniform(40,110)
        if hypot(x-STITCH[0],y-STITCH[1])<105 or y>690+min(x,1440)*.043:continue
        a=r.uniform(22,50)
        poly(V,[(x-a,y-13),(x+a,y-7),(x+a-5,y+13),(x-a-4,y+9)],'#565656')
        V.line((x-a,y-11,x+a,y-6),'#a2a2a2',1)
    h=tailor(i)
    for x in (1118,1202):
        tube(V,[v(x,921),v(x,1210)],10,'#969696')
    tube(V,[v(1092,917),v(1227,917)],14,'#adadad')
    h.paint(V,'#ededed','#9b9b9b')
    p=h.hand()
    closed,gap=seam(i)
    a=STITCH+v(-24,-24)
    b=STITCH+v(65,13)
    poly(V,[a+v(-10,-7),b+v(16,-9),b+v(12,22)+gap,a+v(-10,16)],'#555555')
    tube(V,[a,b],3,'#bbbbbb')
    if i<54:
        tube(V,[STITCH-v(7,3),STITCH+v(49,9)+gap],6*(1-closed)+2,'#111111')
    for j in range(9):
        pos=STITCH+v(-18+j*8,-8+j*2.2)
        tube(V,[pos+v(0,-6),pos+v(3,8)+gap*.47],mix(1.25,5,mode),CANOPY_GOLD if j<6 or i>=19+j else M)
    if i<=78:
        needle=STITCH if i==19 else p+v(16,-10)
        tube(V,[p-v(2,-3),needle],2.7,'#ececec')
        tension=E((i-19)/35)
        line=[STITCH+v(41,10),STITCH+v(34,31*(1-tension)),p+v(15,-8)]
        tube(V,line,2.4,CANOPY_GOLD)
        ball(V,p,10,W)
    if i<51:
        for t in [-4,10,30]:
            f=i-t
            if 0<=f<=26 and t<29:
                q=STITCH+v(39+1.6*f,6+.76*f*f)
                tube(V,[q-v(0,10),q],4.8,'#dbe5ee')
                ball(V,q,3.1,'#e8ecee')
    if 54<=i<=120:
        q=outlet(i)
        tube(V,[q-v(8,0) if i<97 else q-v(0,min(45,9+2*(i-97))),q],mix(3,8,E((i-87)/11)),'#e7e9e9')
        ball(V,q,3.4,'#f3f4f4')
    if i>=105:
        t=(i-105)%19
        for m in range(7):
            q=v(1660+4*m+(m*2+t)*.6,868+((t+m*3)%19)**2*1.54)
            tube(V,[q-v(0,12+2*m),q],2.3,'#92989a')
    downpour(d,V,i,True)
    if i>=188:
        mark(d,'CARE MAKES SHELTER.',393,CANOPY_GOLD,57)


def image(k,i):
    im=sky(1).copy()
    d=ImageDraw.Draw(im)
    (scrap,pottery,pattern,pause,tailoring)[k](d,i)
    n=bounds[k+1]-bounds[k]
    fade=min(1,(i+1)/[1,14,14,14,8][k],(n-i-(k!=4))/[10,15,13,15,14][k])
    if fade<1:
        return im.point([int(x*fade) for x in range(256)]*3)
    return im


def qa():
    duration=int(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=duration_ts','-of','csv=p=0','full.flac']))
    assert duration==bounds[-1]*1470

    def check(pose, first):
        assert abs(hypot(*(pose.hip-pose.shoulder))-89)<1e-6
        assert abs(hypot(*(pose.head-pose.shoulder))-43.5)<1e-6
        assert np.array_equal(pose.origin,first.origin)
        for (e,w),(_,a),(_,f) in zip(pose.arms,pose.legs,first.legs):
            assert abs(hypot(*(e-pose.shoulder))-54)<1e-6
            assert abs(hypot(*(w-e))-54)<1e-6
            assert np.array_equal(a,f) and a[1]==-10

    for make,n in [(scrap_pose,203),(potter,197),(violin_pose,209),(artist,171),(tailor,234),(child,234)]:
        first=make(0)
        for i in range(n):
            check(make(i),first)
    assert abs(hypot(*(tailor(19).hand()-STITCH))-hypot(16,10))<1e-6
    assert seam(19)[0]==0 and seam(54)[0]==1
    for i in range(20,121):
        assert seam(i)[0]>=seam(i-1)[0]
        if i>54:
            assert outlet(i)[1]>=outlet(i-1)[1]
    assert outlet(113)[0]>RIGHT_EAVE[0]>CHILD_X
    assert rain_camera(181)[1]<rain_camera(113)[1]/7
    assert child(142).hand()[1]>child(112).hand()[1]+55
    print('Approved timing, arm lengths, planted feet, stitching and runoff passed')
