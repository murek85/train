# Plan: grafika – tłuczeń i podkłady, kabina

Cel: dwie rzeczy, na które gracz patrzy przez całą jazdę – tor tuż przed pociągiem i wnętrze kabiny – bliżej SimRaila.
Uzupełnia PLAN-TOR-SIEC.md (kształt toru, rozjazdy, sieć – zrobione w 0.59.4) i PLAN-ROSLINNOSC.md (trawa, las, cień
pod drzewami; chwasty w tłuczniu – tam). Tylko WebGPU (WebGL bez zmian). Wszystko w kodzie i z tekstur CC0, bez
modeli od grafika – chyba że zapadnie decyzja o modelu kabiny (koniec planu).

Budżet (do decyzji): tłuczeń i podkłady do −5% FPS na jakości wysokiej (detal tylko blisko kamery), kabina do −5%
w widoku z kabiny; średnia i niska prawie bez zmian.

## Stan wyjściowy (kod, grudzień 2026)

**Tłuczeń** (`world.js` – wstęga podsypki z koroną i skarpą, materiał `ballastTrack`, wariant `gravel`): wzór
proceduralny `gravelPattern` (nodes.js – kamienie z komórek `gStones` w dwóch skalach, wypukłość ok. 3,5 cm przez
normalne, wygaszanie z odległością), zabrudzenie pasami w kolorach wierzchołków (`ballastTint` – między szynami
i przy szynach ciemniej). Z bliska płaski: kamienie namalowane, brzeg korony prosty jak od linijki, kolor jednolicie
beżowo-szary (na zrzutach z Gliwic „piaskowy”). Zestaw tekstur `ground/gravel` to okrągły żwir, nie łamany tłuczeń.

**Podkłady** (`GEO.sleeper` – betonowy z talią i przekrojem trapezowym, materiał `sleeper` – jednolity beton z wzorem
`concrete`; drewniane na bocznicach): wszystkie jednakowe, czyste, bez śladów pod szynami i przy przytwierdzeniach;
tłuczeń między podkładami ok. 4 cm poniżej ich wierzchu (krok 1 PLAN-TOR-SIEC).

**Kabina** (`js/3d/cab.js`, ok. 870 linii – bryły w kodzie): ściany, sufit, pulpit z zaokrąglonymi bryłami, dźwignie,
zegary i ekrany z kanwy, materiały z tekstur PBR (`cab/*`, `nodes.js cabMaterial`), okluzja wypalona z wokseli
(`bakeWear`), słońce przez szyby z cieniami ram. Wygląd: równomiernie jasna, plastikowa – sufit prawie biały (po AgX
w 0.59.5 widać to mocniej), brak zużycia, krawędzie ostre, szyby idealnie czyste.

## Kroki – tłuczeń i podkłady

1. **Tłuczeń z głębią (paralaksa).** W pasie do ok. 30 m od kamery przesunięcie próbek wzoru wg mapy wysokości
   kamieni (parallax occlusion mapping, 8–12 kroków wzdłuż promienia, mniej z odległością) – kamienie wypukłe także
   pod małym kątem (widok z kabiny), szczeliny między nimi ciemne (samocień z tego samego marszu). Dalej – jak dziś.
   Wysokość z `gStones` (bez nowych tekstur). Koszt: tylko piksele tłucznia blisko kamery.
   ✅ (0.59.11) 8 kroków, 3,5 cm, do 30 m; wysokość F2 − F1; bez samocienia od słońca. Koszt w granicach szumu.
2. **Kolor i rodzaj tłucznia.** Tłuczeń łamany z granitu i bazaltu: szaroniebieski i grafitowy, nie piaskowy; nowy
   jaśniejszy, stary ciemniejszy z rdzawym nalotem przy szynach (pył z hamowania), na stacjach olej między szynami.
   Skan CC0 tłucznia łamanego (ambientCG / Poly Haven – do decyzji) jako zestaw `ground/ballast` w tablicy gruntów,
   mieszany z wzorem proceduralnym (z bliska skan, dalej wzór – bez powtarzania kafla).
   ✅ częściowo (0.59.6) Kolor bez skanu: granit/bazalt w `gravelPattern`, odbarwienie, mniejsze kamienie z cieniem
   po bokach. Skan CC0 – nie pobrany (do decyzji).
   ✅ (0.59.16) Olej między szynami na stacjach, odcinki nowszego i starszego tłucznia (kolory wierzchołków).
   ✅ (0.59.17) Skan CC0 `ground/ballast` (ambientCG Rocks006) do 12 m, przejście we wzór do 30 m.
3. **Kamienie na brzegach.** Instancje drobnych kamieni (bryły ok. 12–20 trójkątów, 3–4 odmiany) wzdłuż krawędzi korony
   i stopy skarpy (nieregularny brzeg zamiast linii), kilka na końcach podkładów i między nimi przy szynach; `fine`, do
   ok. 60 m, w siatce instancji kawałka.
   ✅ częściowo (0.59.21) Tor pociągu: końce podkładów, przy szynach, krawędź korony. Brak: tory z mapy, stopa skarpy.
4. **Podkłady z historią.** Fazowane krawędzie (`GEO.sleeper`), podkładki pod szyną (guma), rdzawe zacieki od
   przytwierdzeń, ciemniejszy dół zabrudzony od tłucznia, odpryski na krawędziach; zmienność na egzemplarz z hasza
   (odcień, wiek, brud) – bez nowych obiektów. Drewniane: tekstura drewna z pęknięciami i kreozotem (zestaw CC0).
   ✅ częściowo (0.59.18) Wiek z hasza, rdza i zacieki przy przytwierdzeniach, kurz nad tłuczniem, podkładki (`SLEEPER`).
   ✅ (0.59.19) Fazowania (`GEO.sleeper`) i odpryski. Brak: tekstury drewnianych.
5. **Szyny z bliska.** Bok główki i szyjki z teksturą rdzy (zestaw `train/rust`), na główce wytarta, błyszcząca wstęga
   o zmiennej szerokości i ciemniejsze plamy (jest – dopracować szerokość i odbicie nieba); styki i spawy.
   ✅ częściowo (0.59.20) Wstęga, nalot, plamy, spawy (`railHooks`), rdza plamami na bokach (`railSideHooks`).
   Brak: tekstury `train/rust`, odbicia nieba, styków poza istniejącymi łubkami.

## Kroki – kabina

6. **Światło we wnętrzu.** Dziś wnętrze świeci prawie równo. Wypalić do wokseli (rozszerzenie `bakeWear`) widoczność
   nieba przez otwory szyb – kabina jasna od strony okien, ciemniejsza pod pulpitem, przy ścianie tylnej i pod sufitem;
   światło odbite od blatu i podłogi w ich kolorze (jedno odbicie z tej samej siatki wokseli). Sufit przestaje być biały.
   ✅ częściowo (0.59.12) Widoczność nieba wypalona (`aWear.y`), światło wypełniające × 0,4. Bez odbicia od blatu.
   Wnioski: wnętrze oświetla głównie punktowe światło wypełniające (`cab.fill`) – trzeba je zastąpić światłem
   z widoczności nieba; sufit to ta sama powierzchnia co dach, więc cień dachu na nim nie działa (słońce przenika) –
   ✅ 0.59.14 – powłoka zmniejszona o ok. 5 cm; plamy na suficie – więcej promieni albo gęstsza siatka.
7. **Ekspozycja kabina / świat.** ✅ 0.59.15 (mnożnik wnętrza `uCabExp`: dzień 0,6, noc 1). Jak w aparacie: wnętrze ciemniejsze, widok przez szybę jasny (dziś ekspozycja wnętrza
   ciągnie obraz do jednego poziomu). Stała różnica ekspozycji wnętrza i świata za szybą, łagodnie zmieniana z porą dnia
   (`scene.js` – kabina, `grade`).
8. **Zużycie materiałów.** Maska krawędzi z geometrii (zaokrąglone bryły – krawędź znana) i okluzji: przetarty lakier na
   krawędziach i na uchwytach dźwigni (metal spod spodu), kurz w narożnikach, ślady dłoni na blacie przy nastawniku;
   zestaw `train/grime` i nowy CC0 „zarysowany lakier” (do decyzji). Wszystko w `cabMaterial` – bez nowych obiektów.
9. **Szyba czołowa.** Warstwa kurzu i zacieków (mocniej na brzegach, czyściej w polu wycieraczek), słabe odbicie jasnego
   pulpitu w szybie od środka (przy słońcu na pulpicie – jak w prawdziwej kabinie); wycieraczki w położeniu spoczynku.
10. **Detal brył.** Fazy na wszystkich krawędziach (jest `roundedBox` – użyć wszędzie), śruby i nity jako instancje,
    kable i wiązki pod pulpitem, naklejki i tabliczki ostrzegawcze; najpierw to, co widać z fotela (pulpit, słupki).

## Kolejność i zależności

Tłuczeń: 2 → 1 (paralaksa na docelowym wzorze), potem 4, 3, 5. Kabina: 6 → 7 (ekspozycja po poprawie światła), potem
8, 9, 10. Proponowana kolejność całości: 6, 7, 2, 1, 4, 8, 3, 9, 5, 10 – najpierw to, co zmienia cały kadr z kabiny
(światło wnętrza, ekspozycja, tłuczeń przed pociągiem).

## Ryzyka

- **Paralaksa** a TAA i cienie: przesunięte próbki nie zgadzają się z głębią (cienie i okluzja z ekranu liczone na
  płaskiej wstędze) – ograniczyć głębokość do kilku centymetrów; migotanie na krawędziach kamieni pod małym kątem.
- **Kamienie na brzegach** – liczba instancji przy wielu torach na stacji (tylko tor gracza i najbliższe tory z mapy).
- **Wypalanie światła kabiny** – czas budowy kabiny (dziś `bakeWear` przy zmianie pojazdu); różne kabiny (EN57, SM42,
  ST44 – `cabSpec`, `cabLift`) – sprawdzić każdą.
- **Ekspozycja** – noc i tunel (wnętrze oświetlone lampą, świat czarny), zmierzch; śnieg za szybą (bardzo jasny).
- **Szyba** – deszcz i śnieg na szybie już są (`wetGlass`) – warstwy nie mogą się gryźć.

## Do decyzji

- Budżet FPS (−5% na tłuczeń i podkłady, −5% w kabinie) – czy taki?
- Źródła skanów CC0: tłuczeń łamany, drewno podkładów, zarysowany lakier – pobranie każdego pliku za zgodą.
- **Model kabiny od grafika** zamiast brył w kodzie (np. glTF na licencji CC-BY): największy możliwy skok w kabinie,
  ale wymaga znalezienia modelu konkretnej kabiny (EN57 i inne pojazdy gry), dopasowania dźwigni i zegarów do
  sterowania i zgody na pobranie. Bez tego kroki 6–10 zbliżą wygląd, ale nie do poziomu SimRaila.
- Wersja na każdy krok czy zbiorcza.
