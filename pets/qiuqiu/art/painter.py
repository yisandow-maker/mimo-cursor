"""Local drawing recipe for qiuqiu."""
style = 2


def extras(strip):
    import loaf
    strip('rest',72,lambda k:loaf.sprite(24+k//12,k%12))
    import qiuqiu
    for j,key in enumerate(qiuqiu.KEYS):
        strip(key,36,lambda k:qiuqiu.pose(36*j+k),'actions')
