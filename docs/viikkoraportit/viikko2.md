# Viikko 2

Olen korjannut edellisen viikon palautuksen pohjalla määrittelydokumentaatiota ja jatkoin aikataululla. Sain toimivan ja Pylint-tyylisen ensimmäisen version koodista valmiiksi, jossa on toteutettu FFD ja Extreme Points -heuristiikka ja tulosten näyttö sekä 3 yksikkötestiä, uv-riippuvuudet ja coverage-testaus.

Olen mielestäni edistynyt enemmän tällä viikolla kuin edellisellä, varsinkin koska tarvittavan materiaalin olen käynyt viikko sitten läpi. Päätin käyttää uv:tä Poetryn sijaan, koska käymme juuri sitä läpi "Ohjelmistotuotanto"-kurssilla. Muuten käyttäjä nyt voi antaa kontin ja pakettien mitat, jolloin ohjelma laskee, kuinka paljon kontteja tarvitaan ja kuinka paljon niihin mahtuu paketteja. Ohjelma huomioi kääntävyydet ja järjestää paketit tilavuuden mukaan, estää pakettien päällekkäin sijoittamisen ja sijoittaa paketit ääripisteisiin, luo tarvittaessa lisää kontteja ja kertoo, jos pakettia ei voitu sijoittaa.

En oppinut niin paljon uvin, pytestin ja coveragen käytöstä, koska olen käyttänyt niitä jo noin 2 viikkoa. Mutta oli mielenkiintoista ohjelmoida heuristiikat ja kaikki tarvittavat ehdot, jotta ohjelma olisi jo hyvässä vaiheessa.

En ole varma, että täytyykö minun kirjoittaa koodia suomeksi vai englanniksi, kun minun dokumentaationi kieli on suomi. Piti tarkistaa aina määrittelydokumentin oikeellisuutta, jolloin esim. otin pois BFD-algoritmin, kun en kuitenkaan käyttänyt sitä, vain FFD:tä. Myös Extreme Points oli osittain vaikea toteuttaa. Paljon vei aikaa Pylint-ohjeiden korjaus, mutta alkukoodi ja 3 testiä on tehty, ja oli hieman vaikea päästä alkuun.

Asia, jonka en ehtinyt palautukseen lisätä, on automaattinen Pylint-tarkistus committien seurassa, ettei tarvitse aina tarkistaa Pylintiä käsin. Haluan heti tehdä kolmiulotteisen näkymän, jotta debuggaus ja yksikkötestien tarkistus olisi helpompaa visuaalisesti. Haluan tehdä LiDAR-tyylisen visualisoinnin. Haluan lisätä lisää yksikkötestejä ja verrata heuristiikan tulosta parhaaseen mahdolliseen ratkaisuun.

Käytin yhteensä noin 11 tuntia materiaalien lukemiseen ja koodin tuottamiseen, sekä raportin kirjoittamiseen.