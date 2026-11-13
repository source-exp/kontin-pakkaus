# Testausdokumentti

## Yksikkötestauksen kattavuusraportti

Pakkausalgoritmin yksikkötestit on toteutettu Pythonin standardikirjaston
`unittest`-moduulilla. Testit sijaitsevat tiedostossa
`src/tests/test_packing.py`.

Testejä on tällä hetkellä 12. Coverage-työkalulla mitattu kattavuus on:

| Mittari | Tulos |
|---|---:|
| Lausekattavuus | 100 % |
| Haarakattavuus | 100 % |

Coverage-raportti koskee pakkauslogiikan lähdekoodia hakemistossa
`src/services`.

## Mitä on testattu?

Testeillä on tarkistettu, että:

- paketit sijoitetaan konttiin ilman päällekkäisyyksiä
- tarvittaessa luodaan uusi kontti
- liian suuri paketti jää sijoittamatta
- paketti voidaan sijoittaa sallitun akselikäännön jälkeen
- tyhjä pakettisyöte ei luo kontteja
- virheelliset mitat hylätään
- kontin tilavuus ja täyttöaste lasketaan oikein
- suurempi paketti käsitellään ennen pienempää FFD-järjestyksen mukaisesti
- päällekkäiset laatikot tunnistetaan
- kontin rajojen ylittäminen estetään
- negatiiviseen koordinaattiin sijoittaminen estetään

## Testisyötteet

Testit käyttävät pieniä, käsin valittuja syötteitä esim. 10 x 10 x 10 -kokoinen kontti, johon sijoitetaan kaksi
5 x 5 x 5 -kokoista pakettia. Kääntämistä testataan 3 x 2 x 2 -kokoisella
kontilla ja 2 x 3 x 2 -kokoisella paketilla.

Virhetilanteissa testataan nolla- ja negatiivisia mittoja sekä tilanteita,
joissa mitoissa ei ole kolmea arvoa. Lisäksi testataan pakettia, jonka yksi
mitta ylittää kontin vastaavan mitan.

## Testien toistaminen

Testit voidaan suorittaa projektin juurihakemistossa komennolla:

```bash
PYTHONPATH=src uv run python -m unittest discover -s src/tests
```

Coverage-raportin voi muodostaa komennoilla:

```bash
uv run coverage run --branch -m unittest discover -s src/tests
uv run coverage report -m
```

Testausdokumenttia täydennetään myöhemmin empiiristen suorituskykymittausten
ja mahdollisten visualisointiin liittyvien testien osalta.
