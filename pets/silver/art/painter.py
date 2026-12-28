"""Local drawing recipe for silver."""
style = 3


def extras(strip):
    import silver
    strip('rest',72,lambda k:silver.special(24+k//12,k%12))
    import play
    strip('parkour',36,play.parkour,'actions')
