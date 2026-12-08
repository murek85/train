# Plan: grafika – trawa, las przy torze, cień pod drzewami

Cel: otoczenie toru bliżej SimRaila – ziemia pokryta trawą i zielskiem, las jako zwarta ściana z podszytem, ciemno pod
koronami. Na zrzutach SimRaila (grudzień 2026) różnicę robi głównie gęstość roślinności i światło pod drzewami, nie
efekty obrazu. Tylko WebGPU (WebGL nie jest rozwijany – zostaje jak dziś). Świat dalej z danych (OSM, BDOT, NMT,
pomiar koron `canopyAt`) – nic ręcznie układanego.

Budżet (do decyzji): jakość wysoka do −10% FPS z kabiny i z zewnątrz, średnia do −5%, niska bez zmian. Ograniczenia
WebGPU jak w PLAN-TOR-SIEC: koszt rośnie z liczbą obiektów (ok. 5–10 µs na obiekt i przebieg) – nowa roślinność jako
kilka dużych instancji, nie obiekty na kawałek; przy trawie dochodzi przerysowanie (alphaTest, widok z kabiny nisko nad
ziemią).

## Stan wyjściowy (kod, grudzień 2026)

**Trawa** (`world.js` buildGrass): na kawałek 200 m ok. 11 000 losowań kęp (× gęstość jakości) w pasie 4,2–54 m od osi,
po odrzuceniu (perony, drogi, budynki, pola, place, skupiska z szumu) zostaje rzadko – ok. 0,3–0,5 kępy na m². Kępy
z 3 kart (atlas `textures/foliage/grass_color`, `tools/grass.py`), 2 odmiany, kwiaty – 8% kęp (proste bryły). Instancje
`fine` – znikają dalej niż ok. 230 m. Ziemia pod spodem – tekstura trawy z terenu (`aLand`), z daleka kolor z danych.

**Rośliny** (`buildPlants`): ok. 900 paproci, pokrzyw i krzewów z modeli (`models/`, Poly Haven) na kawałek, w lesie
i w skupiskach.

**Drzewa** (`buildTrees`): EZ-Tree, 6 gatunków × 2 warianty, ok. 550 losowych + drzewa z OSM (`env.vt`) na kawałek,
wysokość z pomiaru koron; dalej niż 150 m od osi – kępy po 5 impostorów; pule drzew świata (`updateTreePool`, ok. 80
siatek). Cień rzucają drzewa w zasięgu cieni (`shadowFar`).

**Światło pod drzewami:** tylko mapa cieni kaskad (najbliższe ok. 700 m) i GTAO z ekranu. Światło nieba (hemi, mapa
otoczenia) pod koroną takie jak na łące – ściółka i pnie w lesie prawie tak jasne jak w słońcu.

## Kroki (każdy osobno, z akceptacją, zrzutami przed/po i pomiarem)

### 0. Punkt odniesienia

Zrzuty i pomiar FPS (z kabiny, za pociągiem, z boku toru) w 4 miejscach: szlak w lesie (Czechowice – Wisła, okolice
Ustronia), nasyp wśród łąk (Mosina), skraj miasta (Gliwice – Katowice), stacja (Toruń Główny); lato w południe i zima.
Te same kadry po każdym kroku (freeTeleport z zapisanymi współrzędnymi).

### Trawa

1. **Pole trawy wokół kamery (GPU).** Zamiast kęp w kawałkach – jedna siatka instancji (2–3 pierścienie gęstości) wokół
   kamery: położenie liczone w shaderze wierzchołków z numeru instancji (siatka przesuwana skokowo z kamerą, rozrzut
   z hasza – kępy nie „pływają”), wysokość terenu i gęstość z tekstury maski. Maska ok. 256 × 256 m (1 m na teksel)
   liczona na procesorze z dzisiejszych reguł buildGrass (`eff(d)`, `areaAt`, `onRoad`, `inBuilding`, `field`, perony,
   przejazdy, `dip`, `sandK`) – kanały: gęstość, sucha/zielona, kwiaty, wysokość terenu; dopisywana pasami przy
   przesunięciu kamery o ok. 32 m (bez przeliczania całości).
   Gęstość (jakość wysoka): do 25 m ok. 4 kępy/m², 25–60 m ok. 1/m², 60–100 m ok. 0,3/m² z większymi kartami;
   razem ok. 25 tys. instancji, 2–3 obiekty. Średnia – do 50 m; niska – dzisiejsze kępy. Przejście do tekstury terenu:
   kolor trawy z dala z tej samej maski (bez jaśniejszego pasa za ostatnią kępą).
   Pora roku: zima – rzadkie suche źdźbła spod śniegu; jesień – żółknięcie (`seasonGreen`). Wiatr – istniejący
   wariant `grass`. Cień: trawa przyjmuje, nie rzuca; ciemniejsza u podstawy (jest).
   ✅ częściowo (0.59.5, `world.js updateGrassField`) Zamiast maski w teksturze i położeń z shadera – kafle 8 × 8 m
   liczone na procesorze tymi samymi regułami (`grassOk`, `grassXform` – wspólne z buildGrass), dwie siatki instancji
   przepisywane przy zmianie zestawu kafli; gęstości jak wyżej, tylko na zbudowanych kawałkach. Zostało: kolor terenu
   pod trawą z dala (przejście), zima (suche źdźbła zamiast zielonych), pomiar FPS na nieobciążonym komputerze.
2. **Kwiaty i zielsko.** Nowe pola atlasu (`tools/grass.py`, źródła CC0): wrotycz (żółty), krwawnik i marchew zwyczajna
   (białe), wyka (fiolet), wysokie trawy z kłosami, łopiany; skupiska z szumu, częściej na skarpach i przy płotach.
   Zastępują dzisiejsze kwiaty-bryły. Tylko w polu trawy (krok 1).
   ✅ (0.59.5) Atlas rysowany w kodzie (`tools/flowers.py` – bez skanów): wrotycz, krwawnik, chaber z wyką, jaskier;
   dwie odmiany kart w polu trawy, płatami, częściej przy torze. Bez łopianów i wysokich traw z kłosami (są w atlasie
   trawy – pole 2).
3. **Krzewy na skarpach.** Na nasypach i w przekopach (spadek terenu przy torze, poza lasem) gęstsze krzewy z modeli
   (`shrub_03`) i karty krzaków (`props` bush) w pasie 5–25 m od osi; najgęściej przy brzegu lasu i pod wiaduktami.
   Instancje w istniejących siatkach kawałka.

### Las

4. **Brzeg lasu.** Z pomiaru koron (`canopyAt`, bez danych – `areaAt` las) wyznaczyć brzeg lasu do ok. 150 m od toru;
   wzdłuż brzegu drzewa co 3–5 m (dziś losowo, z przerwami – widać prześwity i pojedyncze drzewa), przed nim podszyt:
   krzewy i młode drzewa 2–6 m (te same modele w skali 0,3–0,5) – ściana zieleni od ziemi, jak u SimRaila.
5. **Gęstszy las przy torze, impostory bliżej.** W komórkach lasu do ok. 60 m od osi drzewa co ok. 5 m (wg zwarcia
   koron), dalej kępy impostorów od 60 m zamiast od 150 m i gęściej – bez dziur między pasem drzew a masą lasu.
   Między pniami paprocie i ściółka (są – większa gęstość w pasie przy brzegu). Koszt: trójkąty EZ-Tree w zasięgu
   „hi” (170 m) – możliwe zmniejszenie zasięgu wersji dokładnej dla drzew wewnątrz lasu (widać tylko korony).

### Światło pod drzewami

6. **Mapa koron wokół kamery.** Tekstura z góry ok. 512 × 512 na 1 km (2 m na teksel): zwarcie i wysokość koron
   z `canopyAt` i z położeń drzew kawałków (te same dane, co rozmieszczenie), aktualizowana pasami jak maska trawy.
7. **Światło nieba pod koroną.** W materiałach na zewnątrz (tam, gdzie dziś cień chmur – `cloudShade`, nodes.js
   setupCascades) światło rozproszone (hemi, mapa otoczenia) × (1 − ok. 0,6 × zwarcie korony w punkcie) – ciemna
   ściółka, pnie i trawa pod drzewami; liście dolnej części korony ciemniejsze niż szczyt.
8. **Słońce przez korony za kaskadami i plamki światła.** Za zasięgiem map cieni (i dla obiektów, które cienia nie
   rzucają, np. pole trawy w lesie) – słońce × przepuszczalność korony z mapy, przesuniętej wzdłuż kierunku słońca
   o wysokość korony (cień pada we właściwą stronę); w mapie szum prześwitów → plamki słońca na ściółce, lekko ruchome
   z wiatrem. W zasięgu kaskad – tylko plamki (cień daje mapa cieni).

### 9. Pomiar i strojenie

Porównanie z wersją przed etapem (kopia gry, te same ustawienia, kadry z kroku 0): FPS, p95 klatki, liczba obiektów
i trójkątów; gęstości i zasięgi trawy dobrane do budżetu; przełącznik „Trawa: gęsta / zwykła” w Ustawieniach → Jakość
tylko, jeśli budżet nie wystarczy.

## Kolejność i zależności

1 → 2 (kwiaty tylko w polu trawy), 6 → 7 → 8 (wszystkie z mapy koron). 4 i 5 niezależne od trawy. Proponowana kolejność:
0, 1, 7 (z prostą mapą koron z kroku 6), 4, 5, 2, 3, 8, 9 – najpierw to, co zmienia obraz najbardziej (pokrycie ziemi
i ciemny las), potem detal.

## Ryzyka

- **Przerysowanie trawy** z kabiny (karty pod małym kątem, alphaTest): koszt karty graficznej rośnie z pokryciem
  ekranu, nie z liczbą kęp – mniej kart bliżej kamery, karty niższe przy torze, wygaszanie z odległością.
- **Migotanie** źdźbeł z daleka bez TAA (FXAA) – grubsze karty i rzadziej dalej; z TAA – rozmycie przy ruchu kamery.
- **Liczba obiektów:** pole trawy i mapy wokół kamery to stała liczba obiektów; drzewa i krzewy brzegu lasu tylko
  jako instancje istniejących pul.
- **Dane koron:** `canopyAt` jest tylko na trasach z pomiarem koron z generatora – bez niego las z `areaAt` (gorszy
  brzeg). Trasy własne gracza (generator) – ta sama reguła.
- **Śnieg i pory roku** na nowych materiałach (maska śniegu, kolory sezonowe) – sprawdzić zimą i jesienią przy każdym
  kroku.
- **Cień pod koroną a GTAO:** podwójne przyciemnienie przy pniach – ograniczyć siłę kroku 7 przy włączonej okluzji.

## Do decyzji

- Budżet FPS (−10% wysoka / −5% średnia) – czy taki?
- Źródła tekstur kwiatów i zielska (krok 2): skany CC0 (ambientCG, Poly Haven), czy rysowane w `tools/grass.py`.
- Wersja na każdy krok (0.60.x) czy jedna zbiorcza na koniec.
