"""Bake upright lettering and short, medium and full walking strides for the five companions."""
from draw import work,pose
from PIL import Image
import sys
if '--pounce-only' not in sys.argv:
    sheet=Image.new('RGBA',(1536,70*128))
    for g in range(5):
        for i in range(12):
            for k,row in enumerate((6,14)):
                sheet.paste(pose(row,i,g,True),(128*i,128*(g*2+k)))
        for band,length in enumerate((4.8,9,13.5)):
            for k in range(48):
                img=pose(1,k/4,g,walk_length=length)
                assert img.getchannel('A').getbbox()
                sheet.paste(img,((k%12)*128,(10+g*12+band*4+k//12)*128))
    sheet.save(work/'facing.png')

# Five rows per skin, kept separate from the walk and text atlases.
leaps=Image.new('RGBA',(1536,25*128))
review=Image.new('RGB',(12*96,5*96),'#edece8')
for g in range(5):
    for k in range(60):
        im=pose(18,k,g) if 0<k<59 else pose(0,0,g)
        x,y,X,Y=im.getchannel('A').point(lambda v:255 if v>120 else 0).getbbox()
        assert min(x,y,128-X,128-Y)>0,(g,k,x,y,X,Y)
        leaps.paste(im,((k%12)*128,(5*g+k//12)*128))
        poses=(0,10,13,18,23,28,32,36,39,45,48,54)
        if k in poses:
            f=im.resize((96,96),Image.Resampling.LANCZOS)
            review.paste(f,(poses.index(k)*96,g*96),f)
review.save(work/'pounce-review.png')
leaps.save(work/'pounce.png')
