"""Kolmiulotteinen projektio konttipakkauksen tarkastelemiseen."""

import math
import tkinter as tk

from services.models import Container, PackingResult


def _flatten_points(points):
    """Muuttaa pisteparit Tkinterin odottamaksi x/y-koordinaattilistaksi."""
    return tuple(coordinate for point in points for coordinate in point)


def draw_box(canvas, corners, fill, angle):
    """Piirtää laatikon näkyvät sivut vaalealla, läpikuultavaa muistuttavalla värillä."""
    top_a = corners[4]
    top_b = corners[5]
    top_c = corners[6]
    top_d = corners[7]

    x_side = (1, 2, 6, 5) if _is_positive_side(angle, "x") else (0, 3, 7, 4)
    z_side = (2, 3, 7, 6) if _is_positive_side(angle, "z") else (0, 1, 5, 4)
    pale_fill = _blend_with_white(fill, 0.55)

    canvas.create_polygon(
        *_flatten_points((top_a, top_b, top_c, top_d)),
        fill=_adjust_color(pale_fill, 1.12),
        outline="black",
        stipple="gray25",
    )
    canvas.create_polygon(
        *_flatten_points(tuple(corners[index] for index in x_side)),
        fill=_adjust_color(pale_fill, 0.92),
        outline="black",
        stipple="gray25",
    )
    canvas.create_polygon(
        *_flatten_points(tuple(corners[index] for index in z_side)),
        fill=_adjust_color(pale_fill, 0.80),
        outline="black",
        stipple="gray25",
    )


def draw_box_wireframe(canvas, corners):
    """Näyttää laatikon kaikki särmät myös muiden laatikoiden läpi."""
    edges = (
        (0, 1), (1, 2), (2, 3), (3, 0), (0, 4), (1, 5),
        (2, 6), (3, 7), (4, 5), (5, 6), (6, 7), (7, 4),
    )
    for start, end in edges:
        canvas.create_line(
            *corners[start],
            *corners[end],
            fill="#65717a",
            width=1,
            dash=(3, 2),
        )


def _is_positive_side(angle, axis):
    """Valitsee kulman perusteella kameran puoleisen kontin sivun."""
    sine = math.sin(angle)
    cosine = math.cos(angle)

    if axis == "x":
        return sine > 1e-9 or (abs(sine) <= 1e-9 and cosine >= 0)
    return cosine > 1e-9 or (abs(cosine) <= 1e-9 and sine >= 0)


def _blend_with_white(color, color_weight):
    """Vaalentaa pakettien täyttöväriä läpinäkyvän vaikutelman luomiseksi."""
    if not color.startswith("#") or len(color) != 7:
        return color

    channels = []
    for start in (1, 3, 5):
        channel = int(color[start:start + 2], 16)
        blended = int(channel * color_weight + 255 * (1 - color_weight))
        channels.append(blended)

    return f"#{channels[0]:02x}{channels[1]:02x}{channels[2]:02x}"


def _adjust_color(color, factor):
    """Säätää paketin pinnan sävyä ilman ulkoisia värikirjastoja."""
    if not color.startswith("#") or len(color) != 7:
        return color

    red = int(color[1:3], 16)
    green = int(color[3:5], 16)
    blue = int(color[5:7], 16)
    red = min(255, int(red * factor))
    green = min(255, int(green * factor))
    blue = min(255, int(blue * factor))
    return f"#{red:02x}{green:02x}{blue:02x}"


def draw_container(canvas, corners, angle):
    """Piirtää kontin lattian ja kameran puoleiset seinät kevyesti."""
    canvas.create_polygon(
        *_flatten_points((corners[0], corners[1], corners[2], corners[3])),
        fill="#fbfcfd",
        outline="#a0a0a0",
    )
    x_wall = (1, 2, 6, 5) if _is_positive_side(angle, "x") else (0, 3, 7, 4)
    z_wall = (2, 3, 7, 6) if _is_positive_side(angle, "z") else (0, 1, 5, 4)
    canvas.create_polygon(
        *_flatten_points(tuple(corners[index] for index in x_wall)),
        fill="#fdfefe",
        outline="#a0a0a0",
    )
    canvas.create_polygon(
        *_flatten_points(tuple(corners[index] for index in z_wall)),
        fill="#fafcfe",
        outline="#a0a0a0",
    )


def draw_wireframe(canvas, corners):
    """Piirtää kontin näkyvät rajat viimeiseksi."""
    edges = (
        (0, 1), (1, 2), (2, 3), (3, 0), (0, 4),
        (1, 5), (2, 6), (3, 7), (4, 5), (5, 6),
        (6, 7), (7, 4),
    )
    for start, end in edges:
        canvas.create_line(
            *corners[start],
            *corners[end],
            fill="#333333",
            width=2,
        )


def get_container_offsets(containers):
    """Laskee jokaisen kontin vaakasuoran erottimen."""
    offsets = []
    offset_x = 0
    for container in containers:
        offsets.append(offset_x)
        offset_x += container.dimensions[0] + 5
    return offsets


def get_box_corners(origin, dimensions):
    """Muodostaa laatikon kahdeksan kulmaa."""
    x, y, z = origin
    width, height, depth = dimensions
    return [
        (x, y, z),
        (x + width, y, z),
        (x + width, y, z + depth),
        (x, y, z + depth),
        (x, y + height, z),
        (x + width, y + height, z),
        (x + width, y + height, z + depth),
        (x, y + height, z + depth),
    ]


def raw_project(point, angle):
    """Muuntaa kolmiulotteisen pisteen ilman skaalausta."""
    x, y, z = (float(coordinate) for coordinate in point)
    rotated_x = x * math.cos(angle) - z * math.sin(angle)
    rotated_z = x * math.sin(angle) + z * math.cos(angle)
    return (rotated_x, -y + rotated_z * 0.35)


def get_projected_bounds(packing_result, offsets, angle):
    """Laskee kaikki piirrettävät pisteet ja niiden rajat."""
    points = []
    for container_index, container in enumerate(packing_result.containers):
        offset_x = offsets[container_index]
        points.extend(
            raw_project(point, angle)
            for point in get_box_corners(
                (offset_x, 0, 0),
                container.dimensions,
            )
        )
        for placement in container.placements:
            origin = (
                placement.position[0] + offset_x,
                placement.position[1],
                placement.position[2],
            )
            points.extend(
                raw_project(point, angle)
                for point in get_box_corners(origin, placement.dimensions)
            )

    xs = [point[0] for point in points]
    ys = [point[1] for point in points]
    return min(xs), max(xs), min(ys), max(ys)


def get_projection(packing_result, offsets, angle):
    """Luo kuvatasoon skaalatun projektiofunktion."""
    min_x, max_x, min_y, max_y = get_projected_bounds(
        packing_result,
        offsets,
        angle,
    )
    scale = min(
        800 / max(max_x - min_x, 1),
        500 / max(max_y - min_y, 1),
    )
    center_x = (min_x + max_x) / 2
    center_y = (min_y + max_y) / 2

    def project(point):
        raw_x, raw_y = raw_project(point, angle)
        return (
            450 + (raw_x - center_x) * scale,
            320 + (raw_y - center_y) * scale,
        )

    return project


def draw_placement(canvas, placement, offset_x, project, angle):
    """Piirtää paketin pinnat ja palauttaa sen särmät sekä tunnisteen sijainnin."""
    origin = (
        placement.position[0] + offset_x,
        placement.position[1],
        placement.position[2],
    )
    corners = [
        project(point)
        for point in get_box_corners(origin, placement.dimensions)
    ]
    color_number = sum(ord(letter) for letter in placement.package_id)
    colors = ["#78c0a8", "#f07878", "#79aaf2", "#f2c14e"]
    draw_box(canvas, corners, colors[color_number % len(colors)], angle)

    center = (
        origin[0] + placement.dimensions[0] / 2,
        origin[1] + placement.dimensions[1] / 2,
        origin[2] + placement.dimensions[2] / 2,
    )
    text_position = project(center)
    return corners, text_position


def draw_container_packing(canvas, container, offset_x, project, angle):
    """Piirtää kontin ja kaikki sen paketit sisältöineen."""
    origin = (offset_x, 0, 0)
    container_corners = [
        project(point)
        for point in get_box_corners(origin, container.dimensions)
    ]
    draw_container(canvas, container_corners, angle)

    placements = sorted(
        container.placements,
        key=lambda placement: (
            float(placement.position[0]) * math.sin(angle)
            + float(placement.position[2]) * math.cos(angle)
        ),
    )
    package_edges = []
    package_labels = []
    for placement in placements:
        package_corners, text_position = draw_placement(
            canvas,
            placement,
            offset_x,
            project,
            angle,
        )
        package_edges.append(package_corners)
        package_labels.append((placement.package_id, text_position))

    for package_corners in package_edges:
        draw_box_wireframe(canvas, package_corners)
    for package_id, text_position in package_labels:
        canvas.create_text(
            text_position[0],
            text_position[1],
            text=package_id,
        )
    draw_wireframe(canvas, container_corners)


def show_packing(packing_result, container_dimensions=None):
    """Avaa ikkunan, jossa paketit näytetään kolmiulotteisena projektiona."""
    display_result = packing_result
    if packing_result.container_count == 0:
        if not packing_result.unpacked_package_ids or container_dimensions is None:
            print("Ei ole pakattuja kontteja, joita voisi näyttää.")
            return

        display_result = PackingResult(
            [Container(container_dimensions)],
            packing_result.unpacked_package_ids,
        )

    try:
        root = tk.Tk()
    except tk.TclError as error:
        print(
            "3D-projektiota ei voitu avata, koska graafinen "
            f"käyttöliittymä ei ole käytettävissä: {error}"
        )
        return

    root.title("Konttipakkaus")

    canvas = tk.Canvas(root, width=900, height=600, background="white")
    canvas.pack()

    angle = math.radians(35)

    def redraw():
        canvas.delete("all")
        offsets = get_container_offsets(display_result.containers)
        project = get_projection(display_result, offsets, angle)

        canvas.create_text(
            450,
            20,
            text="Nuolinäppäimet pyörittävät näkymää. Enter sulkee ikkunan.",
        )
        if display_result.unpacked_package_ids:
            unpacked = ", ".join(display_result.unpacked_package_ids)
            canvas.create_text(
                450,
                40,
                text=f"Sijoittamatta: {unpacked}",
            )

        for container_index, container in enumerate(display_result.containers):
            offset_x = offsets[container_index]
            draw_container_packing(
                canvas,
                container,
                offset_x,
                project,
                angle,
            )

            label_origin = (
                offset_x + container.dimensions[0] / 2,
                0,
                container.dimensions[2],
            )
            label_position = project(label_origin)
            canvas.create_text(
                label_position[0],
                570,
                text=f"Kontti {container_index + 1}",
            )

    def rotate_left(_event):
        nonlocal angle
        angle -= math.radians(10)
        redraw()

    def rotate_right(_event):
        nonlocal angle
        angle += math.radians(10)
        redraw()

    def close_window(_event):
        root.destroy()

    root.bind("<Left>", rotate_left)
    root.bind("<Right>", rotate_right)
    root.bind("<Return>", close_window)
    root.after(100, redraw)
    root.mainloop()
