"""Bölüm 1, açılış. (kimlik, seslendirme metni, sonraki cümleden önceki boşluk sn)"""
VOICE, SPEED, LANG = "bm_george", 0.98, "en-gb"
# okunuş düzeltmeleri (IPA): modelin ürettiği -> doğrusu
IPA = {"bɪzˈantiːn": "bˈɪzəntˌaɪn", "nɪkˈiə": "naɪsˈiːə", "tˈɪmə": "tɪmˈʊə", "bˈeɪɪzˌɪd": "bˈaɪəzˌɪd", "ˈɔːhən": "ɔːhˈɑːn"}
LINES = [
 ("vienna", "In 1683, an Ottoman army stands outside the walls of Vienna.", .25),
 ("extent", "Behind it lies an empire on three continents, from Algiers to the Persian Gulf.", .7),
 ("rewind", "Now go back almost four hundred years.", .9),
 ("small", "This is all there was. A patch of hills in north-west Anatolia, so small that the chronicles of the day barely mention it.", .35),
 ("question", "So how did one of the smallest players on this map end up owning it?", 2.6),
 ("pieces", "Around the year 1300, Anatolia is in pieces. The Seljuk sultanate is dying. The Mongols take tribute from the east. And a dozen Turkish principalities fight over what is left.", .35),
 ("address", "The one led by Osman is not the richest, and not the strongest. But it has the best address.", .3),
 ("byz", "It sits right against Byzantium: an ancient empire with rich towns, and too few soldiers left to guard them.", .6),
 ("bapheus", "Around 1302, Osman beats a Byzantine force at Bapheus. It is not a huge battle. But news travels, and fighters looking for land begin riding his way.", .6),
 ("orhan", "His son, Orhan, takes the cities.", .15),
 ("bursa", "Bursa, in 1326.", .3),
 ("nicaea", "Nicaea, in 1331.", .3),
 ("nicomedia", "Nicomedia, in 1337.", .35),
 ("rulers", "The raiders have become rulers.", .9),
 ("quake", "Then, in March 1354, the ground itself moves. An earthquake shatters Gallipoli, on the European shore.", .3),
 ("walkin", "The walls are down. The people flee. And the Ottomans simply cross the water, and move in.", .35),
 ("europe", "They are in Europe now. And they are not going back.", .8),
 ("adrianople", "In the 1360s, Adrianople falls. In 1371, the Serbian lords are crushed on the river Maritsa.", .3),
 ("kosovo", "And in 1389, two armies meet on the field of Kosovo.", 1.0),
 ("numbers", "Nobody knows the real numbers.", .5),
 ("clash", "By most accounts, the Serbian knights break one Ottoman wing. Then Bayezid, the sultan's son, strikes back.", .9),
 ("bothdie", "By evening, both rulers are dead.", 1.4),
 ("bayezid", "Bayezid takes the throne. He moves so fast that they call him the Thunderbolt. He swallows Bulgaria. He swallows his Turkish rivals.", .3),
 ("nicopolis", "In 1396, he destroys a whole crusade at Nicopolis, and tightens the noose around Constantinople.", .7),
 ("nothing", "A hundred years after Osman, it seems that nothing can stop them.", 1.1),
 ("timur", "And then, from the east, comes a man who has spent thirty years destroying empires.", .6),
 ("name", "His name is Timur.", 3.2),
]
