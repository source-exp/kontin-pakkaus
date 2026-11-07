"""First Fit Decreasing- ja Extreme Points -pakkaus."""

from .geometry import boxes_overlap, get_orientations, validate_dimensions
from .models import Container, PackingResult, Placement, calculate_volume


def can_place(container, point, dimensions):
    """Tarkistaa, mahtuuko paketti annettuun pisteeseen."""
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
    """Lisää uuden paketin viereen kolme mahdollista sijoituspistettä."""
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
    """Yrittää sijoittaa paketin kontin ääripisteeseen."""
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
    """
    validate_dimensions(container_dimensions, "Kontin")
    package_list = list(packages)

    for package_id, dimensions in package_list:
        validate_dimensions(dimensions, f"Paketin {package_id}")

    # Suurimmat paketit yritetään sijoittaa ensin.
    ordered_packages = sorted(
        package_list,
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
        new_container = Container(container_dimensions)
        placement = try_place_package(new_container, package_id, dimensions)

        if placement is None:
            unpacked_package_ids.append(package_id)
        else:
            containers.append(new_container)

    return PackingResult(containers, unpacked_package_ids)
