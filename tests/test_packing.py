"""Testit pakkausalgoritmeille."""

from decimal import Decimal
from itertools import permutations
import random
import unittest
from unittest.mock import patch

from services.geometry import (
    boxes_overlap,
    get_orientations,
    restore_packing_result,
    scale_packing_inputs,
)
import services.exact
from services.exact import find_exact_packing, search_packing
from services.models import Container, PackingResult, Placement
from services.packer import can_place
from services.packing import pack_packages
from services.benchmark import (
    _create_benchmark_packages,
    compare_results,
    run_benchmark,
)


def boxes_overlap_independently(first, second):
    """Tarkistaa laatikoiden leikkauksen ilman tuotannon geometriakoodia."""
    for axis in range(3):
        first_start = Decimal(str(first.position[axis]))
        first_end = first_start + Decimal(str(first.dimensions[axis]))
        second_start = Decimal(str(second.position[axis]))
        second_end = second_start + Decimal(str(second.dimensions[axis]))
        if first_start >= second_end or second_start >= first_end:
            return False
    return True


def assert_valid_packing(test_case, container_dimensions, packages, result):
    """Tarkistaa pakkauksen rajat, yksikäsitteiset paketit ja päällekkäisyydet."""
    expected_ids = [package_id for package_id, _dimensions in packages]
    actual_ids = [
        placement.package_id
        for container in result.containers
        for placement in container.placements
    ] + result.unpacked_package_ids
    test_case.assertCountEqual(actual_ids, expected_ids)

    original_dimensions = dict(packages)
    for container in result.containers:
        test_case.assertEqual(
            tuple(Decimal(str(value)) for value in container.dimensions),
            tuple(Decimal(str(value)) for value in container_dimensions),
        )
        for index, placement in enumerate(container.placements):
            test_case.assertEqual(
                sorted(Decimal(str(value)) for value in placement.dimensions),
                sorted(
                    Decimal(str(value))
                    for value in original_dimensions[placement.package_id]
                ),
            )
            test_case.assertEqual(
                Decimal(str(placement.volume)),
                (
                    Decimal(str(original_dimensions[placement.package_id][0]))
                    * Decimal(str(original_dimensions[placement.package_id][1]))
                    * Decimal(str(original_dimensions[placement.package_id][2]))
                ),
            )
            for axis in range(3):
                test_case.assertGreaterEqual(placement.position[axis], 0)
                test_case.assertLessEqual(
                    Decimal(str(placement.position[axis]))
                    + Decimal(str(placement.dimensions[axis])),
                    Decimal(str(container_dimensions[axis])),
                )
            for other_placement in container.placements[index + 1:]:
                test_case.assertFalse(
                    boxes_overlap_independently(
                        placement,
                        other_placement,
                    )
                )


class TestPacking(unittest.TestCase):
    """Pakkausalgoritmien yksikkötestit."""

    def test_pakkaa_paketit_ilman_paallekkayksia(self) -> None:
        """Paketit sijoitetaan ilman päällekkäisyyksiä."""
        result = pack_packages(
            (10, 10, 10),
            [("A", (5, 5, 5)), ("B", (5, 5, 5))],
        )

        self.assertEqual(result.unpacked_package_ids, [])
        self.assertEqual(result.container_count, 1)
        self.assertEqual(len(result.containers[0].placements), 2)
        self.assertEqual(result.containers[0].fill_rate, 0.25)
        self.assertFalse(
            boxes_overlap(
                result.containers[0].placements[0].position,
                result.containers[0].placements[0].dimensions,
                result.containers[0].placements[1],
            )
        )

    def test_luo_uuden_kontin_kun_paketit_eivat_mahdu_samaan(self) -> None:
        """Uusi kontti luodaan, kun paketit eivät mahdu samaan konttiin."""
        result = pack_packages(
            (4, 4, 4),
            [("A", (4, 4, 4)), ("B", (4, 4, 4))],
        )

        self.assertEqual(result.container_count, 2)
        self.assertEqual(
            [len(container.placements) for container in result.containers],
            [1, 1],
        )
        self.assertEqual(result.unpacked_package_ids, [])

    def test_liian_suuri_paketti_jatetaan_sijoittamatta(self) -> None:
        """Konttia suurempi paketti jää sijoittamatta."""
        result = pack_packages(
            (4, 4, 4),
            [("mahtuva", (4, 4, 2)), ("liian-suuri", (5, 1, 1))],
        )

        self.assertEqual(
            [placement.package_id for placement in result.containers[0].placements],
            ["mahtuva"],
        )
        self.assertEqual(result.unpacked_package_ids, ["liian-suuri"])

    def test_kokeilee_paketin_kaantamista(self) -> None:
        """Paketti voidaan sijoittaa sallitun akselikäännön jälkeen."""
        result = pack_packages((3, 2, 2), [("kaannettava", (2, 3, 2))])

        placement = result.containers[0].placements[0]
        self.assertEqual(placement.dimensions, (3, 2, 2))
        self.assertEqual(result.unpacked_package_ids, [])

    def test_tyhjalla_syotteella_ei_luoda_kontteja(self) -> None:
        """Tyhjä pakettisyöte ei luo kontteja."""
        result = pack_packages((10, 10, 10), [])

        self.assertEqual(result.containers, [])
        self.assertEqual(result.unpacked_package_ids, [])
        self.assertEqual(result.container_count, 0)

    def test_virheelliset_mitat_hylataan(self) -> None:
        """Virheelliset mitat aiheuttavat ValueError-poikkeuksen."""
        invalid_inputs = [
            ((0, 10, 10), []),
            ((10, -1, 10), []),
            ((10, 10), []),
            ((10, 10, 10), [("virheellinen", (1, 0, 1))]),
            ((10, 10, 10), [("virheellinen", (1, 2))]),
        ]

        for container_dimensions, packages in invalid_inputs:
            with self.subTest(
                container_dimensions=container_dimensions,
                packages=packages,
            ):
                with self.assertRaises(ValueError):
                    pack_packages(container_dimensions, packages)

    def test_tilavuus_ja_tayttoaste_lasketaan_oikein(self) -> None:
        """Kontin tilavuus- ja täyttöastetiedot lasketaan oikein."""
        result = pack_packages(
            (4, 4, 4),
            [("A", (2, 2, 2)), ("B", (2, 2, 2))],
        )

        container = result.containers[0]
        self.assertEqual(container.used_volume, 16)
        self.assertEqual(container.volume, 64)
        self.assertEqual(container.fill_rate, 0.25)

    def test_suurempi_paketti_sijoitetaan_ennen_pienempaa(self) -> None:
        """FFD sijoittaa suuremman paketin ennen pienempää."""
        result = pack_packages(
            (10, 10, 10),
            [("pieni", (1, 1, 1)), ("suuri", (3, 3, 3))],
        )

        package_ids = [
            placement.package_id
            for placement in result.containers[0].placements
        ]
        self.assertEqual(package_ids[0], "suuri")

    def test_leikkaavat_laatikot_tunnistetaan(self) -> None:
        """Päällekkäiset laatikot tunnistetaan leikkaaviksi."""
        placement = Placement("vanha", (2, 2, 2), (0, 0, 0))

        self.assertTrue(boxes_overlap((1, 1, 1), (2, 2, 2), placement))

    def test_kontin_ulkopuolelle_ei_sijoiteta(self) -> None:
        """Pakettia ei sijoiteta, jos se ylittää kontin rajat."""
        container = Container((4, 4, 4))

        self.assertFalse(can_place(container, (3, 0, 0), (2, 2, 2)))

    def test_negatiiviseen_sijaintiin_ei_sijoiteta(self) -> None:
        """Pakettia ei sijoiteta negatiiviseen koordinaattiin."""
        container = Container((4, 4, 4))

        self.assertFalse(can_place(container, (-1, 0, 0), (1, 1, 1)))

    def test_paallekkaista_pakettia_ei_sijoiteta(self) -> None:
        """Pakettia ei sijoiteta olemassa olevan paketin päälle."""
        container = Container((10, 10, 10))
        existing = Placement("vanha", (4, 4, 4), (0, 0, 0))
        container.placements.append(existing)

        self.assertFalse(can_place(container, (1, 1, 1), (2, 2, 2)))

    def test_eksakti_haku_loytaa_kahden_kontin_ratkaisun(self) -> None:
        """Eksakti haku löytää pienimmän tarvittavan konttimäärän."""
        result = find_exact_packing(
            (4, 4, 4),
            [("A", (4, 4, 4)), ("B", (4, 4, 4))],
        )

        self.assertEqual(result.container_count, 2)

    def test_eksakti_haku_hylkaa_liian_suuren_paketin(self) -> None:
        """Eksakti haku jättää kontin ulkopuolelle liian suuret paketit."""
        result = find_exact_packing(
            (4, 4, 4),
            [("liian-suuri", (5, 1, 1))],
        )

        self.assertEqual(result.unpacked_package_ids, ["liian-suuri"])
        self.assertEqual(result.container_count, 0)

    def test_vertailu_palauttaa_molempien_algoritmien_tulokset(self) -> None:
        """Vertailu mittaa ja palauttaa konttimäärät."""
        comparison = compare_results(
            (10, 10, 10),
            [("A", (5, 5, 5)), ("B", (5, 5, 5))],
        )

        self.assertEqual(comparison["heuristic_container_count"], 1)
        self.assertEqual(comparison["exact_container_count"], 1)
        self.assertGreaterEqual(comparison["heuristic_seconds"], 0)
        self.assertGreaterEqual(comparison["exact_seconds"], 0)

    def test_vertailu_hylkaa_yli_kahdeksan_pakettia(self) -> None:
        """Eksaktia vertailua ei suoriteta liian suurelle syötteelle."""
        packages = [(str(number), (1, 1, 1)) for number in range(9)]

        with self.assertRaises(ValueError):
            compare_results((10, 10, 10), packages)

    def test_suorituskykyvertailu_palauttaa_pakettimaarelle_tulokset(self):
        """Mittaus käyttää validia syötettä ja palauttaa pakkaamattomat määrät."""
        results = run_benchmark((10, 10, 10), [1, 2])

        self.assertEqual(len(results), 2)
        self.assertEqual(results[0]["package_count"], 1)
        self.assertGreaterEqual(results[0]["heuristic_seconds"], 0)
        self.assertGreaterEqual(results[0]["exact_seconds"], 0)
        self.assertEqual(results[0]["heuristic_unpacked_count"], 0)
        self.assertEqual(results[0]["exact_unpacked_count"], 0)

    def test_suorituskykyvertailussa_yli_kahdeksaa_ei_ratkaista_tarkasti(self):
        """Yli kahdeksan pakettia mitataan vain heuristiikalla."""
        results = run_benchmark((10, 10, 10), [9])

        self.assertEqual(results[0]["package_count"], 9)
        self.assertIsNone(results[0]["exact_seconds"])
        self.assertIsNone(results[0]["exact_container_count"])
        self.assertIsNone(results[0]["exact_unpacked_count"])
        self.assertEqual(results[0]["heuristic_unpacked_count"], 0)

    def test_eksakti_haku_hylkaa_yli_kahdeksan_pakettia(self):
        """Eksaktin haun rajaa yli kahdeksan pakettia ei ohiteta."""
        packages = [(str(number), (1, 1, 1)) for number in range(9)]

        with self.assertRaises(ValueError):
            find_exact_packing((10, 10, 10), packages)

    def test_eksakti_haku_palauttaa_tyhjan_tuloksen_mikali_haku_epaonnistuu(self):
        """Eksaktin hakufunktio palauttaa tyhjan tuloksen varmistuspolussa."""
        packages = [("A", (1, 1, 1))]

        with patch.object(services.exact, "search_packing", return_value=False):
            result = find_exact_packing((10, 10, 10), packages)

        self.assertEqual(result.container_count, 0)
        self.assertEqual(result.unpacked_package_ids, [])


class TestBenchmarkValidation(unittest.TestCase):
    """Benchmarkin syötteiden validointitestit."""

    def test_hylkaa_virheelliset_toisto_ja_pakettimaarat(self):
        """Benchmark vaatii positiiviset toistot ja epänegatiiviset pakettimäärät."""
        for repetitions in (0, -1, True, 1.5):
            with self.subTest(repetitions=repetitions):
                with self.assertRaises(ValueError):
                    run_benchmark((10, 10, 10), [1], repetitions=repetitions)

        for package_count in (-1, True, 1.5):
            with self.subTest(package_count=package_count):
                with self.assertRaises(ValueError):
                    run_benchmark((10, 10, 10), [package_count], repetitions=1)

    def test_desimaalinen_tilavuusalaraja_pyoristyy_ylos(self):
        """Paketit, joiden yhteistilavuus ylittää kontin tilavuuden, vaativat kaksi konttia."""
        result = run_benchmark(
            (5, 4, 5.975),
            [2],
            repetitions=1,
        )[0]

        self.assertEqual(result["volume_lower_bound"], 2)
        self.assertEqual(result["heuristic_container_count"], 2)
        self.assertEqual(result["exact_container_count"], 2)

    def test_benchmark_tukee_useita_toistettavia_pakettiperheita(self):
        """Eri benchmark-perheet tuottavat omat määrämuotoiset syötteensä."""
        results = {
            family: run_benchmark(
                (10, 10, 10),
                [2],
                repetitions=1,
                package_family=family,
            )[0]
            for family in ("mixed", "cubes", "long-thin")
        }

        self.assertEqual(set(results), {"mixed", "cubes", "long-thin"})
        self.assertTrue(
            all(result["heuristic_unpacked_count"] == 0 for result in results.values())
        )
        self.assertNotEqual(
            _create_benchmark_packages(2, "mixed"),
            _create_benchmark_packages(2, "cubes"),
        )
        self.assertNotEqual(
            _create_benchmark_packages(2, "cubes"),
            _create_benchmark_packages(2, "long-thin"),
        )

    def test_benchmark_hylkaa_tuntemattoman_pakettiperheen(self):
        """Tuntemattoman pakettiperheen nimi aiheuttaa ValueErrorin."""
        with self.assertRaises(ValueError):
            run_benchmark(
                (10, 10, 10),
                [1],
                repetitions=1,
                package_family="unknown",
            )

    def test_benchmark_tyhjalla_syotteella_nollaa_alarajan(self):
        """Tyhjä benchmark-syöte ei vaadi kontteja."""
        result = run_benchmark(
            (10, 10, 10),
            [0],
            repetitions=1,
        )[0]

        self.assertEqual(result["volume_lower_bound"], 0)
        self.assertEqual(result["heuristic_container_count"], 0)
        self.assertEqual(result["exact_container_count"], 0)


class TestGeometryHelpers(unittest.TestCase):
    """Geometrian skaalaus-, palautus- ja orientaatioapureiden testit."""

    def test_skaalaus_muodostaa_tarkan_yhteisen_ruudukon(self):
        """Desimaalit skaalataan täsmällisiksi kokonaisluvuiksi."""
        scale, container, packages = scale_packing_inputs(
            (1, 1, 1),
            [("A", (Decimal("0.16666666666666666"), 1, 1))],
        )

        self.assertEqual(scale, 10**17)
        self.assertEqual(container, (10**17, 10**17, 10**17))
        self.assertEqual(
            packages,
            [("A", (16666666666666666, 10**17, 10**17))],
        )

    def test_palautus_sailyttaa_decimal_tarkkuuden(self):
        """Kokonaislukukoordinaatit palautuvat tarkkoina Decimal-arvoina."""
        scaled_container = Container((10**17, 10**17, 10**17))
        scaled_container.placements.extend([
            Placement("A", (16666666666666666, 10**17, 10**17), (0, 0, 0)),
            Placement(
                "B",
                (16666666666666666, 10**17, 10**17),
                (16666666666666666, 0, 0),
            ),
        ])
        result = PackingResult([scaled_container], [])

        restored = restore_packing_result(result, 10**17)

        self.assertEqual(
            restored.containers[0].placements[1].position[0],
            Decimal("0.16666666666666666"),
        )
        self.assertIsInstance(
            restored.containers[0].placements[1].position[0],
            Decimal,
        )

    def test_orientaatiot_poistavat_samat_sivujarjestykset(self):
        """Orientaatiovaihtoehtoja on 1, 3 tai 6 sivujen yhtäsuuruuden mukaan."""
        self.assertEqual(set(get_orientations((2, 2, 2))), {(2, 2, 2)})
        self.assertEqual(
            set(get_orientations((2, 2, 3))),
            {(2, 2, 3), (2, 3, 2), (3, 2, 2)},
        )
        self.assertEqual(
            set(get_orientations((2, 3, 4))),
            {
                (2, 3, 4),
                (2, 4, 3),
                (3, 2, 4),
                (3, 4, 2),
                (4, 2, 3),
                (4, 3, 2),
            },
        )


class TestPackingInvariants(unittest.TestCase):
    """Testit pakkaustuloksen yleisille oikeellisuusehdoille."""

    def test_heuristiikka_sijoittaa_15_erikokoista_pakettia_kelvollisesti(self):
        """Kiinteä 15 paketin syöte säilyttää pakkauksen keskeiset invariantit."""
        container_dimensions = (20, 20, 20)
        packages = [
            ("A", (4, 3, 2)),
            ("B", (2, 5, 3)),
            ("C", (3, 3, 3)),
            ("D", (1, 4, 2)),
            ("E", (5, 2, 2)),
            ("F", (2, 2, 2)),
            ("G", (3, 4, 1)),
            ("H", (4, 2, 3)),
            ("I", (1, 1, 5)),
            ("J", (2, 3, 4)),
            ("K", (3, 2, 2)),
            ("L", (4, 1, 3)),
            ("M", (2, 4, 2)),
            ("N", (1, 3, 3)),
            ("O", (5, 1, 2)),
        ]

        result = pack_packages(container_dimensions, packages)

        self.assertEqual(result.unpacked_package_ids, [])
        self.assertEqual(result.container_count, 1)
        self.assertEqual(
            sum(len(container.placements) for container in result.containers),
            len(packages),
        )
        assert_valid_packing(self, container_dimensions, packages, result)

    def test_eparealliset_mitat_hylataan(self) -> None:
        """Äärettömät ja ei-numeeriset mitat eivät kelpaa pakkaukseen."""
        for invalid_dimension in (float("nan"), float("inf"), "10"):
            with self.subTest(dimension=invalid_dimension):
                with self.assertRaises(ValueError):
                    pack_packages(
                        (10, 10, invalid_dimension),
                        [("A", (1, 1, 1))],
                    )

    def test_vierekkain_sivua_koskevat_paketit_mahtuvat(self) -> None:
        """Paketit saavat koskettaa toisiaan ilman että ne leikkaavat."""
        container = Container((4, 2, 2))
        container.placements.append(Placement("A", (2, 2, 2), (0, 0, 0)))

        self.assertTrue(can_place(container, (2, 0, 0), (2, 2, 2)))

    def test_eksakti_haku_toimii_kahdeksan_paketin_raja_arvolla(self):
        """Eksakti haku sallii enimmäismäärän paketteja."""
        packages = [(str(number), (1, 1, 1)) for number in range(8)]

        result = find_exact_packing((2, 2, 2), packages)

        self.assertEqual(result.container_count, 1)
        self.assertEqual(result.unpacked_package_ids, [])
        assert_valid_packing(self, (2, 2, 2), packages, result)

    def test_benchmarkin_erikokoiset_paketit_mahtuvat(self):
        """Toistettava benchmark-syöte ei jätä paketteja sijoittamatta."""
        result = run_benchmark((10, 10, 10), [15], repetitions=1)[0]

        self.assertEqual(result["heuristic_unpacked_count"], 0)

    def test_desimaalimitat_taysmittasovituksessa_jaavat_yhteen_konttiin(self):
        """Kymmenkantaiset desimaalit ja skaalatut kokonaisluvut antavat saman tuloksen."""
        decimal_container = (0.3, 1, 1)
        decimal_packages = [
            ("A", (0.1, 1, 1)),
            ("B", (0.1, 1, 1)),
            ("C", (0.1, 1, 1)),
        ]
        scaled_container = (3, 10, 10)
        scaled_packages = [
            ("A", (1, 10, 10)),
            ("B", (1, 10, 10)),
            ("C", (1, 10, 10)),
        ]

        decimal_heuristic = pack_packages(decimal_container, decimal_packages)
        decimal_exact = find_exact_packing(decimal_container, decimal_packages)
        integer_heuristic = pack_packages(scaled_container, scaled_packages)
        integer_exact = find_exact_packing(scaled_container, scaled_packages)

        self.assertEqual(decimal_heuristic.container_count, 1)
        self.assertEqual(decimal_exact.container_count, 1)
        self.assertEqual(decimal_heuristic.container_count, integer_heuristic.container_count)
        self.assertEqual(decimal_exact.container_count, integer_exact.container_count)
        assert_valid_packing(
            self,
            decimal_container,
            decimal_packages,
            decimal_heuristic,
        )
        assert_valid_packing(
            self,
            decimal_container,
            decimal_packages,
            decimal_exact,
        )

    def test_palautetut_desimaalikoordinaatit_eivat_paallekkaannu(self):
        """Kuusi äärellistä desimaalipalaa säilyvät erillään palautuksessa."""
        container_dimensions = (1, 1, 1)
        package_size = 0.16666666666666666
        packages = [
            (f"paketti-{index}", (package_size, 1, 1))
            for index in range(6)
        ]

        for algorithm in (pack_packages, find_exact_packing):
            with self.subTest(algorithm=algorithm.__name__):
                result = algorithm(container_dimensions, packages)
                self.assertEqual(result.container_count, 1)
                self.assertEqual(result.unpacked_package_ids, [])
                assert_valid_packing(
                    self,
                    container_dimensions,
                    packages,
                    result,
                )

    def test_tunnettu_tayspakkaus_tayttaa_kontin_kokonaan(self):
        """Neljä kuutiota täyttää 4 x 4 x 2 -kontin kokonaan."""
        container_dimensions = (4, 4, 2)
        packages = [
            (f"kuutio-{index}", (2, 2, 2))
            for index in range(4)
        ]

        for algorithm in (pack_packages, find_exact_packing):
            with self.subTest(algorithm=algorithm.__name__):
                result = algorithm(container_dimensions, packages)
                self.assertEqual(result.container_count, 1)
                self.assertEqual(result.containers[0].fill_rate, 1)
                self.assertEqual(result.unpacked_package_ids, [])
                assert_valid_packing(
                    self,
                    container_dimensions,
                    packages,
                    result,
                )

    def test_yhtatilavuuksiset_eri_muotoiset_paketit_toimivat_molemmissa_jarjestyksissa(self):
        """Tasatilanteessa eri muotoisten pakettien käsittelyjärjestys vaihtuu."""
        package_a = ("A", (1, 2, 6))
        package_b = ("B", (1, 3, 4))

        for packages in ((package_a, package_b), (package_b, package_a)):
            with self.subTest(order=[package_id for package_id, _ in packages]):
                result = pack_packages((4, 4, 6), packages)
                placed_ids = [
                    placement.package_id
                    for container in result.containers
                    for placement in container.placements
                ]
                self.assertEqual(placed_ids, [package_id for package_id, _ in packages])
                self.assertEqual(result.unpacked_package_ids, [])
                assert_valid_packing(self, (4, 4, 6), packages, result)

    def test_toistettava_100_paketin_pakkaus_on_kelvollinen(self):
        """Satunnaistetut, mutta toistettavat mitat tuottavat usean kontin pakkauksen."""
        generator = random.Random(20261201)
        packages = [
            (
                f"paketti-{index}",
                tuple(generator.randint(2, 5) for _axis in range(3)),
            )
            for index in range(100)
        ]
        container_dimensions = (10, 10, 10)

        result = pack_packages(container_dimensions, packages)

        self.assertGreater(result.container_count, 1)
        self.assertEqual(result.unpacked_package_ids, [])
        assert_valid_packing(self, container_dimensions, packages, result)

    def test_eksaktihaku_sailyttaa_optimin_syotejarjestyksen_muuttuessa(self):
        """Pienten pakettien syöttöjärjestys ei muuta tarkan haun optimia."""
        packages = [
            ("iso", (3, 3, 3)),
            ("pieni-a", (2, 2, 2)),
            ("pieni-b", (2, 2, 2)),
        ]

        for package_order in permutations(packages):
            with self.subTest(order=[package_id for package_id, _ in package_order]):
                result = find_exact_packing((4, 4, 4), package_order)
                self.assertEqual(result.container_count, 2)
                self.assertEqual(result.unpacked_package_ids, [])
                assert_valid_packing(self, (4, 4, 4), package_order, result)


class TestExactSearch(unittest.TestCase):
    """Testit tarkan haun optimointitulokselle."""

    def test_tarkan_haun_optimaaliset_konttimaarat_ja_sijoitukset(self):
        """Tunnettujen pienten esimerkkien tarkat tulokset ovat kelvollisia."""
        cases = [
            (
                (4, 4, 4),
                [(str(number), (2, 2, 2)) for number in range(4)],
                1,
            ),
            (
                (3, 3, 3),
                [(str(number), (2, 2, 2)) for number in range(3)],
                3,
            ),
            (
                (4, 4, 4),
                [("A", (4, 4, 4)), ("B", (4, 4, 4))],
                2,
            ),
        ]

        for container_dimensions, packages, expected_count in cases:
            with self.subTest(packages=packages):
                result = find_exact_packing(container_dimensions, packages)

                self.assertEqual(result.container_count, expected_count)
                self.assertEqual(result.unpacked_package_ids, [])
                assert_valid_packing(
                    self,
                    container_dimensions,
                    packages,
                    result,
                )

    def test_vertailussa_eksakti_haku_ei_kayta_heuristiikkaa_enempaa_kontteja(self):
        """Eksaktin ratkaisun konttimäärä ei ylitä heuristiikan määrää."""
        packages = [
            ("A", (1, 3, 3)),
            ("B", (1, 3, 3)),
            ("C", (1, 3, 3)),
            ("D", (1, 3, 3)),
            ("E", (2, 2, 3)),
        ]

        comparison = compare_results((4, 4, 4), packages)

        self.assertLessEqual(
            comparison["exact_container_count"],
            comparison["heuristic_container_count"],
        )
        self.assertEqual(comparison["exact_unpacked"], [])
        self.assertEqual(comparison["heuristic_unpacked"], [])

    def test_tarkka_haku_loytaa_heuristiikkaa_paremman_pakkauksen(self):
        """Tarkka haku löytää yhden kontin ratkaisun heuristiikalle hankalassa tapauksessa."""
        packages = [
            ("A", (1, 3, 3)),
            ("B", (1, 3, 3)),
            ("C", (1, 3, 3)),
            ("D", (1, 3, 3)),
            ("E", (2, 2, 3)),
        ]

        heuristic = pack_packages((4, 4, 4), packages)
        exact = find_exact_packing((4, 4, 4), packages)

        self.assertEqual(heuristic.container_count, 2)
        self.assertEqual(exact.container_count, 1)
        self.assertEqual(exact.unpacked_package_ids, [])
        placements = exact.containers[0].placements
        self.assertEqual(
            {placement.package_id for placement in placements},
            {"A", "B", "C", "D", "E"},
        )
        for index, placement in enumerate(placements):
            for other_placement in placements[index + 1:]:
                self.assertFalse(
                    boxes_overlap(
                        placement.position,
                        placement.dimensions,
                        other_placement,
                    )
                )

    def test_tarkka_haku_kokeilee_uusia_konttimaariarajoja(self):
        """Haku hylkaa liian pienen maaran kontteja ja jatkaa seuraavaan."""
        packages = [
            ("A", (2, 2, 2)),
            ("B", (2, 2, 2)),
            ("C", (2, 2, 2)),
        ]

        result = find_exact_packing((3, 3, 3), packages)

        self.assertEqual(result.container_count, 3)

    def test_tarkka_haku_kokeilee_saman_kontin_muita_sijoituksia(self):
        """Haku jatkaa seuraavaan sijaintiin, jos ensimmäinen jatkopolku epäonnistuu."""
        package = ("A", (1, 1, 1))
        placements = [
            Placement("A", (1, 1, 1), (0, 0, 0)),
            Placement("A", (1, 1, 1), (1, 0, 0)),
        ]

        with (
            patch.object(
                services.exact,
                "get_package_placements",
                return_value=placements,
            ),
            patch.object(
                services.exact,
                "search_packing",
                side_effect=[False, True],
            ),
        ):
            result = search_packing(
                (4, 4, 4),
                [package],
                [[0, 1], [0], [0]],
                [],
                1,
            )

        self.assertTrue(result)

    def test_tarkka_haku_poistaa_tyhjanyuden_kontin(self):
        """Tyhjä kontti poistetaan, jos siihen ei löydy paketin sijoitusta."""
        containers = []
        with patch.object(services.exact, "get_package_placements", return_value=[]):
            result = search_packing(
                (4, 4, 4),
                [("A", (1, 1, 1))],
                [[0], [0], [0]],
                containers,
                1,
            )

        self.assertFalse(result)
        self.assertEqual(containers, [])

    def test_tarkka_haku_peruu_sijoitukset_epaonnistuneen_jatkohaun_jalkeen(self):
        """Hakutila palautetaan ennalleen, kun kokeillut sijoitukset epäonnistuvat."""
        container = Container((4, 4, 4))
        container.placements.append(Placement("A", (1, 1, 1), (0, 0, 0)))
        packages = [("A", (1, 1, 1)), ("B", (1, 1, 1))]
        coordinates = [[0], [0], [0]]

        with (
            patch.object(
                services.exact,
                "get_package_placements",
                return_value=[Placement("B", (1, 1, 1), (0, 0, 0))],
            ),
            patch.object(services.exact, "search_packing", return_value=False),
        ):
            result = search_packing(
                container.dimensions,
                packages,
                coordinates,
                [container],
                2,
            )

        self.assertFalse(result)
        self.assertEqual(len(container.placements), 1)
