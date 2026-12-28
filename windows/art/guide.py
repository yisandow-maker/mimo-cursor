"""Pack the real wand and plush cursor frames for the offline native guides."""
from PIL import Image
from suite import rates, render, fetch, pointer, work
from pointers import resize

def build(dest):
    head = fetch.portrait()
    # Ten rows per theme. Four animated roles, then single cells indexed by role.
    atlas = Image.new('RGBA', (12*96, 20*96))
    for dog in (False, True):
        for role in range(17):
            animated = role in rates
            offset = (0,2,3,14).index(role)*24 if animated else 96+role
            for frame in range(24 if animated else 1):
                if not dog:
                    pic, _ = render(role, frame)
                elif role in (4,6,8,9,10,11,12,13):
                    pic, _, _ = pointer(role,4,frame,role==6,head)
                else:
                    pic, _ = fetch.render(role,frame,head)
                k = dog*120 + offset + frame
                assert pic.getbbox()
                atlas.paste(resize(pic,96), (k%12*96,k//12*96))
    atlas.save(dest/'guide.png')

if __name__ == '__main__':
    build(work)
