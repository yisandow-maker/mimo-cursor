"""Bake upright lettering and short, medium and full walking strides for the three cats."""
from draw import work,pose
from PIL import Image
sheet=Image.new('RGBA',(1536,42*128))
for g in range(3):
    for i in range(12):
        for k,row in enumerate((6,14)):
            sheet.paste(pose(row,i,g,True),(128*i,128*(g*2+k)))
    # Six lettering rows, followed by three four-row cycles per cat.
    for band,length in enumerate((4.8,9,13.5)):
        for k in range(48):
            img=pose(1,k/4,g,walk_length=length)
            assert img.getchannel('A').getbbox()
            sheet.paste(img,((k%12)*128,(6+g*12+band*4+k//12)*128))
sheet.save(work/'facing.png')
