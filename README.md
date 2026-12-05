# kontin-pakkaus

[![codecov](https://codecov.io/gh/source-exp/kontin-pakkaus/graph/badge.svg?token=R1PHAZ23WH)](https://codecov.io/gh/source-exp/kontin-pakkaus)
[![example workflow](https://github.com/source-exp/kontin-pakkaus/actions/workflows/main.yml/badge.svg)](https://github.com/source-exp/kontin-pakkaus/actions)

Kurssin "Aineopintojen harjoitustyö: Algoritmit ja tekoäly" projekti

## Dokumentaatio

- [Määrittelydokumentti](docs/maarittelydokumentti.md)
- [Käyttöohje](docs/kayttoohje.md)
- [Testausdokumentti](docs/testausdokumentti.md)
- [Toteutusdokumentti](docs/toteutusdokumentti.md)

## Viikkoraportit

- [Viikko 1](docs/viikkoraportit/viikko1.md)
- [Viikko 2](docs/viikkoraportit/viikko2.md)
- [Viikko 3](docs/viikkoraportit/viikko3.md)
- [Viikko 4](docs/viikkoraportit/viikko4.md)
- [Viikko 5](docs/viikkoraportit/viikko5.md)
- [Viikko 6](docs/viikkoraportit/viikko6.md)


## Asennus ja käynnistys

Asenna riippuvuudet komennolla `uv sync`.
Suorita esimerkki komennolla `uv run python src/main.py`.
Suorita testit komennolla `PYTHONPATH=src uv run python -m unittest discover -s tests`.

## JSON- ja CSV-syöte

Ohjelma kysyy käynnistyessä tiedoston polun. Tyhjä vastaus aloittaa
käsin syötettävän pakkaustilanteen.

JSON-esimerkki:

```json
{
  "container_dimensions": [10, 10, 10],
  "packages": [
    {"id": "A", "dimensions": [5, 5, 5]},
    {"id": "B", "width": 2, "height": 3, "depth": 4}
  ]
}
```

CSV-esimerkki:

```text
type,id,width,height,depth
container,,10,10,10
package,A,5,5,5
package,B,2,3,4
```
