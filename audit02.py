from ep02 import qa,image,bounds
import subprocess,sys,os
from PIL import Image,ImageChops
import rolling
from math import *
import numpy as np
import scale
qa()
times=[[8,17,27,39,48,55,74,95,121,145,155,181],[17,26,35,46,55,63,70,80,95,124,145,171],[84,109,112,116,122,131,139,146,151,155,162,178],[17,31,48,57,64,70,78,85,94,110,127,149],[9,33,54,89,111,133,145,154,167,178,193,215]]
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
