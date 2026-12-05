"""Testit visualisoinnin piirtoapureille."""

from decimal import Decimal
import math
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
        self.after_callbacks = []
        self.after_delays = []
        self.after_callbacks_run = 0
        self.destroyed = False

    def title(self, _title):
        """Vastaa ikkunan otsikon asettamiseen."""

    def bind(self, event, callback):
        """Tallentaa näppäintapahtuman käsittelijän."""
        self.bindings[event] = callback

    def after(self, delay, callback):
        """Queue a timer callback for the initial window draw."""
        self.after_delays.append(delay)
        self.after_callbacks.append(callback)

    def update_idletasks(self):
        """Vastaa Tkinterin ikkunan päivitystyön suorittamisesta."""

    def destroy(self):
        """Vastaa Tk-ikkunan sulkemista."""
        self.destroyed = True

    def mainloop(self):
        """Ajaa pyöritystapahtumat kerran testin aikana."""
        for callback in self.after_callbacks:
            callback()
            self.after_callbacks_run += 1
        self.after_callbacks.clear()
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

        draw_box(canvas, corners, "#ff0000", 0)

        self.assertGreaterEqual(len(canvas.polygons), 3)
        for coordinates, options in canvas.polygons:
            self.assertEqual(len(coordinates), 8)
            self.assertTrue(
                all(isinstance(coordinate, (int, float)) for coordinate in coordinates)
            )
            self.assertTrue(options["fill"].startswith("#"))
            self.assertEqual(options["outline"], "black")
            self.assertEqual(options["stipple"], "gray25")

    def test_draw_box_shows_sides_from_the_rotated_view(self):
        """Laatikon sivut vaihtuvat, kun näkymä kääntyy 180 astetta."""
        corners = [(index, index) for index in range(8)]
        first_canvas = FakeCanvas()
        turned_canvas = FakeCanvas()

        draw_box(first_canvas, corners, "#78c0a8", 0)
        draw_box(turned_canvas, corners, "#78c0a8", math.pi)

        self.assertNotEqual(
            first_canvas.polygons[1][0],
            turned_canvas.polygons[1][0],
        )
        self.assertNotEqual(
            first_canvas.polygons[2][0],
            turned_canvas.polygons[2][0],
        )
        self.assertEqual(
            first_canvas.polygons[0][1]["fill"],
            turned_canvas.polygons[0][1]["fill"],
        )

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
        self.assertIn(
            "Nuolinäppäimet pyörittävät näkymää. Enter sulkee ikkunan.",
            [
                options["text"]
                for _coordinates, options in canvas.texts
                if "text" in options
            ],
        )
        for coordinates, _options in canvas.polygons:
            self.assertGreaterEqual(len(coordinates), 6)
            self.assertTrue(
                all(isinstance(coordinate, (int, float)) for coordinate in coordinates)
            )

    def test_enter_closes_window(self):
        """Enter-näppäin sulkee visualisointi-ikkunan."""
        root = FakeRoot()
        canvas = FakeCanvas()
        result = pack_packages((10, 10, 10), [("A", (5, 5, 5))])

        with (
            patch.object(visualization.tk, "Tk", return_value=root),
            patch.object(visualization.tk, "Canvas", return_value=canvas),
        ):
            visualization.show_packing(result)

        root.bindings["<Return>"](None)

        self.assertTrue(root.destroyed)

    def test_visualisoi_tasmalliset_decimal_koordinaatit(self):
        """Palautetut Decimal-koordinaatit piirretään Tk-canvasille floatteina."""
        root = FakeRoot()
        canvas = FakeCanvas()
        result = pack_packages(
            (1, 1, 1),
            [
                (f"paketti-{index}", (Decimal("0.16666666666666666"), 1, 1))
                for index in range(6)
            ],
        )

        with (
            patch.object(visualization.tk, "Tk", return_value=root),
            patch.object(visualization.tk, "Canvas", return_value=canvas),
        ):
            visualization.show_packing(result)

        self.assertGreaterEqual(len(canvas.polygons), 18)
        self.assertTrue(
            all(
                isinstance(coordinate, (int, float))
                for coordinates, _options in canvas.polygons
                for coordinate in coordinates
            )
        )

    def test_pakettien_sarmat_piirretaan_pintojen_paalle(self):
        """Paketin särmät piirretään pintojen jälkeen ja aloituspiirto suoritetaan."""
        root = FakeRoot()
        canvas = FakeCanvas()
        result = pack_packages(
            (10, 10, 10),
            [("A", (5, 5, 5)), ("B", (5, 5, 5))],
        )

        with (
            patch.object(visualization.tk, "Tk", return_value=root),
            patch.object(visualization.tk, "Canvas", return_value=canvas),
        ):
            visualization.show_packing(result)

        self.assertEqual(root.after_delays, [100])
        self.assertEqual(root.after_callbacks_run, 1)
        self.assertGreaterEqual(len(canvas.lines), 36)
        self.assertTrue(
            any(options.get("dash") == (3, 2) for _coords, options in canvas.lines)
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

    def test_visualisoi_tyhjankin_kontin_jos_yksikaan_paketti_ei_mahdu(self):
        """Koko ei-mahtuva paketti ei estä kontin ensimmäistä piirtoa."""
        root = FakeRoot()
        canvas = FakeCanvas()
        result = pack_packages((10, 10, 10), [("liian-suuri", (11, 11, 11))])

        with (
            patch.object(visualization.tk, "Tk", return_value=root),
            patch.object(visualization.tk, "Canvas", return_value=canvas),
        ):
            visualization.show_packing(result, (10, 10, 10))

        self.assertEqual(root.after_callbacks_run, 1)
        self.assertEqual(result.container_count, 0)
        self.assertGreaterEqual(len(canvas.polygons), 3)
        self.assertTrue(
            any(
                options.get("text") == "Sijoittamatta: liian-suuri"
                for _coordinates, options in canvas.texts
            )
        )


if __name__ == "__main__":
    unittest.main()
