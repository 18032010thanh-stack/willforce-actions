"""Prepare an edit of the source with per-frame cup masks."""
import pathlib
import subprocess
import sys

import cv2 as cv
import numpy as np

cv.setNumThreads(2)
FPS = 30000 / 1001

def pot_sprite():
    im = np.zeros((184, 160, 4), np.uint8)
    edge = (23, 25, 42, 255)
    def shape(points, color):
        p = np.array(points, np.int32)
        cv.fillPoly(im, [p], color, cv.LINE_AA)
        cv.polylines(im, [p], True, edge, 3, cv.LINE_AA)

    cv.line(im, (80, 116), (77, 36), (72, 126, 106, 255), 5, cv.LINE_AA)
    for side, height in [(-1, 79), (1, 58), (-1, 47)]:
        tip = (79 + side * (37 if height > 49 else 22), height - 26)
        shape([(79, height + 15), (79 - side * 5, height - 7),
               (tip[0] + side * 2, tip[1] + 4), tip,
               (tip[0] - side * 2, tip[1] + 18)], (75, 157, 118, 255))
        cv.line(im, (79, height + 12), (tip[0], tip[1] + 4),
                (98, 182, 155, 255), 2, cv.LINE_AA)

    shape([(31, 111), (129, 111), (114, 169), (46, 169)], (70, 123, 195, 255))
    shape([(30, 106), (131, 106), (129, 122), (32, 122)], (84, 151, 223, 255))
    cv.ellipse(im, (81, 105), (51, 8), 0, 0, 360, edge, -1, cv.LINE_AA)
    cv.ellipse(im, (81, 105), (45, 4), 0, 0, 360, (42, 61, 85, 255), -1, cv.LINE_AA)
    cv.line(im, (43, 127), (55, 162), (102, 155, 222, 255), 3, cv.LINE_AA)
    return im

SPRITE = pot_sprite()

def recolor_shards(frame, red):
    if not red.any():
        return
    mask = red.astype(bool)
    pixels = frame[mask].astype(np.float32)
    brightness = pixels[:, 2]
    pixels[:, 0] = np.maximum(pixels[:, 0], brightness * .29)
    pixels[:, 1] = np.maximum(pixels[:, 1], brightness * .57)
    pixels[:, 2] *= .89
    frame[mask] = pixels.astype(np.uint8)

def draw_pot(frame, red, t, takeoff, impact):
    count, labels, stats, centers = cv.connectedComponentsWithStats(red)
    if count < 2:
        return
    idx = 1 + np.argmax(stats[1:, cv.CC_STAT_AREA])
    x, y, w, h, area = stats[idx]
    if area < 45:
        return
    padding = max(5, int(h * .20))
    x0, y0 = max(0, x-padding), max(0, y-padding)
    x1, y1 = min(540, x+w+padding), min(960, y+h+padding)
    # Fill the silhouette to cover pale lettering inside the painted red cup.
    component = ((labels[y0:y1, x0:x1] == idx) * 255).astype(np.uint8)
    points = cv.findNonZero(component)
    cv.fillConvexPoly(component, cv.convexHull(points), 255)
    component = cv.dilate(component, cv.getStructuringElement(cv.MORPH_ELLIPSE, (7, 7)))
    roi = frame[y0*2:y1*2, x0*2:x1*2]
    roi[:] = cv.inpaint(roi, cv.resize(component, (roi.shape[1], roi.shape[0])), 6, cv.INPAINT_TELEA)

    cx, cy = centers[idx] * 2
    progress = np.clip((t-takeoff)/(impact-takeoff), 0, 1)
    # Position comes from each source frame. Rotation follows the tossed arc.
    angle = -360 * progress - 9 * np.sin(progress*np.pi)
    scale = max(h, w * .74) * 2 / 69 * .94
    transform = cv.getRotationMatrix2D((80, 136), angle, scale)
    transform[:, 2] += (cx - 80, cy - 136)
    extent = cv.transform(np.float32([[[0, 0], [160, 0], [0, 184], [160, 184]]]), transform)[0]
    left, top = np.maximum(0, np.floor(extent.min(axis=0))).astype(int)
    right, bottom = np.minimum([1080, 1920], np.ceil(extent.max(axis=0))).astype(int)
    if right <= left or bottom <= top:
        return
    transform[:, 2] -= (left, top)
    prop = cv.warpAffine(SPRITE, transform, (right-left, bottom-top))
    alpha = prop[:, :, 3:4].astype(np.float32) / 255
    target = frame[top:bottom, left:right]
    target[:] = prop[:, :, :3]*alpha + target*(1-alpha)

def edit(frame, t):
    if not (t < 6.47 or 25.89 < t < 45.8):
        return
    small = cv.resize(frame, (540, 960), interpolation=cv.INTER_AREA)
    b, g, r = (c.astype(np.int16) for c in cv.split(small))
    red = ((r > 118) & (r-g > 55) & (r-b > 50)).astype(np.uint8)*255
    minimum_y = 455
    if 2.18 < t < 2.36 or 28.55 < t < 28.85:
        minimum_y = 200
    red[:minimum_y] = 0
    if t < 2.30 or 25.89 < t < 28.82:
        throw, impact = (1.56, 2.30) if t < 10 else (27.62, 28.82)
        draw_pot(frame, red, t, throw, impact)
    else:
        recolor_shards(frame, cv.resize(red, (1080, 1920), interpolation=cv.INTER_NEAREST))

if __name__ == '__main__':
    video = pathlib.Path(sys.argv[1])
    out = pathlib.Path(sys.argv[2])
    capture = cv.VideoCapture(str(video))
    assert capture.isOpened(), video
    command = ['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','bgr24',
               '-video_size','1080x1920','-framerate','30000/1001','-i','-',
               '-an','-c:v','libx264','-threads','3','-preset','ultrafast','-crf','20',
               '-pix_fmt','yuv420p',str(out)]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        count = 0
        while True:
            ok, frame = capture.read()
            if not ok:
                break
            edit(frame, count / FPS)
            encoder.stdin.write(frame.tobytes())
            count += 1
        encoder.stdin.close()
        assert encoder.wait() == 0 and count == 1373, count
