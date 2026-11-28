# Viikko 5

Lisäsin JSON- ja CSV-tiedostojen lukemisen, paransin pienten pakkaustapausten tarkkaa hakua ja lisäsin testejä. Päivitin myös toteutus- ja testausdokumentteja sekä tarkistin sovelluksen toiminnan.

Ohjelman ydintoiminta on valmis: paketit voi syöttää käsin tai tiedostosta, ja ne voi pakata heuristiikalla. Pienillä syötteillä ohjelma vertaa tulosta tarkalla hakuohjelmalla. Omat tietorakenteet ovat melkein valmiit. Testit kattavat keskeiset pakkaus-, tiedostonluku- ja vertailutoiminnot.

Opin, että heuristiikan tulosta ei voi pitää parhaana mahdollisena vain vertaamalla sitä toiseen rajattuun hakuun. Siksi tarkka haku käy nyt läpi orientaatioita ja mahdollisia sijoituskoordinaatteja sekä etsii pienintä konttimäärää. Haku toimii vain pienillä syötteillä, koska vaihtoehtojen määrä kasvaa nopeasti.

Tarkan haun täydellisyyden varmistaminen ja sen rajaaminen olivat vaikeimpia kohtia. Se löytää pienimmän konttimäärän, mutta eksponentiaalinen hakutila rajoittaa käytännöllisen syötekoon. Testien kattavuus on 100 % lauseille ja 99 % haaroille `src/services`-hakemistossa, käyttöliittymä ja visualisointi eivät kuulu tähän coverage-mittaukseen.

Teen testitietojen generoinnin, jolla voi kokeilla eri pakettimääriä yhden kontin tapauksissa. Mittaan esimerkiksi, miten heuristiikka toimii 1000 paketilla ja miten ajoaika kasvaa syötteen koon mukana.

Käytin tällä viikolla 13 tuntia.s