"""Reusable breed identities. Pet-specific roles, labels and artwork live with the pet."""
from species import Cat, Dog


class Tabby(Cat):
    rig = 'ginger'


class Ragdoll(Cat):
    rig = 'ragdoll'


class Silver(Cat):
    rig = 'silver'


class Schnauzer(Dog):
    rig = 'dog'
