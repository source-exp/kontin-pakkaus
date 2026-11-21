"""Testit visualisoinnin piirtoapureille."""

import unittest
from unittest.mock import patch

import visualization
from services.packing import pack_packages
from visualization import draw_box


class FakeCanvas:
    """Tallentaa piirto-operaatiot ilman graafista käyttöliittymää."""

    def __init__(self):
        """Alustaa tyhjän piirto-operaatioiden listan."""
        self.polygons = []
        self.lines = []
        self.texts = []

    def pack(self):
        """Vastaa canvasin lisäämiseen ikkunaan."""

    def delete(self, _tag):
        """Vastaa piirtoalustan tyhjentämiseen."""

    def create_polygon(self, *coordinates, **options):
        """Tallentaa polygonin koordinaatit ja asetukset."""
        self.polygons.append((coordinates, options))

    def create_line(self, *coordinates, **options):
        """Tallentaa viivan koordinaatit ja asetukset."""
        self.lines.append((coordinates, options))

    def create_text(self, *coordinates, **options):
        """Vastaa tekstin piirtämiseen."""
        self.texts.append((coordinates, options))


class FakeRoot:
    """Tallentaa ikkunan tapahtumakäsittelijät ilman Tk-ikkunaa."""

    def __init__(self):
        """Alustaa tapahtumakäsittelijät."""
        self.bindings = {}

    def title(self, _title):
        """Vastaa ikkunan otsikon asettamiseen."""

    def bind(self, event, callback):
        """Tallentaa näppäintapahtuman käsittelijän."""
        self.bindings[event] = callback

    def mainloop(self):
        """Ajaa pyöritystapahtumat kerran testin aikana."""
        self.bindings["<Left>"](None)
        self.bindings["<Right>"](None)


class TestVisualization(unittest.TestCase):
    """Visualisoinnin koordinaatit annetaan Tkinterille oikeassa muodossa."""

    def test_draw_box_flattens_polygon_coordinates(self):
        """Laatikon polygonien koordinaatit annetaan erillisinä lukuina."""
        canvas = FakeCanvas()
        corners = [
            (0, 0),
            (10, 0),
            (10, 10),
            (0, 10),
            (0, 5),
            (10, 5),
            (10, 15),
            (0, 15),
        ]

        draw_box(canvas, corners, "red")

        self.assertGreaterEqual(len(canvas.polygons), 3)
        for coordinates, options in canvas.polygons:
            self.assertEqual(len(coordinates), 8)
            self.assertTrue(
                all(isinstance(coordinate, (int, float)) for coordinate in coordinates)
            )
            self.assertEqual(options["fill"], "red")
            self.assertEqual(options["outline"], "black")

    def test_show_packing_flattens_all_polygons_and_handles_rotation(self):
        """Koko näkymä piirtää polygonit koordinaatteina ja pyörii."""
        root = FakeRoot()
        canvas = FakeCanvas()
        result = pack_packages((10, 10, 10), [("A", (5, 5, 5))])

        with (
            patch.object(visualization.tk, "Tk", return_value=root),
            patch.object(visualization.tk, "Canvas", return_value=canvas),
        ):
            visualization.show_packing(result)

        self.assertGreaterEqual(len(canvas.lines), 12)
        self.assertGreaterEqual(len(canvas.polygons), 3)
        for coordinates, _options in canvas.polygons:
            self.assertGreaterEqual(len(coordinates), 6)
            self.assertTrue(
                all(isinstance(coordinate, (int, float)) for coordinate in coordinates)
            )

    def test_unpacked_packages_are_not_drawn(self):
        """Sijoittamatta jäänyt paketti ei ilmesty visualisointiin."""
        root = FakeRoot()
        canvas = FakeCanvas()
        result = pack_packages(
            (4, 4, 4),
            [("mahtuva", (4, 4, 2)), ("liian-suuri", (5, 1, 1))],
        )

        with (
            patch.object(visualization.tk, "Tk", return_value=root),
            patch.object(visualization.tk, "Canvas", return_value=canvas),
        ):
            visualization.show_packing(result)

        labels = [
            options["text"]
            for _coordinates, options in canvas.texts
            if "text" in options
        ]
        self.assertIn("mahtuva", labels)
        self.assertNotIn("liian-suuri", labels)


if __name__ == "__main__":
    unittest.main()
