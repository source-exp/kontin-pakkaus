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

Visualisoinnin ensimmäinen piirto ajoitetaan Tkinterin `after_idle`-kutsulla,
jotta ikkuna ehtii alustua. Kääntö päivittää kameran puoleiset sivut ja
pakettien piirtojärjestyksen. Pakettien pinnat ovat vaaleita ja käyttävät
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
Ran 39 tests
OK
```

Coverage-haaran kanssa mitattu lause- ja haarakattavuus on 100 %
`src/services`-hakemistolle. Mittaus ei sisällä komentorivikäyttöliittymää
`src/main.py` eikä visualisointia `src/visualization.py`, koska
`.coveragerc` rajaa mittauksen `src/services`-hakemistoon.

Testit tarkistavat muun muassa:

- pakettien sijoittamisen ilman päällekkäisyyksiä
- kontin rajojen ja negatiivisten koordinaattien estämisen
- pakettien akselisuuntaiset käännöt
- uuden kontin luomisen
- liian suuren paketin jättämisen sijoittamatta
- täyttöasteen ja tilavuuden laskemisen
- tarkan haun pienimmän konttimäärän
- tapauksen, jossa tarkka haku löytää heuristiikkaa paremman tuloksen
- vaihtoehtoisten sijoitusten kokeilemisen ja epäonnistuneen haaran perumisen
- heuristiikan ja tarkan haun vertailun
- JSON- ja CSV-tiedostojen lukemisen
- tiedostojen virheellisten rakenteiden hylkäämisen
- yli kahdeksan paketin benchmarkin rajauksen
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
PYTHONPATH=src uv run coverage run --branch -m unittest discover -s tests
uv run coverage report -m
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

Suorituskyvyn mittaustyökalu muodostaa tällä hetkellä samankokoisia
1 x 1 x 1 -paketteja. Erilaisten pakettimäärien automaattista testaustietojen
generointia ja esimerkiksi yhden kontin 1000 paketin testiä ei ole vielä
toteutettu.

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
