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
def beam(i):
    u=E((i-85)/48)
    a=31*cos(.112*i)*(1-u)
    h=hero.stance(207,1350,1.94,.25+.1*cos(i*.11),6,0,12-a*.48,(-27,8),(44+13*u,119+a*.55))
    return h,hero.axis(90+a),.52-.46*u
def light(d,i):
    h,b,w=beam(i);p=h.hand();q=p+62*b;n=v(-b[1],b[0])
    floor(d,1350)
    for j in range(5):
        r=20-j*3
        poly(d,[q-r*n,q+r*n,q+1150*b+n*(r+w*1150*(1-.12*j)),q+1150*b-n*(r+w*1150*(1-.12*j))],['#181715','#24221d','#302c24','#393426','#453e30'][j])
    h.paint(d)
    tube(d,[p-39*b,p+42*b],29,M)
    poly(d,[p+22*b-14*n,q-27*n,q+27*n,p+22*b+14*n],W)
    tube(d,[q-23*n,q+23*n],8,G);ball(d,p,19,W)
    H,B,_=beam(153)
    center=v(819,H.hand()[1])
    u=E((i-98)/35)
    for j,r in enumerate([149,139,105,95,61,51,28]):
        ball(d,center,r,(G if j==6 else (int(44+192*u),)*3) if j%2==0 else '#121212')
    if 133<=i<151:rays(d,center,151,(i-133)/18)
    title(d,'EVERYWHERE' if i<100 else 'ONE TARGET')
def level(i,j):
    return min(156,max(0,i-19))*(3.25 if j else .51)
def tanks(d,i):
    blue='#66bce1'
    for j,x in enumerate([296,764]):
        l=x-151;r=x+151
        tube(d,[v(x-97,515),v(x,515),v(x,570)],42,M)
        tube(d,[v(x-23,570),v(x+23,570)],14,W)
        start=570+max(0,i-175)**2*2
        end=min(1330-level(i,j),570+2*i*i)
        if start<end:
            tube(d,[v(x,start),v(x,end)],24,blue)
            for k in range(4):
                y=570+((i*31+k*198)%790)
                if start<y<end:ball(d,v(x,y),5,W)
        if i>=20:
            y=1330-level(i,j)
            d.rectangle((l,y,r,1330),'#23485d')
            tube(d,[v(l+m*15.1,y+min(5,level(i,j)/2)*sin(m*.8+i*.32)) for m in range(21)],6,blue)
            if i<194:
                for k in range(7):
                    t=(i+k*7)%15/15
                    ball(d,v(x+(-1)**k*92*t,y-182*t*(1-t)),6*(1-t)+2,blue)
        tube(d,[v(l,757),v(l,1330),v(r,1330),v(r,757)],12,W)
        for k in range(5):d.line((l,1230-100*k,l+34,1230-100*k),W,5)
        if not j and i>=20:
            d.rectangle((x-26,1323,x+26,1338),K)
            tube(d,[v(x,1324),v(x,min(1500,1324+(i-20)**2))],21,blue)
            if i>=34:
                w=min(187,(i-34)*2)
                d.ellipse((x-w,1496-w*.09,x+w,1496+w*.09),'#326886')
            if i>80:
                for a in [-1,1]:
                    t=(i%32)/32
                    tube(d,[v(x+a*(115-30*t),1410),v(x+a*(60-30*t),1410)],6,G)
                    tube(d,[v(x+a*(80-30*t),1390),v(x+a*(60-30*t),1410),v(x+a*(80-30*t),1430)],6,G)
    title(d,'SAME EFFORT' if i<91 else 'FIX THE LEAK')
hits=[36,83,139]
def hammer(i):
    u=sum(pulse(i,t-14,t,t+25) for t in hits)
    a=sum(pulse(i,t-34,t-14,t) for t in hits)
    h=hero.stance(257,1350,1.88,.28+.55*u,4+17*u-10*a,9*u-6*a,14+9*u,(-21-45*u,10-37*u),(30+42*u-12*a,118-23*u+22*a))
    b=hero.axis(161-51*u+10*a)
    return h,b,h.hand()+195*b
def face(i):
    h,b,p=hammer(i)
    return p[0]+39*b[0]-63*b[1]
wall=face(36)
def smash(d,i):
    h,b,p=hammer(i);n=v(-b[1],b[0])
    u=E((i-139)/34)
    floor(d,1350)
    if u:
        for r in range(10,0,-1):ball(d,v(862,1255-314*u),r*42,(21+7*(10-r),18+5*(10-r),11+2*(10-r)))
        ball(d,v(862,1255-314*u),105,G)
        d.rectangle((0,390,wall-1,1349),'#020202')
        for j,c in enumerate(['#473522','#211d17','#101010']):
            poly(d,[v(wall,1350)]+[v(wall+x,1090+68*j+65*sin(x*.014+j*2)) for x in range(0,601,15)]+[v(1300,1350)],c)
    for j in range(9):
        y=1350-100*j+1000*u
        if y>=1350:continue
        for x in [wall,wall+181 if j%2 else wall+298]:
            d.rounded_rectangle((x,y-98,x+(178 if j%2 else 295) if x==wall else 1200,y-3),7,'#303030','#666666',3)
    for j,t in enumerate(hits):
        if i<t:continue
        for k in [-1,1]:
            x,y=wall,hammer(t)[2][1]+1000*u
            pts=[v(x,y)]
            for m in range(1,10):
                f=min(1,(i-t+1)*1.35/m)
                pts.append(v(x+(m*(15+8*j)+17*sin(4*m))*f,y+k*(m*(12+10*j)+25*cos(4*m+j))*f))
            tube(d,pts,7,G if i-t<5 else K)
        if i-t<16:
            f=(i-t)/16
            for m in range(11):
                ball(d,v(wall-12-(50+11*m)*f,hammer(t)[2][1]+(m-7)*44*f+170*f*f),3+7*(1-f),G if m%2 else W)
    floor(d,1350)
    h.paint(d);tube(d,[p-246*b,p],20,'#bbbbbb')
    poly(d,[p+s*39*b+r*63*n for s,r in [(-1,-1),(1,-1),(1,1),(-1,1)]],W)
    tube(d,[p-42*n,p+42*n],41,'#888888');ball(d,h.hand(),19,W)
    title(d,'STILL STUCK?' if i<93 else 'ONE MORE HIT' if i<149 else 'BREAKTHROUGH')
def days(d,i):
    d.rounded_rectangle((120,598,960,1310),38,'#121212',W,8)
    d.line((120,747,960,747),W,7)
    for x in [224,856]:tube(d,[v(x,555),v(x,642)],27,W)
    label(d,540,678,'DAILY HABIT',W,44,6)
    for j in range(28):
        x=207+111*(j%7);y=838+125*(j//7)
        t=i-(6+j*5 if j<10 else 82+(j-10)*3)
        c=G if j==9 else W
        d.rounded_rectangle((x-46,y-46,x+46,y+46),16,'#212121',c if t>=0 else '#494949',4)
        if t<0:label(d,x,y,str(j+1),'#929292',30)
        elif j==9:
            for a in [-1,1]:tube(d,[v(x-22,y-22*a),v(x+22,y+22*a)],11,G)
            if t<16:rays(d,v(x,y),45,t/16,8)
        else:
            u=E(t/2);w=E((t-2)/2)
            tube(d,[v(x-26,y),v(x-26+18*u,y+19*u),v(x-26+18*u+37*w,y+19*u-42*w)],11,W)
    title(d,'ON A ROLL' if i<51 else 'MISSED A DAY?' if i<85 else 'SHOW UP AGAIN')
def lift(u,s=1.57):
    h=hero.stance(0,0,s,.14+.38*u,2+15*u,5*u,-10+16*u,(-26,4),(76-18*u,146-36*u))
    b=hero.axis(177-42*u)
    return h,b,h.hand()+97*s*b
gap=lift(1)[2][0]+14
def pair(i,j):
    h,b,p=lift(pulse(i,9,58,101))
    h.facing=1-2*j;h.origin=v(540-h.facing*gap,1350)
    return h,b*v(h.facing,1),h.world(p/h.scale)
def fire(d,h,b,p,i,on,small=False):
    s=h.scale;n=v(-b[1],b[0])
    if on:
        for r,c in [(81,'#171209'),(59,'#38260d'),(38,'#79521f')]:
            ball(d,p-v(0,18*s),r*s,c)
    h.paint(d)
    tube(d,[p-125*s*b,p],max(1,11*s),M)
    poly(d,[p+s*(a*b+k*n) for a,k in [(-33,-8),(-33,8),(0,17),(0,-17)]],W)
    ball(d,h.hand(),10*s,W)
    if on:
        if small:ball(d,p-v(0,22*s),30*s,G)
        for r,c in [(17,G),(9,'#fff2be')]:
            q=p-v(0,r*.65*s)
            ball(d,q,r*s,c)
            poly(d,[q-r*s*v(1,0),q+s*v(4*sin(i*.29),-r*2),q+s*v(9*sin(i*.35),-r*(3+.4*sin(.41*i))),q+r*s*v(1,0)],c)
def crowd(d,i):
    for j in reversed(range(5)):
        for k in range(-6,7):
            t=i-96-j*11-abs(k)*7
            h,b,p=lift(1-E((t+12)/19),1.18)
            h.facing=1 if k<=0 else -1
            h.origin=v(540+k*386+(j%2)*66,949-512*j)
            fire(d,h,b*v(h.facing,1),h.world(p/h.scale),i+k+j,t>=0,True)
    for j in range(5):
        y=949-512*j
        d.line((-2400,y,3500,y),'#444444',4)
@cache(1)
def shade():
    a=Image.new('L',(1,1920))
    a.putdata([int(255*E((y-421)/191)) for y in range(1920)])
    return a.resize((1080,1920))
def image(k,i):
    im=sky(1).copy();d=ImageDraw.Draw(im)
    if k==0:light(d,i)
    elif k==1:tanks(d,i)
    elif k==2:smash(d,i)
    elif k==3:days(d,i)
    else:
        t=E((i-83)/101);z=1.19-.98*t
        view=View(d,z,540-z*540,1400-z*1350-92*t)
        if i>83:
            crowd(view,i)
            alpha=E((i-83)/37)
            mask=shade() if alpha==1 else shade().point([round(x*alpha) for x in range(256)])
            im=Image.composite(im,sky(1),mask)
            d=ImageDraw.Draw(im);view.d=d
        floor(view,1350,-2300,3500)
        for j in range(2):fire(view,*pair(i,j),i,j==0 or i>=58)
        title(d,'ONE FLAME' if i<58 else 'PASS IT ON' if i<165 else 'ONE FLAME. MANY LIGHTS.')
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
        h,b,w=beam(i);check(h)
        assert h.hand()[0]+64<819-149
        if i>=133:assert abs(b[1])<1e-6 and w<.061
    for i in range(197):
        assert 0<=level(i,0)<=level(i,1)<560
        assert (level(i,0)>0)==(570+2*i*i>=1330)
    for i in range(209):
        h,b,p=hammer(i);check(h)
        assert face(i)<=wall+1e-6 and (abs(face(i)-wall)<1e-5)==(i in hits)
        assert hypot(*(p-h.world(h.head)))>120
        assert abs(hypot(*(p-h.hand()))-195)<1e-6
    assert 51+16<82 and 82+17*3+4<171-15
    for i in range(234):
        a,b,p=pair(i,0);c,e,q=pair(i,1)
        check(a);check(c)
        assert abs(hypot(*(p-a.hand()))-97*a.scale)<1e-6
        assert q[0]-p[0]>=28-1e-5 and (abs(q[0]-p[0]-28)<1e-5)==(i==58)
        h,b,p=lift(1-E(i/19),1.18)
        check(h)
        assert p[0]+21<386-70 and -p[1]+65<512
