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

### Eksakti vertailuhaku

Eksakti haku kokeilee pienillä syötteillä pakettien sijoittamista eri
kontteihin, sijoituspisteisiin ja orientaatioihin. Rekursiivinen haku säilyttää
parhaan löydetyn ratkaisun ja lopettaa, kun kaikki sijoitettavissa olevat
paketit on käsitelty tai käytettävissä oleva konttiraja on saavutettu.
Menetelmässä ei ole heuristiikan nopeusetua, joten sitä käytetään
`main.py`-ohjelmassa vain, kun paketteja on enintään kahdeksan.

### Visualisointi

Visualisointi käyttää Tkinterin `Canvas`-komponenttia. Kolmiulotteiset
koordinaatit muunnetaan kaksiulotteisiksi isometrisen kaltaisella
projektiolla. Kontin pohja ja kaksi seinäpintaa piirretään vaaleina pintoina.
Paketeista piirretään ylä-, oikea- ja vasen näkyvä sivu eri sävyillä.
Piirtojärjestys perustuu paketin x- ja z-koordinaatteihin, jotta syvemmällä
olevat paketit eivät peitä etummaisia paketteja väärin. Näkymän kulmaa voi
muuttaa vasemmalla ja oikealla nuolinäppäimellä.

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
| Eksakti backtracking-haku | eksponentiaalinen | eksponentiaalinen |

Orientaatioita on korkeintaan kuusi, joten niiden kokeilu on vakioaikainen
suhteessa `n`:ään. Heuristiikassa sijoituspisteitä voi syntyä lineaarinen
määrä. Jokaisessa pisteessä tarkistetaan orientaatiot ja aiemmat paketit,
minkä vuoksi yhden paketin sijoitus on pahimmillaan neliöllinen. Kaikkien
pakettien ja mahdollisten konttien käsittely antaa toteutuksen
pahimman tapauksen arvioksi `O(n^3)`.

Eksakti haku käy läpi useita pakettien, konttien, orientaatioiden ja
sijoituspisteiden yhdistelmiä. Sen aikavaativuus kasvaa eksponentiaalisesti,
minkä vuoksi sitä ei käytetä suurissa syötteissä.

## Suorituskyky- ja testitulokset

Projektissa käytetään `uv`-työkalua riippuvuuksien ja komentojen ajamiseen.
`pyproject.toml` määrittelee projektin ja kehitysriippuvuudet, ja `uv.lock`
lukitsee niiden versiot. GitHub Actions -työnkulku asentaa `uv`:n, suorittaa
`uv sync` -komennon, testit, coverage-mittauksen ja Pylintin.

Nykyinen testiajo:

```text
Ran 19 tests
OK
```

Coverage-haaran kanssa mitattu kattavuus on 99 %. Pakkauslogiikan keskeiset
moduulit ovat kokonaan katettuja. Kattavuudesta puuttuu kolme haaraa:
benchmarkin yli kahdeksan paketin rajaus sekä eksaktin haun harvemmin
suoritettavat palautuspolut.

Testit tarkistavat muun muassa:

- pakettien sijoittamisen ilman päällekkäisyyksiä
- kontin rajojen ja negatiivisten koordinaattien estämisen
- pakettien akselisuuntaiset käännöt
- uuden kontin luomisen
- liian suuren paketin jättämisen sijoittamatta
- täyttöasteen ja tilavuuden laskemisen
- eksaktin haun konttimäärän
- heuristiikan ja eksaktin haun vertailun
- visualisoinnin koordinaatit, pyöritystapahtumat ja sijoittamatta jääneiden
  pakettien jättämisen pois näkymästä

Pakkaus- ja visualisointitestit ajetaan komennolla:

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

Käyttöliittymä hyväksyy tällä hetkellä tiedot vain komentoriviltä. Määrittelyssä
mainittu JSON- ja CSV-tuki puuttuu vielä. Lisäksi visualisoinnin
piirtojärjestys on projektioon perustuva approksimaatio, joten kaikki
mahdolliset pakettilimit eivät ole yleisessä tapauksessa täydellisesti
ratkaistavissa.

Eksakti haku on tarkoitettu vain pienille tapauksille. Sen käyttörajaa,
suorituskykyä ja karsintaa voisi kehittää, mutta suurilla syötteillä
heuristiikka on edelleen käytännöllisempi.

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
