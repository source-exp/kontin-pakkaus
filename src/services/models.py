"""Pakkauksessa käytettävät yksinkertaiset luokat."""


def calculate_volume(dimensions):
    """Laskee laatikon tilavuuden."""
    return dimensions[0] * dimensions[1] * dimensions[2]


class Placement:
    """Yhden paketin sijainti ja käännetyt mitat."""

    def __init__(self, package_id, dimensions, position):
        """Luo uuden paketin sijoituksen."""
        self.package_id = package_id
        self.dimensions = dimensions
        self.position = position

    @property
    def volume(self):
        """Palauttaa paketin tilavuuden."""
        return calculate_volume(self.dimensions)


class Container:
    """Kontti, johon paketteja sijoitetaan."""

    def __init__(self, dimensions):
        """Luo tyhjän kontin."""
        self.dimensions = dimensions
        self.placements = []
        self.extreme_points = {(0, 0, 0)}

    @property
    def volume(self):
        """Palauttaa kontin tilavuuden."""
        return calculate_volume(self.dimensions)

    @property
    def used_volume(self):
        """Palauttaa kontissa olevien pakettien yhteistilavuuden."""
        total = 0
        for placement in self.placements:
            total += placement.volume
        return total

    @property
    def fill_rate(self):
        """Palauttaa kontin täyttöasteen."""
        return self.used_volume / self.volume


class PackingResult:
    """Pakkausalgoritmin palauttama tulos."""

    def __init__(self, containers, unpacked_package_ids):
        """Luo pakkaamisen tuloksen."""
        self.containers = containers
        self.unpacked_package_ids = unpacked_package_ids

    @property
    def container_count(self):
        """Palauttaa käytettyjen konttien määrän."""
        return len(self.containers)
