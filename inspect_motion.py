from film import qa,image,bounds
import subprocess,sys,os
from PIL import Image,ImageChops
import rolling
from math import *
import numpy as np
import scale
qa()
for lane in range(9):
    track=rolling.path(lane)
    spin=np.diff([state[4] for state in track])
    print('rock',lane,'net degrees',degrees(sum(spin)),'steps',len(spin))
    assert max(spin)>0
    if lane==0:assert min(spin)<0
    for q,_,_,r,a in track:
        for s in [-1,1]:
            ax,lift=rolling.stance(q,r,s,0)
            if lift==0:assert abs(q-ax)<=.256*r
for i in range(197):
    left,right=scale.pans(i)
    for j in [0,1]:
        hip,sh,h,e,b,t=scale.pose(i,j)
        for link in [h-e,e-sh]:assert abs(hypot(*link)-14.5)<.001
    if 121<=i<=140:
        x=scale.pose(i,1)[2][0]
        assert 10<x<260,(i,x)
times=[[3,8,12,16,20,55,90,135,145,163,176,190],[57,59,60,61,62,64,66,68,69,71,90,104],[8,22,43,50,56,72,96,106,120,155,175,194],[10,30,45,65,73,81,90,100,114,125,138,155],[7,29,53,80,105,139,164,179,191,204,211,221],[136,139,140,141,143,145,147,149,152,155,159,164]]
def preview(k):
    sheets={j:Image.new('RGB',(960,4* (214 if k==1 else 306))) for j in ([1,5] if k==1 else [k])}
    cmd=['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','360x640','-r','30','-i','-','-c:v','libx264','-threads','2','-preset','veryfast','-crf','15','-pix_fmt','yuv420p',f'part{k}.mp4']
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as p:
        for i in range(bounds[k+1]-bounds[k]):
            im=image(k,i)
            for j,sheet in sheets.items():
                if i in times[j]:
                    at=times[j].index(i)
                    crop=im.crop((0,553,1080,1275) if k==1 else (0,330,1080,1363))
                    sheet.paste(crop.resize((320,sheet.height//4),Image.Resampling.LANCZOS),(320*(at%3),sheet.height//4*(at//3)))
            if k==1 and i in (103,162):
                im.crop((0,525,1080,1255)).save('metal%d.png'%i)
            p.stdin.write(im.resize((360,640),Image.Resampling.BILINEAR).tobytes())
        p.stdin.close()
        assert p.wait()==0
    for j,sheet in sheets.items():sheet.save('sequence%d.jpg'%j,quality=94)
from multiprocessing import Pool
with Pool(3) as workers:workers.map(preview,range(5))
