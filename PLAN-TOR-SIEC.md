# Plan: grafika – tor z rozjazdami i sieć trakcyjna

Cel: tor i sieć z bliska i z kabiny bliżej SimRaila – to, na co gracz patrzy przez całą jazdę. Tylko WebGPU (WebGL nie
jest rozwijany). Wszystko budowane w kodzie (bez zewnętrznych modeli), tekstury CC0 jak w etapach 1–3. Dane bez zmian
tam, gdzie się da: rozjazdy (`env.sw`), tory z mapy (`env.t`), słupy (`envPoles`) już są w trasach.

Budżet: do −5% FPS na jakości wysokiej w widoku z kabiny i z zewnątrz (pomiar jak w etapie 3: Toruń Główny, Mosina);
średnia i niska prawie bez zmian (detal tylko w zasięgu wysokiej jakości). Ograniczenie WebGPU: koszt rośnie z liczbą
osobnych obiektów (ok. 5–10 µs na obiekt w każdym przebiegu), nie trójkątów – nowe części jako instancje w istniejących
siatkach kawałka, nie nowe obiekty.

## Stan wyjściowy (kod i obraz, grudzień 2026)

**Tor pociągu gracza** (`world.js` chunkSteps): szyna z profilem (stopka, szyjka, główka – rdzawe boki, wytarta główka),
podkłady betonowe co 0,6 m z przytwierdzeniami (instancje), podsypka – wstęga z koroną i skarpą, tekstura żwiru,
korytka kablowe (`buildCableTrough`). Z bliska: tłuczeń płaski (bez wypukłości kamieni), krawędź korony słabo widoczna,
brak rowów i ścieżki wzdłuż toru.

**Tory z mapy** (`real-env.js` buildEnvTracks – stacyjne, bocznice, linie równoległe): szyna uproszczona (płaska
listwa), podkłady co 0,65 m bez przytwierdzeń (drewniane na bocznicach), podsypka jasna i płaska – podkłady wyglądają jak
klocki położone na niej. To widać na każdej stacji obok pociągu gracza.

**Rozjazdy** (`real-env.js` buildEnvSwitches): jest dużo – podrozjazdnice (betonowe / drewniane), iglice, krzyżownica,
kierownice, napęd elektryczny z szafką ogrzewania albo zwrotnik ręczny z latarnią; rozjazdy symetryczne, skrzyżowania,
rozjazdy krzyżowe. Ale części to prostopadłościany: iglica z odcinków po 1 m, krzyżownica i kierownice jako jednolite
klocki, szyny toków to zwykłe szyny obu torów nachodzące na siebie (bez opornic i przerw). Iglice nie zmieniają położenia.

**Sieć trakcyjna** (`real-env.js` buildEnvCatenary): przęsła z przewodem jezdnym (zygzakowanie ±0,25 m), liną nośną
z ugięciem i wieszakami; słupy kratowe na fundamentach, wysięgniki rurowe z izolatorami, bramki kratowe nad grupami
torów, kotwienia z ciężarkami co ok. 24 przęsła, wsporniki pod wiaduktami i stropem tunelu. Przewody: linia 1 piksel +
dwa skrzyżowane wąskie pasy – z daleka migoczą i są grube i czarne, z bliska płaskie. Słupy tylko kratowe (na szlakach
PKP przeważają betonowe wirowane); izolatory i uchwyty uproszczone; brak sieci nad rozjazdami (przewody toru
zwrotnego) i odłączników.

## Kroki (każdy osobno, z akceptacją i pomiarem)

### Tor

1. **Tory z mapy jak tor gracza.** W zasięgu ok. 150 m od kamery (instancje `fine`, jak podkłady gracza): szyna z profilem
   z tej samej siatki co tor gracza, przytwierdzenia na podkładach (betonowe – sprężyste, drewniane – podkładki
   z wkrętami), podkłady osadzone w podsypce (wierzch tłucznia przy górnej krawędzi podkładu, nie pod spodem); podsypka
   z koroną, ramionami i skarpą jak przy torze gracza, ciemniejsza przy torach stacyjnych (olej, smar). Dalej – jak dziś.
   Koszt: jedna siatka profilu szyny i jedna instancja przytwierdzeń więcej na kawałek.
   ✅ (real-env.js buildEnvTracks, world.js World.RAIL_PROF) Szyna z profilem toru gracza (bok w siatce rdzawych szyn –
   ten sam materiał, główka z aRail), przytwierdzenia sprężyste na betonowych i podkładki na drewnianych (fine – do
   ok. 230 m); tłuczeń między szynami do −0,21 m (podkład wystaje ok. 4 cm) – przy torach z mapy i przy torze gracza.
   Koszt (Gliwice, A/B w jednej sesji): ok. +0,7 ms rysowania na stacji (10 obiektów przytwierdzeń w zasięgu, ok. 4%).

2. **Tłuczeń i otoczenie toru.** Kamienie tłucznia z wypukłością (mapa wysokości z tekstury żwiru → mikrorzeźba jak
   w nawierzchniach, `bump`), wyraźna krawędź korony; pas między szynami ciemniejszy (smar, olej – już jest jako
   zabarwienie); wzdłuż szlaku: rów odwadniający lub ścieżka służbowa (z danych terenu – tam, gdzie nasyp lub przekop),
   słupki z betonu przy skarpach. Teren przy torze (siatka co 4 m) nie zmienia się.
   ✅ częściowo (world.js buildTrackside) Kamienie z wypukłością już były (gravelPattern – mikrorzeźba, BUMP_K.gravel).
   Na szlaku (poza mostami, tunelami, przejazdami, stacjami i innymi torami): w przekopie betonowe korytka ściekowe po
   obu stronach (4,05–4,55 m od osi), poza przekopem po lewej ścieżka służbowa z ubitej ziemi (3,6–4,6 m; po prawej
   korytka kablowe) – gdzie teren przy podsypce jest płaski. Skarpa za krawędzią korony (ponad 2,2 m od osi)
   ciemniejsza – widoczna krawędź. Słupki betonowe co 20 m przy krawędzi korony na wysokim nasypie (teren 6,5 m od osi
   ponad 1,2 m niżej). Zostało: prawdziwy rów (wymaga zmiany siatki terenu).

3. **Rozjazdy – kształt części.** Iglica jako zwężający się profil szyny przylegający do opornicy (opornica z wycięciem),
   krzyżownica z dziobem, szynami skrzydłowymi i żłobkiem (jedna bryła na rozjazd, z profilem), kierownice z odgiętymi
   końcami, zamknięcia nastawcze i pręty łączące iglice, płyty ślizgowe pod iglicami; szyny toków przerwane w miejscu
   krzyżownicy (dziś przechodzą przez siebie). Geometria części – raz na typ (jak `catGeometries`), egzemplarze jak dziś.
   ✅ częściowo (real-env.js buildEnvSwitches – rozjazdy zwykłe i symetryczne) Iglica z profilem szyny, przy ostrzu wąska
   i niższa, przylega do opornicy, wytarta główka (aRail); płyty ślizgowe pod iglicami, zamknięcia przy ostrzu;
   krzyżownica – blok pod główkami z szynami skrzydłowymi przy dziobie; kierownice wyższe od główki, z odgiętymi
   końcami. Bryły scalone w 2 siatki na kawałek (nie na typ – kształt zależy od promienia). Toki przerwane od gardzieli
   do ostrza dzioba (envFrogGaps / envGapCuts – szyny torów z mapy i toru pociągu, World.cutRows). Skrzyżowania
   i rozjazdy krzyżowe: krzyżownice ostre jak w rozjazdach; iglice rozjazdów krzyżowych z profilem (bladeP, 4 na koniec).
   Krzyżownice rozwarte – krótki blok pod główkami obu toków i kierownica z odgiętymi końcami (checkP).
   Przerwy w tokach skrzyżowań i rozjazdów krzyżowych (envFrogGaps): w krzyżownicach ostrych od gardzieli do dzioba,
   w rozwartych po kilka cm od przecięcia.

4. **Rozjazdy – stan i otoczenie.** Iglice w położeniu zgodnym z drogą pociągu gracza (rozjazd na jego drodze – w stronę
   toru, którym jedzie; pozostałe – zasadniczo), latarka zwrotnicowa pokazuje położenie; ogrzewanie rozjazdów zimą
   (grzałki przy opornicach, stopiony śnieg w obrębie iglic – maska śniegu), kable od szafki do napędu.
   ✅ (real-env.js buildEnvSwitches – rozjazdy zwykłe i symetryczne) Iglica dosunięta przylega, odsunięta – 14 cm przy
   ostrzu; położenie wg toru pociągu (punkt za krzyżownicą na torze pociągu – w tę stronę), pozostałe na wprost; tarcze
   latarki zwrotnicowej obrócone o 90° przy jeździe na bok; zimą (napęd elektryczny) grzałki przy stopkach opornic
   i ciemna, mokra plama stopionego śniegu w obrębie iglic; kabel od szafki ogrzewania do napędu.

5. **Wyposażenie przy torze.** Złącza izolowane i styki szyn (łubki co 30 m na torach z mapy z drewnianymi podkładami),
   czujniki liczników osi przy semaforach, szafki i kontenery SRK przy głowicach stacji, korytka kablowe także przy
   torach z mapy na stacjach; tabliczki W (W4, W24 itp. – część już jest). Tylko w zasięgu ok. 200 m.
   ✅ częściowo (real-env.js buildEnvTrackEquip, buildEnvTracks) Łubki na stykach co 30 m na torach z mapy z podkładami
   drewnianymi; czujnik licznika osi 4 m za każdym semaforem toru pociągu (na szynie od zewnątrz) ze skrzynką przytorową
   i kablem; kontener SRK przy każdej głowicy stacji z rozjazdami (220 m od peronów, wolne miejsce obok torów) z drzwiami
   i klimatyzatorem. Złącza izolowane 3 m przed semaforem toru pociągu (łubki z obu stron i ciemna przekładka); korytka
   kablowe przy równoległych torach z mapy na stacjach (ponad 6 m od toru pociągu, 2,3 m od osi, gdzie wolne).
   Zostało: nowe tabliczki W.

### Sieć trakcyjna

6. **Przewody.** Przewód jezdny, lina nośna i wieszaki jako cienkie rurki (6 ścian) w zasięgu ok. 250 m, z minimalną
   szerokością ok. 1 piksela i przygaszeniem z odległością (jak główka szyny – bez migotania i bez grubej czarnej
   kreski w oddali); dalej – linie jak dziś. Przewód jezdny z jasnym, wytartym spodem (połysk od pantografu).
   Przewody wzmacniające / powrotne na słupach szlakowych (linia na izolatorach na szczycie słupa).
   ✅ (real-env.js buildEnvCatenary – tylko WebGPU; WebGL jak dawniej) Przewód jezdny (miedź, 6 mm), lina
   nośna (7 mm) i wieszaki (3 mm) jako rurki o 6 ścianach, min. ok. 1 piksel (nodes.js railHooks z promieniem i tagiem
   'wirepx', poszerzanie do 0,3 m); bez nowych obiektów (2 siatki na kawałek – jak dawniej linie i pasy). Przy okazji:
   rozmiar piksela szyn i przewodów jako uniform klatki (renderGroup) zamiast reference() – bez pełnego odświeżania
   co klatkę obiektów z główkami szyn. Spód przewodu jezdnego jasny (wytarty – kolor w wierzchołkach, bez nowego
   materiału z węzłem koloru). Przewód wzmacniający (9 mm, ugięcie 0,6 m) na izolatorze na szczycie słupa toru pociągu –
   słupy pojedyncze i przy parze torów; przy bramkach (stacje) przerwany.

7. **Słupy i wysięgniki wg typów PKP.** Słupy betonowe wirowane (szlak – domyślnie), stalowe kratowe (stacje, bramki,
   kotwienia – jak dziś) i rurowe; wybór wg miejsca (szlak / stacja), na trasach z mapy – materiał z OSM, gdy jest
   (`railway=catenary_mast`, `material=*` – generator `--objects-only`). Wysięgnik z rurą górną, odciągiem i ramieniem
   przewodu jezdnego z prawdziwymi przekrojami, izolatory kompozytowe z kloszami i porcelanowe (starsze), tabliczki
   numeru słupa i ostrzegawcze.
   ✅ częściowo (real-env.js buildEnvCatenary) Słupy betonowe wirowane (stożek, bez fundamentu) na szlaku – słupy
   pojedyncze i przy parze torów poza stacjami (przystanki to szlak, stacje ±350 m od peronu – kratowe), kotwienia,
   bramki i stacje – kratowe; tabliczka numeru (biała z ciemnym polem) od strony toru na każdym słupie. Na betonowych:
   opaski z uchami wysięgnika, daszek, izolatory kompozytowe (szare, gęste klosze); porcelanowe – na kratowych; uchwyt
   na końcu ramienia przewodu jezdnego. Zostało: materiał słupów z OSM (przebieg generatora `--objects-only` – pobiera
   dane z mapy).

8. **Sieć nad rozjazdami i na stacjach.** Przewody toru zwrotnego krzyżujące się z przewodami toru zasadniczego nad
   rozjazdem (skrzyżowanie sieci z rurką ślizgową), izolatory sekcyjne i przerwy na głowicach stacji, odłączniki
   sekcyjne z napędem na słupie, odciągi bramek i kotwień.
   ✅ częściowo (real-env.js buildEnvCatenary) Izolatory sekcyjne na przewodzie toru pociągu przy głowicach stacji
   (150 m przed i za peronami stacji z rozjazdami): pręt izolacyjny 2 m i dwie płozy; odłącznik sekcyjny na najbliższym
   słupie toru pociągu (wysięgnik albo słup bramki): podstawa, dwa izolatory, nóż, napęd nisko na słupie z drążkiem.
   Skrzyżowanie sieci nad rozjazdem (envWireSupports): tor z mapy zaczynający się / kończący na rozjeździe (do 6 m od
   jego punktu) i odbiegający w bok dostaje podwieszenie także na słupie przed ostrzem, nad torem zasadniczym – przewód
   toru zwrotnego idzie nad rozjazdem i przecina przewód toru zasadniczego (także między torami z mapy). Odciągi kotwień
   już są. Rurka ślizgowa (1,6 m) pod przewodem toru zwrotnego ok. 0,45 m w bok od podwieszenia nad torem zasadniczym.
   Zostało: zakotwienie przewodu za skrzyżowaniem.

### Pomiar i strojenie

9. **Pomiar i strojenie.** Porównanie z wersją przed etapem (osobna kopia gry, te same ustawienia): FPS z kabiny
   i z zewnątrz na Toruniu Głównym (stacja: dużo rozjazdów i bramek) i za Mosiną (szlak), liczba obiektów rysowanych
   i trójkątów; zasięgi detalu (150 / 200 / 250 m) dobrane do budżetu; przełącznik „Detal toru i sieci: jak jakość /
   uproszczony” – tylko jeśli budżet nie wystarczy.

## Kolejność i zależności

Najpierw 1 i 6 (widoczne zawsze, najmniejsze ryzyko), potem 3 i 7 (geometria części – najwięcej pracy), na końcu
2, 4, 5 i 8 (detal). Krok 7 z materiałem słupów z OSM wymaga przebiegu generatora `--objects-only` na trasach – bez
niego słupy wg reguły (szlak – betonowe, stacja – kratowe).

## Ryzyka

- Liczba obiektów na kawałek (WebGPU): każda nowa część jako instancja w siatce już istniejącej albo scalona – inaczej
  spadek FPS jak przy drzewach w etapie 2 (−28% przed pulami).
- Migotanie cienkich elementów (przewody, iglice) – minimalna szerokość piksela i TAA; bez TAA (FXAA) – przygaszanie.
- Stan iglic (krok 4) wymaga wiedzy, którym torem jedzie gracz przez rozjazd – dziś gra zna tylko jego tor; rozjazdy
  z mapy trzeba dopasować do toru gracza (odsunięcie i kąt – jest w `env.sw`).
- Śnieg i pogoda na nowych materiałach (wariant `train` / `lit` – maska śniegu z geometrii, jak po poprawce 0.59.2).
- Dane słupów z OSM rzadkie – reguła musi wyglądać dobrze bez nich.

## Do decyzji

- ~~Słupy na szlaku~~ – postanowione: betonowe wirowane na szlaku, kratowe na stacjach, bramkach i kotwieniach.
- Czy przełączać iglice wg drogi gracza (krok 4) – to jedyny krok wymagający logiki poza grafiką.
- Wersja na każdy krok (0.60.x) czy jedna zbiorcza na koniec, jak przy grafice PBR.
