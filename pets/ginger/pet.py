"""橘猫的独立伙伴定义。"""
from breeds import Tabby

class Companion(Tabby):
    original = 'ginger'
    theme = 'Ginger'
    paper, floor = 0xffe0a3, 0xffc166
    idle = (('slouch','大爷坐','收起后脚'), ('pompom','头顶毛球','躲开毛球'))
    orange_tip = True
    name = '橘猫'
    order = 20
    roam = (75, 120, 15, 145)
    cursor_pounce = 15
