"""Defaults for pet authors. Only explicit capabilities enable special interactions."""
class Pet:
    species = 'pet'
    order = 100
    idle = ()
    labels = {}
    paper, floor = 0xfadfd7, 0xf7beb1
    plush = False
    tug = False
    chase = False
    orange_tip = False
    paw_clearance = 95  # Minimum text hotspot distance in thousandths of pet size.
    # Seconds between searches (min, max), pounce %, sitting/nap duration %.
    roam = (45, 75, 35, 100)
    cursor_pounce = 30  # Chance per close encounter, independent of object play.

class Cat(Pet):
    species = 'cat'

class Dog(Pet):
    species = 'dog'
    labels = {14: '汪一声'}
