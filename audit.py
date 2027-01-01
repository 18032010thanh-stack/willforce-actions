from episode import qa,image,bounds,torch,hammer,pull,builder,crown
import subprocess,sys,os
from PIL import Image,ImageChops
import rolling
from math import *
import numpy as np
import scale
qa()
times=[[4,19,37,51,69,76,93,113,128,149,163,183],[14,35,45,56,57,58,68,84,107,132,156,179],[19,20,21,58,59,82,106,143,157,158,159,190],[16,29,44,58,81,102,113,114,115,125,139,154],[9,18,19,20,45,63,90,112,138,159,185,216]]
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
    for row,n in enumerate([[1,7,11],[0,6,11],[1,6,11],[0,3,11],[1,6,11]][k]):
        x,y=250*(n%3),444*(n//3)
        sheet.paste(src.crop((x,y,x+250,y+444)).resize((202,359)),(202*k,359*row))
sheet.save('sequence-review.jpg',quality=95)
# A reusable pose sheet, drawn by the exact same puppet as the film.
import hero
from PIL import ImageDraw
sheet=Image.new("RGB",(1200,860),"black")
d=ImageDraw.Draw(sheet)
poses=[torch(76)[0],hammer(20)[0],hammer(95)[0],pull(17),pull(146),builder(0),builder(19),crown(217)]
for j,h in enumerate(poses):
    h.origin=hero.pt(107+300*(j%4),403+420*(j//4))
    h.scale=1.19
    h.paint(d)
sheet.save('sequence-hero.jpg',quality=96)
