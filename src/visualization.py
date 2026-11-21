"""Kolmiulotteinen projektio konttipakkauksen tarkastelemiseen."""

import math
import tkinter as tk


def _flatten_points(points):
    """Muuttaa pisteparit Tkinterin odottamaksi x/y-koordinaattilistaksi."""
    return tuple(coordinate for point in points for coordinate in point)


def draw_box(canvas, corners, fill):
    """Piirtää laatikon isometrisen projektion näkyvät sivut."""
    top_a = corners[4]
    top_b = corners[5]
    top_c = corners[6]
    top_d = corners[7]

    canvas.create_polygon(
        *_flatten_points((top_a, top_b, top_c, top_d)),
        fill=_adjust_color(fill, 1.12),
        outline="black",
    )
    canvas.create_polygon(
        *_flatten_points((corners[1], corners[2], top_c, top_b)),
        fill=_adjust_color(fill, 0.88),
        outline="black",
    )
    canvas.create_polygon(
        *_flatten_points((corners[2], corners[3], top_d, top_c)),
        fill=_adjust_color(fill, 0.72),
        outline="black",
    )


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


def draw_container(canvas, corners):
    """Piirtää kontin lattian ja seinät vaaleina pintoina."""
    canvas.create_polygon(
        *_flatten_points((corners[0], corners[1], corners[2], corners[3])),
        fill="#f3f3f3",
        outline="#a0a0a0",
    )
    canvas.create_polygon(
        *_flatten_points((corners[1], corners[2], corners[6], corners[5])),
        fill="#fafafa",
        outline="#a0a0a0",
    )
    canvas.create_polygon(
        *_flatten_points((corners[2], corners[3], corners[7], corners[6])),
        fill="#f7f7f7",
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
    x, y, z = point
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


def draw_placement(canvas, placement, offset_x, project):
    """Piirtää yhden paketin laatikkona."""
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
    draw_box(canvas, corners, colors[color_number % len(colors)])

    center = (
        origin[0] + placement.dimensions[0] / 2,
        origin[1] + placement.dimensions[1] / 2,
        origin[2] + placement.dimensions[2] / 2,
    )
    text_position = project(center)
    canvas.create_text(
        text_position[0],
        text_position[1],
        text=placement.package_id,
    )


def show_packing(packing_result):
    """Avaa ikkunan, jossa paketit näytetään kolmiulotteisena projektiona."""
    if packing_result.container_count == 0:
        print("Ei ole pakattuja kontteja, joita voisi näyttää.")
        return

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
        offsets = get_container_offsets(packing_result.containers)
        project = get_projection(packing_result, offsets, angle)

        for container_index, container in enumerate(packing_result.containers):
            offset_x = offsets[container_index]
            origin = (offset_x, 0, 0)
            corners = [
                project(point)
                for point in get_box_corners(origin, container.dimensions)
            ]
            draw_container(canvas, corners)
            draw_wireframe(canvas, corners)

            placements = sorted(
                container.placements,
                key=lambda placement: placement.position[0] + placement.position[2],
            )
            for placement in placements:
                draw_placement(canvas, placement, offset_x, project)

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

    root.bind("<Left>", rotate_left)
    root.bind("<Right>", rotate_right)
    canvas.create_text(
        450,
        20,
        text="Pyöritä nuolinäppäimillä",
    )
    redraw()
    root.mainloop()
