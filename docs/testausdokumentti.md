# Testausdokumentti

## Yksikkötestit ja kattavuus

Testit käyttävät Pythonin `unittest`-kirjastoa. Ne sijaitsevat tiedostoissa
`tests/test_packing.py`, `tests/test_file_io.py` ja
`tests/test_visualization.py`. Testejä on 62.

`src/services`-hakemiston lausekattavuus on 99,5 % (379/381) ja
haarakattavuus 100 % (170/170). Kaikkien `src`-tiedostojen lausekattavuus
on 86,2 % (531/616) ja haarakattavuus 88,8 % (199/224). `src/main.py` ei
kuulu automaattitesteihin, ja sen haarat sisältyvät koko `src`-mittaukseen.
Visualisointi testataan valecanvasilla: piirto-operaatiot ja
pyörityskäsittelijät tarkistetaan, mutta oikeaa Tk-ikkunaa ei avata.

## Testien tavoitteet ja syötteet

Pakkaustulosten oikeellisuutta tarkistava apufunktio varmistaa, että jokainen
syötepaketti esiintyy tuloksessa täsmälleen kerran joko sijoitettuna tai
sijoittamatta jääneenä. Testi tarkistaa myös kontin rajat, mittojen ja
tilavuuden säilymisen. Päällekkäisyydet tarkistetaan erillisellä
Decimal-pohjaisella akselivälien vertailulla, ei tuotannon
`boxes_overlap`-funktiolla.

Geometrian apufunktioista testataan erikseen mittasyötteen skaalaus,
kokonaislukukoordinaattien tarkka palautus ja orientaatioiden odotetut joukot.
Kuution orientaatioita on yksi, kahden saman sivun paketilla kolme ja
erisivuisella paketilla kuusi.

Heuristiikalle on kiinteä, toistettava testi 15 erikokoisella paketilla.
Kaikkien pakettien tulee mahtua 20 x 20 x 20 -konttiin. Testissä tarkistetaan,
ettei yhtään pakettia jää sijoittamatta ja että koko sijoitus on kelvollinen.
Eksaktia hakua ei käytetä tässä tapauksessa. Lisäksi toistettavassa 100
paketin testissä käytetään satunnaislukugeneraattorin kiinteää alkuarvoa
`20261201`, eri pakettimittoja ja useita kontteja. Desimaalimittojen
regressiotestissä tarkistetaan sekä 0,1 x 1 x 1 -pakettien täsmäsovitus että
kuusi `0.16666666666666666 x 1 x 1` -pakettia 1 x 1 x 1 -konttiin.
Heuristiikan ja eksaktin haun palauttamissa sijoituksissa ei saa olla
päällekkäisyyttä. Tunnettu täyspakkaus tarkistaa lisäksi sadan prosentin
täyttöasteen. Eksaktin haun optimaalimäärä tarkistetaan eri
syöttöjärjestyksillä. Saman tilavuuden mutta eri muotoisten pakettien
käsittelyjärjestys testataan erikseen heuristiikalla.

Eksaktin haun tulosta verrataan kolmeen tapaukseen, joiden optimaalinen
konttimäärä tiedetään: neljä 2 x 2 x 2 -pakettia mahtuu yhteen 4 x 4 x 4
-konttiin, kolme 2 x 2 x 2 -pakettia vaatii kolme 3 x 3 x 3 -konttia ja kaksi
kontin kokoista pakettia vaatii kaksi konttia. Jokaisessa tapauksessa
tarkistetaan myös sijoitusten kelvollisuus. Erillisessä vertailutestissä
varmistetaan, ettei eksakti haku käytä tunnettua esimerkkiä enempää kontteja
kuin heuristiikka.

Kaksi testiä kuvaa erityisen selvästi tulosten eroa:

- Neljä 2 x 2 x 2 -pakettia pakataan 4 x 4 x 2 -konttiin. Sekä heuristiikan
  että eksaktin haun tulos on yksi kontti, jonka täyttöaste on 100 %.
- Konttiin 4 x 4 x 4 pakataan neljä pakettia, joiden mitat ovat 1 x 3 x 3,
  sekä yksi 2 x 2 x 3 -paketti. Heuristiikka käyttää kaksi konttia, kun taas
  eksakti haku löytää yhden kontin ratkaisun. Testi tarkistaa kummankin
  tuloksen konttimäärän ja sijoittamatta jääneiden pakettien listan. Lisäksi
  eksaktin tuloksen tunnisteet tarkistetaan ja sen sijoitusten päällekkäisyydet
  käydään läpi pareittain.

Raja- ja virhetilanteissa testataan muun muassa tyhjä syöte, nolla- ja
negatiiviset mitat, ääretön ja ei-numeerinen mitta, liian suuri paketti sekä
paketit, jotka koskettavat toisiaan sivuista. Eksaktin haun sallittu yläraja
testataan kahdeksalla paketilla; yhdeksän pakettia hylätään.

JSON- ja CSV-lukeminen testataan väliaikaisilla tiedostoilla. Testeissä on
sekä kelvollisia tiedostoja että puuttuvia kenttiä, virheellisiä rivejä,
duplikaattikontti ja rikkinäinen JSON. JSONin `null`- ja boolean-mittojen
sekä tyhjien, null- ja muun kuin merkkijonotunnisteen hylkääminen tarkistetaan.
Testit eivät käynnistä koko komentorivikäyttöliittymää.

## Testien ajaminen ja kattavuusraportti

Yksikkötestit suoritetaan projektin juurihakemistossa:

```bash
PYTHONPATH=src uv run python -m unittest discover -s tests
```

Kattavuusraportin voi muodostaa komennoilla:

```bash
PYTHONPATH=src uv run coverage run --rcfile=/dev/null --source=src --branch \
  -m unittest discover -s tests
uv run coverage report --rcfile=/dev/null -m
```

Raportin mittarit ovat eroteltuina:

| Mittari | Kattavuus |
|---|---:|
| Kaikki `src`-lauseet | 531/616 = 86,2 % |
| Kaikki `src`-haarat | 199/224 = 88,8 % |
| `src/services`-lauseet | 379/381 = 99,5 % |
| `src/services`-haarat | 170/170 = 100 % |

## Suorituskyvyn vertailu

`run_benchmark` tarjoaa kolme erilaista syöteluokkaa: `mixed` kiinteällä
eri kokoisten pakettien sarjalla, `cubes` kuutionmuotoisilla paketeilla ja
`long-thin` pitkänomaisilla paketeilla. Jokaisen luokan sisällä pakettikoot
toistuvat, kun pakettimäärä ylittää sarjan pituuden. Kontin koko on
10 x 10 x 10. Eksaktia hakua ajetaan enintään kahdeksalle paketille;
suuremmissa tapauksissa mitataan vain heuristiikka.

Mittaukset tehtiin macOS-ympäristössä Python 3.14.10:llä. Aika on
suoritusten mediaani: yhdeksän ajoa pakettimäärille 5–100 ja kolme ajoa
1000 paketille. Vertailu syöteluokkien välillä tehtiin sadalla paketilla ja
kolmen ajon mediaanilla. Tilavuuden alaraja lasketaan tarkoista
kymmenkantaisista syötearvoista eikä se huomioi geometrisia rajoitteita.
Ajat vaihtelevat laitteen ja kuormituksen mukaan.

| Paketteja | Heuristiikan mediaaniaika (s) | Kontteja | Sijoittamatta | Tilavuuden alaraja | Tarkan haun mediaaniaika (s) | Tarkka konttimäärä | Heuristiikka / tarkka |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 5 | 0.0001338 | 1 | 0 | 1 | 0.0133273 | 1 | 1,00 |
| 8 | 0.0003120 | 1 | 0 | 1 | 0.0258596 | 1 | 1,00 |
| 15 | 0.0016691 | 2 | 0 | 1 | – | – | – |
| 50 | 0.0119830 | 4 | 0 | 3 | – | – | – |
| 100 | 0.0407145 | 8 | 0 | 6 | – | – | – |
| 1000 | 3.5713865 | 70 | 0 | 55 | – | – | – |

Pylväät näyttävät heuristiikan konttimäärän ja viiva tilavuuden alarajan.
```mermaid
xychart-beta
    x-axis "Pakettien määrä" [5, 8, 15, 50, 100, 1000]
    y-axis "Konttien määrä" 0 --> 70
    bar [1, 1, 2, 4, 8, 70]
    line [1, 1, 1, 3, 6, 55]
```

Seuraava kuvaaja näyttää `mixed`-syötteen heuristiikan mediaaniajan
pakettimäärän kasvaessa. Tuhannen paketin tulos on jätetty siitä pois, jotta
pienempien syötteiden ajat erottuvat.

```mermaid
xychart-beta
    x-axis "Pakettien määrä" [5, 8, 15, 50, 100]
    y-axis "Aika sekunteina" 0 --> 0.05
    line [0.0001338, 0.0003120, 0.0016691, 0.0119830, 0.0407145]
```

Syöteluokkien vertailu sadalla paketilla:

| Pakettiperhe | Mediaaniaika (s) | Kontteja | Sijoittamatta | Tilavuuden alaraja |
|---|---:|---:|---:|---:|
| `mixed` | 0.0475538 | 8 | 0 | 6 |
| `cubes` | 0.0061143 | 6 | 0 | 4 |
| `long-thin` | 0.1128547 | 2 | 0 | 2 |

Kaikki mitatut paketit sijoittuivat. Kahdessa eksaktisti mitatussa tapauksessa
heuristiikka käytti saman määrän kontteja kuin tarkka haku. Suurempien
syötteiden optimaalista konttimäärää ei mitattu, joten näiden tapausten
heuristiikan laatua ei voi verrata tarkkaan tulokseen.

Ajat voi mitata uudelleen komennoilla:

```bash
PYTHONPATH=src uv run python -c "from services.benchmark import run_benchmark; print(run_benchmark((10, 10, 10), [5, 8, 15, 50, 100], repetitions=9))"
PYTHONPATH=src uv run python -c "from services.benchmark import run_benchmark; print(run_benchmark((10, 10, 10), [1000], repetitions=3))"
PYTHONPATH=src uv run python -c "from services.benchmark import run_benchmark; print({family: run_benchmark((10, 10, 10), [100], repetitions=3, package_family=family)[0] for family in ('mixed', 'cubes', 'long-thin')})"
```

Benchmarkin testit tarkistavat mittaustulosten muodostumisen, tyhjän syötteen,
desimaalisen tilavuusalarajan, eri pakettiperheet ja virheellisten toisto- ja
pakettimäärien hylkäämisen. Yli kahdeksan paketin syötteillä eksakti haku
jätetään suorittamatta.
