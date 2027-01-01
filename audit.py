from episode import qa,image,bounds,scrap_pose,potter,violin_pose,artist,tailor,child
import subprocess,sys,os
from PIL import Image,ImageChops
import rolling
from math import *
import numpy as np
import scale
qa()
times=[[4,19,25,26,27,62,93,110,126,140,159,186],
       [9,13,14,15,46,64,76,94,115,136,157,174],
       [11,22,23,24,57,77,96,112,131,152,165,191],
       [9,12,26,37,58,75,88,105,111,112,132,150],
       [4,18,19,20,53,54,70,96,113,139,181,207]]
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
    for row,n in enumerate([[2,7,11],[0,6,11],[1,6,11],[0,5,11],[2,8,11]][k]):
        x,y=250*(n%3),444*(n//3)
        sheet.paste(src.crop((x,y,x+250,y+444)).resize((202,359)),(202*k,359*row))
sheet.save('sequence-review.jpg',quality=95)
# A reusable pose sheet, drawn by the exact same puppet as the film.
import hero
from PIL import ImageDraw
sheet=Image.new("RGB",(1200,860),"black")
d=ImageDraw.Draw(sheet)
poses=[scrap_pose(26),potter(14),violin_pose(50),artist(15),
       tailor(19),tailor(54),child(112),child(143)]
for j,h in enumerate(poses):
    h.origin=hero.pt(107+300*(j%4),403+420*(j//4))
    h.scale=1.19
    h.paint(d)
sheet.save('sequence-hero.jpg',quality=96)
