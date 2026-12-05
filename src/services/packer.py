"""First Fit Decreasing- ja Extreme Points -pakkaus."""

from .geometry import (
    boxes_overlap,
    get_orientations,
    restore_packing_result,
    scale_packing_inputs,
)
from .models import Container, PackingResult, Placement, calculate_volume


def can_place(container, point, dimensions):
    """Tarkistaa sijoituksen kontin rajat ja aiemmat paketit.

    `container` on tutkittava kontti, `point` on (x, y, z) ja `dimensions`
    ovat paketin kolme sivumittaa. Palauttaa `True`, jos sijoitus on kelvollinen.
    """
    for axis in range(3):
        coordinate = point[axis]
        size = dimensions[axis]
        container_size = container.dimensions[axis]

        if coordinate < 0:
            return False
        if coordinate + size > container_size:
            return False

    for old_placement in container.placements:
        if boxes_overlap(point, dimensions, old_placement):
            return False

    return True


def add_new_extreme_points(container, placement):
    """Lisää konttiin paketin sivujen muodostamat kolme uutta sijoituspistettä.

    Muokkaa `container.extreme_points`-joukkoa eikä palauta arvoa.
    """
    x = placement.position[0]
    y = placement.position[1]
    z = placement.position[2]

    width = placement.dimensions[0]
    height = placement.dimensions[1]
    depth = placement.dimensions[2]

    container.extreme_points.add((x + width, y, z))
    container.extreme_points.add((x, y + height, z))
    container.extreme_points.add((x, y, z + depth))


def try_place_package(container, package_id, dimensions):
    """Sijoittaa paketin ensimmäiseen kelvolliseen ääripisteeseen.

    `container` on kohdekontti, `package_id` paketin tunniste ja `dimensions`
    alkuperäiset mitat. Palauttaa luodun `Placement`-olion tai `None`, jos
    paketti ei mahdu konttiin.
    """
    points = sorted(container.extreme_points)
    package_orientations = get_orientations(dimensions)

    for point in points:
        for orientation in package_orientations:
            if can_place(container, point, orientation):
                placement = Placement(package_id, orientation, point)
                container.placements.append(placement)
                container.extreme_points.discard(point)
                add_new_extreme_points(container, placement)
                return placement

    return None


def pack_packages(container_dimensions, packages):
    """Pakkaa paketit FFD- ja EP-heuristiikalla.

    Paketit järjestetään ensin tilavuuden mukaan ja sen jälkeen jokainen
    paketti sijoitetaan ensimmäiseen sopivaan konttiin ja ääripisteeseen.

    Kontin mitat (`container_dimensions`) ja pakettien pari-lista (`packages`)
    hyväksyvät kolme äärellistä, positiivista kokonais- tai desimaalilukua.
    Desimaalit tulkitaan `str`-esityksensä mukaisina kymmenkantaisina arvoina.
    Palauttaa `PackingResult`-olion, jossa ovat kontit ja sijoittamatta jääneet
    pakettitunnisteet. Mitat ja koordinaatit ovat tarkkoja `Decimal`-arvoja;
    visualisointi muuntaa ne liukuluvuiksi piirtovaiheessa. Virheelliset mitat
    aiheuttavat `ValueError`-poikkeuksen.
    """
    scale, scaled_container, scaled_packages = scale_packing_inputs(
        container_dimensions,
        packages,
    )

    # Suurimmat paketit yritetään sijoittaa ensin.
    ordered_packages = sorted(
        scaled_packages,
        key=lambda package: calculate_volume(package[1]),
        reverse=True,
    )

    containers = []
    unpacked_package_ids = []

    for package_id, dimensions in ordered_packages:
        package_was_placed = False

        # Kokeillaan olemassa olevat kontit järjestyksessä eli First Fit.
        for container in containers:
            placement = try_place_package(container, package_id, dimensions)
            if placement is not None:
                package_was_placed = True
                break

        if package_was_placed:
            continue

        # Jos paketti ei mahdu vanhoihin kontteihin, kokeillaan uutta.
        new_container = Container(scaled_container)
        placement = try_place_package(new_container, package_id, dimensions)

        if placement is None:
            unpacked_package_ids.append(package_id)
        else:
            containers.append(new_container)

    return restore_packing_result(
        PackingResult(containers, unpacked_package_ids),
        scale,
    )
