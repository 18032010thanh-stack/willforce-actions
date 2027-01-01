from episode import qa,image,bounds,beam,hammer,pair
import subprocess,sys,os
from PIL import Image,ImageChops
import rolling
from math import *
import numpy as np
import scale
qa()
times=[[3,17,35,50,71,90,110,132,133,134,146,182],[14,19,20,21,33,34,35,71,103,127,164,180],[21,35,36,37,82,83,84,138,139,140,160,189],[14,31,50,51,52,68,81,82,83,94,126,149],[15,36,57,58,59,78,91,110,141,171,194,212]]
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
    for row,n in enumerate([[1,5,11],[2,7,11],[0,8,11],[1,5,11],[0,3,11]][k]):
        x,y=250*(n%3),444*(n//3)
        sheet.paste(src.crop((x,y,x+250,y+444)).resize((202,359)),(202*k,359*row))
sheet.save('sequence-review.jpg',quality=95)
# A reusable pose sheet, drawn by the exact same puppet as the film.
import hero
from PIL import ImageDraw
sheet=Image.new("RGB",(1200,860),"black")
d=ImageDraw.Draw(sheet)
poses=[beam(0)[0],beam(27)[0],beam(147)[0],hammer(22)[0],hammer(36)[0],hammer(49)[0],pair(58,0)[0],pair(101,0)[0]]
for j,h in enumerate(poses):
    h.origin=hero.pt(107+300*(j%4),403+420*(j//4))
    h.scale=1.19
    h.paint(d)
sheet.save('sequence-hero.jpg',quality=96)
