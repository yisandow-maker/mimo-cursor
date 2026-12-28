"""Local drawing recipe for ginger."""
style = 1


def extras(strip):
    import tabby
    strip('rest',72,lambda k:tabby.rest(24+k//12,k%12))
