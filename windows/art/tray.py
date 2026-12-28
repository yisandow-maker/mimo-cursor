"""Render compact tray portraits from the selected local painter as the desktop pets."""
from PIL import Image, ImageDraw, ImageFilter
import draw as r

SIZES = (16, 20, 24, 32, 40, 48, 64)

def portrait(index):
    if index == 4:
        import schnauzer as dog
        dog.start()
        dog.face(64,64,1,0,False,.69)
        face=dog.finish().crop((27,27,101,101))
    else:
        r.pose(0, 0, index)  # Initialize the rig palette
        r.cat = r.blank()
        r.d = ImageDraw.Draw(r.cat)
        rig = __import__({1:'tabby',2:'plume',3:'silver'}[index])
        rig.head(64, 68, 0, 1, 1)
        rig.outline()
        face = r.cat
    face = face.crop(face.getbbox())
    scale = 180 / max(face.size)
    face = face.resize(tuple(round(n * scale) for n in face.size), Image.Resampling.LANCZOS)
    canvas = Image.new('RGBA', (192, 192))
    canvas.alpha_composite(face, ((192-face.width)//2, (192-face.height)//2))
    rim = Image.new('RGBA', canvas.size, '#fff8e9')
    rim.putalpha(canvas.getchannel('A').filter(ImageFilter.MaxFilter(11)))
    rim.alpha_composite(canvas)
    return rim
