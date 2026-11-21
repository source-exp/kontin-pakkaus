# Testausdokumentti

## Yksikkötestauksen kattavuusraportti

Pakkausalgoritmin yksikkötestit on toteutettu Pythonin standardikirjaston
`unittest`-moduulilla. Testit sijaitsevat tiedostossa
`tests/test_packing.py` ja `tests/test_visualization.py`.

Testejä on tällä hetkellä 19. Coverage-työkalulla mitattu kattavuus on:

| Mittari | Tulos |
|---|---:|
| Lausekattavuus | 99 % |
| Haarakattavuus | 98 % |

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
- eksakti haku löytää pienimmän tarvittavan konttimäärän
- eksakti haku jättää liian suuret paketit sijoittamatta
- heuristiikan ja eksaktin haun vertailu palauttaa tulokset
- visualisoinnin laatikkokoordinaatit ja pyöritys
- sijoittamatta jääneiden pakettien puuttuminen visualisoinnista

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
PYTHONPATH=src uv run python -m unittest discover -s tests
```

Coverage-raportin voi muodostaa komennoilla:

```bash
PYTHONPATH=src uv run coverage run --branch -m unittest discover -s tests
uv run coverage report -m
```

Empiiriset suorituskykymittaukset ja visualisointiin liittyvät testit
toteutetaan nykyisten yksikkötestien lisäksi vain, jos ne tuottavat
aiheelle olennaista lisätietoa. Suorituskykytestauksen kannalta
olennaisia mittaustapauksia ovat useiden pakettien määrät, eri konttien
lukumäärät ja eksaktin haun kahdeksan paketin rajapiste.
