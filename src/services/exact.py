"""Täydellinen backtracking-haku pienille pakkaustilanteille."""

from itertools import product

from .geometry import (
    get_orientations,
    restore_packing_result,
    scale_packing_inputs,
)
from .models import Container, PackingResult, Placement, calculate_volume
from .packer import can_place


def get_candidate_coordinates(packages, container_size):
    """Muodostaa akselin mahdolliset alkukoordinaatit kokonaislukuruudukolla.

    `packages` sisältää tunniste- ja mittapareja ja `container_size` on akselin
    koko samalla ruudukolla. Palauttaa järjestetyn listan osasummakoordinaatteja.
    """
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
    """Etsii syötteelle pienimmän konttimäärän eksaktilla haulla.

    `container_dimensions` on kontin kolme mittaa ja `packages` sisältää
    `(tunniste, mitat)`-pareja. Mitat voivat olla äärellisiä positiivisia
    kokonais- tai desimaalilukuja; desimaalit käsitellään täsmällisesti
    kymmenkantaisina arvoina. Palauttaa `PackingResult`-olion, jonka mitat ja
    koordinaatit ovat tarkkoja `Decimal`-arvoja. Yli kahdeksan konttiin
    mahtuvaa pakettia aiheuttaa `ValueError`-poikkeuksen.
    """
    scale, container_dimensions, packages = scale_packing_inputs(
        container_dimensions,
        packages,
    )
    placeable_packages = []
    unpacked_package_ids = []

    for package_id, dimensions in packages:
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
        return restore_packing_result(
            PackingResult([], unpacked_package_ids),
            scale,
        )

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
            return restore_packing_result(
                PackingResult(containers, unpacked_package_ids),
                scale,
            )

    return restore_packing_result(
        PackingResult([], unpacked_package_ids),
        scale,
    )


def search_packing(
    container_dimensions,
    packages,
    candidate_coordinates,
    containers,
    container_limit,
):
    """Etsii kelvollisen sijoituksen rajoitetulla backtracking-haulla.

    `container_dimensions`, `packages` ja `candidate_coordinates` ovat
    yhteisellä kokonaislukuruudukolla. `containers` on muokattava hakutila ja
    `container_limit` sallittu konttien enimmäismäärä. Palauttaa `True`, kun
    kaikki paketit on sijoitettu; epäonnistunut haara perutaan ennen `False`-
    palautusta.
    """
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
    """Palauttaa paketin kaikki kelvolliset sijoitukset yhteen konttiin.

    `container`, `package_id`, `dimensions` ja akselikohtaiset
    `candidate_coordinates` käyttävät samaa kokonaislukuruudukkoa. Palauttaa
    listan `Placement`-olioita; tyhjä lista tarkoittaa, ettei sijoitusta löydy.
    """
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
