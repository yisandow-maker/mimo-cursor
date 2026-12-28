"""银渐层的独立伙伴定义。"""
from breeds import Silver

class Companion(Silver):
    original = 'silver'
    theme = 'Silver'
    paper, floor = 0xe2ebdc, 0xbfd8b9
    idle = (('bowl','猫碗举爪','跳出猫碗'), ('groom','舔鸡腿','放下后腿'))
    name = '银渐层'
    order = 40
    roam = (55, 85, 25, 115)
    cursor_pounce = 25
    paw_clearance = 118
