"""Local drawing recipe for schnauzer."""
style = 4


def extras(strip):
    import schnauzer
    strip('rest',72,lambda k:schnauzer.special(24+k//12,k%12))
    strip('turn',48,schnauzer.chase)
    strip('tug',48,schnauzer.tug)
    strip('slide',36,schnauzer.slide)
    strip('waitplay',36,schnauzer.waitplay,'actions')
