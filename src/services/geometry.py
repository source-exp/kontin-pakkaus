"""Pakkauksessa tarvittavia yksinkertaisia geometriatoimintoja."""

from itertools import permutations


def validate_dimensions(dimensions, name):
    """Tarkistaa, että mitoissa on kolme positiivista lukua."""
    if len(dimensions) != 3:
        raise ValueError(f"{name} mittojen tulee olla kolme positiivista lukua")

    for dimension in dimensions:
        if dimension <= 0:
            raise ValueError(f"{name} mittojen tulee olla kolme positiivista lukua")


def get_orientations(dimensions):
    """Palauttaa paketin mahdolliset akselikäännöt.

    Esimerkiksi mitat (2, 3, 4) voidaan kokeilla eri järjestyksissä.
    Jos kaksi mittaa ovat samoja, samanlaiset vaihtoehdot poistetaan.
    """
    orientations = []

    for orientation in permutations(dimensions):
        if orientation not in orientations:
            orientations.append(orientation)

    return orientations


def boxes_overlap(point, dimensions, placement):
    """Kertoo, leikkaavatko kaksi laatikkoa toisensa."""
    for axis in range(3):
        start = point[axis]
        size = dimensions[axis]
        other_start = placement.position[axis]
        other_size = placement.dimensions[axis]

        # Jos laatikot eivät leikkaa yhdellä akselilla, ne eivät voi leikata toisiaan.
        if start >= other_start + other_size:
            return False
        if other_start >= start + size:
            return False

    return True
