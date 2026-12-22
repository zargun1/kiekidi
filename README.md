# Kiekidi

Een taalspel voor ouder en peuter (1–2 jaar): samen **benoemen**, **nazeggen** en **aanwijzen**.

**Openen:** https://zargun1.github.io/kiekidi/

## Op je iPhone zetten
1. Open het adres hierboven in **Safari**.
2. Tik op **Deel** (vierkantje met pijl omhoog).
3. Kies **Zet op beginscherm** en tik op **Voeg toe**.

De app opent dan schermvullend, werkt ook zonder internet en bewaart alles alleen op je telefoon. Geen reclame, geen tracking.
Vegen werkt zo ook het best: in Safari zelf kan een veeg vanaf de rand van het scherm een pagina terug gaan.

## Spelen
- **Vegen:** naar links = verder (of overslaan), naar rechts = terug.
- **Tik op de foto** om het woord te horen.
- **Mijn lessen:** stel zelf een les samen uit woorden van alle thema’s (minstens 2, het best 4 tot 8).
- **Eigen woorden:** voeg een woord toe met een foto (camera of fotorol) en je eigen stem. Zonder opname leest de telefoon het woord voor.
- 134 woorden in 11 thema’s, waaronder **Doen** (eten, slapen, lopen…) en **Kleine woordjes** (meer, op, dag, ja, nee…).
- **Beweging:** bij 27 woorden (poes, hond, koe, eend, kip, schaap, varken, paard, leeuw, vogel, muis, olifant, aap, uil, konijn, vlinder, bus, trein, vliegtuig, brandweerauto, helikopter, telefoon, ja, nee, zwaaien, dansen en springen) komt de foto even tot leven als je tikt (de poes miauwt echt). Daarna staat het plaatje weer stil. Uit te zetten bij *Voor ouders → Beweging bij tikken*; staat vanzelf uit als de telefoon op ‘minder beweging’ staat.

## ABC-boek (nog niet zichtbaar)
Het ABC-boek met klanken staat klaar in de code en in `audio/nl/abc-*.mp3`, maar is uitgezet (`ABC_AAN=false` in `index.html`) omdat de klanken nog niet goed genoeg klinken.

## Wat er in staat
- `index.html` – de hele app (schermen, tekeningen, spel)
- `manifest.webmanifest`, `icons/` – naam en icoon op het beginscherm
- `sw.js` – bewaart de app op de telefoon voor gebruik zonder internet
- `fonts/` – lettertype Nunito (SIL Open Font License)
- `audio/nl/` – de stem (woorden, zinnetjes, vragen, complimentjes en de klanken van het ABC-boek), gemaakt met ElevenLabs (stem: Daantje)
- `audio/sfx/` – geluiden van dieren en dingen (miauw, woef, toet-toet, tsjoek-tsjoek…), gemaakt met ElevenLabs
- `vid/` – korte beweegfilmpjes (4 seconden, zonder geluid) die beginnen en eindigen op de foto, gemaakt met Higgsfield
- `img/` – echte foto’s, meestal twee per woord (`<woord>-a.jpg` en `<woord>-b.jpg`), gemaakt met Higgsfield. Buik en de familie (mama, papa, oma, opa) hebben geen ingebouwde foto: daar werken eigen foto’s het best.

Eigen foto’s, opnames, eigen woorden en lessen staan alleen op de telefoon zelf (IndexedDB en localStorage).

Er zit geen sleutel of account in de app: de geluiden zijn vooraf gemaakt en worden als gewone bestanden meegeleverd.

## Proef: het boek

`proef/` is een losse proef van de app als boekenplank (https://kiekidi.com/proef/). Hij gebruikt alleen de geluiden en enkele foto's van de app; de app zelf verandert er niet door.

- **Boekenplank:** elk thema is een boekje (`BOEKEN` in `proef/index.html`). Woordbladzijden zijn er nog alleen voor poes, hond en trein; elk boekje heeft al wel een kiekeboe-bladzijde.
- **Woordbladzijde:** een tekening die na een tik zelf beweegt. Omslaan is stil, de stem komt pas na een tik.
- **Kiekeboe-bladzijde:** elk boekje heeft een eigen verstopplek (`PLEK`): struiken (Dieren), garages (Op pad), pannen (Eten), speelgoedkisten (Spelen), kastjes (Thuis), wolken (Buiten), laden (Kleren), theatergordijn (Doen) en raamluiken (Woordjes). Bij Familie, Mijn lijf en Ons boek zitten er handen voor het gezicht (`HAND`); gaan ze open, dan roept de stem "Kiekeboe!" (`audio/nl/kiekeboe-1.mp3` en `-2.mp3`, om de beurt). Fout bestaat niet: wat je aantikt komt tevoorschijn en zegt hoe het heet. De filmpjes `vid/*-kiek1.mp4` hebben boven de kleur en onder het masker.
- **Ons boek:** eigen foto's met naam, alleen bewaard in de browser van het toestel (localStorage).
- `maken/` bevat de scripts voor de tekeningen, struiken en bewegingen.
