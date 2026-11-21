# Viikko 4

Tällä viikolla lisäsin ohjelmaan 3D-projektiolla toteutetun visualisoinnin Tkinterillä. Visualisointi näyttää kontit ja niihin pakatut paketit omassa ikkunassa, ja näkymää voi pyörittää nuolinäppäimillä. Lisäsin myös eksaktin haun pienille tapauksille sekä vertailun heuristiikan ja eksaktin ratkaisun välillä. main.py näyttää vertailun, kun paketteja on enintään kahdeksan, ja kysyy lopuksi, haluaako käyttäjä avata visualisoinnin.Päivitin testejä ja dokumentaatiota. Testejä on nyt 19, ja ne kattavat pakkausalgoritmin, eksaktin haun, vertailutoiminnon sekä visualisoinnin perustoiminnan.

Ohjelma on edistynyt selvästi. Aiemmin tulokset näkyivät vain tekstinä, mutta nyt pakkauksen voi tarkastella myös graafisesti. Pienillä syötteillä ohjelma voi nyt verrata FFD/Extreme Points -heuristiikan tulosta eksaktiin ratkaisuun ja näyttää molempien ajat.

Opin käyttämään Tkinterin canvasia yksinkertaisen 3D-projektion piirtämiseen. Opin myös, miten eksakti hakualgoritmi voidaan rakentaa rekursiivisesti kokeilemalla pakettien orientaatioita, sijoituspisteitä ja konttien määrää. Samalla tuli kerrattua, miksi eksakti ratkaisu sopii vain pienille syötteille.

Tkinterin visualisoinnin saaminen selkeäksi vei aikaa, erityisesti projektion, skaalaamisen ja piirtojärjestyksen kanssa. Eksaktin haun rajaus niin, että se pysyy käytännöllisenä, vaati myös harkintaa.

JSON- ja CSV-muotoisten tiedostojen tuki jäi tämän viikon jälkeen jatkokehitykseen. Sen lisäksi haluan korjata visualisoinnin bugi, jolloin se ei näy heti vain nuolinäppäiten panamisen jälkeen.

Käytin tällä viikolla noin 16 tuntia, enimmäkseen kirjaston dokumentaation lukemiseen.
