"""Luetaan kontin mitat ja paketit JSON- tai CSV-tiedostosta."""

import csv
import json
from decimal import Decimal, InvalidOperation

from .geometry import validate_dimensions


def read_json_container(data):
    """Lukee kontin mitat JSON-datasta."""
    if "container_dimensions" in data:
        container_dimensions = data["container_dimensions"]
    elif "container" in data:
        container_dimensions = data["container"]
    else:
        raise ValueError("JSON-tiedostosta puuttuu container tai container_dimensions")

    if not isinstance(container_dimensions, list):
        raise ValueError("Kontin mittojen on oltava lista")
    if len(container_dimensions) != 3:
        raise ValueError("Kontilla on oltava leveys, korkeus ja syvyys")

    dimensions = tuple(container_dimensions)
    validate_dimensions(dimensions, "Kontin")
    return dimensions


def read_json_package(package):
    """Lukee yhden paketin JSON-datasta."""
    if not isinstance(package, dict):
        raise ValueError("Jokaisen paketin on oltava objekti")

    if "id" in package:
        package_id = package["id"]
    elif "name" in package:
        package_id = package["name"]
    else:
        raise ValueError("Paketilta puuttuu id tai name")
    if not isinstance(package_id, str) or not package_id.strip():
        raise ValueError("Paketin tunnisteen on oltava ei-tyhjä merkkijono")
    package_id = package_id.strip()

    if "dimensions" in package:
        dimensions = package["dimensions"]
    else:
        try:
            dimensions = [
                package["width"],
                package["height"],
                package["depth"],
            ]
        except KeyError as error:
            raise ValueError(
                "Paketilta puuttuu dimensions tai width, height ja depth"
            ) from error

    if not isinstance(dimensions, list) or len(dimensions) != 3:
        raise ValueError("Paketilla on oltava kolme mittaa")

    package_dimensions = tuple(dimensions)
    validate_dimensions(package_dimensions, f"Paketin {package_id}")
    return package_id, package_dimensions


def read_json_input(path):
    """Lukee pakkaustiedot JSON-tiedostosta."""
    with open(path, "r", encoding="utf-8") as input_file:
        data = json.load(input_file, parse_float=Decimal)

    if not isinstance(data, dict):
        raise ValueError("JSON-tiedoston juuren on oltava objekti")

    container_dimensions = read_json_container(data)

    if "packages" not in data:
        raise ValueError("JSON-tiedostosta puuttuu packages-lista")
    if not isinstance(data["packages"], list):
        raise ValueError("packages:in on oltava lista")

    packages = [read_json_package(package) for package in data["packages"]]
    return container_dimensions, packages


def read_csv_input(path):
    """Lukee pakkaustiedot CSV-tiedostosta."""
    with open(path, "r", encoding="utf-8-sig", newline="") as input_file:
        rows = list(csv.reader(input_file))

    if len(rows) == 0:
        raise ValueError("CSV-tiedosto on tyhja")

    container_dimensions = None
    packages = []
    first_row = rows[0]
    start_row = 0

    if first_row and first_row[0].strip().lower() in ("type", "row", "kind"):
        start_row = 1

    for row_number, row in enumerate(rows[start_row:], start=start_row + 1):
        if not row or all(value.strip() == "" for value in row):
            continue
        if len(row) != 5:
            raise ValueError(
                f"CSV-rivilla {row_number} on oltava 5 saraketta"
            )

        row_type = row[0].strip().lower()
        identifier = row[1].strip()

        try:
            dimensions = (
                Decimal(row[2]),
                Decimal(row[3]),
                Decimal(row[4]),
            )
        except (InvalidOperation, ValueError) as error:
            raise ValueError(
                f"CSV-rivilla {row_number} on virheelliset mitat"
            ) from error
        validate_dimensions(dimensions, f"CSV-rivin {row_number}")

        if row_type == "container":
            if container_dimensions is not None:
                raise ValueError("CSV-tiedostossa saa olla vain yksi container-rivi")
            container_dimensions = dimensions
        elif row_type == "package":
            if identifier == "":
                raise ValueError(
                    f"CSV-rivilta {row_number} puuttuu paketin tunniste"
                )
            packages.append((identifier, dimensions))
        else:
            raise ValueError(
                f"Tuntematon rivityyppi rivilla {row_number}: {row_type}"
            )

    if container_dimensions is None:
        raise ValueError("CSV-tiedostosta puuttuu container-rivi")

    return container_dimensions, packages


def read_packing_input(path):
    """Valitsee tiedostomuodon ja lukee tiedot."""
    if str(path).lower().endswith(".json"):
        return read_json_input(path)
    if str(path).lower().endswith(".csv"):
        return read_csv_input(path)
    raise ValueError("Syötetiedoston tulee olla JSON- tai CSV-muotoinen")
