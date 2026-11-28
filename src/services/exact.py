"""Täydellinen backtracking-haku pienille pakkaustilanteille."""

from itertools import product

from .geometry import get_orientations, validate_dimensions
from .models import Container, PackingResult, Placement, calculate_volume
from .packer import can_place


def get_candidate_coordinates(packages, container_size):
    """Muodostaa mahdolliset laatikon alkukoordinaatit yhdellä akselilla."""
    coordinates = {0}

    for _package_id, dimensions in packages:
        old_coordinates = set(coordinates)
        for coordinate in old_coordinates:
            for dimension in set(dimensions):
                new_coordinate = coordinate + dimension
                if new_coordinate <= container_size:
                    coordinates.add(new_coordinate)

    return sorted(coordinates)


def find_exact_packing(container_dimensions, packages):
    """Etsii pienimmän konttimäärän täydellisellä koordinaattihakulla."""
    validate_dimensions(container_dimensions, "Kontin")

    placeable_packages = []
    unpacked_package_ids = []

    for package_id, dimensions in packages:
        validate_dimensions(dimensions, f"Paketin {package_id}")

        orientations = get_orientations(dimensions)
        fits = any(
            all(
                orientation[axis] <= container_dimensions[axis]
                for axis in range(3)
            )
            for orientation in orientations
        )

        if fits:
            placeable_packages.append((package_id, dimensions))
        else:
            unpacked_package_ids.append(package_id)

    if len(placeable_packages) == 0:
        return PackingResult([], unpacked_package_ids)

    if len(placeable_packages) > 8:
        raise ValueError("Tarkkaa hakua voi käyttää korkeintaan kahdeksalle paketille")

    placeable_packages.sort(
        key=lambda package: calculate_volume(package[1]),
        reverse=True,
    )

    candidate_coordinates = []
    for axis in range(3):
        candidate_coordinates.append(
            get_candidate_coordinates(
                placeable_packages,
                container_dimensions[axis],
            )
        )

    package_volume = sum(
        calculate_volume(dimensions)
        for _package_id, dimensions in placeable_packages
    )
    container_volume = calculate_volume(container_dimensions)

    for container_limit in range(1, len(placeable_packages) + 1):
        if package_volume > container_limit * container_volume:
            continue

        containers = []
        if search_packing(
            container_dimensions,
            placeable_packages,
            candidate_coordinates,
            containers,
            container_limit,
        ):
            return PackingResult(containers, unpacked_package_ids)

    return PackingResult([], unpacked_package_ids)


def search_packing(
    container_dimensions,
    packages,
    candidate_coordinates,
    containers,
    container_limit,
):
    """Etsii paketeille kaikki koordinaatti- ja orientaatioyhdistelmät."""
    package_index = sum(len(container.placements) for container in containers)
    if package_index == len(packages):
        return True

    package_id, dimensions = packages[package_index]

    for container in containers:
        placements = get_package_placements(
            container,
            package_id,
            dimensions,
            candidate_coordinates,
        )
        for placement in placements:
            container.placements.append(placement)
            if search_packing(
                container_dimensions,
                packages,
                candidate_coordinates,
                containers,
                container_limit,
            ):
                return True

            container.placements.pop()

    if len(containers) < container_limit:
        new_container = Container(container_dimensions)
        containers.append(new_container)

        placements = get_package_placements(
            new_container,
            package_id,
            dimensions,
            candidate_coordinates,
        )
        for placement in placements:
            new_container.placements.append(placement)
            if search_packing(
                container_dimensions,
                packages,
                candidate_coordinates,
                containers,
                container_limit,
            ):
                return True

            new_container.placements.pop()

        containers.pop()

    return False


def get_package_placements(container, package_id, dimensions, candidate_coordinates):
    """Palauttaa paketin kaikki kelvolliset sijoitukset yhteen konttiin."""
    placements = []
    for orientation in get_orientations(dimensions):
        axis_coordinates = []
        for axis in range(3):
            last_coordinate = container.dimensions[axis] - orientation[axis]
            axis_coordinates.append(
                [
                    coordinate
                    for coordinate in candidate_coordinates[axis]
                    if coordinate <= last_coordinate
                ]
            )

        for position in product(*axis_coordinates):
            if can_place(container, position, orientation):
                placements.append(Placement(package_id, orientation, position))

    return placements
