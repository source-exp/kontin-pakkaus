"""Suorituskykyvertailu heuristiikan ja eksaktin haun välillä."""

import time

from .exact import find_exact_packing
from .packing import pack_packages


def compare_results(container_dimensions, packages, exact_package_limit=8):
    """Mittaa ja vertailee FFD/EP-heuristiikan ja eksaktin haun tuloksia."""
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


def run_benchmark(container_dimensions, package_counts):
    """Mittaa heuristiikan ja tarvittaessa eksaktin haun suoritusajan."""
    results = []

    for package_count in package_counts:
        packages = []
        for number in range(package_count):
            package_id = f"paketti-{number + 1}"
            packages.append((package_id, (1, 1, 1)))

        start = time.perf_counter()
        heuristic = pack_packages(container_dimensions, packages)
        heuristic_seconds = time.perf_counter() - start

        exact_seconds = None
        exact_container_count = None
        if package_count <= 8:
            start = time.perf_counter()
            exact = find_exact_packing(container_dimensions, packages)
            exact_seconds = time.perf_counter() - start
            exact_container_count = exact.container_count

        results.append({
            "package_count": package_count,
            "heuristic_seconds": heuristic_seconds,
            "exact_seconds": exact_seconds,
            "heuristic_container_count": heuristic.container_count,
            "exact_container_count": exact_container_count,
        })

    return results
