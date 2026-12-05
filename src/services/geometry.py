"""Pakkauksessa tarvittavia yksinkertaisia geometriatoimintoja."""

from decimal import Decimal
from itertools import permutations


def validate_dimensions(dimensions, name):
    """Tarkistaa, että mitoissa on kolme äärellistä positiivista lukua."""
    if len(dimensions) != 3:
        raise ValueError(f"{name} mittojen tulee olla kolme positiivista lukua")

    for dimension in dimensions:
        if isinstance(dimension, bool) or not isinstance(
            dimension, (int, float, Decimal)
        ):
            raise ValueError(f"{name} mittojen tulee olla kolme positiivista lukua")
        try:
            decimal_dimension = Decimal(str(dimension))
        except (ValueError, ArithmeticError):
            raise ValueError(
                f"{name} mittojen tulee olla kolme positiivista lukua"
            ) from None
        if not decimal_dimension.is_finite() or decimal_dimension <= 0:
            raise ValueError(f"{name} mittojen tulee olla kolme positiivista lukua")


def scale_packing_inputs(container_dimensions, packages):
    """Muuntaa desimaalimitat yhteiselle kokonaislukuruudukolle."""
    validate_dimensions(container_dimensions, "Kontin")
    package_list = list(packages)
    for package_id, dimensions in package_list:
        validate_dimensions(dimensions, f"Paketin {package_id}")

    all_dimensions = list(container_dimensions)
    all_dimensions.extend(
        dimension
        for _package_id, package_dimensions in package_list
        for dimension in package_dimensions
    )
    decimals = [Decimal(str(dimension)) for dimension in all_dimensions]
    precision = max(
        0,
        *(-value.as_tuple().exponent for value in decimals),
    )
    scale = 10 ** precision

    def convert(dimensions):
        converted = []
        for value in dimensions:
            decimal_value = Decimal(str(value))
            sign, digits, exponent = decimal_value.as_tuple()
            integer = int("".join(str(digit) for digit in digits))
            integer *= 10 ** (exponent + precision)
            converted.append(-integer if sign else integer)
        return tuple(converted)

    scaled_container = convert(container_dimensions)
    scaled_packages = [
        (package_id, convert(dimensions))
        for package_id, dimensions in package_list
    ]
    return scale, scaled_container, scaled_packages


def restore_packing_result(result, scale):
    """Palauttaa kokonaislukuruudukon tuloksen täsmällisinä Decimal-arvoina.

    `result` sisältää skaalatun pakkaustuloksen ja `scale` on skaalausfunktion
    tuottama kymmenpotenssi. Palauttaa saman tulosolion muokattuna.
    """
    precision = len(str(scale)) - 1

    def restore(value):
        decimal_value = Decimal(value)
        sign, digits, exponent = decimal_value.as_tuple()
        return Decimal((sign, digits, exponent - precision))

    for container in result.containers:
        container.dimensions = tuple(restore(value) for value in container.dimensions)
        container.extreme_points = {
            tuple(restore(value) for value in point)
            for point in container.extreme_points
        }
        for placement in container.placements:
            placement.dimensions = tuple(
                restore(value) for value in placement.dimensions
            )
            placement.position = tuple(
                restore(value) for value in placement.position
            )
    return result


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
        start = Decimal(str(point[axis]))
        size = Decimal(str(dimensions[axis]))
        other_start = Decimal(str(placement.position[axis]))
        other_size = Decimal(str(placement.dimensions[axis]))

        # Jos laatikot eivät leikkaa yhdellä akselilla, ne eivät voi leikata toisiaan.
        if start >= other_start + other_size:
            return False
        if other_start >= start + size:
            return False

    return True
