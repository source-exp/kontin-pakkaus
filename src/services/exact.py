"""Eksakti vertailuhaku pienille pakkaustilanteille."""

from .geometry import get_orientations, validate_dimensions
from .models import Container, PackingResult, Placement
from .packer import can_place


def find_exact_packing(container_dimensions, packages):
    """Etsii pienimmän kontin määrän, johon kaikki mahdutettavat paketit mahtuvat."""
    validate_dimensions(container_dimensions, "Kontin")

    placeable_packages = []
    unpacked_package_ids = []

    for package_id, dimensions in packages:
        validate_dimensions(dimensions, f"Paketin {package_id}")

        fits = False
        for orientation in get_orientations(dimensions):
            if all(
                orientation[axis] <= container_dimensions[axis]
                for axis in range(3)
            ):
                fits = True
                break

        if fits:
            placeable_packages.append((package_id, dimensions))
        else:
            unpacked_package_ids.append(package_id)

    if len(placeable_packages) == 0:
        return PackingResult([], unpacked_package_ids)

    if len(placeable_packages) > 8:
        raise ValueError("Eksaktia hakua voi käyttää korkeintaan kahdeksalle paketille")

    # Suuret paketit ensin helpottavat hakua.
    placeable_packages = sorted(
        placeable_packages,
        key=lambda package: package[1][0] * package[1][1] * package[1][2],
        reverse=True,
    )

    for container_count in range(1, len(placeable_packages) + 1):
        containers = []
        answer = search_packing(
            container_dimensions,
            placeable_packages,
            containers,
            container_count,
            0,
        )
        if answer:
            return PackingResult(containers, unpacked_package_ids)

    return PackingResult([], unpacked_package_ids)


def search_packing(container_dimensions, packages, containers, container_limit, index):
    """Kokeilee kaikki kelvolliset sijoitukset jollakin kontin määrällä."""
    if index == len(packages):
        return True

    package_id = packages[index][0]
    dimensions = packages[index][1]
    orientations = get_orientations(dimensions)

    # Yritä ensin olemassa olevat kontit.
    for container in containers:
        for point in sorted(container.extreme_points):
            for orientation in orientations:
                if not can_place(container, point, orientation):
                    continue

                placement = Placement(package_id, orientation, point)
                old_points = set(container.extreme_points)
                old_placements = list(container.placements)

                container.placements.append(placement)
                container.extreme_points.discard(point)
                container.extreme_points.add(
                    (point[0] + orientation[0], point[1], point[2])
                )
                container.extreme_points.add(
                    (point[0], point[1] + orientation[1], point[2])
                )
                container.extreme_points.add(
                    (point[0], point[1], point[2] + orientation[2])
                )

                if search_packing(
                    container_dimensions,
                    packages,
                    containers,
                    container_limit,
                    index + 1,
                ):
                    return True

                container.placements = old_placements
                container.extreme_points = old_points

    # Jos uutta konttia saa vielä lisätä, kokeile sitä.
    if len(containers) < container_limit:
        new_container = Container(container_dimensions)
        containers.append(new_container)

        if search_packing(
            container_dimensions,
            packages,
            containers,
            container_limit,
            index,
        ):
            return True

        containers.pop()

    return False
