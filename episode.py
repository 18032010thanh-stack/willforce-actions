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



def camera(d, focus, z, y=1000):
    return View(d,z,540-z*focus[0],y-z*focus[1])


def oval(d,c,rx,ry,color,outline=None,w=1):
    d.ellipse((c[0]-rx,c[1]-ry,c[0]+rx,c[1]+ry),color,outline,w)


def ring(d,c,r,color,w=1):
    oval(d,c,r,r,None,color,w)


def shadow(d,p,width):
    for j in range(4):
        oval(d,p,width*(1-j*.11),width*.125*(1-j*.13),gray(16-3*j))


def draw_here(p, points):
    return [p+v(x,y) for x,y in points]


def map_pose(i):
    set_down=E(i/24)
    stroke=E((i-72)/27)+.17*pulse(i,109,114,140)-.79*E((i-141)/40)
    return hero.stance(-173,210,1.2,.21+.33*set_down,19+18*stroke,
                       1+7*stroke,31,(32,100),
                       (42+37*set_down+8*stroke,132-21*set_down-14*stroke))


DIAL_R=63
DIAL=map_pose(24).hand()+v(49,-32)
MAGNET=v(map_pose(109).hand()[0]+159,DIAL[1]-10)
STAR=DIAL+v(-173,-85)


def magnet_motion(i):
    u=E((i-114)/25)
    return MAGNET+v(174*u,-48*u)


def compass_tip_angle(i):
    before=atan2(*(MAGNET-DIAL)[::-1])
    north=atan2(*(STAR-DIAL)[::-1])
    u=E((i-111)/61)
    turn=(north-before+pi)%(2*pi)-pi
    delay=max(0,i-111)
    return before+turn*u + .40*exp(-.085*abs(i-24))*sin((i-24)*.47)+.22*sin(.31*delay)*sin(pi*u)


def compass(d,i):
    pan=E((i-45)/46)
    settle=E((i-118)/65)
    focus=(DIAL+v(-20,19))*(1-pan)+(MAGNET+v(12,15))*pan
    focus=focus*(1-settle)+(DIAL+v(-32,-17))*settle
    z=3.58-1.83*pan+.55*settle
    V=camera(d,focus,z,1008)
    V.rectangle((-820,-360,830,330),'#101010')
    poly(V,[(-445,-289),(482,-338),(653,157),(-472,269)],'#2d2c2a')
    tube(V,draw_here(v(0,0),[(-445,-289),(482,-338),(653,157),(-472,269),(-445,-289)]),2.7,'#73716d')
    for j in range(17):
        x=-445+j*59
        V.line((x,-300,x+6,194),'#41403e',.9)
    for j in range(8):
        y=-285+j*62
        V.line((-445,y+27,489,y-18),'#42413f',1)
    for k in range(18):
        offset = (k-8)*17
        pts=[v(x,57+61*sin(x/132)+.00075*x*x+offset) for x in range(-445,490,13)]
        tube(V,pts,.93,gray(76-2*abs(k-8)))
    axis=(STAR-DIAL)/hypot(*(STAR-DIAL))
    for s in range(7):
        p=DIAL+axis*(79+12*s)
        tube(V,[p,p+axis*6],2,'#98948c')
    poly(V,[STAR+unit(pi*j/4)*(19 if j%2==0 else 5) for j in range(8)],'#c5c3be')
    for j in range(10):
        p=STAR+v(-100+j*21,38)
        tube(V,[p,p+v(5,2)],1.8,'#62605b')

    h=map_pose(i)
    put=E(i/24)
    cen=DIAL+(h.hand()-map_pose(24).hand())*(1-put)
    rim=E((i-26)/31)*1.01
    shadow(V,cen+v(3,52),69)
    ball(V,cen,65,'#151515')
    for r,c in [(63,'#96938c'),(60,'#262626'),(55,'#6a6a68'),(52,'#121212')]:
        ball(V,cen,r,c)
    for j in range(48):
        a=j*pi/24+rim
        u=unit(a)
        tube(V,[cen+u*(39 if j%4==0 else 45),cen+u*49],1.6,'#c3beb2')
    label(V,*(cen+unit(-pi*.5+rim)*35),'N','#ddd5c7',12,0)
    a=compass_tip_angle(i)
    u=unit(a);p=unit(a+pi/2)
    poly(V,[cen+41*u,cen-7*p,cen-36*u,cen+7*p],'#898988')
    poly(V,[cen+41*u,cen-7*p,cen+7*p],G)
    ball(V,cen,5,'#f4e3bd')

    m=magnet_motion(i)
    shadow(V,m+v(55,22),102)
    left=m+v(0,-34)
    right=m+v(0,34)
    bend=[m+v(81+38*cos(a),38*sin(a)) for a in np.linspace(-pi/2,pi/2,40)]
    pts=[left]+bend+[right]
    # Both open tips point directly back toward the compass.
    tube(V,pts,25,'#141414')
    tube(V,[p-v(0,7) for p in pts],19,'#767775')
    tube(V,[left-v(0,7),left+v(25,-7)],19,'#c8c7c4')
    tube(V,[right-v(0,7),right+v(25,-7)],19,'#c8c7c4')
    tube(V,[p+v(0,1) for p in bend],3,'#bebebb')
    h.paint(V)
    if 92<=i<=147:
        grip=h.hand()
        attempt=E((i-92)/18)
        # A wooden straightedge extends the push without hiding the magnet.
        tip=magnet_motion(min(i,122))+v(-8,34)
        direction=mix(-.46,atan2(*(tip-grip)[::-1]),attempt)+.57*E((i-130)/17)
        length=hypot(*(MAGNET+v(-8,34)-map_pose(110).hand()))
        tip=grip+unit(direction)*length
        tube(V,[grip,tip],7,'#b1a48b')
        tube(V,[grip+v(0,-3),tip+v(0,-3)],1,'#eee1c4')
    if 10<i<61 or 92<=i<=147:
        ball(V,h.hand(),11,W)
    if i>=180:
        mark(d,'CLEAR THE NOISE.',319)


def fold_pose(i):
    place=pulse(i,0,18,63)+pulse(i,113,145,174)
    crease=pulse(i,61,82,109)
    high=E((i-110)/28)-E((i-153)/23)
    return hero.stance(-210,313,1.5,.19+.33*place,22+9*place,6*place,26,
                       (mix(22,70,crease),mix(23,114,crease)),
                       (46+21*place+25*crease,114-27*place+19*crease+60*high))


def fold_state(i):
    shape=E((i-62)/48)
    center=fold_pose(18).hand()+v(53,0)
    center[1]=0
    first_contact=center+v(0,52)
    park=center+v(-157,65)
    final_contact=center+v(0,-43)
    if i<=18:
        block=fold_pose(i).hand()+v(53,25)
    elif i<=61:
        p=E((i-30)/31)
        block=first_contact*(1-p)+park*p+v(0,sin(pi*p)*25)
    elif i<109:
        block=park
    else:
        p=E((i-109)/37)
        block=park*(1-p)+final_contact*p+v(0,sin(pi*p)*18)
    if i==18:
        block[1]=52
    return shape,center,block



def fold_contact(i):
    h=fold_pose(i)
    _,_,block=fold_state(i)
    grip=pulse(i,24,30,64)+pulse(i,103,109,154)
    if not grip:
        return h
    hold=pulse(i,24,30,32)+E((i-30)/2)-E((i-60)/4)
    if i>=103:
        hold=E((i-103)/6)-E((i-146)/8)
    target=h.hand()*(1-hold)+(block+v(-55,-25))*hold
    offset=(target-h.world(h.shoulder))/h.scale
    r=hypot(*offset)
    if r>107.8:
        offset*=107.8/r
        r=107.8
    bearing=atan2(offset[0],offset[1])
    delta=acos(r/108)
    h.arms=(h.arms[0],hero.arm(h.shoulder,degrees(bearing-delta),degrees(bearing+delta)))
    return h

def fold(d,i):
    q=E((i-47)/34)-E((i-103)/43)
    z=1.59+.39*q
    shape,center,block=fold_state(i)
    V=camera(d,v(center[0]-81+75*q,-48+25*q),z,1012)
    for j in range(14):
        V.line((-980,314+27*j,820,314+27*j),gray(39-j*2.3),1.5)
    a=center[0]-188
    b=center[0]+188
    h=fold_pose(i)
    def sheet(x,depth):
        fold_index=int(round(depth*8))
        height=(fold_index%2)*-43*shape
        sag=52*pulse(i,0,19,49)*sin(pi*(x-a)/(b-a))
        return v(x+depth*(105-25*q),height+sag-depth*(49-43*q))
    for x in (a,b):
        y=sheet(x,0)[1]
        shadow(V,v(x+33,313),87)
        poly(V,[(x-33,y),(x+35,y),(x+112,y-47),(x+46,y-47)],'#73736f')
        poly(V,[(x-27,y),(x+31,y),(x+31,313),(x-27,313)],'#343432')
        poly(V,[(x+31,y),(x+104,y-46),(x+104,259),(x+31,313)],'#212121')
        tube(V,[v(x-27,8),v(x-27,312)],2,'#686861')
    for j in reversed(range(8)):
        p0=j/8
        p1=(j+1)/8
        top=[sheet(x,p1) for x in np.linspace(a,b,26)]
        front=[sheet(x,p0) for x in np.linspace(a,b,26)]
        value=mix(214,205+27*(-1)**j,shape)
        poly(V,top+front[::-1],gray(value))
        tube(V,front,1.6,'#76766f')
    start=sheet(a+26,0)+v(0,-2)
    tube(V,[start,start+v(25,0)],5,'#50504d')
    # The side tray supports the block while both hands make the folds.
    V.rectangle((a-43,65,a+111,78),'#464644')
    tube(V,[v(a-43,65),v(a+111,65)],4,'#90908b')
    tube(V,[v(a+35,71),v(a+41,133),v(a+4,153)],5,'#61615e')
    mid=block
    shadow(V,v(mid[0]+13,max(13,block[1]+20)),63)
    x,y=mid
    poly(V,[(x-55,y-70),(x+53,y-70),(x+91,y-96),(x-16,y-96)],'#a8a9aa')
    poly(V,[(x+53,y-70),(x+91,y-96),(x+91,y-23),(x+53,y)],'#454748')
    V.rectangle((x-55,y-70,x+53,y),'#777877')
    V.rectangle((x-49,y-63,x+46,y-4),'#67686a')
    V.line((x-46,y-58,x-27,y-58),'#d9d9d7',3)
    h=fold_contact(i)
    h.paint(V)
    if i>=157:
        mark(d,'CHANGE THE SHAPE.',315)


def shutter_pose(i):
    a=pulse(i,0,15,62)
    return hero.stance(-175,340,1.25,.26+.29*a,22+8*a,0,33,(33,91),(49+23*a,106+15*a))


def stadium_ridge(width,height,offset=0):
    return [(x,height+width*(.55*cos(x*.008+offset)+.26*sin(x*.018-offset)+.12*cos(x*.06)+.07*sin(x*.14))) for x in range(-12,1100,5)]


@cache(1)
def stars():
    rng=np.random.default_rng(817)
    return rng.uniform(.07,5.37,252), rng.uniform(27,1250,252), rng.uniform(.11,1,252)


def arc_field(d,progress,pos):
    turn=E(progress)*.88
    bases,radii,brights=stars()
    for idx,(a,r,b) in enumerate(zip(bases,radii,brights)):
        # The first visible star is brighter and remains in view through the exposure.
        if idx==0:
            a,r,b=.51,590,1.24
        points=[pos+r*unit(a+u) for u in np.linspace(0,turn,max(2,int(turn*r/11)))]
        if b>.34 and turn>.008:
            for n in range(6):
                j1=round(n*(len(points)-1)/6)
                j2=round((n+1)*(len(points)-1)/6)
                if j2>j1:
                    c=45+119*b*(.28+.72*(n/5)**.56)
                    tube(d,points[j1:j2+1],1.05+2.5*b,gray(c))
        dot=points[-1]
        if idx==0:
            ball(d,dot,9,warm(69))
            ball(d,dot,4.7,'#f7ddad')
        else:
            ball(d,dot,1.1+2.5*b,gray(58+145*b))
    ball(d,pos,4.2,'#fffff1')
    for j in range(4):
        tube(d,[pos+unit(pi*j/2)*7,pos+unit(pi*j/2)*15],1.6,'#93918a')


def exposure(d,i):
    u=E((i-24)/62)
    horizon=v(545,654)
    arc_field(d,E((i-46)/117)*1.0,horizon)
    for j,fill in enumerate(['#0e0e12','#151518','#262527']):
        ridge=stadium_ridge(123+22*j,1260+j*118,1.2+j*1.2)
        poly(d,ridge+[(1100,1920),(-12,1920)],fill)
        if j==1:
            tube(d,ridge,2,'#45434a')
            for k in range(8):
                x=k*153-59
                poly(d,[(x,1418),(x+56,1314-26*sin(k)),(x+133,1447),(x+54,1370)],'#49484d')
    if i<89:
        h=shutter_pose(i)
        p=shutter_pose(15).hand()+v(43,16)
        z=1.89+8.7*u
        V=camera(d,(p-v(104,10))*(1-u)+(p+v(68,-5))*u,z,960)
        poly(V,[(-700,359),(566,290),(1182,620),(-811,1220)],'#1f1f21')
        shadow(V,p+v(8,335),151)
        for o in (v(-95,335),v(83,335),v(28,281)):
            tube(V,[p+v(0,25),p+o],9,'#909093')
        V.rounded_rectangle((p[0]-72,p[1]-50,p[0]+71,p[1]+50),14,'#515154','#a8a8a8',4)
        V.rounded_rectangle((p[0]-45,p[1]-61,p[0]-9,p[1]-39),4,'#b3b3b3')
        V.rounded_rectangle((p[0]+23,p[1]-31,p[0]+99,p[1]+32),8,'#222225','#858489',3)
        for Rx,Ry,C in ((40,51,'#929195'),(35,45,'#414144'),(28,42,'#141416'),(23,37,'#09090a')):
            oval(V,p+v(84,0),Rx,Ry,C)
        for x,y,r in [(79,-13,3),(84,-4,1),(89,8,2)]:
            ball(V,p+v(x,y),r,'#dfd2c3')
        h.paint(V)
        if i>=53:
            q=V.xy(p+v(84,0))
            r=(17+68*E((i-53)/36))*z
            overlay=Image.new('L',(1080,1920))
            ImageDraw.Draw(overlay).ellipse((q[0]-r,q[1]-r,q[0]+r,q[1]+r),fill=255)
            sky_plate=Image.new('RGB',(1080,1920),'#020202')
            sd=ImageDraw.Draw(sky_plate)
            arc_field(sd,E((i-46)/117),horizon)
            ridge=stadium_ridge(123,1260,1.2)
            poly(sd,ridge+[(1100,1920),(-12,1920)],'#0e0e12')
            d._image.paste(sky_plate,(0,0),overlay)
    if i>=166:
        mark(d,'LOOK BACK FARTHER.',324)


def award_pose(i):
    raise_hand=E((i-118)/63)
    relax=E((i-190)/25)
    bow=E((i-191)/22)
    return hero.stance(-79,0,1.4,.22+.17*bow,7+16*raise_hand+15*bow,
                       4+12*raise_hand,8+54*bow,
                       (-23-21*bow,19+12*bow),
                       (54+11*raise_hand-56*relax,131-75*raise_hand-33*relax))


HOOK=award_pose(181).hand()+v(8,-4)
CHAIR_WIDTH=172
CHAIR_FOOT=v(HOOK[0]-102,0)
TRACK_MARK=-216
RUNNER_X=-432


def first_pose(i):
    prep=E(i/14)
    look=E((i-133)/20)
    hip=v(-12,-140+44*prep)
    lean=24+74*prep-33*look
    shoulder=hip-89*hero.axis(-lean)
    head=shoulder-43.5*hero.axis(-min(107,57+43*prep-92*look))
    legs=((v(-60,-83+17*prep),v(-101,-10)),(v(53,-89+24*prep),v(30,-10)))
    arms=(hero.arm(shoulder,41,12),hero.arm(shoulder,64-11*prep,14-3*look))
    return hero.Hero(v(RUNNER_X,0),1.43,1,hip,shoulder,head,legs,arms)


def observer(i):
    clap=pulse(i,114,132,144)
    again=.87*pulse(i,144,152,162)
    meet=clap+again
    # Offset the elbow angles so the hands travel on separate arcs.
    h=hero.seated(HOOK[0]-64,0,-1,True,0)
    h.scale=1.0
    h.arms=(hero.arm(h.shoulder,50,125),hero.arm(h.shoulder,22+28*meet,81+44*meet))
    return h


def old_chair(d):
    x,y=HOOK
    seat=-116
    tube(d,[v(x-17,-13),v(x-105,seat),v(x-118,seat)],11,'#696966')
    tube(d,[v(x-111,-10),v(x-87,-90),v(x-46,seat),v(x+3,y+17)],12,'#aca9a1')
    tube(d,[v(x-18,-6),v(x-77,seat),v(x+1,seat-15)],10,'#8e8c85')
    ball(d,v(x-73,-71),7,'#cecbc2')
    poly(d,draw_here(v(x,seat),[(-158,1),(-38,-12),(8,-5),(-20,9),(-155,13)]),'#66615a')
    tube(d,[v(x-153,seat+7),v(x-42,seat+7),v(x+1,seat-5)],8,'#a19e94')
    outline=[v(x-19,y-10),v(x-6,y-10),v(x+1,y),v(x+8,y),
             v(x-13,y+74),v(x-47,y+79),v(x-24,y+12)]
    poly(d,outline,'#a9a49a')
    poly(d,draw_here(v(x,y),[(-23,9),(-1,6),(-21,64),(-41,70)]),'#6f6d66')
    tube(d,[v(x-22,y+7),v(x-37,y+51)],2,'#cac6bb')
    tube(d,[v(x-15,y-10),v(x-6,y-10),v(x+1,y)],2,'#d6d3cb')
    tube(d,[v(x-106,-39),v(x-72,-85)],8,'#ded9cf')
    for s,h in ((-109,-10),(-17,-11)):
        tube(d,[v(x+s-8,h),v(x+s+13,h)],8,'#9a968b')


def stadium_view(d,activity,pan,z):
    # A raked bowl. The light rails keep the curvature legible even in the dim flashback.
    base=460 if activity>.3 else 428
    drift=-pan*.29
    for k in range(26):
        x=(k-12)*79+drift
        h=276+67*cos(k*.37)
        poly(d,[(x,base+21),(x+8,base-h),(x+51,base-h-18),(x+62,base+22)],
             gray(11+13*activity+7*cos(k*.27)**2))
    for tier in reversed(range(3)):
        t=base+165*tier
        dx=drift-tier*19
        curve=[v(x,t+129*(1-((x-dx-540)/805)**2)) for x in range(-15,1101,14)]
        poly(d,curve+[p+v(0,146) for p in curve[::-1]],gray(12+tier*6+12*activity))
        tube(d,curve,4,gray(43+tier*8+37*activity))
        for row in range(5):
            for col in range(43):
                x=-23+col*27.5+dx*.16+6*sin(tier+row*.72+col)
                y=t+135*(1-((x-dx-540)/805)**2)+22+row*25
                if y<250:continue
                r=17+16*activity
                w=13+tier*2
                poly(d,[(x-w/2,y),(x+w/2,y-1),(x+w/2+3,y+12),(x-w/2-3,y+13)],gray(r))
                if activity:
                    rng=(col*29+row*17+tier*19)%31
                    value=(40+rng*2.7)*activity
                    body=hero.stance(x,y+17,.056+tier*.006,.2,8,0,0,
                                     (36,125) if rng%3 else (130,146),(15+rng%5*12,50+rng%4*34))
                    body.paint(d,gray(value),gray(value*.66))
        tube(d,[p+v(0,149) for p in curve],5,gray(34+15*activity))
    for tier in range(2):
        for j in range(8):
            x=18+j*148+drift*.42+14*tier
            y=560+tier*167-60*((x-540)/600)**2
            tube(d,[v(x-13,y+16),v(x+21,y+16)],3,gray(34+29*activity))
            if activity>.7:
                ball(d,v(x+10,y-7),4,'#555550')
    for j,x in enumerate([58+drift*.4,570+drift*.34,1030+drift*.21]):
        y=405-67*(j%2)
        if activity>.3:
            for r in range(8,0,-1):
                oval(d,v(x,y),r*27,r*11,gray(10+activity*(8-r)*8))
            for k in range(5):
                oval(d,v(x-38+k*19,y),9,4,gray(68+activity*116))
        else:
            tube(d,[v(x-27,y),v(x+31,y)],5,'#232323')


def field(d,V,active):
    y=V.xy((0,0))[1]
    top=min(mix(905,925,active),y-29)
    d.rectangle((0,top,1080,1920),gray(16+15*active))
    d.rectangle((0,top,1080,top+18),gray(32+26*active))
    for j in range(9):
        c=gray(33+22*active+j)
        V.line((-2400,-38+j**1.47*34,3300,-25+j**1.47*39),c,2.6)
    for j in range(5):
        x=TRACK_MARK+(j-2)*481
        V.line((x,-31,x-105,853),gray(72+24*active),3.6)
    y=142
    for j in range(10):
        p=TRACK_MARK-17+j*59
        V.line((p,y,p+31,y+1),'#4a4a4a',3)


def railing(d,V,x0,span,y0,shade):
    # The dark edge in front of the practice seat naturally crosses the lens during the pan.
    for j in range(4):
        x=x0+j*span/3
        tube(V,[v(x,18),v(x,y0)],11,gray(shade))
        tube(V,[v(x-9,18),v(x+11,18)],4,gray(shade+10))
    tube(V,[v(x0,y0),v(x0+span,y0)],9,gray(shade+12))


def spectator(d,i):
    reveal=E((i-34)/78)
    wide=E((i-119)/35)
    focus=v(-356+520*reveal-266*wide,-104+12*wide)
    z=2.35-1.34*wide-.22*reveal
    V=camera(d,focus,z,1125)
    stadium_view(d,0,focus[0],z)
    field(d,V,0)
    V.line((TRACK_MARK,-25,TRACK_MARK-86,485),'#9a9a95',9)
    h=first_pose(i)
    for x in (RUNNER_X,CHAIR_FOOT[0]):
        shadow(V,v(x,1),115)
    railing(d,V,-630,975,-255,52)
    old_chair(V)
    s=observer(i)
    s.paint(V,'#dfddda','#8d8b89')
    h.paint(V)
    if 129<=i<=140:
        a=(i-129)/11
        p=s.hand()
        for k in range(3):
            angle=2.67+k*.67
            tube(V,[p+unit(angle)*(17+7*a),p+unit(angle)*(24+11*a)],max(1,2-a),'#b8b5ac')
    curtain=1-E((i-63)/49)
    if curtain>0:
        x=V.xy((0,0))[0]+28+(1-curtain)*525
        right=max(0,min(1080,x+max(24,164*curtain)))
        left=max(0,min(1080,x))
        if left<right:
            d.rectangle((left,328,right,1496),'#171716')
            d.line((left+3,330,left+3,1493),'#3d3d3a',4)


def medal_anchor(i):
    h=award_pose(i)
    return h.hand()+v(8,-4) if i<181 else HOOK


def medal_position(i):
    p=medal_anchor(i)
    # Scale the horizontal excursion down as the ribbon loads against the chair.
    u=max(0,i-181)
    phase=sin(.135*i) if i<181 else sin(.135*181+.29*u)*exp(-.052*u)
    dx=34+13*phase
    dy=sqrt(117**2-dx**2)
    return p+v(dx,dy)


def medal(d,i):
    p=medal_anchor(i)
    c=medal_position(i)
    bend=v(-18,14)*(1-E((i-165)/16))
    tube(d,[c+v(-9,-18),p+v(-11,9)+bend,p-v(5,2),p+v(8,2),c+v(10,-18)],6,'#64605a')
    tube(d,[c+v(-8,-19),p+v(-9,7)+bend,p-v(5,3)],2,'#bab4a8')
    tube(d,[p+v(7,1),c+v(11,-17)],2,'#b2aba2')
    oval(d,c-v(0,23),10,7,'#aa8050')
    f=1-.19*sin(i*.175)**2*(1-.57*E((i-181)/28))
    oval(d,c,26*f,26,'#846032')
    oval(d,c+v(1,-2),23*f,23,'#f5c67c')
    oval(d,c+v(1,-2),19*f,19,'#bd893e')
    oval(d,c+v(1,-2),16*f,16,'#c99950')
    for j in range(25):
        a=j*2*pi/25
        ball(d,c+v(18.6*f*cos(a),18.6*sin(a)-2),.92,'#ffda90')
    poly(d,[c+v((7 if j%2==0 else 3.2)*f*cos(j*pi/5-pi/2),(7 if j%2==0 else 3.2)*sin(j*pi/5-pi/2)-3) for j in range(10)],'#ffe7b0')


def award_camera(i):
    pull=E((i-12)/43)
    tuck=E((i-63)/55)
    intimate=E((i-113)/63)
    h=award_pose(0)
    start=(h.hand()+v(23,49))*(1-pull)+v(-120,-179)*pull
    start=(1-tuck)*start+tuck*v(HOOK[0]-61,-115)
    start+=v(14,6)*intimate
    z=exp(mix(log(4.75),log(1.18),pull)+log(1.85)*intimate)
    return start,z


def tribute(d,i):
    focus,z=award_camera(i)
    V=camera(d,focus,z,1121)
    scale_down=E((i-104)/85)
    widen=E((i-19)/35)
    activity=.91*widen-.41*scale_down
    stadium_view(d,max(0,activity),focus[0],z)
    activity_dark=E((i-108)/67)
    if activity_dark:
        rim=d._image
        shade=Image.new('L',(1,1920))
        shade.putdata([round(72*activity_dark*(1-E((y-695)/382))) for y in range(1920)])
        rim.paste('#080808',(0,0,1080,1920),shade.resize((1080,1920)))
    field(d,V,.86-.37*scale_down)
    V.line((TRACK_MARK,-25,TRACK_MARK-86,485),'#a5a29a',9)
    pan=E((i-65)/56)
    # Podium steps stay on the same side of the track during the whole shot.
    X=-850; Y=41
    for j in range(3):
        left=X+j*242
        top=Y+61*abs(j-1)-214
        poly(V,[(left,top),(left+241,top),(left+299,top-41),(left+58,top-41)],'#777473')
        V.rectangle((left,top,left+241,Y),'#363535')
        V.line((left,top+4,left+241,top+4),'#b4b1aa',3)
    label(V,X+362,-103,'1','#a8a097',52)
    railing(d,V,-630,975,-255,52)
    for j in range(13,0,-1):
        r=j/13
        level=34+30*scale_down*(1-r)
        oval(V,v(24,3),45+268*r,12+38*r,warm(level*1.16))
    shadow(V,v(-81,1),107)
    shadow(V,CHAIR_FOOT+v(34,1),105)
    old_chair(V)
    h=award_pose(i)
    # A nearby railing stanchion clears the sheet as the camera moves past the podium.
    cover=1-pan
    if cover>0:
        edge=V.xy((HOOK[0]-CHAIR_WIDTH-10,-190))[0]+665*(1-cover)
        x=max(-200,min(1500,edge))
        y=763-144*E((i-14)/24)
        d.polygon([(x,y),(1120,y-45),(1120,1923),(x+73,1923)],'#191919')
        d.line((x,y,1120,y-45),'#888683',5)
        d.line((x+3,y+4,x+73,1923),'#494744',7)
    h.paint(V)
    medal(V,i)
    if i<=190:
        ball(V,h.hand(),12,W)
    if i>=195:
        shade=E((i-194)/7)
        mark(d,'FOR THE ONE WHO STAYED.',323,warm(110+128*shade),42)


def image(k,i):
    im=sky(1).copy()
    d=ImageDraw.Draw(im)
    (compass,fold,exposure,spectator,tribute)[k](d,i)
    n=bounds[k+1]-bounds[k]
    fade=min(1,(i+1)/[1,14,14,14,8][k],(n-i-(k!=4))/[10,15,13,15,14][k])
    return im if fade>=1 else im.point([int(x*fade) for x in range(256)]*3)


def qa():
    duration=int(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=duration_ts','-of','csv=p=0','full.flac']))
    assert duration==bounds[-1]*1470
    for make,n in [(map_pose,203),(fold_contact,197),(shutter_pose,209),(first_pose,171),(observer,171),(award_pose,234)]:
        first=make(0)
        for i in range(n):
            pose=make(i)
            assert abs(hypot(*(pose.hip-pose.shoulder))-89)<1e-6
            assert abs(hypot(*(pose.head-pose.shoulder))-43.5)<1e-6
            assert np.array_equal(pose.origin,first.origin)
            for (e,w),(_,a),(_,f) in zip(pose.arms,pose.legs,first.legs):
                assert abs(hypot(*(e-pose.shoulder))-54)<1e-6
                assert abs(hypot(*(w-e))-54)<1e-6
                assert np.array_equal(a,f) and a[1]==-10
    assert hypot(*(observer(132).hand()-observer(132).hand(0)))<1e-6
    assert abs(first_pose(14).hand()[1])<14 and abs(first_pose(14).hand()[0]-TRACK_MARK)<40
    assert hypot(*(medal_anchor(180)-HOOK))<1
    assert np.array_equal(medal_anchor(195),medal_anchor(181))
    for i in range(234):
        assert abs(hypot(*(medal_position(i)-medal_anchor(i)))-117)<1e-6
    assert hypot(*(magnet_motion(144)-DIAL))>hypot(*(magnet_motion(109)-DIAL))+150
    assert abs(sin(compass_tip_angle(180)-atan2(*(STAR-DIAL)[::-1])))<.02
    for i in [32,47,58,112,126,144]:
        assert hypot(*(fold_contact(i).hand()-(fold_state(i)[2]+v(-55,-25))))<2
    for i in [18,146,157]:
        sh,p,b=fold_state(i)
        assert abs(b[0]-p[0])<16
        assert abs(b[1]-(52 if i==18 else -43))<1
    print('Approved timing, rig, clap, starting hand, paper load and medal contact passed')
