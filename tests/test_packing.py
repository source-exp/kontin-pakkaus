"""Testit pakkausalgoritmeille."""

import unittest

from services.geometry import boxes_overlap
from services.models import Container, Placement
from services.packer import can_place
from services.packing import pack_packages
from services.exact import find_exact_packing
from services.benchmark import compare_results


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
