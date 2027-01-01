import focus,scale,design as art
from PIL import Image
import subprocess,sys
bounds=[0,203,400,609,780,1014]
def image(k,i):
    n=bounds[k+1]-bounds[k]
    im=[focus.frame,scale.frame,art.gym,art.hills,art.summit][k](i)
    art.header(im,k+1)
    if k!=1:im=im.convert("L").convert("RGB")
    fade=min(1,(i+1)/[1,14,14,14,8][k],(n-i-(k!=4))/[10,15,13,15,14][k])
    return im.point([int(x*fade) for x in range(256)]*3)
def qa():
    # Run all pose calculations, skipping rasterization of backgrounds and rocks.
    probe=art.ImageDraw.Draw(Image.new("RGB",(160,160)))
    sky,rock,ramp=art.sky,art.rock,art.ramp
    art.sky=lambda n:Image.new('RGB',(1,1))
    art.ramp=art.sky
    art.rock=lambda *args:None
    for k,n in enumerate([203,197,209,171,234]):
        assert n==bounds[k+1]-bounds[k]
        for i in range(n):
            if k==0:
                art.helmet(probe,(80,80),26*(.91+.61*(1-focus.ease((i/30-.48)/2.77))),art.gold)
                for side in [0,1]:
                    rig=focus.motion(i/30,side)[2]
                    for hand,dist in zip(rig[4],[86,54]):
                        assert art.np.linalg.norm(hand[-1]-rig[5]-rig[6]*dist)<.001
            elif k==1:
                for side in [0,1]:scale.pose(i,side)
                assert abs(art.np.linalg.norm(scale.pans(i)[0]-scale.pans(i)[1])-114)<1e-5
            else:[art.gym,art.hills,art.summit][k-2](i)
    art.sky,art.rock,art.ramp=sky,rock,ramp
    assert int(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=duration_ts','-of','csv=p=0','full.flac']))==1014*1470
    print('1014 frame states and soundtrack passed')
if __name__=='__main__':
    qa()
    if sys.argv[1]=='proof':
        for k,times in enumerate([[0,42,91,140,165,190],[16,60,100,141,156,168],[3,39,62,105,151,190],[21,63,85,103,126,150],[13,66,117,162,192,222]]):
            sheet=Image.new('RGB',(1080,1280))
            for j,i in enumerate(times):
                sheet.paste(image(k,i).resize((360,640),Image.Resampling.LANCZOS),(360*(j%3),640*(j//3)))
            sheet.save(f'check{k}.jpg',quality=94)
    elif sys.argv[1]=='master':
        cmd=['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i','full.flac','-c:v','libx264','-crf','15','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart','Full-HD.mp4']
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as p:
            for k in range(5):
                for i in range(bounds[k+1]-bounds[k]):p.stdin.write(image(k,i).tobytes())
            p.stdin.close()
            assert p.wait()==0
