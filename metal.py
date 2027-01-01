"""Shared bevelled ingot mesh, orthographic projection, studio lighting."""
import numpy as np
from math import sin,cos,pi
def ingot(d,light,p,q,angle,gold,size):
    # Units match the balance drawing. Flat bottom and inset top.
    w=(21 if gold else 10.9)*size
    c,s=cos(angle),sin(angle)
    tilt=.26+.38*sin(angle)
    yaw=.18+.48*sin(angle)
    a,b=cos(tilt),sin(tilt)
    h,k=cos(yaw),sin(yaw)
    M=np.array([[c,-s,0],[s,c,0],[0,0,1]])@np.array([[1,0,0],[0,a,b],[0,-b,a]])@np.array([[h,0,k],[0,1,0],[-k,0,h]])
    rings=[]
    for y,u,z in [(-.175,.388,.14),(-.146,.412,.156),(.141,.475,.185),(.175,.456,.16)]:
        rings.append(np.array([[-u,y,-z],[u,y,-z],[u,y,z],[-u,y,z]])@M.T)
    faces=[rings[0][::-1],rings[-1]]
    for lo,hi in zip(rings,rings[1:]):
        for i in range(4):faces.append(np.array([lo[i-1],lo[i],hi[i],hi[i-1]]))
    for face in sorted(faces,key=lambda f:f[:,2].mean()):
        n=np.cross(face[1]-face[0],face[2]-face[0])
        n/=np.linalg.norm(n)
        if np.dot(n,face.mean(axis=0))<0:n=-n
        if n[2]<=0:continue
        l=max(0,np.dot(n,[-.32,-.89,.32]))
        shine=max(0,np.dot(n,[-.21,-.55,.808]))**14
        value=.31+.68*l+.5*shine
        palette=np.array([310,208,26]) if gold else np.array([246,246,246])
        rgb=tuple(np.clip(palette*value+shine*80,0,255).astype(int))
        points=[p(q+w*vert[:2]) for vert in face]
        d.polygon(points,rgb)
        if gold:light.polygon(points,148)
        top=face[0,:2]+(face[1,:2]-face[0,:2])*.15
        d.line([p(q+w*top),points[1]],tuple(min(255,int(t)+43) for t in rgb),max(1,round(w*.12)))
