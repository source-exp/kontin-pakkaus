# Viikko 6

Kävin läpi kurssivetäjän palautetta ja paransin testejä sen perusteella. Lisäsin
pakkausalgoritmeille testejä erityisesti desimaalimitoista, tunnetuista
pakkaustuloksista ja pakkausten oikeellisuutta koskevista ehdoista. Testit
tarkistavat esimerkiksi, etteivät paketit mene päällekkäin ja että mitat
säilyvät. Täydensin myös benchmarkia erikokoisilla paketeilla ja eri
pakettiperheillä. Korjasin desimaalimittoihin liittyviä ongelmia sekä tulosten tarkkuudessa että
benchmarkin tilavuuden alarajassa. Täydensin virheellisten JSON-syötteiden
validointia. Päivitin testaus- ja toteutusdokumentteja sekä laadin
käyttöohjeen. Korjasin visualisoinnin ensimmäisen piirron ajoitusta ja lisäsin
näkymään ohjeet pyörittämisestä ja sulkemisesta.

Pakkausohjelman keskeiset osat ovat nyt käytössä: paketit voi syöttää käsin
tai JSON- ja CSV-tiedostoista, heuristiikka sijoittaa paketit kontteihin ja
pienillä syötteillä tulosta voi verrata eksaktiin hakuun. Testejä on 62.
Koko src-hakemiston lausekattavuus on 531/616 eli 86,2 %, ja
src/services-hakemiston haarakattavuus on 100 %. Kattavuus ei yksin osoita
algoritmin oikeellisuutta, joten testit tarkistavat myös konkreettisia
pakkaustuloksia ja niiden ehtoja.

Opin, ettei korkea kattavuus yksin riitä. Tärkeämpää on testata
ohjelman toimintalogiikkaa, raja- ja virhetilanteita sekä tarkistaa algoritmin
tulokset riippumattomilla tarkistuksilla. Desimaalimitat toivat
esiin, että liukulukujen pyöristys voi vaikuttaa sijoitusten rajoihin ja
tulosten palautukseen, vaikka haku itsessään löytäisi ratkaisun.

Desimaalilukujen käsittely oli vaikeaa, koska pienet pyöristyserot voivat
muuttaa sitä, katsotaanko pakettien mahtuvan vierekkäin. Myös eksaktin haun
testaamisessa pitää huomioida, että hakutila kasvaa nopeasti ja siksi
vertailu on rajattu pieniin syötteisiin. Visualisoinnin ensimmäisen piirron
toimintaa en ole varmistanut oikeassa Tk-ikkunassa samalla tavalla kuin
automaattitestien valecanvasilla.

Tarkistan vielä ohjelman ydintoimintaa omassa ympäristössä, ettei mitään
jäänyt väliin lopullista palautusta varten. Käyn lisäksi toisen vertaisarvioinnin
palautteen läpi ja arvioin tarvittavat parannukset.

Käytin tällä viikolla yhteensä 20 tuntia.
