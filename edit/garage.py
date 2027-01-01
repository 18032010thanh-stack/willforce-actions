"""Track the garage wall and composite a hanging tool rack."""
import hashlib
import subprocess

import cv2 as cv
import numpy as np

cv.setNumThreads(2)
FPS = 30000 / 1001
NAME = 'Chau-cay-va-dung-cu.mp4'
INK = (25, 25, 29, 255)
STEEL = (146, 153, 148, 255)
WOOD = (65, 83, 100, 255)

def rack_image():
    img = np.zeros((185, 245, 4), np.uint8)

    def shape(points, fill):
        path = np.array(points, dtype=np.int32)
        cv.fillPoly(img, [path], fill, cv.LINE_AA)
        cv.polylines(img, [path], True, INK, 2, cv.LINE_AA)

    shape([(7, 15), (234, 15), (234, 160), (7, 160)], WOOD)
    for row in range(26, 154, 14):
        for col in range(17, 225, 14):
            cv.circle(img, (col, row), 1, INK, -1, cv.LINE_AA)
    for x, y in [(15, 22), (226, 22), (15, 153), (226, 153)]:
        cv.circle(img, (x, y), 3, STEEL, -1, cv.LINE_AA)

    # Cordless drill, with chuck, bit and removable battery.
    drill = (49, 135, 182, 255)
    cv.line(img, (57, 29), (57, 54), STEEL, 2, cv.LINE_AA)
    shape([(30, 53), (89, 53), (101, 64), (95, 84), (76, 85),
           (72, 118), (46, 118), (52, 84), (30, 82)], drill)
    shape([(40, 115), (77, 115), (83, 122), (82, 134), (39, 134)], (58, 57, 51, 255))
    shape([(93, 61), (109, 64), (109, 76), (93, 79)], (71, 74, 71, 255))
    cv.line(img, (109, 70), (127, 70), STEEL, 3, cv.LINE_AA)
    for y in [61, 67, 73]:
        cv.line(img, (37, y), (50, y), INK, 2, cv.LINE_AA)

    # Wrench and two screwdrivers on individual hooks.
    shape([(150, 52), (151, 66), (158, 71), (164, 67), (165, 53),
           (172, 62), (170, 78), (161, 85), (161, 137), (151, 137),
           (151, 85), (143, 77), (141, 65)], STEEL)
    cv.circle(img, (156, 130), 3, INK, -1, cv.LINE_AA)
    for x, height, color in [(191, 71, (38, 131, 170, 255)), (214, 60, (96, 129, 78, 255))]:
        cv.line(img, (x, height), (x, 135), STEEL, 3, cv.LINE_AA)
        shape([(x-5, height-15), (x+5, height-15), (x+5, height+19), (x-5, height+19)], color)

    shadow = cv.GaussianBlur(img[:, :, 3], (19, 19), 5) / 255.0
    return img, shadow

RACK, SHADOW = rack_image()

class Wall:
    def __init__(self):
        self.previous = None
        self.shift = np.zeros(2)

    def composite(self, frame):
        gray = cv.resize(cv.cvtColor(frame, cv.COLOR_BGR2GRAY), (540, 960))
        patch = gray[155:385, 100:425].astype(np.float32)
        if self.previous is not None:
            step, response = cv.phaseCorrelate(self.previous, patch)
            if response > .27 and np.linalg.norm(step) < 12:
                self.shift += step
        self.previous = patch

        x, y = np.round([243, 394] + self.shift*2).astype(int)
        height, width = RACK.shape[:2]
        dark = frame[y+6:y+6+height, x+11:x+11+width]
        dark[:] = dark * (1-SHADOW[:, :, None]*.48)
        dest = frame[y:y+height, x:x+width]
        illumination = np.clip(dest.mean() / 88, .61, 1.03)
        alpha = RACK[:, :, 3:4].astype(np.float32)/255
        dest[:] = dest*(1-alpha) + alpha*RACK[:, :, :3]*illumination

def digest(path):
    data = subprocess.check_output(['ffmpeg','-v','error','-i',path,'-map','0:a','-c','copy','-f','adts','-'])
    return hashlib.sha256(data).hexdigest()

def main():
    video = cv.VideoCapture('edit/plate.mp4')
    assert video.isOpened()
    args = ['ffmpeg','-v','error','-f','rawvideo','-pixel_format','bgr24',
            '-video_size','1080x1920','-framerate','30000/1001','-i','-','-i','edit/original.m4a',
            '-map','0:v','-map','1:a','-c:v','libx264','-preset','fast','-crf','16',
            '-vf','delogo=x=413:y=1515:w=254:h=37','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',NAME]
    wall = Wall()
    count = 0
    with subprocess.Popen(args, stdin=subprocess.PIPE) as encoder:
        while True:
            ok, frame = video.read()
            if not ok:
                break
            t = count/FPS
            if 2.14 < t < 2.30 or 28.57 < t < 28.82:
                top = 380 if t < 3 else 650
                area = frame[top:1420]
                blue, green, red = (channel.astype(np.int16) for channel in cv.split(area))
                mask = ((red > 125) & (green*5 < red*2) & (red-blue > 77)).astype(np.uint8)*255
                mask = cv.dilate(mask, np.ones((5, 5), np.uint8))
                if cv.countNonZero(mask):
                    area[:] = cv.inpaint(area, mask, 7, cv.INPAINT_TELEA)
            if 6.68 <= t <= 9.74:
                wall.composite(frame)
            encoder.stdin.write(frame.tobytes())
            count += 1
            if count % 150 == 0:
                print(f'{count} / 1373', flush=True)
        encoder.stdin.close()
        assert encoder.wait() == 0
    assert count == 1373
    assert digest(NAME) == digest('edit/original.m4a')
    print('1373 frames and original AAC verified')

if __name__ == '__main__':
    main()
