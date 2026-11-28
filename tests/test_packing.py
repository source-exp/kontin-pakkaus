"""Testit pakkausalgoritmeille."""

import unittest
from unittest.mock import patch

from services.geometry import boxes_overlap
import services.exact
from services.exact import find_exact_packing, search_packing
from services.models import Container, Placement
from services.packer import can_place
from services.packing import pack_packages
from services.benchmark import compare_results
from services.benchmark import run_benchmark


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
        """Suorituskykymittaus palauttaa sekä heuristiikan että eksaktin tuloksen."""
        results = run_benchmark((10, 10, 10), [1, 2])

        self.assertEqual(len(results), 2)
        self.assertEqual(results[0]["package_count"], 1)
        self.assertGreaterEqual(results[0]["heuristic_seconds"], 0)
        self.assertGreaterEqual(results[0]["exact_seconds"], 0)

    def test_suorituskykyvertailussa_yli_kahdeksaa_ei_ratkaista_tarkasti(self):
        """Yli kahdeksan pakettia mitataan vain heuristiikalla."""
        results = run_benchmark((10, 10, 10), [9])

        self.assertEqual(results[0]["package_count"], 9)
        self.assertIsNone(results[0]["exact_seconds"])
        self.assertIsNone(results[0]["exact_container_count"])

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


class TestExactSearch(unittest.TestCase):
    """Testit tarkan haun optimointitulokselle."""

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
