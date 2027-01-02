from episode import qa,image,bounds,map_pose,fold_pose,shutter_pose,first_pose,observer,award_pose
import subprocess,sys,os
from PIL import Image,ImageChops
import rolling
from math import *
import numpy as np
import scale
qa()
times=[[4,23,24,25,47,70,94,111,132,161,180,189],
       [12,17,18,19,36,48,76,108,124,146,157,177],
       [9,14,15,16,48,72,89,112,136,158,173,192],
       [8,13,14,15,48,70,98,112,131,132,141,151],
       [7,29,54,85,110,113,135,180,181,191,207,218]]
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
    for row,n in enumerate([[2,6,11],[2,6,11],[2,7,11],[2,7,11],[2,5,10]][k]):
        x,y=250*(n%3),444*(n//3)
        sheet.paste(src.crop((x,y,x+250,y+444)).resize((202,359)),(202*k,359*row))
sheet.save('sequence-review.jpg',quality=95)
# A reusable pose sheet, drawn by the exact same puppet as the film.
import hero
from PIL import ImageDraw
sheet=Image.new("RGB",(1200,860),"black")
d=ImageDraw.Draw(sheet)
poses=[map_pose(24),fold_pose(18),shutter_pose(15),first_pose(14),
       observer(132),first_pose(153),award_pose(181),award_pose(207)]
for j,h in enumerate(poses):
    h.origin=hero.pt(107+300*(j%4),403+420*(j//4))
    h.scale=1.19
    h.paint(d)
sheet.save('sequence-hero.jpg',quality=96)
