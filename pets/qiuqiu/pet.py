"""布偶的独立伙伴定义。"""
from breeds import Ragdoll

class Companion(Ragdoll):
    original = 'qiuqiu'
    theme = 'Ragdoll'
    paper, floor = 0xdcecfb, 0xb6d7f3
    idle = (('box','钻纸箱','爬出纸箱'), ('belly','摊开晒肚皮','翻身起来'))
    name = '布偶'
    order = 30
    roam = (45, 75, 35, 100)
    cursor_pounce = 40
