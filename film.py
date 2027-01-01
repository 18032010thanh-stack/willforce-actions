from PIL import Image, ImageDraw, ImageFont, ImageOps
from math import sin,cos,pi
import numpy as np
import random, subprocess, functools, hashlib

ink='#191c30'
gold='#ffbe51'
cream='#fff3cf'
skin='#ffcc96'
wood='#633939'
red='#ef633f'
green='#378d73'
def pts(p):
    return [(round(2*x),round(2*y)) for x,y in p]
def line(points,color,w=2):
    d.line(pts(points),fill=color,width=round(w*2),joint='curve')
def oval(x,y,a,b,c,edge=None,w=2):
    d.ellipse(pts([(x-a,y-b),(x+a,y+b)]),c,edge,round(w*2))
def box(x,y,X,Y,c,r=0,edge=None,w=2):
    d.rounded_rectangle(pts([(x,y),(X,Y)]),r*2,c,edge,round(w*2))
def poly(p,c,e=None):
    d.polygon(pts(p),c)
    if e:line(p+[p[0]],e)
def ease(a,b):
    v=min(1,max(0,(t-a)/(b-a)))
    return v*v*(3-2*v)
def leaf(x,y,dx,dy,c):
    poly([(x,y),(x+.34*dx-.26*dy,y+.34*dy+.26*dx),(x+.7*dx-.18*dy,y+.7*dy+.18*dx),(x+dx,y+dy),(x+.55*dx+.21*dy,y+.55*dy-.21*dx)],c,'#163e39')
    line([(x,y),(x+.7*dx,y+.7*dy)],'#c3d66e',1)
def plant(x,y,s=1,bloom=0):
    a=x+5*s*sin(t*4)
    line([(x,y),(x-4*s,y-25*s),(a,y-54*s)],'#173b37',6*s)
    line([(x,y),(x-4*s,y-25*s),(a,y-54*s)],'#9bc959',3*s)
    leaf(x-3*s,y-19*s,-33*s,-19*s,'#57be68')
    leaf(x-3*s,y-28*s,34*s,-22*s,'#a9df61')
    leaf(a,y-46*s,-17*s,-22*s,'#cee860')
    if bloom:
        for i in range(6):
            oval(a+11*bloom*cos(i*pi/3),y-57*s+11*bloom*sin(i*pi/3),8*bloom,8*bloom,cream)
        oval(a,y-57*s,7*bloom,7*bloom,gold)
def pot(x,y,c=red):
    poly([(x-28,y-40),(x+28,y-40),(x+20,y),(x-20,y)],c,ink)
    poly([(x-26,y-36),(x-13,y-35),(x-8,y-2),(x-19,y-2)],'#963f36' if c==red else '#226167')
    box(x-32,y-48,x+32,y-34,c,4,ink)
    line([(x-27,y-44),(x+24,y-44)],'#ffd593',2)
    for i in range(-1,2):
        a=x+i*13
        poly([(a-5,y-18),(a,y-24),(a+5,y-18),(a,y-12)],cream)

@functools.lru_cache(None)
def background(kind):
    global d
    rng=random.Random(42)
    glass=kind in ['garden','build']
    top,mid,base={'home':('#14182e','#b87254','#422137'),'rain':('#0b1232','#466485','#13233b'),'garden':('#0b2537','#75b49b','#163948'),'build':('#281f44','#ffab66','#50373b'),'mind':('#05091a','#182037','#090c1b')}[kind]
    y,x=np.mgrid[:960,:540]
    a=np.array([list(bytes.fromhex(z[1:])) for z in [top,mid,base]])
    colors=np.stack([np.interp(y,[0,540,960],col) for col in a.T],2)
    colors+=np.exp(-((x-265)**2+(y-525)**2)/71000)[:,:,None]*[44,31,15]
    im=Image.fromarray(colors.clip(0,255).astype('uint8')).resize((1080,1920))
    d=ImageDraw.Draw(im,'RGBA')
    if kind=='home':
        for i in range(0,540,36):
            box(i,0,i+17,690,'#ffc5810d')
            for j in range(40,650,58):oval(i+8,j,2,5,'#ffe9b929')
        box(0,563,540,705,'#59323a')
        for i in range(0,540,33):line([(i,563),(i,705)],'#391e31',3)
        box(0,558,540,571,wood,0,ink)
        box(34,202,202,464,'#253350',4,ink,8)
        oval(97,289,33,33,'#ffe5ac')
        for i in range(40,200,20):
            j=rng.randint(334,398)
            box(i,j,i+18,460,'#141e36')
            for k in range(j+6,450,18):box(i+4,k,i+9,k+9,rng.choice([gold,'#384664']))
        line([(120,202),(120,464)],wood,9)
        line([(35,320),(202,320)],wood,9)
        box(19,458,218,476,wood,3,ink)
        for i in [366,455]:
            box(i,325,i+63,409,wood,2,ink)
            box(i+7,332,i+56,401,'#d4a378')
            leaf(i+19,385,24,-38,green)
        line([(297,0),(297,220)],ink,4)
        for i in range(160,0,-5):oval(297,258,i,i,'#ffc16105')
        oval(297,251,21,20,cream)
        poly([(249,250),(275,210),(319,210),(345,250)],'#284052',ink)
    if kind=='rain' or glass:
        oval(400,241,55,55,'#fff6c4')
        for i in range(-10,540,29):
            j=rng.randint(353,498)
            box(i,j,i+28,706,'#26334a')
            for k in range(j+5,605,26):box(i+8,k,i+14,k+13,rng.choice([gold,'#55617b',ink]))
        if kind=='rain':
            for i in (0,420):
                box(i,0,i+125,702,'#111b32')
                for j in range(150,650,140):
                    box(i+25,j,i+94,j+94,'#5c5a66',0,ink,6)
                    box(i+32,j+6,i+53,j+86,gold)
            line([(350,701),(350,277),(317,277)],ink,8)
            poly([(313,290),(180,780),(427,780)],'#ffe29230')
            oval(313,295,25,9,cream)
    if glass:
        for i in range(-10,550,110):
            box(i,299,i+107,702,'#58989855')
            line([(i,300),(i,704)],'#203738',12)
            line([(i+5,300),(i+5,704)],'#f9cb83',2)
            line([(i+8,431),(i+94,320)],'#ffffff1b',14)
        for w,c in [(18,ink),(10,'#89604a'),(3,'#fadc94')]:
            line([(-22,311),(270,126),(562,311)],c,w)
            line([(0,300),(540,300)],c,w)
            line([(270,130),(270,300)],c,w)
        if kind=='garden':
            box(0,516,540,701,'#194946')
            for i in range(100):
                leaf(rng.randint(0,540),rng.randint(540,700),rng.randint(-72,72),-rng.randint(52,151),rng.choice(['#267456','#378962','#1b5949']))
            for i in range(15):
                x1=i*39
                h=300+54*sin(pi*x1/540)
                if i:line([prev,(x1,h)],ink,3)
                prev=x1,h
                for r in range(34,2,-4):oval(x1,h+10,r,r,'#ffe0700c')
                oval(x1,h+10,6,9,cream)
    if kind!='mind':
        box(0,698,540,960,'#120e203f')
        for j in [698,722,754,799,858,939]:
            line([(0,j),(540,j)],'#100b2390',3)
            line([(0,j+3),(540,j+3)],'#ffdb9736',1)
        for i in range(-610,1150,130):line([(270+(i-270)*.32,698),(i,960)],'#140e2240',2)
        if kind=='home':oval(263,749,312,57,'#984941','#f7bc72',5)
    else:
        poly([(184,0),(360,0),(526,757),(14,757)],'#ffbf6115')
        oval(270,754,255,65,'#f6a95735')
    for i in range(140):
        x1=rng.randrange(540)
        y1=rng.randrange(120,700)
        oval(x1,y1,1,1,'#fff7b961')
    shade=np.maximum(0,((x-270)/365)**2+((y-480)/602)**2-.23)
    grain=np.random.default_rng(6).normal(0,3,y.shape)
    mask=Image.fromarray((shade*165+grain+6).clip(0,225).astype('uint8')).resize(im.size)
    return Image.composite(Image.new('RGB',im.size,'#060c21'),im,mask)

def actor(x,s,f,role,mood='calm',bend=0,walk=0,hand=None,back=None):
    # Local coordinates relative to feet, facing right.
    shirt={'father':'#ae5050','hero':green,'baby':'#ed9952'}[role]
    def p(a,b):return x+s*f*a,750+s*b
    def dot(a,b,r,h,c,e=None):oval(*p(a,b),s*r,s*h,c,e)
    def limb(path,c,w):
        points=[p(*v) for v in path]
        for col,width in [(ink,w+5),(c,w)]:
            line(points,col,width*s)
            for X,Y in points:oval(X,Y,s*width/2,s*width/2,col)
    bounce=abs(walk)*8+2*sin(t*4)
    hip=-137+94*bend-bounce
    shoulder=hip+19*bend-90
    lean=46*bend+(21 if mood=='mad' else 0)
    oval(x,752,82*s,11*s,'#0d102778')
    for side in [-1,1]:
        foot=side*(25+39*walk)-45*bend
        height=-12-17*max(0,side*walk)
        knee=side*18+12+side*20*walk+36*bend
        limb([(0,hip),(knee,(hip+height)/2+24*bend),(foot,height)],'#273049' if side<0 else '#394866',26)
        limb([(foot-3,height),(foot+16,height)],'#202136',19)
        limb([(foot-5,height+6),(foot+21,height+6)],cream,4)
    def arm(target,shade):
        a,b=target
        elbow=((lean+a)/2-12,(shoulder+b)/2+28)
        limb([(lean,shoulder),elbow,target],shade,23)
        dot(a,b,14,15,skin,ink)
    arm(back or (lean+24-36*walk,hip-5),'#263647')
    limb([(0,hip-9),(lean,shoulder)],shirt,73)
    limb([(-23,hip+15),(25,hip+15)],'#22283c',8)
    for i in range(3):dot(lean+17-i*lean/4,shoulder+20+20*i,3,3,gold)
    if role=='hero':
        limb([(lean-33,shoulder-21),(lean+29,shoulder-12)],gold,19)
        limb([(lean-26,shoulder-17),(lean-50,shoulder+24),(lean-60+8*sin(t*6),shoulder+36)],gold,13)
    h=shoulder-78+10*(mood=='sad')
    u=lean+8+9*(mood=='sad')
    dot(u,h,62,59,ink)
    dot(u+7,h+4,54,51,skin,ink)
    dot(u-43,h+10,12,14,skin,ink)
    hair='#272137'
    for a,b,r in [(-38,-16,23),(-16,-36,27),(8,-40,21),(34,-41,17)]:
        dot(u+a,h+b,r,r,hair)
    if role=='baby':
        dot(u-36,h-56,23,24,hair,ink)
        dot(u-32,h-51,7,7,gold)
    else:
        cap=gold if role=='hero' else '#4c6080'
        dot(u-5,h-42,58,36,cap,ink)
        limb([(u-57,h-33),(u+50,h-39)],cap,17)
        if role=='hero':dot(u-9,h-80,15,14,cream,ink)
        line([p(u-32,h-61),p(u-36,h-48)],cream,2)
    for a,k in [(10,1),(46,-1)]:
        v=u+a
        dy={'mad':6,'sad':-5}.get(mood,0)*k
        limb([(v-7,h-6-dy),(v+6,h-6+dy)],ink,2)
        if t%3.1<.12 or mood=='flinch':
            line([p(v-6,h+10),p(v+6,h+9)],ink,3)
        else:
            dot(v+1,h+10,5,8,ink)
            dot(v+2,h+7,1.7,2,cream)
        if mood in ['sad','flinch']:dot(v,h+23,3,6,'#a4e6ed')
    dot(u-7,h+23,10,5,'#f79875')
    if mood=='mad':dot(u+30,h+30,12,7+4*sin(t*26),wood,ink)
    else:line([p(u+18,h+30),p(u+29,h+(36 if mood=='calm' else 26)),p(u+37,h+30)],ink,2.5)
    arm(hand or (lean-14+32*walk,hip-5),shirt)
def say(words,y=195,size=35):
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',size*2)
    width=font.getlength(words)/4+22
    box(270-width,y-35,270+width,y+35,ink,20,cream,2)
    d.text((540,2*y),words,font=font,anchor='mm',fill=cream)
def shards(age):
    rng=random.Random(19)
    oval(268,757,95,11,'#17112588')
    for i in range(33):
        a=rng.uniform(-124,121)
        k=min(1,age*rng.uniform(1.15,3))
        x=270+a*(1-(1-k)**2)
        y=750+rng.uniform(-6,16)-rng.uniform(32,175)*4*k*(1-k)
        if i%3:oval(x,y,5,4,wood,ink)
        else:poly([(x-12,y),(x+7,y-17),(x+14,y+1),(x-5,y+4)],red,ink)
def world(time):
    global t,d
    t=time
    memory=31.85<=t<33.88
    if memory:t=3.65+(time-31.85)*1.25
    kind='home' if t<11.6 else 'rain' if t<17.14 else 'build' if t<20 else 'mind' if 36.55<=t<42 else 'garden'
    im=background(kind).copy()
    d=ImageDraw.Draw(im,'RGBA')
    zoom=1
    focus=(270,480)
    if t<6.65 or 25.92<=t<42:
        past=t<6.65
        age=t-(2.28 if past else 28.8)
        fall=max(0,min(1,1+age/.65))
        stride=max(0,-age-.67)
        kid=388+76*stride
        crouch=min(1,fall*1.3)
        mad=ease(2.58,3.8) if past else ease(29.25,30.32)*(1-ease(34.2,36))
        if kind=='mind':
            for i in range(8):
                a=270+85*sin(i*2+t)
                b=410-i*47-23*ease(37,40)
                oval(a,b,13,13,'#eb955560')
                line([(a,b+13),(a-6,b+42),(a+11,b+62)],'#eb955560',9)
                line([(a,b+15),(a+33,b+30)],'#eb955560',8)
        mood='mad' if mad>.6 else ('sad' if age>.05 else 'calm')
        actor(116+28*mad,1.15,1,'father' if past else 'hero',mood,.27*(1-mad),0,(22+92*mad,-146-67*mad+8*sin(t*8)))
        actor(kid,.69,-1,'hero' if past else 'baby','flinch' if age>.5 else 'sad' if fall else 'calm',crouch,sin(t*10)*min(1,stride*5),(88-60*crouch,-162-8*crouch),(103-63*crouch,-170))
        if age<0:
            x=kid-87-31*fall
            y=660+90*fall**2+3*sin(t*9)
            pot(x,y)
            plant(x,y-48)
        else:
            shards(age)
            plant(270,745-28*abs(sin(age*9))*max(0,1-age*1.6))
        if -.23<age<1.04:
            zoom=2.55
            focus=(270,771)
        elif age>1.04:
            zoom=1+.1*mad
            focus=(245,586)
        if past and age>1.38:say('Con lại làm vỡ rồi!',210)
        if 29.93<t<30.92:say('Con lại…')
        if 31<t<31.85 or 33.88<t<34.5:
            zoom=2.38
            focus=(195,446)
        if 40.15<t<42:say('Đủ rồi.',352)
    elif t<11.6:
        lift=ease(8.75,10.63)
        wrap=ease(7.58,8.75)
        actor(382,.82,-1,'hero','sad',1-lift,0,(115,-29-126*lift),(109,-34-129*lift))
        shards(4)
        y=736-135*lift
        oval(270,y,21,14,wood)
        if wrap:
            poly([(270-37*wrap,y-28),(270,y-12),(270+37*wrap,y-28),(290,y+14),(250,y+14)],gold,ink)
            line([(246,y-6),(294,y+4)],cream,4)
        plant(270,y-10)
        zoom=1.76-.42*lift
        focus=(315,716-133*lift)
    elif t<17.14:
        x=64+451*ease(11.65,17)
        actor(x,.83,1,'hero','sad',0,sin(t*10),(79,-157))
        oval(x+79,610,26,22,gold,ink)
        plant(x+79,593)
        for i in range(245):
            a=(i*173-t*117)%561
            b=(i*77+t*(551+i%5*64))%990
            line([(a,b),(a-5,b+29)],'#b6ebff77',1)
        if 14<t<16.3:say('Mình sẽ chăm cây.',155,32)
        if 16.21<t<16.33:box(0,0,540,960,'#ffffff81')
    elif t<20:
        impact=min(abs(t-k) for k in [17.5,18.29,19.22,19.69])
        a=1.47*min(1,impact*3.8)
        actor(356,1.1,-1,'hero','calm',0,0,(76,-226-39*sin(a)),(84,-199))
        x=356-76*1.1
        y=750-1.1*(226+39*sin(a))
        X=x-65*cos(a)
        Y=y-65*sin(a)
        line([(x,y),(X,Y)],wood,12)
        line([(X-18*sin(a),Y+18*cos(a)),(X+18*sin(a),Y-18*cos(a))],'#bfd1e0',19)
        box(164,355,193,755,'#ab6644',2,ink)
        line([(191,501),(206,501)],cream,5)
        say('10 NĂM SAU',181,40)
    elif t<25.92:
        if t<22:
            x=52+237*ease(20,21.8)
            actor(x,1.05,1,'hero','calm',0,sin(t*10),(86,-165))
            pot(x+101,589,green)
            plant(x+101,542,1.45,1)
        else:
            box(259,383,442,696,'#c89664',4,ink)
            for i in range(5):
                line([(260,386+i*61),(440,386+i*61)],wood)
            for i in range(3):
                u=max(0,min(1,(t-22)*.83-i))
                if u:box(262+i*59,390,321+i*59,390+301*u,green)
            x=158+59*min(2,int((t-22)*.83))
            y=407+263*((t-22)*.83%1)
            actor(x,1,1,'hero','calm',.35*(y-407)/263,0,(95,(y-750)*.6-35))
            line([(x+95,715+(y-750)*.6),(x+135,y)],ink,6)
            box(x+103,y-12,x+165,y+12,'#61cfad',6,ink)
            box(74,684,145,750,green,5,ink)
            oval(109,684,36,9,'#93e8ae',ink)
    else:
        kneel=ease(42,43.35)
        recover=ease(42.6,43.85)
        setdown=ease(43.75,45.4)
        shards(5)
        actor(119+27*kneel,1.02,1,'hero','calm',kneel,0,(39+76*kneel,-158+111*kneel))
        actor(389,.73,-1,'baby','calm' if recover>.63 else 'sad',1-.6*recover,0,(32+104*recover,-143+73*recover))
        x=205+61*kneel
        pot(x,749,green)
        plant(271,741-107*recover+67*setdown,1,1.1*ease(45,45.68))
        if t>42.58:say('Mình trồng lại nhé.',300,34)
        zoom=1+.29*setdown
        focus=(270,607)
    if zoom>1:
        w,h=1080/zoom,1920/zoom
        x=max(0,min(1080-w,2*focus[0]-w/2))
        y=max(0,min(1920-h,2*focus[1]-h/2))
        im=im.resize((1080,1920),Image.Resampling.BICUBIC,box=(x,y,min(1080,x+w),min(1920,y+h)))
    if memory:im=ImageOps.colorize(ImageOps.grayscale(im),'#141523','#f3ece2')
    for cut in [31.85,33.88]:
        if abs(time-cut)<.14:im=Image.blend(im,Image.new('RGB',im.size,'white'),1-abs(time-cut)/.14)
    return im

def audio_hash(src):
    data=subprocess.check_output(['ffmpeg','-loglevel','error','-i',src,'-map','0:a','-c','copy','-f','adts','-'])
    return hashlib.sha256(data).digest()
if __name__=='__main__':
    output='Minh-trong-lai-nhe.mp4'
    enc=subprocess.Popen(['ffmpeg','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30000/1001','-i','-','-i','original.m4a','-map','0:v','-map','1:a','-c:v','libx264','-preset','fast','-pix_fmt','yuv420p','-crf','16','-c:a','copy','-movflags','+faststart',output],stdin=subprocess.PIPE)
    for frame in range(1373):
        if frame%90==0:print(frame,'/ 1373',flush=True)
        enc.stdin.write(world(frame*1001/30000).tobytes())
    enc.stdin.close()
    assert enc.wait()==0
    assert audio_hash(output)==audio_hash('original.m4a')
    print('Original AAC verified')
