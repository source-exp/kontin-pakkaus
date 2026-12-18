# Käyttöohje

## Vaatimukset ja asennus

Tarvitset Python 3.10:n tai uudemman, `uv`-työkalun ja Tkinterin. Ohjelma tuo
visualisointimoduulin käynnistyksen yhteydessä, joten myös komentorivikäyttö
vaatii Tkinterin, vaikka 3D-näkymää ei avata. Tkinter sisältyy tavallisesti
Python-asennukseen, mutta joissakin Linux-jakeluissa se asennetaan erillisenä
pakettina.

Suorita repositorion juurihakemistossa:

```bash
uv sync
```

Käynnistä ohjelma komennolla:

```bash
uv run python src/main.py
```

Mitat annetaan samassa yksikössä, esimerkiksi senttimetreinä. Niiden tulee
olla positiivisia ja äärellisiä. Desimaalierottimena käytetään pistettä, kuten
`2.5`; pilkkua ei käytetä.

## Syöttötavat

Käynnistyksen jälkeen ohjelma kysyy JSON- tai CSV-tiedoston polkua. Anna
tiedostopolku, jos haluat lukea syötteen tiedostosta. Jätä vastaus tyhjäksi,
jos syötät arvot käsin:

1. Anna kontin leveys, korkeus ja syvyys välilyönneillä erotettuina.
2. Anna paketin tunniste ja sen leveys, korkeus ja syvyys.
3. Jätä paketin tunniste tyhjäksi, kun olet syöttänyt kaikki paketit.

Esimerkkejä tuetuista [JSON- ja CSV-syötteistä on README-tiedostossa](../README.md#json--ja-csv-syöte).
JSONissa paketit annetaan `packages`-listana. CSV-tiedostossa käytetään yhtä
`container`-riviä ja yhtä riviä jokaista `package`-pakettia kohti.
Virheellisestä tiedostopolusta, sisällöstä tai mitasta näytetään virheilmoitus.

## Esimerkki käsinsyötöstä

Esimerkissä kontti on 10 x 10 x 10, ja siihen pakataan 5 x 5 x 5 -paketti A
sekä 2 x 3 x 4 -paketti B. Syötä ohjelman kysyessä:

```text
JSON- tai CSV-tiedoston polku (jätä tyhjäksi käsin syöttämiseen): [Enter]

Kontin mitat (leveys korkeus syvyys): 10 10 10

Syötä paketit yksi kerrallaan.
Lopeta antamalla paketille tyhjä nimi.

Paketin nimi: A
Paketin A mitat (leveys korkeus syvyys): 5 5 5
Paketin nimi: B
Paketin B mitat (leveys korkeus syvyys): 2 3 4
Paketin nimi: [Enter]
```

Ohjelman oleellinen tuloste:

```text
Kontteja tarvitaan: 1
Kontti 1: 2 pakettia
  Täyttöaste: 14.9%
Kaikki paketit saatiin sijoitettua.

Vertailu tarkkaan hakuun:
  Heuristiikka: 1 konttia
  Tarkka haku: 1 konttia
```

Ajoajat vaihtelevat koneen mukaan, joten niitä ei ole sisällytetty esimerkin
tulosteeseen.

Tulosteen jälkeen ohjelma kysyy, avataanko 3D-näkymä:

```text
Näytetäänkö pakkaus 3D-projektiossa? (k/e) e
```

## Tulosten tulkinta

Ohjelma käyttää FFD- ja Extreme Points -heuristiikkaa. Tulosteessa näkyvät
konttien määrä, kuhunkin konttiin sijoitettujen pakettien määrä, täyttöaste
ja mahdollisesti sijoittamatta jääneet paketit.

Enintään kahdeksalle syötepaketille ohjelma näyttää lisäksi vertailun eksaktiin
hakuun. Raja koskee kaikkia syötepaketteja, myös niitä, joita ei saada mahtumaan
konttiin. Eksakti haku etsii pienimmän konttimäärän, mutta voi olla hidas;
suuremmalla syötteellä vertailua ei tehdä. Heuristiikka ei takaa pienintä
mahdollista konttimäärää.

Kun ohjelma kysyy visualisoinnista, vastaa `k`, jos haluat avata
Tkinter-näkymän. Sitä voi pyörittää vasemmalla ja oikealla nuolinäppäimellä.
Pakkaus piirretään ikkunan avauduttua. Paina Enter, kun haluat sulkea ikkunan;
ohjelma päättyy samalla.

## Testit, Pylint ja kattavuus

Yksikkötestit voi ajaa komennolla:

```bash
PYTHONPATH=src uv run python -m unittest discover -s tests
```

Pylint-tarkistus:

```bash
uv run pylint src tests
```

Alla oleva tavallinen coverage-komento käyttää repon `.coveragerc`-asetuksia:
se mittaa `src/services`-hakemistoa ja jättää `src/main.py`:n pois.

```bash
PYTHONPATH=src uv run coverage run --branch -m unittest discover -s tests
uv run coverage report -m
```

Jos haluat mitata koko `src`-hakemiston, myös komentorivikäynnistimen ja
visualisoinnin, käytä testausdokumentin komentoa. Se ohittaa `.coveragerc`-
asetukset ja asettaa lähdekoodin rajaukseksi koko `src`-hakemiston.
