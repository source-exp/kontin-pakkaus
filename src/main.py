"""Sovelluksen komentorivikäynnistin.

Ohjelma kysyy kontin mitat ja paketit käyttäjältä. Pakettien syöttäminen
lopetetaan antamalla tyhjä paketin nimi.
"""

from services.packing import pack_packages
from services.benchmark import compare_results
from visualization import show_packing


def ask_dimensions(question):
    """Kysyy käyttäjältä laatikon kolme mittaa."""
    while True:
        try:
            answer = input(f"{question} (leveys korkeus syvyys): ")
            numbers = answer.split()

            if len(numbers) != 3:
                raise ValueError

            dimensions = (float(numbers[0]), float(numbers[1]), float(numbers[2]))
            for dimension in dimensions:
                if dimension <= 0:
                    raise ValueError

            return dimensions
        except ValueError:
            print("Anna kolme positiivista lukua, esimerkiksi: 10 5 4")

def main() -> None:
    """Kysyy tiedot, pakkaa paketit ja näyttää vastauksen."""
    print("Kolmiulotteinen konttipakkaus")
    print("Anna mitat samoissa yksiköissä, esimerkiksi senttimetreinä.")

    container_dimensions = ask_dimensions("Kontin mitat")
    packages = []

    print("Syötä paketit yksi kerrallaan.")
    print("Lopeta antamalla paketille tyhjä nimi.")

    while True:
        package_id = input("Paketin nimi: ").strip()
        if package_id == "":
            break

        package_dimensions = ask_dimensions(f"Paketin {package_id} mitat")
        packages.append((package_id, package_dimensions))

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
        print("Vertailu eksaktiin ratkaisuun:")
        comparison = compare_results(container_dimensions, packages)
        print(
            "  Heuristiikka:",
            comparison["heuristic_container_count"],
            "konttia",
        )
        print(
            "  Eksakti ratkaisu:",
            comparison["exact_container_count"],
            "konttia",
        )
        print(
            f"  Heuristiikan aika: {comparison['heuristic_seconds']:.6f} s"
        )
        print(f"  Eksaktin haun aika: {comparison['exact_seconds']:.6f} s")
    else:
        print()
        print("Eksaktia vertailua ei suoritettu, koska paketteja on yli 8.")

    answer = input(
        "Näytetäänkö pakkaus 3D-projektiossa? (k/e) "
        "HUOM! Jos visualisointia ei näy, paina nuolinäppäimiä: "
    ).strip().lower()
    if answer == "k":
        show_packing(result)


if __name__ == "__main__":
    main()
