"""Testit JSON- ja CSV-tiedostojen lukemiselle."""

import json
import tempfile
import unittest
from pathlib import Path

from services.file_io import read_packing_input


class TestFileInput(unittest.TestCase):
    """Pakkaustiedot luetaan molemmista tuetuista tiedostomuodoista."""

    def test_lue_json_tiedosto(self):
        """JSON-tiedostosta luetaan kontin mitat ja paketit."""
        data = {
            "container_dimensions": [10, 10, 10],
            "packages": [
                {"id": "A", "dimensions": [5, 5, 5]},
                {"name": "B", "width": 2, "height": 3, "depth": 4},
            ],
        }

        with tempfile.TemporaryDirectory() as temporary_directory:
            path = Path(temporary_directory) / "input.json"
            path.write_text(json.dumps(data), encoding="utf-8")

            container, packages = read_packing_input(path)

        self.assertEqual(container, (10.0, 10.0, 10.0))
        self.assertEqual(
            packages,
            [("A", (5.0, 5.0, 5.0)), ("B", (2.0, 3.0, 4.0))],
        )

    def test_lue_csv_tiedosto(self):
        """CSV-tiedostosta luetaan yksi kontti ja paketit."""
        csv_text = (
            "type,id,width,height,depth\n"
            "container,,10,10,10\n"
            "package,A,5,5,5\n"
            "package,B,2,3,4\n"
        )

        with tempfile.TemporaryDirectory() as temporary_directory:
            path = Path(temporary_directory) / "input.csv"
            path.write_text(csv_text, encoding="utf-8")

            container, packages = read_packing_input(path)

        self.assertEqual(container, (10.0, 10.0, 10.0))
        self.assertEqual(
            packages,
            [("A", (5.0, 5.0, 5.0)), ("B", (2.0, 3.0, 4.0))],
        )

    def test_lue_json_container_muoto(self):
        """JSON-tiedostossa `container`-kentta kelpaa."""
        data = {
            "container": [10, 10, 10],
            "packages": [],
        }

        with tempfile.TemporaryDirectory() as temporary_directory:
            path = Path(temporary_directory) / "input.json"
            path.write_text(json.dumps(data), encoding="utf-8")

            container, packages = read_packing_input(path)

        self.assertEqual(container, (10.0, 10.0, 10.0))
        self.assertEqual(packages, [])

    def test_lue_csv_ilman_otsikkoa_ja_tyhja_rivi(self):
        """CSV voi olla otsikko ilman rivien valissa."""
        csv_text = (
            "container,,10,10,10\n"
            "package,A,5,5,5\n"
            "\n"
        )

        with tempfile.TemporaryDirectory() as temporary_directory:
            path = Path(temporary_directory) / "input.csv"
            path.write_text(csv_text, encoding="utf-8")

            container, packages = read_packing_input(path)

        self.assertEqual(container, (10.0, 10.0, 10.0))
        self.assertEqual(packages, [("A", (5.0, 5.0, 5.0))])

    def test_virheellinen_tiedostomuoto_hylataan(self):
        """Muut tiedostopaatteet kuin JSON ja CSV hylataan."""
        with self.assertRaises(ValueError):
            read_packing_input("input.txt")

    def test_json_virheelliset_tiedot_hylataan(self):
        """Puuttuvat tai vääränmuotoiset JSON-arvot hylataan."""
        invalid_data = [
            [],
            {"container_dimensions": [10, 10]},
            {"container_dimensions": "10,10,10", "packages": []},
            {"packages": []},
            {"container_dimensions": [10, 10, 10]},
            {"container_dimensions": [10, 10, 10], "packages": "not-a-list"},
            {
                "container_dimensions": [10, 10, 10],
                "packages": [{"dimensions": [5, 5, 5]}],
            },
            {
                "container_dimensions": [10, 10, 10],
                "packages": [{"id": "A", "width": 5, "height": 5}],
            },
            {
                "container_dimensions": [10, 10, 10],
                "packages": [{"id": "A", "dimensions": "5,5,5"}],
            },
            {
                "container_dimensions": [10, 10, 10],
                "packages": [["A", [5, 5, 5]]],
            },
            {
                "container_dimensions": [10, 10, float("inf")],
                "packages": [],
            },
            {
                "container_dimensions": [10, 10, 10],
                "packages": [{"id": "A", "dimensions": [5, float("nan"), 5]}],
            },
            {
                "container_dimensions": [10, None, 10],
                "packages": [],
            },
            {
                "container_dimensions": [10, True, 10],
                "packages": [],
            },
            {
                "container_dimensions": [10, 10, 10],
                "packages": [{"id": "A", "dimensions": [5, None, 5]}],
            },
            {
                "container_dimensions": [10, 10, 10],
                "packages": [{"id": "A", "dimensions": [5, True, 5]}],
            },
            {
                "container_dimensions": [10, 10, 10],
                "packages": [{"id": "", "dimensions": [5, 5, 5]}],
            },
            {
                "container_dimensions": [10, 10, 10],
                "packages": [{"id": None, "dimensions": [5, 5, 5]}],
            },
            {
                "container_dimensions": [10, 10, 10],
                "packages": [{"id": True, "dimensions": [5, 5, 5]}],
            },
        ]

        with tempfile.TemporaryDirectory() as temporary_directory:
            for number, data in enumerate(invalid_data):
                path = Path(temporary_directory) / f"invalid-{number}.json"
                path.write_text(json.dumps(data), encoding="utf-8")
                with self.subTest(number=number):
                    with self.assertRaises(ValueError):
                        read_packing_input(path)

    def test_csv_virheelliset_tiedot_hylataan(self):
        """Puuttuva kontti ja virheelliset rivit hylataan."""
        invalid_csv_files = [
            "",
            "type,id,width,height,depth\npackage,A,5,5,5\n",
            "type,id,width,height,depth\npackage,A,1,1\n",
            "type,id,width,height,depth\npackage,,1,1,1\n",
            "type,id,width,height,depth\ncontainer,,10,10,10\ncontainer,,10,10,10\n",
            "type,id,width,height,depth\nother,A,1,1,1\n",
            "type,id,width,height,depth\npackage,A,x,1,1\n",
            "type,id,width,height,depth\ncontainer,,10,10,inf\n",
            "type,id,width,height,depth\ncontainer,,10,10,10\npackage,A,1,nan,1\n",
        ]

        with tempfile.TemporaryDirectory() as temporary_directory:
            for number, csv_text in enumerate(invalid_csv_files):
                path = Path(temporary_directory) / f"invalid-{number}.csv"
                path.write_text(csv_text, encoding="utf-8")
                with self.subTest(number=number):
                    with self.assertRaises(ValueError):
                        read_packing_input(path)

    def test_rikkinainen_json_hylataan(self):
        """Epaeheaa JSON-muotoa ei lueta."""
        with tempfile.TemporaryDirectory() as temporary_directory:
            path = Path(temporary_directory) / "broken.json"
            path.write_text("{ broken", encoding="utf-8")

            with self.assertRaises(json.JSONDecodeError):
                read_packing_input(path)


if __name__ == "__main__":
    unittest.main()
