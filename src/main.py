"""Sovelluksen komentorivikäynnistin.

Ohjelma kysyy kontin mitat ja paketit käyttäjältä. Pakettien syöttäminen
lopetetaan antamalla tyhjä paketin nimi.
"""

import json

from services.geometry import validate_dimensions
from services.packing import pack_packages
from services.benchmark import compare_results
from services.file_io import read_packing_input
from visualization import show_packing


def ask_three_dimensions(question: str) -> tuple[float, float, float]:
    """Palauttaa mitat leveys-, korkeus- ja syvyysjärjestyksessä.

    Args:
        question: Käyttäjälle näytettävä mittakysymyksen nimi.

    Returns:
        Kolme äärellistä positiivista lukua.
    """
    while True:
        try:
            answer = input(f"{question} (leveys korkeus syvyys): ")
            numbers = answer.split()

            if len(numbers) != 3:
                raise ValueError

            dimensions = (float(numbers[0]), float(numbers[1]), float(numbers[2]))
            validate_dimensions(dimensions, "Syötteen")
            return dimensions
        except ValueError:
            print("Anna kolme positiivista lukua, esimerkiksi: 10 5 4")


def ask_packages():
    """Kysyy käyttäjältä paketit yksi kerrallaan."""
    packages = []
    print("Syötä paketit yksi kerrallaan.")
    print("Lopeta antamalla paketille tyhjä nimi.")
    print()

    while True:
        package_id = input("Paketin nimi: ").strip()
        if package_id == "":
            break

        package_dimensions = ask_three_dimensions(f"Paketin {package_id} mitat")
        packages.append((package_id, package_dimensions))

    return packages


def read_input():
    """Lukee tiedoston tai pyytää tiedot käyttäjältä."""
    input_path = input(
        "JSON- tai CSV-tiedoston polku "
        "(jätä tyhjäksi käsin syöttämiseen): "
    ).strip()

    if input_path:
        try:
            return read_packing_input(input_path)
        except (OSError, json.JSONDecodeError, ValueError) as error:
            print(f"Tiedoston lukeminen epäonnistui: {error}")
            return None

    print()
    container_dimensions = ask_three_dimensions("Kontin mitat")
    print()
    packages = ask_packages()
    return container_dimensions, packages


def main() -> None:
    """Kysyy tiedot, pakkaa paketit ja näyttää vastauksen."""
    print("Kolmiulotteinen konttipakkaus")
    print("Anna mitat samoissa yksiköissä, esimerkiksi senttimetreinä.")
    print()

    input_data = read_input()
    if input_data is None:
        return

    container_dimensions, packages = input_data

    if len(packages) == 0:
        print("Et syöttänyt yhtään pakettia.")
        return

    result = pack_packages(container_dimensions, packages)

    print()
    print(f"Kontteja tarvitaan: {result.container_count}")
    for number, container in enumerate(result.containers, start=1):
        print(f"Kontti {number}: {len(container.placements)} pakettia")
        print(f"  Täyttöaste: {container.fill_rate:.1%}")

    if result.unpacked_package_ids:
        print("Sijoittamatta jääneet paketit:")
        for package_id in result.unpacked_package_ids:
            print(f"  - {package_id}")
    else:
        print("Kaikki paketit saatiin sijoitettua.")

    if len(packages) <= 8:
        print()
        print("Vertailu tarkkaan hakuun:")
        comparison = compare_results(container_dimensions, packages)
        print(
            "  Heuristiikka:",
            comparison["heuristic_container_count"],
            "konttia",
        )
        print(
            "  Tarkka haku:",
            comparison["exact_container_count"],
            "konttia",
        )
        print(
            f"  Heuristiikan aika: {comparison['heuristic_seconds']:.6f} s"
        )
        print(f"Tarkan haun aika: {comparison['exact_seconds']:.6f} s")
    else:
        print()
        print("Eksaktia vertailua ei suoritettu, koska paketteja on yli 8.")

    print()
    answer = input(
        "Näytetäänkö pakkaus 3D-projektiossa? (k/e) "
    ).strip().lower()
    if answer == "k":
        show_packing(result, container_dimensions)


if __name__ == "__main__":
    main()
