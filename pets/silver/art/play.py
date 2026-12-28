"""Silver's two-beat parkour, in 128 px pose space."""
from math import sin, pi
from PIL import Image, ImageDraw, ImageFilter

import draw as r
from draw import S, blank, oval, stroke
from silver import head, bib, tail, outline, snow, coat, shade


def ease(x):
    x = min(1, max(0, x))
    return x*x*(3-2*x)


def start():
    r.cat = blank()
    r.d = ImageDraw.Draw(r.cat)


def finish(air=0):
    outline()
    scene = blank()
    r.d = ImageDraw.Draw(scene)
    oval(65, 107, 35-14*air, 5-air, (20, 15, 20, round(54-32*air)))
    scene = scene.filter(ImageFilter.GaussianBlur(3*S))
    halo = Image.new('RGBA', scene.size, snow)
    mask = r.cat.getchannel('A').resize((128, 128))
    halo.putalpha(mask.filter(ImageFilter.MaxFilter(5)).resize(scene.size))
    scene.alpha_composite(halo)
    scene.alpha_composite(r.cat)
    return scene.resize((128, 128), Image.Resampling.LANCZOS)


def leg(x, y, bend, X, Y, front=True):
    for color, w in ((shade, 7.4), (snow if front else '#e2e6ec', 6.4)):
        stroke(color, (w+1, w-.4), x, y, x+bend, y+(Y-y)*.45, X+bend*.3, Y, X, Y)


# Hips, head, front toes, back toes, tail tip and rotation around the
# gathered body. The front feet catch the landing before the hind feet.
STAND = (67, 77, 40, 60, 50, 103, 72, 98, 94, 29, 0)
LOAD = (82, 83, 40, 79, 35, 103, 79, 98, 101, 35, 0)
FLIGHT = (
    (80, 75, 39, 63, 30, 88, 81, 98, 108, 46, 0),
    (77, 64, 37, 49, 22, 63, 91, 89, 112, 57, 0),
    (76, 55, 38, 41, 25, 65, 93, 71, 113, 61, 0),
    (75, 48, 42, 44, 46, 69, 79, 70, 102, 73, 12),
    (76, 46, 45, 49, 54, 69, 69, 69, 81, 80, 54),
    (76, 46, 45, 49, 55, 68, 67, 67, 66, 80, 115),
    (76, 46, 45, 49, 55, 68, 67, 67, 59, 80, 180),
    (76, 46, 45, 49, 55, 68, 67, 67, 62, 80, 245),
    (76, 56, 44, 59, 51, 81, 72, 77, 77, 88, 306),
    (78, 55, 42, 58, 36, 88, 81, 76, 102, 69, 344),
    (81, 64, 38, 71, 28, 103, 85, 86, 110, 49, 0),
    (81, 79, 37, 80, 31, 103, 80, 98, 105, 32, 0),
    (78, 85, 41, 80, 36, 103, 71, 98, 93, 34, 0),
    (73, 72, 40, 65, 40, 91, 76, 98, 104, 42, 0),
    (76, 62, 36, 54, 29, 78, 91, 90, 110, 55, 0),
    (79, 56, 35, 49, 21, 68, 101, 75, 113, 55, 0),
    (80, 54, 34, 49, 21, 69, 103, 66, 114, 48, 0),
    (79, 56, 34, 53, 21, 76, 102, 68, 114, 42, 0),
    (77, 61, 34, 61, 21, 88, 97, 74, 111, 34, 0),
    (74, 69, 34, 72, 22, 103, 86, 84, 106, 28, 0),
    (72, 81, 34, 79, 26, 103, 73, 98, 98, 24, 0),
    (68, 81, 35, 73, 34, 103, 67, 98, 91, 21, 0),
    (66, 77, 38, 64, 44, 103, 69, 98, 91, 25, 0),
    STAND,
)


def parkour(frame):
    if frame in (0, 35):
        return r.pose(0, 0, 3)
    start()
    if frame < 12:
        k = ease(frame/11)
        pose = [a+(b-a)*k for a, b in zip(STAND, LOAD)]
        pose[0] += 3*k*sin(frame*1.6)
        pose[8] += 9*sin(frame*1.6-.7)*k
        pose[9] -= 13*sin(pi*k)
    else:
        pose = FLIGHT[frame-12]
    bx, by, x, y, fx, fy, rx, ry, tx, ty, angle = pose
    tuck = ease((90-tx)/21) if angle else 0
    air = max(0, min(1, (99-max(ry, fy-4))/30))
    tail(bx+10, by, bx+29, by-4, min(115, tx+10+28*tuck), ty+14, tx, ty)
    for j in (-1, 1):
        gap = 8-6*tuck
        leg(bx+j*5, by+4, -5, rx+j*gap, ry+2*j, j>0)
    stroke(coat, (15, 17), x+12, y+13, x+19, y+11, bx-9, by-6, bx, by)
    oval(bx, by, 17, 17, coat)
    oval(bx-7, by+6, 15, 9, '#eef1f5')
    for j in (-1, 1):
        leg(x+12+j*4, y+12, 3, fx+j*(7-4*tuck), fy+2*j, j>0)
    bib(x+6, y, .8*air)
    head(x, y, 4+(by-y-17)*.48, 0 if frame in (17, 18, 19, 23, 32) else 1,
         .15, glare=.5+.44*min(frame/9, 1))
    if angle:
        r.cat = r.spin(r.cat, angle, 64, by+5)
    return finish(air)
