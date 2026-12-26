"""Bake text upright for right-facing cats. All other poses share mirrored frames."""
from draw import work,pose
from PIL import Image
sheet=Image.new('RGBA',(1536,768))
for g in range(3):
    for i in range(12):
        for k,row in enumerate((6,14)):
            sheet.paste(pose(row,i,g,True),(128*i,128*(g*2+k)))
sheet.save(work/'facing.png')
