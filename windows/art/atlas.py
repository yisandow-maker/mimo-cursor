"""Bake a reusable pose sheet and a self-contained cursor theme for one rig."""
from PIL import Image
from draw import work

def sheet(name,count,make):
    atlas=Image.new('RGBA',(1536,128*(count//12)))
    for i in range(count):
        pic=make(i)
        x,y,X,Y=pic.getchannel('A').point(lambda v:255 if v>120 else 0).getbbox()
        assert min(x,y,128-X,128-Y)>0,(name,i,x,y,X,Y)
        atlas.paste(pic,(i%12*128,i//12*128))
    atlas.save(work/(name+'.png'))
    return atlas
