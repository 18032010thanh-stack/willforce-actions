"""Two diggers. All joint targets and terrain are in world units."""
from math import sin, cos, radians, pi, sqrt, exp
import subprocess
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

COUNT = 203
GROUND = 402
ORE = 678
DARK = (4, 5, 7)
WHITE = (250, 251, 253)
DUST = random.Random(29)
STARS = [(DUST.randrange(540), DUST.randrange(250, 890), DUST.randrange(10,42)) for _ in range(350)]
FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 39)

def ease(x):
    a = max(0, min(1, x))
    return a*a*(3-2*a)

def vec(a,b):
    return np.array([a,b],float)

def joint(root, end, length, side):
    delta = end-root
    span = np.linalg.norm(delta)
    if not 0.1 < span < length*2:
        raise ValueError((root,end,span,length))
    perpendicular = vec(-delta[1],delta[0])/span
    return (root+end)*.5 + perpendicular*side*sqrt(length**2-span**2*.25)

# phase, blade tip, shaft angle from vertical, torso lean, hip height
KEYS = [
    (0, 35,-18, 12, 19,55),
    (.22,32,14, 13, 42,44),
    (.36,34,16, 23, 46,43),
    (.52,54,-15, 42, 27,51),
    (.66,85,-62, 80,  4,55),
    (.76,76,-68, 77, -4,55),
    (.90,48,-40, 37,  8,55),
    (1,35,-18,12,19,55)
]

def rig(phase, step, finish, right):
    for start,end in zip(KEYS,KEYS[1:]):
        if phase<=end[0]:
            w=ease((phase-start[0])/(end[0]-start[0]))
            params=np.array(start[1:])*(1-w)+np.array(end[1:])*w
            break
    x,y,angle,lean,height=params*(1-finish)+np.array([26,0,3,6,55])*finish
    angle+=max(0,1-angle/55)*14*(1-finish)
    if right:
        # Keep the blade inside the narrow shaft during recovery.
        x=min(34,x)
        angle=min(angle,30)
        y=max(-38,y)
    tip=vec(x,y)
    axis=vec(-sin(radians(angle)),-cos(radians(angle)))
    hip=vec(0,-height)
    spine=vec(sin(radians(lean)),-cos(radians(lean)))
    shoulder=hip+spine*39
    head=shoulder+spine*19+vec(4,0)
    legs=[]
    for foot,offset in [(-16,.36),(16,0)]:
        stride=ease((step-offset)/.64)
        ankle=vec(foot+32*(stride-step),-6-10*sin(pi*stride))
        legs.append([hip,joint(hip,ankle,30,-1),ankle,ankle+vec(9,0)])
    arms=[]
    for grip,side in [(86,1),(54,-1)]:
        hand=tip+axis*grip
        arms.append([shoulder,joint(shoulder,hand,27,side),hand])
    return legs,hip,shoulder,head,arms,tip,axis

def motion(t,right):
    period=.521 if right else .569
    cycle=t/period + (.31 if right else .11)
    index=min(int(cycle),8)
    phase=min(.999,cycle-index)
    transfer=ease((phase-.57)/.43) if index<8 else 0
    step=0 if right else transfer
    finish=ease((cycle-8.69)/.31)
    if right:
        x=425
        level=GROUND+28+min(8,index+transfer)*31
    else:
        x=314-32*(index+step)
        level=GROUND
    return vec(x,level),1 if right else -1,rig(phase,step,finish,right),cycle

def frame(i):
    t=i/30
    zoom=1+.59*(1-ease((t-.48)/2.77))
    surface=GROUND+110*(1-ease((t-.49)/2.91))
    center=270+87*(zoom-1)
    im=Image.new('RGB',(1080,1920),(1,2,4))
    draw=ImageDraw.Draw(im)
    def project(p):
        return (round(540+(p[0]-center)*2*zoom),round(2*(surface+(p[1]-GROUND)*zoom)))
    def oval(p,r,c):
        x,y=project(p)
        a=max(1,round(r*zoom*2))
        draw.ellipse((x-a,y-a,x+a,y+a),fill=c)
    def path(ps,w,c):
        draw.line([project(p) for p in ps],fill=c,width=max(1,round(w*zoom*2)),joint='curve')
        for p in ps:
            oval(p,w/2,c)
    def polygon(ps,c):
        draw.polygon([project(p) for p in ps],fill=c)
    actors=[motion(t,b) for b in (False,True)]
    left=actors[0][3]
    right=actors[1][3]
    reveal=ease((t-4.47)/.37)
    bottom=actors[1][0][1]
    for x,y,v in STARS:
        oval((x,y),.43,(v,v,v))
    for j in range(9):
        amount=ease((left-j-.54)/.39)
        if amount:
            x=253-32*j
            polygon([(x+k,GROUND-amount*13*cos(k*pi/36)**2) for k in range(-18,19)],(24,25,27))
    polygon([(444+k,GROUND-min(68,10+right*6)*cos(k*pi/188)**2) for k in range(-94,95)],(23,24,26))
    # Build one continuous soil contour with rounded pockets.
    contour=[(-50,GROUND)]
    for j in reversed(range(9)):
        x=282-32*j
        depth=26*ease((left-j-.17)/.29)
        contour.extend((x+u,GROUND+depth*sqrt(max(0,1-(u/12)**2))) for u in range(-12,13))
    contour.extend([(384,GROUND),(384,bottom-7),(390,bottom),(461,bottom),(468,bottom-7),(468,GROUND),(605,GROUND)])
    polygon(contour+[(605,1100),(-50,1100)],(20,21,24))
    draw.line([project(p) for p in contour],(105,106,109),2)
    for j in range(24):
        y=GROUND+17+j*20
        start=80*sin(j*82)+30
        path([(start,y),(start+150+80*cos(j),y)],.47,(27,28,31))
    for x,y,v in STARS:
        if y>GROUND+30 and not 383<x<469:
            oval((x,y),.66,(v,v,v))
    if reveal:
        for h in range(0,275):
            v=int(8+reveal*(8+47*(h/275)**2))
            draw.line([project((385,GROUND+h)),project((467,GROUND+h))],(v,v,v+2),3)
    for origin,direction,pose,cycle in actors:
        legs,hip,shoulder,head,arms,tip,axis=pose
        color=WHITE if direction==1 else (187,189,193)
        shadow=tuple(int(v*.71) for v in color)
        def world(p):
            return origin+p*vec(direction,1)
        def limb(points,width,tint):
            line=[world(p) for p in points]
            path(line,width+2.8,DARK)
            path(line,width,tint)
        limb(legs[0],10,shadow)
        limb(legs[1],11,color)
        limb([hip,shoulder],15,color)
        limb(arms[0],8.5,shadow)
        normal=vec(axis[1],-axis[0])
        limb([tip+axis*10,tip+axis*87],3.7,(137,140,146))
        polygon([world(tip+axis*h+normal*w) for h,w in [(0,0),(4,-8),(17,-7),(21,0),(17,7),(4,8)]],(183,186,191))
        path([world(tip+axis*3),world(tip+axis*18)],1,(71,75,79))
        limb([tip+axis*86-normal*6,tip+axis*86+normal*6],3,(185,189,194))
        oval(world(arms[0][-1]),4.5,shadow)
        limb(arms[1],9,color)
        oval(world(head),14.8,DARK)
        oval(world(head),13.2,color)
        if direction==1:
            polygon([(468,GROUND+1),(535,GROUND+1),(535,bottom+24),(468,bottom+24)],(20,21,24))
            path([(468,GROUND),(468,bottom-7)],.65,(100,101,104))
        for j in range(9):
            age=cycle-j-.65
            if 0<age<.66:
                for k in range(10):
                    u=age/.66
                    if direction==1:
                        px=465+u*(44+k*4)
                        py=GROUND-4-4*u*(1-u)*(28+k*2)
                    else:
                        px=282-32*j-45*u+sin(k*17)*9
                        py=GROUND-57*(1-u)-135*u*(1-u)+cos(k)*8
                    oval((px,py),1+k%3*.65,(77,77,80))
    # The vein lights up at the point of contact, spreading left.
    if reveal:
        light=Image.new('L',im.size)
        glow=ImageDraw.Draw(light)
        rng=random.Random(82)
        for j in range(440):
            x=rng.random()*540
            if abs(x-428)>600*(t-4.47):
                continue
            y=ORE+rng.gauss(0,3)
            a,b=project((x,y))
            radius=rng.randint(1,4)
            glow.ellipse((a-radius,b-radius,a+radius,b+radius),255)
        for j in range(9):
            x=282-32*j
            fraction=ease((t-4.8-.083*j)/.45)
            for y in range(435,673,9):
                if 673-y<245*fraction:
                    a,b=project((x,y))
                    glow.ellipse((a-1,b-1,a+1,b+1),143)
        from PIL import ImageChops
        halo=light.filter(ImageFilter.GaussianBlur(10))
        halo=ImageChops.add(halo,halo)
        mask=ImageChops.add(halo,light)
        im.paste(WHITE,(0,0,1080,1920),mask)
    draw=ImageDraw.Draw(im)
    for x,caption in [(302,'MULTITASKING'),(806,'FOCUS')]:
        draw.text((x,365),caption,font=FONT,fill=WHITE,anchor='mm')
    fade=1-ease((i-192)/10)
    return im.point([int(k*fade) for k in range(256)]*3)

if __name__=='__main__':
    cmd=['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30',
         '-i','-','-i','focus.flac','-map','0:v','-map','1:a','-c:v','libx264','-crf','14',
         '-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart','Focus-IK.mp4']
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as encoder:
        for n in range(COUNT):
            encoder.stdin.write(frame(n).tobytes())
        encoder.stdin.close()
        assert encoder.wait()==0
