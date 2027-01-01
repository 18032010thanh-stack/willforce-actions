"""No slip: integrate signed arc length of offset curve in world coordinates."""
from math import *
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageChops
from scale import v
from focus import ease

def ground(lane,x):
    if lane==0:return 305+360*exp(-((x-565)/316)**2)
    if lane==1:return 1190+191*cos(pi*(x+68)/535)
    if lane==2:return 822+.41*hypot(x,136)-.07*x
    return 1060-215*((lane-3)%2)-.35*x

def center(lane,x,r):
    slope=(ground(lane,x+.01)-ground(lane,x-.01))/.02
    u=v(1,slope)/hypot(1,slope)
    return v(x,ground(lane,x))+r*v(u[1],-u[0]),u

def travel(i,lane):
    # Downhill, overshoot, damped return. The second person crests and releases.
    if lane==0:
        t=i-69
        if t<=0:return 224+341*(1-cos(pi*i/138))
        return 565+112*exp(-t/23)*sin(t*.073)
    if i<=87:return 258+214*(i/87)**1.28
    t=i-87
    return 472+3.14*t+.069*t*t
def summit_x(i):
    if i<175:return -960+4.18*i
    t=i-175
    return -228.5+4.18*t+.104*t*t
def other(i,j):
    t=i-[17,45,67,92,115,146][j]
    return 274+(j//2)*367+(j%2)*108+min(i,i-t)*2.95-0.021*max(t,0)**2

@lru_cache(None)
def path(lane):
    r=[94,94,153,74,61,74,61,74,61][lane]
    result=[]
    theta=0
    for i in range(171 if lane<2 else 234):
        x=travel(i,lane) if lane<2 else summit_x(i) if lane==2 else other(i,lane-3)
        q,u=center(lane,x,r)
        if i:
            prev=result[-1]
            # Integrate at subpixel steps, including the change of normal.
            dx=x-prev[0]
            count=max(1,ceil(abs(dx)*2))
            a=prev[1]
            for j in range(1,count+1):
                b=center(lane,prev[0]+dx*j/count,r)[0]
                theta+=copysign(hypot(*(b-a)),dx)/r
                a=b
            assert abs((theta-prev[4])*r-copysign(hypot(*(q-prev[1])),dx))<.1
        assert abs(hypot(*(q-v(x,ground(lane,x))))-r)<.001
        result.append((x,q,u,r,theta))
    return result

@lru_cache(None)
def texture(lane):
    rng=np.random.default_rng(191+lane)
    field=np.zeros((421,421))
    for f,w in [(7,12),(26,7),(84,6),(421,5)]:
        field+=np.array(Image.fromarray(rng.normal(size=(f,f)).astype('f')).resize((421,421),Image.Resampling.BICUBIC))*w
    albedo=Image.fromarray(np.clip(167+field,0,255).astype('uint8'))
    d=ImageDraw.Draw(albedo)
    for k in range(46):
        x,y=rng.uniform(14,405,2)
        radius=rng.uniform(3,24)
        if k==0:x,y,radius=286,98,31
        pts=[]
        for j in range(10):
            a=j*pi/5
            r=radius*rng.uniform(.61,1.18)
            pts.append((x+r*cos(a),y+.72*r*sin(a)))
        d.polygon(pts,int(rng.integers(78,132)))
        d.line(pts[1:5],205,2)
        if k%6==0:d.line([(x,y),(x+18,y+24),(x+13,y+28),(x+25,y+49)],70,2)
    return albedo.filter(ImageFilter.GaussianBlur(.85))

@lru_cache(None)
def lighting(r):
    y,x=np.mgrid[-1:1:complex(0,r*2),-1:1:complex(0,r*2)]
    z=np.sqrt(np.maximum(0,1-x*x-y*y))
    lambert=np.clip(.60*z-.63*y-.48*x,0,1)
    return (.14+.61*lambert).astype('f'),(90*lambert**32+113*(1-z)**5).astype('f'),Image.fromarray(np.uint8(np.clip((1-np.hypot(x,y))*r,0,1)*255))
def rock(im,q,r,lane,theta):
    # Rotate only the attached material; studio key and rim remain stationary.
    tex=texture(lane).rotate(-degrees(theta),resample=Image.Resampling.BILINEAR).resize((2*r,2*r))
    diffuse,highlight,alpha=lighting(r)
    shaded=Image.fromarray(np.clip(np.asarray(tex)*diffuse+highlight,0,255).astype('uint8'))
    im.paste(shaded.convert('RGB'),tuple(round(a-r) for a in q),alpha)

def stance(x,r,s,cam):
    # One foot is stationary in world coordinates during each half stride.
    step=.51*r
    t=(x+cam)/step+(s>0)
    k=floor(t/2)*2
    f=t-k
    a=(k+.5-(s>0)+2*ease(f-1))*step-cam
    return a, .22*r*sin(pi*max(0,f-1))**2
