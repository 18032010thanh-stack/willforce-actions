"""Side-view puppet. Coordinates in reference units, measured from the floor.
Arm angles in degrees from down toward the facing direction. No IK solve.
Use stance() or seated(), then paint(). world() places props at joints.
"""
from dataclasses import dataclass
from math import sin,cos,radians,hypot
import numpy as np
from design import tube,ball
def pt(x,y):return np.array((x,y),float)
def axis(a):return pt(sin(radians(a)),cos(radians(a)))
def arm(s,a,b):
    elbow=s+54*axis(a)
    return elbow,elbow+54*axis(b)
@dataclass
class Hero:
    origin:object
    scale:float
    facing:int
    hip:object
    shoulder:object
    head:object
    legs:tuple
    arms:tuple
    def world(self,q):
        return self.origin+q*pt(self.facing,1)*self.scale
    def hand(self,j=1):return self.world(self.arms[j][-1])
    def paint(self,d,white='#ffffff',grey='#acacac',shadow=False):
        P=self.world
        def line(points,width,color):
            tube(d,[P(q) for q in points],max(1,self.scale*width),color)
        assert abs(hypot(*(self.head-self.shoulder))-43.5)<.001
        assert all(np.isfinite(z).all() for pair in self.arms+self.legs for z in pair)
        for j,c in enumerate([grey,white]):
            knee,ankle=self.legs[j]
            assert abs(ankle[1]+10)<.01
            line([self.hip,knee,ankle,ankle+pt(22,0)],20,c)
            if j:line([self.hip,self.shoulder],29,c)
            elbow,wrist=self.arms[j]
            if j and not shadow:
                line([self.shoulder*.83+elbow*.17,elbow,wrist],29,'#030303')
            line([self.shoulder,elbow,wrist],19,c)
        ball(d,P(self.head),24*self.scale,white)
def stance(x,y,s,bend,lean,shift,look,far,near):
    hip=pt(shift,-147+17*bend)
    sh=hip-89*axis(-lean)
    head=sh-43.5*axis(-look)
    legs=((pt(-24+19*bend+shift*.4,-78+7*bend),pt(-48,-10)),
          (pt(45+21*bend+shift*.49,-81+4*bend),pt(37,-10)))
    return Hero(pt(x,y),s,1,hip,sh,head,legs,(arm(sh,*far),arm(sh,*near)))
def seated(x,y,face,book,t):
    hip=pt(-30,-126)
    sh=hip-89*axis(-12 if book else -26)
    head=sh-43.5*axis(-32+3*sin(t*.14) if book else -44+2*sin(t*.12))
    legs=((pt(38,-112),pt(30,-10)),(pt(47,-114),pt(71,-10)))
    arms=(arm(sh,55,103),arm(sh,4+2*sin(t*.22),111)) if book else (arm(sh,41,107),arm(sh,17+3*sin(t*.25),111+4*sin(t*.25)))
    return Hero(pt(x,y),1.28,face,hip,sh,head,legs,arms)
def boxer(u,lead,time):
    # the glove radius is 40, left face of the bag x=590
    s=2.1
    target=550-108*s*cos(radians(12))
    shift=(target-276)/s-89*sin(radians(13))
    angles=[(49,153),(12,144)]
    a,b=angles[lead]
    angles[lead]=(a+(78-a)*u,b+(102-b)*u)
    return stance(276,1340,s,.37+.35*u+.045*sin(time*.21),6+7*u,shift*u,17+9*u,*angles)
def shooter(u,b,release=0,rest=0):
    far=(48+90*u-64*rest,147+26*u-139*rest)
    near=(26+90*u+14*release-31*rest,117+54*u-74*release-103*rest)
    return stance(282,1340,2.04,.17+.82*b,10+6*b-6*u,2*b,17+5*b-21*u,
        far,near)
def push(u):
    s=1.54
    dx=(394-.172*209-9.5*s-154)/s-89*sin(radians(29))-54*(sin(radians(23))+sin(radians(55)))
    return stance(154,1330,s,.26+.73*u,6+23*u,dx*u,15+19*u,
        (-35-38*u,8-20*u),(13+10*u,86-31*u))
