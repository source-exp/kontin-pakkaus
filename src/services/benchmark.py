"""Suorituskykyvertailu heuristiikan ja eksaktin haun välillä."""

from fractions import Fraction
from math import ceil
from statistics import median
import time

from .exact import find_exact_packing
from .packing import pack_packages

BENCHMARK_PACKAGE_FAMILIES = {
    "mixed": (
        (5, 4, 3),
        (3, 5, 4),
        (5, 3, 3),
        (4, 4, 4),
        (5, 5, 2),
        (3, 4, 5),
        (4, 3, 4),
        (2, 5, 5),
    ),
    "cubes": ((2, 2, 2), (3, 3, 3), (4, 4, 4)),
    "long-thin": (
        (8, 1, 1),
        (1, 8, 1),
        (1, 1, 8),
        (7, 2, 1),
        (2, 7, 1),
        (1, 2, 7),
        (9, 1, 1),
        (1, 9, 1),
    ),
}


def compare_results(container_dimensions, packages, exact_package_limit=8):
    """Mittaa ja vertailee heuristiikkaa sekä eksaktia hakua.

    `container_dimensions` antaa kontin sivut, `packages` sisältää
    `(tunniste, mitat)`-pareja ja `exact_package_limit` asettaa tarkan haun
    syöterajan. Palauttaa molempien tulosten konttimäärät, ajoajat ja
    sijoittamatta jääneet tunnisteet. Ylitetty pakettiraja aiheuttaa
    `ValueError`-poikkeuksen.
    """
    if len(packages) > exact_package_limit:
        raise ValueError(
            f"Vertailu tukee korkeintaan {exact_package_limit} pakettia"
        )

    start = time.perf_counter()
    heuristic = pack_packages(container_dimensions, packages)
    heuristic_time = time.perf_counter() - start

    start = time.perf_counter()
    exact = find_exact_packing(container_dimensions, packages)
    exact_time = time.perf_counter() - start

    return {
        "heuristic_container_count": heuristic.container_count,
        "exact_container_count": exact.container_count,
        "heuristic_seconds": heuristic_time,
        "exact_seconds": exact_time,
        "heuristic_unpacked": heuristic.unpacked_package_ids,
        "exact_unpacked": exact.unpacked_package_ids,
    }


def _create_benchmark_packages(package_count, package_family):
    """Muodostaa toistettavan pakettijonon nimetystä syöteluokasta."""
    package_sizes = BENCHMARK_PACKAGE_FAMILIES[package_family]
    return [
        (
            f"paketti-{number + 1}",
            package_sizes[number % len(package_sizes)],
        )
        for number in range(package_count)
    ]


def _volume_lower_bound(container_dimensions, packages):
    """Laskee kontin tilavuuteen perustuvan tarkan kokonaislukualarajan."""
    if not packages:
        return 0

    package_volume = sum(
        (
            Fraction(str(width))
            * Fraction(str(height))
            * Fraction(str(depth))
        )
        for _package_id, (width, height, depth) in packages
    )
    container_volume = (
        Fraction(str(container_dimensions[0]))
        * Fraction(str(container_dimensions[1]))
        * Fraction(str(container_dimensions[2]))
    )
    return ceil(package_volume / container_volume)


def run_benchmark(
    container_dimensions,
    package_counts,
    repetitions=9,
    package_family="mixed",
):
    """Mittaa algoritmit kiinteillä syötemäärillä ja pakettiperheillä.

    `container_dimensions` on kontin koko ja `package_counts` sisältää
    mitattavat pakettimäärät. `repetitions` määrittää toistojen määrän.
    `package_family` valitsee `mixed`, `cubes` tai `long-thin` -syöteluokan.
    Palauttaa listan mittaustuloksia, joiden ajat ovat toistojen mediaaneja.
    Tulosrivi sisältää ajat, konttimäärät, sijoittamatta jääneiden määrät,
    tilavuuden alarajan ja tarkan haun suhteen heuristiikan tulokseen.
    Eksakti haku suoritetaan enintään kahdeksalle paketille. Kaikki
    testipaketit tuotetaan deterministisesti. Virheelliset määrät aiheuttavat
    `ValueError`-poikkeuksen.
    """
    if isinstance(repetitions, bool) or not isinstance(repetitions, int):
        raise ValueError("Toistojen määrän tulee olla positiivinen kokonaisluku")
    if repetitions < 1:
        raise ValueError("Toistojen määrän tulee olla positiivinen kokonaisluku")
    if package_family not in BENCHMARK_PACKAGE_FAMILIES:
        raise ValueError(
            "Tuntematon pakettiperhe. Valitse mixed, cubes tai long-thin"
        )

    results = []

    for package_count in package_counts:
        if isinstance(package_count, bool) or not isinstance(package_count, int):
            raise ValueError("Pakettimäärän tulee olla epänegatiivinen kokonaisluku")
        if package_count < 0:
            raise ValueError("Pakettimäärän tulee olla epänegatiivinen kokonaisluku")

        packages = _create_benchmark_packages(package_count, package_family)
        heuristic_times = []
        exact_times = []
        heuristic = None
        exact = None

        for _attempt in range(repetitions):
            start = time.perf_counter()
            heuristic = pack_packages(container_dimensions, packages)
            heuristic_times.append(time.perf_counter() - start)

            if package_count <= 8:
                start = time.perf_counter()
                exact = find_exact_packing(container_dimensions, packages)
                exact_times.append(time.perf_counter() - start)

        results.append({
            "package_count": package_count,
            "package_family": package_family,
            "heuristic_seconds": median(heuristic_times),
            "exact_seconds": median(exact_times) if exact_times else None,
            "heuristic_container_count": heuristic.container_count,
            "heuristic_unpacked_count": len(heuristic.unpacked_package_ids),
            "exact_container_count": exact.container_count if exact else None,
            "exact_unpacked_count": (
                len(exact.unpacked_package_ids) if exact else None
            ),
            "volume_lower_bound": _volume_lower_bound(
                container_dimensions,
                packages,
            ),
            "heuristic_to_exact_ratio": (
                heuristic.container_count / exact.container_count
                if exact and exact.container_count > 0
                else None
            ),
        })

    return results
