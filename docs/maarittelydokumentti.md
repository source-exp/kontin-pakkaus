# Määrittelydokumentti

## Hallinnolliset tiedot
* **Opinto-ohjelma:** Tietojenkäsittelytie­teen kandiohjelma
* **Dokumentaation kieli:** Suomi
* **Käytettävä ohjelmointikieli:** Python
* **Muut hallittavat ohjelmointikielet (vertaisarviointia varten):** Lua, JavaScript / TypeScript

## Ratkaistava ongelma
Rahtifirma NopsaToimitus haluaa optimoida konttikuljetuksissa käytettävän tilan. Tavoitteena on pakata paketit konttiin mahdollisimman tehokkaasti, kun tiedetään pakettien mitat ja kontin mitat.

Pakettien täytyy mahtua kontin sisälle sillä tavalla, että ne eivät leikkaa toisiaan. Paketti voidaan kääntää akseleiden suhteen `90°`:n käännöillä, joten kaikki akselisuuntaiset mittajärjestykset voidaan kokeilla. Tämä on tunnetusti NP-kova ongelma. Lopputulos visualisoidaan, jotta onnistumista voidaan arvioida silmämääräisesti.

Ensisijainen tavoite on käyttää mahdollisimman vähän kontteja. Toissijaisesti tavoitteena on maksimoida käytetty tilavuus ja vähentää tyhjää tilaa viimeisessä käytetyssä kontissa. Jos kaikki paketit mahtuvat yhteen konttiin, kaikki pakettien päällekkäisyydettömät sijoitukset ovat ensisijaisen tavoitteen kannalta yhtä hyviä; tällöin sijoitusta voidaan vertailla toissijaisten mittareiden, kuten täyttöasteen ja tyhjän tilan määrän, avulla.

## Harjoitustyön ydin
Harjoitustyön ydin on kolmiulotteisen pakkausalgoritmin tehokas toteuttaminen. Suurin osa kehitysajasta kuluu juuri algorimin toimivuuteen, pakettien optimaalisen järjestyksen valintaan ja kontin täyttöasteen maksimointiin. Tuloksen arviointiin pitää lisäksi kehittää kolmiulotteinen visualisointi ja syötteiden lukeminen.

## Aihe ja toteutus

### Algoritmit
Tässä työssä käytettävä menetelmä on lähteisiin perustuva yksinkertaistettu heuristiikka, ei lähdeartikkelin täydellinen toteutus eikä approksimaatioalgoritmi. Heuristiikka etsii nopeasti kelvollisen ratkaisun, mutta sille ei tässä työssä luvata matemaattista takuuta ratkaisun suhteesta optimiratkaisuun. Approksimaatioalgoritmilla olisi tällainen ennalta todistettu suorituskykytakuu. Toteutus arvioidaan siksi vertaamalla sen tuloksia pienissä tapauksissa eksaktilla vertailualgoritmilla.

1. **First Fit Decreasing (FFD):**
   * Paketit järjestetään tilavuuden tai pisimmän sivun mukaan järjestykseen.
   * Sen jälkeen paketit sijoitetaan kontteihin yksi kerrallaan.
   * Tässä toteutuksessa paketit järjestetään tilavuuden mukaan suurimmasta pienimpään. Saman tilavuuden paketit säilyttävät Pythonin vakaan järjestyksen.
   * FFD sijoittaa paketin ensimmäiseen olemassa olevaan konttiin, johon paketti mahtuu. Jos sopivaa konttia ei ole, luodaan uusi kontti.
   * Kolmiulotteiseen ongelmaan sovellettuna FFD on tässä toteutuksessa heuristinen sijoitusjärjestys, ei klassisen yksiulotteisen bin-pakkausongelman approksimaatiotakuu.
2. **Extreme Points (EP) -heuristiikka:**
   * Kun paketti asetetaan konttiin, se luo ääripisteitä paketin kulmien viereen: `(x + leveys, y, z)`, `(x, y + korkeus, z)` ja `(x, y, z + syvyys)`.
   * Tässä yksinkertaistetussa toteutuksessa ääripisteet käydään läpi koordinaattijärjestyksessä ja paketti sijoitetaan ensimmäiseen pisteeseen ja mittajärjestykseen, joka mahtuu eikä leikkaa muita paketteja.
   * Lähdeartikkelin yleinen EP-ajatus on toteutettu, mutta lähteen kaikki pisteiden karsinta- ja valintamenetelmät eivät kuulu tähän ensimmäiseen versioon.
   * EP valitsee sijoituskohteen ja mahdollisen akselikäännön heuristisesti; se ei takaa optimaalista pakkausta.

Menetelmien toimivuutta mitataan suorituskykymittareilla, kuten käytettyjen konttien määrällä, täyttöasteella, ajoajalla ja sijoittamatta jääneiden pakettien määrällä. Pienille syötteille muodostetaan eksakti vertailuratkaisu backtracking- eli haarautuva-hakualgoritmilla. Se käy läpi mahdolliset pakettien järjestykset, sallitut käännöt ja kelvolliset sijoituspisteet sekä säilyttää parhaan löydetyn ratkaisun. Hakua voidaan nopeuttaa karsimisella, mutta algoritmin pahimman tapauksen aikavaativuus on eksponentiaalinen, joten sitä käytetään vain pieniin tapauksiin. Heuristiikan laatua voidaan arvioida vertaamalla sen käyttämien konttien määrää ja täyttöastetta tähän parhaaseen tunnettuun ratkaisuun.

### Tietorakenteet
* **Paketti:** Paketin mitat `(w, h, d)` ja sijoituskoordinaatit `(x, y, z)` kontissa.
* **Kontti:** Kontin mitat `(W, H, D)`, lista sinne sijoitetuista paketeista ja lista vapaista sijoituspisteistä.
* **Dynaamiset taulukot/listat:** Lista paketeista, joista jokaisella on tunniste, sekä jokaisen kontin sijoitukset ja ääripisteet. Prioriteettijonoa ei käytetä tässä ensimmäisessä toteutuksessa.

### Syötteet ja tulokset
* **Syötteet:** Kontin mitat `(W, H, D)` ja pakettien tiedot, muodossa JSON, CSV tai komentoriviparametreina.
* **Tulokset:** Tilastotiedot komentoriville ja 3D-visualisointi, jossa paketit ovat eri värisiä ja käyttäjä voi pyörittää mallia.

## Aika- ja tilavaativuus

### Aikavaativuus
1. **Pakettien järjestäminen:** Pythonin `sorted` käyttää Timsort-algoritmia, jonka aikavaativuus on keskimäärin ja pahimmillaan `O(n log n)`.
2. **Pakettien sijoittaminen (FFD + EP):** Koska jokainen uusi sijoitettu paketti luo enintään 3 uutta pistettä, yhdessä kontissa on `O(n)` ääripistettä. Yksi sijoitusyritys voi käydä läpi `O(n)` ääripistettä ja jokaisessa tarkistaa `O(n)` aiempaa pakettia, joten sen aikavaativuus on enintään `O(n^2)`. Kun kaikki paketit ja kontit huomioidaan yhdessä, nykyisen toteutuksen sijoitusvaiheen pahimman tapauksen aikavaativuus on `O(n^3)`. Eksaktin backtracking-vertailualgoritmin aikavaativuus on eksponentiaalinen, minkä vuoksi sitä käytetään vain pienillä syötteillä.

### Tilavaativuus
* **Tavoite:** **`O(n)`**
* Ohjelman tarvitsee pitää muistissa `n` pakettia, enintään `n` konttia sekä korkeintaan `3n` pistettä. Eli nämä kasvavat lineaarisesti syötteen koon `n` suhteen.

## Lähteet
1. Bin packing problem(Wikipedia): [Bin packing problem](https://en.wikipedia.org/wiki/Bin_packing_problem)
2. Extreme Point-Based Heuristics for Three-Dimensional Bin Packing (2007): [Extreme Point-Based Heuristics for Three-Dimensional Bin Packing (2007)](https://www.cirrelt.ca/documentstravail/cirrelt-2007-41.pdf)
3. The Three-Dimensional Bin Packing Problem (1997): [The Three-Dimensional Bin Packing Problem (1997)](https://www.researchgate.net/publication/2353632_The_Three-Dimensional_Bin_Packing_Problem)
