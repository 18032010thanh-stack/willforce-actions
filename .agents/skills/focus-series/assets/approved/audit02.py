from ep02 import qa,image,bounds
import subprocess,sys,os
from PIL import Image,ImageChops
import rolling
from math import *
import numpy as np
import scale
qa()
times=[[9,20,34,56,78,92,117,137,151,159,169,185],[17,35,54,69,87,96,104,115,126,145,163,175],[12,22,44,76,94,107,130,152,159,165,178,191],[17,31,48,57,64,70,78,85,94,110,127,149],[12,26,43,66,92,120,145,158,166,180,196,216]]
def preview(k):
    sheets={k:Image.new("RGB",(750,1776))}
    cmd=['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','360x640','-r','30','-i','-','-c:v','libx264','-threads','2','-preset','veryfast','-crf','15','-pix_fmt','yuv420p',f'part{k}.mp4']
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as p:
        for i in range(bounds[k+1]-bounds[k]):
            im=image(k,i)
            for j,sheet in sheets.items():
                if i in times[j]:
                    at=times[j].index(i)
                    crop=im
                    sheet.paste(crop.resize((250,sheet.height//4),Image.Resampling.LANCZOS),(250*(at%3),sheet.height//4*(at//3)))
            p.stdin.write(im.resize((360,640),Image.Resampling.BILINEAR).tobytes())
        p.stdin.close()
        assert p.wait()==0
    for j,sheet in sheets.items():sheet.save('sequence%d.jpg'%j,quality=94)
from multiprocessing import Pool
with Pool(3) as workers:workers.map(preview,range(5))
sheet=Image.new('RGB',(5*202,3*359))
for k in range(5):
    src=Image.open('sequence%d.jpg'%k)
    for row,n in enumerate([[1,7,10],[0,4,11],[0,7,11],[1,6,11],[1,7,11]][k]):
        x,y=250*(n%3),444*(n//3)
        sheet.paste(src.crop((x,y,x+250,y+444)).resize((202,359)),(202*k,359*row))
sheet.save('sequence-review.jpg',quality=95)
# A reusable pose sheet, drawn by the exact same puppet as the film.
import hero
from PIL import ImageDraw
sheet=Image.new("RGB",(1200,860),"black")
d=ImageDraw.Draw(sheet)
poses=[hero.stance(0,0,1,.14,15,0,26,(57,181),(13,210)),
       hero.boxer(0,1,0),hero.boxer(1,1,0),hero.shooter(1,0),
       hero.seated(0,0,1,True,0),hero.seated(0,0,1,False,0),
       hero.push(0),hero.push(1)]
for j,h in enumerate(poses):
    h.origin=hero.pt(107+300*(j%4),403+420*(j//4))
    h.scale=1.19
    h.paint(d)
sheet.save('sequence-hero.jpg',quality=96)
