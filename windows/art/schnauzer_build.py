"""Bake the fifth companion, ear anchors and cursor theme, then preview the native sprite sheets."""
from PIL import Image,ImageDraw,ImageFont
from draw import out,work
import suite
from mimo_version import VERSION
from schnauzer import pose,special,chase
from silver_build import sheet,cursors
from textpaw import pose as pat,frame

def sprite(i):
    row,f=divmod(i,12)
    if row<16:return pose(row,f)
    if row<24:return pose(1+(row-16)//4,((row%4)*12+f)/4)
    return special(row,f)

def preview(dog,paw):
    frames=[]
    font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',16)
    beam=Image.open(work/'fetch5-0.png').resize((52,52),Image.Resampling.LANCZOS)
    for j in range(120):
        page=Image.new('RGB',(760,218),'#f4eee5')
        d=ImageDraw.Draw(page)
        for col,label in enumerate(('摇尾巴','扒拉指针','鼻尖顶球','歪头听声')):
            x=col*190
            d.rectangle((x,0,x+189,217),('#f6eddb','#e5ecf7','#f8e5de','#dbeee5')[col])
            d.text((x+95,188),label,font=font,fill='#343442',anchor='mm')
            if col==0:
                pic=frame(dog,(j//5)%12)
            elif col==1:
                pic=frame(paw,j)
                page.paste(beam,(x+4,19),beam)
            else:
                if j<16:row,k=24+col,j*12//16
                elif j<112:row,k=22+col,((j-16)//4)%12
                else:row,k=26+col,round((j-112)*11/7)
                pic=frame(dog,row*12+k)
            pic=pic.resize((176,176),Image.Resampling.LANCZOS)
            page.paste(pic,(x+7,6),pic)
        frames.append(page)
    frames[0].save(out/'预览'/f'Mimo-Schnauzer-v{VERSION}.gif',save_all=True,append_images=frames[1:],duration=40,loop=0,disposal=1)

def preview_turn(turn):
    frames=[]
    font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',16)
    for i in range(48):
        page=Image.new('RGB',(432,216),'#e3eef3')
        d=ImageDraw.Draw(page)
        d.rectangle((216,0,431,215),'#faebdc')
        pic=frame(turn,i).resize((176,176),Image.Resampling.LANCZOS)
        ball=Image.open(work/f'fetch0-{i//3}.png').convert('RGBA')
        for col,label in enumerate(('向上滚动 · 往左追','向下滚动 · 往右追')):
            x=216*col
            page.paste(ball,(x+14,24),ball)
            page.paste(pic,(x+20,3),pic)
            d.text((x+108,190),label,font=font,fill='#343442',anchor='mm')
            pic=pic.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        frames.append(page)
    frames[38].save(work/'turn-sample.png')
    frames[0].save(out/'预览'/f'Mimo-Turn-v{VERSION}.gif',save_all=True,append_images=frames[1:],duration=20,loop=0)

if __name__=='__main__':
    suite.build(dog=True)
    preview_turn(sheet('turn',48,chase))
    dog=sheet('schnauzer',360,sprite)
    paw=sheet('paw-schnauzer',240,lambda i:pat(4,i>=120,i%120))
    cursors(dog,4)
    preview(dog,paw)
