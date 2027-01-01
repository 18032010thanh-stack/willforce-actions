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
def gait(z,grade=0):
    # Foot remains attached to terrain for 58% of a stride.
    f=[]; a=[]
    for j in range(2):
        t=(z+j*.5)%1
        u=max(0,(t-.58)/.42)
        x=212*(.29-t+E(u))
        f.append(v(x,-grade*x-52*sin(pi*u)**2))
        swing=cos(t*2*pi-0.18)
        a.append((-.12-.69*swing,.57-.64*swing))
    return f,a,181-6*cos(4*pi*(z-.06))
def walk(d,i,x,y,dist,s=1,grade=0,stop=0,raiseup=0,terrain=None):
    f,a,h=gait(dist/(212*s),grade)
    h=mix(h,188-3*sin(i*.13),stop)-51*grade
    for j in range(2):
        f[j]=mix(f[j],v((2*j-1)*37,-grade*(2*j-1)*37),stop)+v(0,h)
        if terrain:f[j][1]+=grade*f[j][0]+(terrain(x+s*f[j][0])-y)/s
        side=2*j-1
        a[j]=tuple(mix(mix(b,side*.22+.12*k,stop),side*(2.33+.35*k),raiseup) for k,b in enumerate(a[j]))
    actor(d,i,v(x,y-s*(h+14)),mix(.16+grade*.7,.03,stop),f,a,s)
def road(d,i):
    title(d,'BUSY',266);title(d,'MOVING FORWARD',1008)
    t=i*4.05
    y=768
    d.rounded_rectangle((215,y,865,y+79),39,'#242424','#777777',3)
    for x in (256,824):
        ball(d,(x,y+40),31,'#111111')
        for j in range(3):
            tube(d,[(x,y+40),v(x,y+40)+rot(t/32+j*2*pi/3)*23],5,'#808080')
    for x in np.arange(289-t%48,810,48):d.line((x,y,x+19,y),'#dedede',5)
    tube(d,[(811,773),(865,476),(758,476)],15,'#656565')
    walk(d,i,503,y,t,.93)
    floor(d,1530)
    flag(d,909,1530,i,300)
    x=113+.88*t
    walk(d,i,x,1530,.88*t,.88)
def baggage(d,i):
    title(d,'LET GO OF THE WEIGHT')
    y=1300;floor(d,y)
    bend=E((i-19)/36)-E((i-67)/31)
    dist=458*E((i-89)/110)
    x=267+dist-30*bend
    f,a,h=gait(dist/212)
    blend=E((i-89)/20)
    h=mix(185-68*bend+2*sin(i*.16)*(1-bend),h,blend)
    tilt=mix(.17+.65*bend,.15,blend)
    for j in range(2):
        f[j]=mix(v(57*(2*j-1)+30*bend,0),f[j],blend)+v(0,h)
    lift=1-E((i-19)/36)
    bottom=y-109*lift
    bx=374+32*(1-lift)
    d.rounded_rectangle((bx-34,bottom-164,bx+34,bottom-114),9,None,G,9)
    d.rounded_rectangle((bx-101,bottom-130,bx+101,bottom-1),13,'#ac7431',G,4)
    d.rounded_rectangle((bx-96,bottom-125,bx+96,bottom-12),10,G)
    for q in (-70,70):d.rectangle((bx+q-5,bottom-127,bx+q+5,bottom-4),'#77501c')
    label(d,bx,bottom-71,'FEAR',K,32,2)
    p=v(x,y-h-14)
    a[0]=tuple(mix(b,c,blend) for b,c in zip((-.5-.37*bend,.24),a[0]))
    sh=-rot(-tilt)*121
    a[1]=mix(v(bx,bottom-164)-p,sh+rot(a[1][0])*80+rot(a[1][1])*80,E((i-58)/12))
    if i<=58:assert hypot(*(p+a[1]-v(bx,bottom-164)))<.01
    actor(d,i,p,tilt,f,a)
def gap(d,i):
    title(d,'A STEP BACK' if i<83 else 'A LEAP FORWARD')
    y=1260
    floor(d,y,0,395);floor(d,y,700)
    for x,s in [(395,-1),(700,1)]:
        poly(d,[(x,y),(x+s*33,y+168),(x,y+270)],'#303030')
    s=.74
    back=E((i-16)/53)
    prep=E((i-70)/14)-E((i-86)/11)
    u=max(0,min(1,(i-112)/43))
    run=max(0,min(1,(i-84)/28))
    land=E((i-155)/7)-E((i-162)/20)
    x=310-193*back+234*run**1.23+408*u+48*(1-(1-min(1,max(0,(i-155)/21)))**2)
    f,a,h=gait(((351+408*E((u-.22)/.56) if 0<u<1 else x)-117)/(212*s))
    air=E(u*3)*E((1-u)*3)*(.94+.06*sin(pi*u))
    still=1-E((i-85)/13)+E((i-160)/11)-E((i-16)/9)+E((i-60)/9)
    h=mix(h,181-46*prep-59*land,still)
    for j in range(2):
        side=2*j-1
        f[j]=mix(mix(f[j],v(side*62,0),still),v(side*121,-68+side*13),air)+v(0,h)
        a[j]=tuple(mix(mix(b,side*.22-.96*prep+.82*land+k*.36,still),-side*(1.38+.51*k),air) for k,b in enumerate(a[j]))
    actor(d,i,v(x,y-(h+14)*s-245*4*u*(1-u)),.12+.53*prep+.46*land+.22*air,f,a,s)
def ladder(d,i):
    title(d,'ONE RUNG AT A TIME')
    t=8*E((i-7)/157)
    off=54*t
    for x in [417,663]:tube(d,[(x,545),(x,1920)],17,'#696969')
    for n in range(-14,23):
        y=1210+off-54*n
        if y>560:tube(d,[(412,y),(668,y)],12,'#919191')
    for n in range(3):
        label(d,325,1210+off-216*n,str(4*n+1).zfill(2),'#898989',27,2)
    p=v(540+18*sin(pi*t),1078+5*cos(pi*t*2))
    f=[];a=[]
    for j in range(2):
        side=2*j-1
        for hand in (0,1):
            phase=(t+(1-j if hand else j)+.18*hand)/2
            frac=phase%1
            u=E((frac-.5)*2)
            n=floor_int(phase)*2-(1-j if hand else j)+u*2
            target=v(540+side*((89 if hand else 60)+18*sin(pi*u)),1210+off-54*n-(378 if hand else 17))
            (a if hand else f).append(target-p)
            if frac<=.5:assert abs((1210+off-target[1]-(0 if hand else 17))/54-round((1210+off-target[1]-(0 if hand else 17))/54))<.0001
    actor(d,i,p,0,f,a,front=True)
floor_int=lambda x:int(x//1)
def peak(d,i):
    rise=E((i-83)/117)
    title(d,'KEEP GOING' if i<122 else 'ENJOY THE VIEW')
    ball(d,(577,1150-425*rise),211,'#858585')
    for n in range(3):
        pts=[(x,990+120*n+78*sin(x*.012+n*3)+32*sin(x*.023+n)+10*sin(x*.09)-rise*83) for x in range(0,1090,5)]
        poly(d,pts+[(1080,1920),(0,1920)],['#252525','#1a1a1a','#101010'][n])
    def Y(x):return 1135+.36*max(0,594-x)
    poly(d,[(0,Y(0)),(594,1135),(899,1135),(1080,1376),(1080,1920),(0,1920)],K)
    d.line((0,Y(0),594,1135,899,1135,1080,1376),'#828282',3)
    flag(d,827,1135,i,390)
    x=89+565*(1-(1-min(1,i/152))**1.33)
    walk(d,i,x,Y(x),x-89,.86,.36*(1-E((x-536)/100)),E((i-129)/24),E((i-156)/26),Y)
    if i>184:label(d,540,1560,'E V E R Y   S T E P   C O U N T S',W,29)
def image(k,i):
    im=sky(1).copy()
    [road,baggage,gap,ladder,peak][k](ImageDraw.Draw(im),i)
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
