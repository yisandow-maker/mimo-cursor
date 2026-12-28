"""雪纳瑞的独立伙伴定义。"""
from breeds import Schnauzer

class Companion(Schnauzer):
    original = 'schnauzer'
    theme = 'Schnauzer'
    idle = (('invite','叼公仔邀你抢','放下公仔'), ('listen','歪头听声','竖起耳朵'))
    labels = {5:'扒公仔进窝',6:'抱公仔睡觉',12:'开心摇尾',14:'汪一声'}
    plush = True
    name = '雪纳瑞'
    order = 50
    tug = True
    tug_grip_y = 16
    chase = True
    roam = (22, 38, 65, 70)
    cursor_pounce = 70
    paw_clearance = 104
