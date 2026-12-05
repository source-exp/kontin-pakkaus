# Toteutusdokumentti

## Ohjelman yleisrakenne

Projekti ratkaisee kolmiulotteisen konttipakkausongelman. Käyttäjä antaa
kontin mitat ja pakettien tunnisteet sekä mitat komentoriviltä. Ohjelma
muodostaa pakkauksen, tulostaa tulokset ja voi avata pakkauksen
Tkinter-pohjaisessa visualisoinnissa.

Ohjelman pääosat ovat:

- `src/main.py` sisältää komentorivikäyttöliittymän, syötteiden kysymisen,
  tulosten tulostamisen ja visualisoinnin käynnistämisen.
- `src/services/models.py` sisältää `Placement`-, `Container`- ja
  `PackingResult`-tietorakenteet.
- `src/services/geometry.py` sisältää mittojen tarkistamisen, pakettien
  mahdolliset akselisuuntaiset orientaatiot ja laatikoiden
  päällekkäisyyden tarkistamisen.
- `src/services/packer.py` toteuttaa FFD- ja Extreme Points -heuristiikan.
- `src/services/exact.py` toteuttaa pienen syötteen eksaktin
  backtracking-haun.
- `src/services/benchmark.py` vertailee heuristiikan ja eksaktin haun
  konttimääriä ja suoritusaikoja.
- `src/services/file_io.py` lukee JSON- ja CSV-tiedostot ja muuntaa
  niiden sisällön ohjelman pakkaustietomuotoon.
- `src/visualization.py` muodostaa Tkinterin canvasille isometrisen
  projektion konteista ja paketeista. Kontin lattia ja seinät piirretään
  erillisinä pintoina, ja paketit piirretään värillisinä laatikoina.

### Heuristinen pakkaus

Mittojen kymmenkantainen esitys muunnetaan laskennan ajaksi yhteiselle
kokonaislukuruudukolle. Tulos palautetaan tarkkoina `Decimal`-mittoina ja
koordinaatteina. Visualisointi muuntaa arvot liukuluvuiksi vasta piirtovaiheessa.

Paketit järjestetään ensin tilavuuden mukaan suurimmasta pienimpään.
Jokaiselle paketille kokeillaan olemassa olevien konttien Extreme Points
 -sijoituspisteitä ja kaikkia erilaisia mittajärjestyksiä. Paketti sijoitetaan
 ensimmäiseen pisteeseen ja orientaatioon, jossa se mahtuu kontin sisälle eikä
 leikkaa aiempia paketteja. Jos sijoitus ei onnistu olemassa oleviin
 kontteihin, luodaan uusi kontti. Jos paketti ei mahdu tyhjäänkään konttiin,
 sen tunniste lisätään sijoittamatta jääneiden pakettien listaan.

Kun paketti sijoitetaan, kontin vapaisiin Extreme Points -pisteisiin lisätään
paketin oikean, ylä- ja takareunan viereiset pisteet. Pisteet säilytetään
joukkona, joten sama piste ei esiinny useita kertoja.

### Tarkka backtracking-haku

Tarkka haku käy paketit läpi tilavuuden mukaan suurimmasta pienimpään.
Kullekin akselille muodostetaan mahdolliset koordinaatit pakettien sivumittojen
summista. Jokaiselle paketille kokeillaan kaikki erilaiset orientaatiot ja
näiden koordinaattien muodostamat sijainnit. Päällekkäiset sijoitukset
hylätään. Konttimäärärajaa kasvatetaan pienimmästä alkaen, ja ensimmäinen
kaikki paketit sijoittava raja on pienin mahdollinen konttimäärä.

Koordinaattijoukko kattaa akselisuuntaisen ratkaisun: paketteja voidaan siirtää
akseleita pitkin, kunnes niiden sivu osuu kontin seinään tai toiseen
pakettiin. Näin syntyvä koordinaatti on sivumittojen summa. Haku on
eksponentiaalinen, joten `main.py` käyttää sitä enintään kahdeksalle
syötepaketille.

### Visualisointi

Visualisointi käyttää Tkinterin `Canvas`-komponenttia. Kolmiulotteiset
koordinaatit muunnetaan kaksiulotteisiksi isometrisen kaltaisella
projektiolla. Kontin pohja ja kaksi seinäpintaa piirretään vaaleina pintoina.
Paketeista piirretään ylä-, oikea- ja vasen näkyvä sivu eri sävyillä.
Piirtojärjestys perustuu paketin x- ja z-koordinaatteihin, jotta syvemmällä
olevat paketit eivät peitä etummaisia paketteja väärin. Näkymän kulmaa voi
muuttaa vasemmalla ja oikealla nuolinäppäimellä.

Visualisoinnin ensimmäinen piirto ajoitetaan Tkinterin
`root.after(100, redraw)`-kutsulla, jotta ikkuna ehtii avautua ennen piirtoa.
Kääntö päivittää kameran puoleiset sivut ja pakettien piirtojärjestyksen.
Pakettien pinnat ovat vaaleita ja käyttävät
stipple-kuviota. Lisäksi kaikkien pakettien katkoviivaiset särmät piirretään
pintojen päälle, jolloin myös takana olevat paketit erottuvat etummaisten
läpi. Jos yksikään paketti ei mahdu konttiin, visualisointi näyttää silti
tyhjän kontin ja sijoittamatta jääneiden pakettien nimet.

## Saavutetut aika- ja tilavaativuudet

Merkitään pakettien määrää symbolilla `n` ja yhdessä kontissa olevien
pakettien määrää symbolilla `m`.

| Toiminto | Aikavaativuus | Tilavaativuus |
|---|---:|---:|
| Mittojen tarkistus | `O(1)` | `O(1)` |
| Orientaatioiden muodostaminen | `O(1)` | `O(1)` |
| Pakettien järjestäminen | `O(n log n)` | `O(n)` |
| Yhden Extreme Points -sijoituksen haku | `O(m^2)` | `O(m)` |
| Heuristinen koko pakkaus | pahimmillaan `O(n^3)` | `O(n)` |
| Visualisoinnin koordinaattien muodostus | `O(n)` | `O(n)` |
| Tarkka backtracking-haku | eksponentiaalinen | eksponentiaalinen |

Orientaatioita on korkeintaan kuusi, joten niiden kokeilu on vakioaikainen
suhteessa `n`:ään. Heuristiikassa sijoituspisteitä voi syntyä lineaarinen
määrä. Jokaisessa pisteessä tarkistetaan orientaatiot ja aiemmat paketit,
minkä vuoksi yhden paketin sijoitus on pahimmillaan neliöllinen. Kaikkien
pakettien ja mahdollisten konttien käsittely antaa toteutuksen
pahimman tapauksen arvioksi `O(n^3)`.

Tarkka haku muodostaa jokaiselle akselille sivumitoista koostuvat osasummat.
Niiden määrä kasvaa eksponentiaalisesti, ja koordinaattien yhdistelmien sekä
orientaatioiden kokeilu kasvattaa hakutilaa edelleen. Siksi hakua ei käytetä
suurissa syötteissä.

## Suorituskyky- ja testitulokset

Projektissa käytetään `uv`-työkalua riippuvuuksien ja komentojen ajamiseen.
`pyproject.toml` määrittelee projektin ja kehitysriippuvuudet, ja `uv.lock`
lukitsee niiden versiot. GitHub Actions -työnkulku asentaa `uv`:n, suorittaa
`uv sync` -komennon, testit, coverage-mittauksen ja Pylintin.

Nykyinen testiajo:

```text
Ran 62 tests
OK
```

`src/services`-hakemiston lausekattavuus on 99,5 % (379/381) ja
haarakattavuus 100 % (170/170). Kaikkien `src`-tiedostojen lausekattavuus
on 86,2 % (531/616) ja haarakattavuus 88,8 % (199/224). `src/main.py` ei
ole yksikkötestien piirissä, ja sen haarat sisältyvät koko `src`-mittaukseen.
Visualisoinnin automaattitestit käyttävät valecanvasia eivätkä avaa Tk-ikkunaa.

Testit tarkistavat muun muassa:

- pakettien sijoittamisen ilman päällekkäisyyksiä
- 15 erikokoisen paketin sijoituksen kelvollisuuden tarkistamisen
- pakettien mittojen ja tilavuuden säilymisen akselikäännöissä
- desimaalimittojen täsmäsovituksen sekä koordinaattien tarkan palautuksen
- skaalaus- ja orientaatioapureiden odotetut tulokset
- kuuden `0.16666666666666666 x 1 x 1` -paketin päällekkäisyydettömän
  sijoituksen molemmilla algoritmeilla
- tunnetun täyspakkauksen sadan prosentin täyttöasteen
- riippumattoman päällekkäisyystarkistuksen tunnetuissa ja toistettavissa
  syötteissä
- 100 paketin usean kontin pakkauksen kelvollisuuden ja pienen pakettijoukon
  järjestyksen vaikutuksen eksaktin haun optimimäärään
- saman tilavuuden mutta eri muotoisten pakettien käsittelyjärjestyksen
  vaihtumisen heuristiikassa
- kontin rajojen ja negatiivisten koordinaattien estämisen
- sivu sivua vasten osuvien pakettien sallimisen
- pakettien akselisuuntaiset käännöt
- uuden kontin luomisen
- liian suuren paketin jättämisen sijoittamatta
- täyttöasteen ja tilavuuden laskemisen
- tarkan haun pienimmän konttimäärän
- kolmen pienen tunnetun tapauksen optimaalisen konttimäärän
- kahdeksan paketin eksaktin haun ylärajan sekä yhdeksän paketin hylkäämisen
- tapauksen, jossa tarkka haku löytää heuristiikkaa paremman tuloksen
- heuristiikan ja eksaktin haun konttimäärien vertailun
- vaihtoehtoisten sijoitusten kokeilemisen ja epäonnistuneen haaran perumisen
- heuristiikan ja tarkan haun vertailun
- JSON- ja CSV-tiedostojen lukemisen
- tiedostojen virheellisten rakenteiden hylkäämisen
- JSONin null- ja boolean-mittojen sekä virheellisten tunnisteiden hylkäämisen
- äärellisten ja positiivisten mittojen validoinnin JSON- ja CSV-syötteissä
- benchmarkin desimaalisen tilavuusalarajan ja tyhjän syötteen käsittelyn
- eri benchmark-pakettiperheet ja yli kahdeksan paketin eksaktihaun ohituksen
- visualisoinnin koordinaatit, pyöritystapahtumat ja sijoittamatta jääneiden
  pakettien ilmoittamisen näkymässä sekä tyhjän kontin piirtämisen
- paketin sivujen vaihtuminen 180 asteen käännössä ja pintojen stipple-kuvio
- pakettien läpi näkyvät särmät ja ensimmäisen piirron ajoitus

Yksikkötestit ajetaan komennolla:

```bash
PYTHONPATH=src uv run python -m unittest discover -s tests
```

Coverage-raportti muodostetaan komennoilla:

```bash
PYTHONPATH=src uv run coverage run --rcfile=/dev/null --source=src --branch \
  -m unittest discover -s tests
uv run coverage report --rcfile=/dev/null -m
```

## Puutteet ja parannusehdotukset

Visualisointi on Tkinterin canvasille piirretty isometrinen projektio, ei
varsinainen 3D-moottori. Se ei tue hiirellä vapaasti pyöritettävää kameraa,
perspektiivistä projektiota tai zoomausta. Näitä varten visualisointi voisi
siirtyä esimerkiksi `matplotlib`in 3D-näkymään tai erilliseen OpenGL-,
WebGL- tai pelimoottoripohjaiseen ratkaisuun.

Heuristiikka tuottaa nopeasti kelvollisen ratkaisun, mutta se ei takaa
minimikonttimäärää eikä aina käytä kontin tilaa parhaalla tavalla. Sijoitus-
ja pistevalintaa voisi parantaa esimerkiksi pisteiden dominanssikarsinnalla,
paremmalla tukipintojen arvioinnilla ja usean ehdokkaan vertailulla.

Käyttöliittymä hyväksyy tiedot käsin, JSON-tiedostosta tai CSV-tiedostosta.
JSON-tiedostossa kontin mitat annetaan listana `container_dimensions`-
avaimen alla ja paketit `packages`-listassa. CSV-tiedosto käyttää
`container`- ja `package`-rivityyppejä. Visualisoinnin piirtojärjestys on
projektioon perustuva approksimaatio, joten kaikki mahdolliset pakettilimit
eivät ole yleisessä tapauksessa täydellisesti ratkaistavissa.

Tarkka haku on tarkoitettu vain pienille tapauksille, koska koordinaattien
osasummien ja niiden yhdistelmien määrä kasvaa nopeasti. Kahdeksan paketin
raja on käytännöllinen suoja, ei lupaus, että jokainen sen alle jäävä syöte
ratkeaa nopeasti. Suurilla syötteillä heuristiikka on käytännöllisempi, mutta
se ei takaa pienintä konttimäärää.

Benchmarkissa on kolme pakettiperhettä: erikokoiset `mixed`-paketit,
kuutionmuotoiset `cubes`-paketit sekä pitkät ja ohuet `long-thin`-paketit.
Jokaisessa perheessä mittojen sarja toistuu tarpeen mukaan. Kontti on
10 x 10 x 10. Mittaukset tehtiin macOS-ympäristössä Python 3.14.10:llä.
Pakettimäärille 5–100 aika on yhdeksän ajon mediaani; 1000 paketin tulos on
kolmen ajon mediaani. Eksakti haku suoritetaan vain enintään kahdeksalle
paketille. Tilavuuden alaraja ei huomioi geometrisia rajoitteita.

| Paketteja | Heuristiikan mediaaniaika (s) | Kontteja | Sijoittamatta | Tilavuuden alaraja | Tarkan haun mediaaniaika (s) | Tarkka konttimäärä |
|---:|---:|---:|---:|---:|---:|---:|
| 5 | 0.0001338 | 1 | 0 | 1 | 0.0133273 | 1 |
| 8 | 0.0003120 | 1 | 0 | 1 | 0.0258596 | 1 |
| 15 | 0.0016691 | 2 | 0 | 1 | – | – |
| 50 | 0.0119830 | 4 | 0 | 3 | – | – |
| 100 | 0.0407145 | 8 | 0 | 6 | – | – |
| 1000 | 3.5713865 | 70 | 0 | 55 | – | – |

Syöteluokkien ajoaikojen ja konttimäärien vertailu 100 paketilla, kolmen
ajon mediaanina:

| Pakettiperhe | Mediaaniaika (s) | Kontteja | Sijoittamatta | Tilavuuden alaraja |
|---|---:|---:|---:|---:|
| `mixed` | 0.0475538 | 8 | 0 | 6 |
| `cubes` | 0.0061143 | 6 | 0 | 4 |
| `long-thin` | 0.1128547 | 2 | 0 | 2 |

`mixed`-perheen ajoaika kasvaa syötemäärän mukana. Kuvaajasta on jätetty pois
1000 paketin tulos, jonka 3,57 sekunnin aika venyttäisi pienempien mittausten
asteikkoa.

```mermaid
xychart-beta
    x-axis "Pakettien määrä" [5, 8, 15, 50, 100]
    y-axis "Aika sekunteina" 0 --> 0.05
    line [0.0001338, 0.0003120, 0.0016691, 0.0119830, 0.0407145]
```

Kahdessa eksaktissa vertailussa heuristiikka käytti saman määrän kontteja.
Suurempien tapausten optimaalista määrää ei tunneta, joten niitä ei voi
verrata tarkasti.

## Laajojen kielimallien käyttö

Projektin toteutuksessa on käytetty GitHub Copilotia koodin tarkistamiseen,
visualisoinnin korjaamiseen ja dokumentaation kirjoittamisen tukena.
Kielimallia ei ole käytetty suorituskykymittausten tai testitulosten
keksimiseen: dokumentissa ilmoitetut tulokset perustuvat tässä projektissa
ajettuihin testeihin ja coverage-raporttiin. Lopulliset ratkaisut, muutokset
ja niiden hyväksyminen ovat projektin tekijän vastuulla.

## Lähteet

- [Bin packing problem, Wikipedia](https://en.wikipedia.org/wiki/Bin_packing_problem)
- [Extreme Point-Based Heuristics for Three-Dimensional Bin Packing (2007)](https://www.cirrelt.ca/documentstravail/cirrelt-2007-41.pdf)
- [The Three-Dimensional Bin Packing Problem (1997)](https://www.researchgate.net/publication/2353632_The_Three-Dimensional_Bin_Packing_Problem)
- [Python `unittest` documentation](https://docs.python.org/3/library/unittest.html)
- [Tkinter documentation](https://docs.python.org/3/library/tkinter.html)
