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
    hits=[13,39,62,85,107,126,151]
    cap(d,'SELF-DOUBT' if i<151 else 'SHOW UP ANYWAY')
    floor(d,1340)
    j=min(hits,key=lambda h:abs(h-i))
    u=pulse(i,j-6,j,j+8)
    prep=pulse(i,j-11,j-6,j)
    z=sum((1.65 if h==151 else 1)*max(0,sin((i-h)*pi/17))*exp(-(i-h)*.043) for h in hits if 0<=i-h<17)
    x=694+88*z
    for a in [-64,64]:
        tube(d,[(694,490),(x+a,692)],9,M)
    tube(d,[(614,453),(774,453)],11,M)
    tube(d,[(694,453),(694,489)],8,M)
    ball(d,(694,489),16,M)
    d.rounded_rectangle((x-104,675,x+104,1160),56,'#242424','#bcbcbc',5)
    for a in [698,1108]:d.rounded_rectangle((x-93,a,x+93,a+28),12,'#555555')
    for a in range(750,1090,19):d.line((x+78,a,x+78,a+9),M,3)
    label(d,x,922,'DOUBT','#bebebe' if i<151 else '#494949',37)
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
    cap(d,'NO RESULTS?' if i<83 else 'GROWTH STARTS BELOW')
    floor(d,1020)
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
    for a in [-1,0,1]:grow(v(540,1084),a,107,14,i-16-abs(a)*11,6)
    g=E((i-76)/76)
    stem=lambda t:v(540+26*sin(t*5)*g,1084-t*467)
    if g:tube(d,[stem(t) for t in np.linspace(0,g,50)],15,W)
    for j in range(5):
        t=.27+j*.165
        f=E((g-t)*6)
        if f:
            p=stem(t)
            side=(-1)**j
            e=v(side*(180-13*j),-98)*f
            poly(d,[p+e*u+v(28*side,48)*sin(pi*u)*s*f for s in [1,-1] for u in np.linspace((1-s)/2,(1+s)/2,26)],W)
            tube(d,[p,p+e*.8],4,'#555555')
    d.ellipse((498,1064,582,1108),'#888888',W,3)
    if i>145:
        r=E((i-145)/24)
        p=stem(1)
        for a in range(10):ball(d,p+rot(a*pi/5)*50*r,24*r,W)
        ball(d,p,34*r,G)
def basket(d,i):
    shots=[29,88,149]
    j=min(shots,key=lambda n:abs(i-n))
    # Use previous shot for the entire flight
    j=29 if i<70 else 88 if i<131 else 149
    t=i-j
    cap(d,'MISS.' if 51<=i<81 else 'ADJUST.' if 81<=i<142 else 'TRY AGAIN.' if i>=142 else 'TAKE THE SHOT')
    floor(d,1340)
    tube(d,[(994,1330),(994,558),(920,558)],22,'#585858')
    tube(d,[(921,473),(921,748)],14,W)
    for k in range(7):
        x=757+25*k
        for a in [-1,1]:
            tube(d,[(x,702),(832+(x-832)*.65+a*17,759),(832+(x-832)*.64,808+15*pulse(i,173,177,184))],3,M)
    u=E((t+10)/10)-E((t-8)/14)
    b=pulse(t,-17,-10,1)
    p=mix(v(463,868+48*b),v(458,690),u)
    hands=[p+v(-38,-6),p+v(-9,38)]
    pose(d,i,282,1.52,.18+.78*b,.16+.04*u,hands)
    if t>=0:
        end=[704,970,832][shots.index(j)]
        a=t/22
        p=v(458+(end-458)*a,690+12*a-730*a*(1-a))
        if j!=149:
            hit=22 if j==29 else 18
            rebound=41 if j==29 else 43
            wall=v(704,702) if j==29 else v(877,591)
            if t>=hit:
                z=(t-hit)/(34-hit)
                p=mix(wall,v(570,1297),z)-v(0,205*z*(1-z))
            if t>=34:
                z=(t-34)/(rebound-34)
                p=mix(v(570,1297),v(463,868),z)-v(0,285*z*(1-z))
            if t==hit:assert abs(p[0]-(749 if j==29 else 921))<=45
        elif t>=34:
            z=t-34
            p=v(1036+16*z,1297-31*z+1.5*z*z)
    if p[0]<1130:
        ball(d,p,45,K);ball(d,p,42,'#dadada')
        for j2 in range(2):
            e=rot(i*.125+j2*pi/2)
            tube(d,[p-e*41,p+e*41],4,K)
            for s in [-1,1]:
                if not j2:tube(d,[p+e*x+v(-e[1],e[0])*s*(20+.012*x*x) for x in range(-26,27)],3,K)
    tube(d,[(749,702),(919,702)],11,W)
    if 176<=i<189:rays(d,v(831,766),103,(i-176)/13)
def shadow(d,i):
    f=E((i-29)/49)
    match=E((i-86)/35)
    cap(d,'HOW YOU SEE YOURSELF' if i<75 else 'WHAT YOU CAN BECOME')
    floor(d,1440)
    for large in [True,False]:
        s=1.36+.98*f if large else 1.36
        h=1440-s*(181+11*f)
        p=v(540,h)
        c='#404040' if large else W
        sh=p-v(0,121)*s
        tube(d,[p,sh],46*s,c)
        for side in [-1,1]:
            ankle=v(540+side*55*s,1440-14*s)
            limb(d,p,ankle,102*s,-side,32*s,c)
            tube(d,[ankle,ankle+v(side*24*s,0)],24*s,c)
            a=sh+v(side*32*s,0)
            tube(d,[sh,a],34*s,c)
            angle=1.68*f if large else .32*f+1.36*match
            m=a+v(side*sin(angle+.20),cos(angle+.20))*80*s
            ang=.05+(2.91*f if large else .21*f+2.70*match)
            hand=m+v(side*sin(ang),cos(ang))*80*s
            tube(d,[a,m,hand],(38 if large else 26)*s,c)
            ball(d,hand,18*s,c)
        helmet(d,sh-v(0,44+17*f)*s,44*s,c)
def chain(d,i):
    cap(d,'ONE SMALL PUSH' if i<129 else 'START TODAY')
    floor(d,1330)
    u=pulse(i,12,26,46)
    pose(d,i,154,1.15,.26+.69*u,.09+.34*u,[v(224,1068),v(258+84*u,1105+39*u)])
    if i==26:assert abs(258+84*u+15*1.15-(394-36))<2
    t=E((i-120)/9)
    d.rounded_rectangle((877,1288,981,1329),9,M)
    d.rounded_rectangle((890,1264+22*t,968,1295),9,W)
    tube(d,[(948,1296),(1001,1296),(1001,883),(810,883),(810,783)],6,G if t else '#505050')
    p=v(810,650)
    if t:
        for n in range(12,0,-1):
            shade=round((13-n)*t*3)
            ball(d,p,111+n*(9+sin(i*.14)),(shade,int(shade*.68),int(shade*.25)))
    ball(d,p,112,G if t else '#303030')
    for a in [-1,1]:
        tube(d,[p+v(19*a,98),p+v(39*a,4),p+v(0,27)],8,W if t else M)
    for j in range(3):tube(d,[(773+j*4,755+j*15),(847-j*4,755+j*15)],12,M)
    if t:
        for j in range(11):
            a=rot(.56+j*.51)
            tube(d,[p+a*143,p+a*(145+52*t+6*sin(i*.2))],8,G)
    angles=[0.]*7
    for j in reversed(range(7)):
        if j==6:
            angles[j]=1.254*E((i-104)/16)+.105*t
        else:
            q=angles[j+1]
            angles[j]=q+asin((62*cos(q)-36)/(209+j*10))*E((i-26-13*j)/13)
    for j in reversed(range(7)):
        h=209+j*10
        a=angles[j]
        e=v(sin(a),-cos(a));w=v(cos(a),sin(a))
        p=v(394+j*62,1330)
        if j==6 and i>=120:assert abs(1330-202/tan(a)-(1264+22*t))<2
        poly(d,[p,p-w*36,p-w*36+e*h,p+e*h],W)
        for n in (0.21,.34,.67,.80):ball(d,p-w*18+e*h*n,5,K)
        tube(d,[p-w*34+e*h*.5,p-w*2+e*h*.5],3,K)
def image(k,i):
    im=sky(1).copy()
    [boxing,sprout,basket,shadow,chain][k](ImageDraw.Draw(im),i)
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
