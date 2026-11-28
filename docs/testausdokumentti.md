# Testausdokumentti

## Yksikkötestauksen kattavuusraportti

Pakkausalgoritmin yksikkötestit on toteutettu Pythonin standardikirjaston
`unittest`-moduulilla. Testit sijaitsevat tiedostoissa
`tests/test_packing.py`, `tests/test_file_io.py` ja
`tests/test_visualization.py`.

Testejä on tällä hetkellä 39. Coverage-työkalulla mitattu kattavuus on:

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
- tarkka haku löytää pienimmän tarvittavan konttimäärän
- tarkka haku löytää heuristiikkaa paremman pakkauksen pienessä tapauksessa
- tarkka haku kokeilee vaihtoehtoisen sijoituksen epäonnistuneen yrityksen jälkeen
- tarkka haku jättää liian suuret paketit sijoittamatta
- heuristiikan ja tarkan haun vertailu palauttaa tulokset
- JSON- ja CSV-tiedostoista luetaan jatkuva pakkaustieto
- tiedostonmuoto-, rivirakenne- ja mitatarkistukset hylkäävät virheelliset tiedot
- yli kahdeksan pakettia sisältävä suorituskykymittaus ei käynnistä eksaktia hakua
- visualisoinnin laatikkokoordinaatit ja pyöritys
- laatikon sivujen vaihtuminen 180 asteen käännössä sekä pintojen stipple-kuvio
- pakettien särmien piirtyminen pintojen päälle ja ensimmäisen piirron ajoitus
- sijoittamatta jääneiden pakettien ilmoittaminen ja tyhjän kontin piirtäminen,
  kun kaikki paketit ovat konttia suurempia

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

`run_benchmark` muodostaa synteettisiä tapauksia, joissa kaikkien pakettien
mitat ovat 1 x 1 x 1, ja mittaa heuristiikan sekä enintään kahdeksan paketin
tapauksissa myös tarkan haun ajan. Yli kahdeksan paketin tapauksissa
mitataan vain heuristiikka. Testit tarkistavat mittaustulosten rakenteen ja
rajan toiminnan; dokumenttiin ei ole kirjattu laajaa suorituskykyvertailua
eri kokoisilla tai satunnaisesti muodostetuilla syötteillä. Eri pakettimäärien
testitietojen generointia ja esimerkiksi yhden kontin 1000 paketin mittausta
ei ole vielä tehty.
