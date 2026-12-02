# Strojenie systemu

Każda zmiana zbiorów, reguł lub uczenia: co zmieniono, dlaczego i z jakim efektem.
Liczby pochodzą z uruchomienia skryptów w `matlab/` na danych do 29 listopada 2026.

## 1. Reguła „RSI neutralny i trend spadkowy” (30 listopada 2026)

**Problem.** System kazał sprzedawać tuż po dołku. Trend liczymy ze średniej z 50 dni, więc po dużym
spadku długo pozostaje „spadkowy”. Gdy cena zaczyna odbijać, RSI wraca z „wyprzedanego” do
„neutralnego” i odpalała się reguła „RSI neutralny i trend spadkowy → sprzedaj”.
Przykład: dołek 30 czerwca 2026 (58 625 USDT), a najmocniejsze „sprzedaj” (−41,9) padło 3 lipca,
gdy cena odbiła już do 62 583.

**Zmiana.** Reguła „RSI neutralny i trend spadkowy” daje „sprzedaj” tylko przy wysokiej zmienności.
Przy niskiej i średniej daje „trzymaj”. Zmienione są dwie z 27 reguł.

**Efekt.**

| | Przed | Po |
| --- | --- | --- |
| Udział dni „kup” / „trzymaj” / „sprzedaj” | 16% / 69% / 15% | 20% / 76% / 4% |
| Rekomendacja 3 lipca 2026 (po dołku) | −41,9 | 0,0 |
| Średnia zmiana ceny 30 dni po „sprzedaj” | +1,2% (375 dni) | −0,8% (96 dni) |
| Średnia zmiana ceny 30 dni po „kup” | +2,4% (397 dni) | +1,0% (490 dni) |
| Scenariusze testowe zgodne z oczekiwaniem | 6 z 6 | 6 z 6 |

Sygnał „sprzedaj” jest rzadszy, ale trafniejszy: po nim cena średnio spadała, a wcześniej rosła.
Sygnał „kup” się nie poprawił: po nim cena rośnie wolniej niż przeciętnie (+4,4% dla wszystkich dni).
Porównanie to proste średnie, bez testu istotności i bez prowizji.

**Odrzucony wariant.** Zamiana tej reguły na „trzymaj” przy każdej zmienności: „sprzedaj” zostawało
w 3 dniach na 2476, a scenariusz „krach, wysoka zmienność” przestawał dawać „sprzedaj”.

## 2. Uczenie ANFIS: sprawdzone ustawienia (30 listopada 2026)

**Pytanie.** Dlaczego błąd uczenia prawie się nie zmienia, a najlepsza jest epoka 1?

**Sprawdzone ustawienia** (błąd RMSE w punktach procentowych):

| Zbiory na wejście | Krok początkowy | Epoki | Błąd uczący: epoka 1 → koniec | Błąd testowy (najlepsza epoka) |
| --- | --- | --- | --- | --- |
| 2 | 0,01 | 60 | 2,650 → 2,648 | 1,856 |
| 2 | 0,1 | 200 | 2,650 → 2,607 | 1,856 |
| 2 | 1,0 | 200 | 2,650 → 2,607 | 1,873 |
| 3 | 0,01 | 60 | 2,539 → 2,525 | 2,374 |
| 3 | 0,1 | 200 | 2,539 → 2,498 | 1,873 |

Dla porównania regresja liniowa na tych samych wejściach: błąd uczący 2,699, testowy 1,838.

**Wnioski.**

- W uczeniu hybrydowym pierwsza epoka od razu dobiera najlepsze współczynniki wzorów liniowych
  metodą najmniejszych kwadratów. Krzywa uczenia zaczyna się więc prawie w optimum i jest płaska.
- Zależność jest prawie liniowa: ANFIS ma błąd uczący 2,65, a zwykła regresja 2,70.
  Nieliniowa część modelu ma do zyskania około 2%.
- Cel jest w większości szumem. Odchylenie standardowe zakresu dnia na danych testowych to 2,05,
  a najlepszy błąd 1,84, czyli model wyjaśnia około 19% zmienności.
- Dalsze uczenie i większy model tylko przeuczają: błąd uczący lekko spada, walidacyjny rośnie
  (np. z 2,07 do 2,31), a przy 3 zbiorach zaczyna od 12,2.
- Okres uczący (2020–2024) był dużo bardziej nerwowy niż testowy: odchylenie celu 3,25 wobec 2,05.

**Decyzja.** Zostają 2 zbiory na wejście i wybór epoki po błędzie walidacyjnym. Poprawy trzeba szukać
w innych wejściach (np. dzień tygodnia, bo w weekendy rynek jest spokojniejszy), a nie w dłuższym uczeniu.

## 3. ANFIS na tydzień do przodu (2 grudnia 2026)

**Pytanie.** Czy ANFIS lepiej przewiduje zmienność na dłuższy okres niż jeden dzień i czy wtedy bardziej
wpływa na rekomendacje?

**Co zmieniono (tylko w teście, główny system bez zmian).** Skrypt `matlab/test_horyzont.m` uczy ANFIS
z tymi samymi wejściami, zbiorami i podziałem 70/15/15, ale celem jest średni zakres dnia w kolejnych
7 dniach zamiast zakresu jutro. Dla porównania liczy też wariant 1-dniowy (zgadza się z `demo_anfis`).

**Prognoza** (błąd RMSE na danych testowych, punkty procentowe):

| Horyzont | ANFIS | „jak dziś” | średnia z 14 dni | regresja liniowa | najlepsza epoka |
| --- | --- | --- | --- | --- | --- |
| 1 dzień | 1,856 | 2,189 | 1,976 | 1,838 | 1 |
| 7 dni | **1,274** | 1,918 | 1,377 | 1,283 | 56 |

**Wpływ na rekomendacje** (okres testowy, około 371 dni):

| Horyzont | średnia różnica rekomendacji | dni z inną decyzją | portfel z ANFIS / bez, decyzja codziennie | kup i trzymaj |
| --- | --- | --- | --- | --- |
| 1 dzień | 1,5 pkt | 10 | 62,1 / 61,7 | 70,1 |
| 7 dni | 1,6 pkt | 15 | 69,3 / 63,7 | 66,4 |

Przy decyzji raz w tygodniu wynik zależy od dnia startu: dla 7 możliwych dni startu portfel wynosi
od 69,3 do 81,8 z ANFIS i od 63,3 do 82,9 bez ANFIS (średnio 75,2 i 74,9).

**Wnioski.**

- Zmienność na tydzień da się przewidzieć wyraźnie dokładniej niż na jeden dzień: błąd 1,27 zamiast 1,86.
  ANFIS jest o 7,5% lepszy od średniej z 14 dni i pierwszy raz minimalnie lepszy od regresji liniowej.
- Uczenie zaczęło działać: najlepsza jest epoka 56, a nie 1. Przy celu z mniejszym szumem gradient
  ma czego się nauczyć.
- Wpływ na decyzje nadal jest mały: inna decyzja w 15 dniach zamiast 10.
- Różnica portfeli 69,3 wobec 63,7 wygląda dobrze, ale jest w granicach przypadku: sama zmiana dnia startu
  przy decyzji tygodniowej przesuwa wynik o kilkanaście punktów. Okres testowy jest też o kilka dni
  przesunięty względem wariantu 1-dniowego (kup i trzymaj 66,4 zamiast 70,1), więc liczb z obu
  wierszy nie należy porównywać wprost.

**Decyzja.** Do ustalenia przez zespół. Prognoza tygodniowa jest lepszym modelem i lepiej pasuje do
rekomendacji „na najbliższy tydzień”. Zmiana wymagałaby aktualizacji `przygotuj_dane_anfis.m`,
`demo_hybryda.m`, `docs/PLAN.md` i prezentacji.

## 4. System bez ograniczeń: kupuje i sprzedaje według trendu (2 grudnia 2026)

**Pytanie.** Obecny system prawie nigdy nie sprzedaje i kupuje z opóźnieniem. Czy prosty, symetryczny
zestaw reguł bez hamulców daje lepsze decyzje?

**Co zmieniono (tylko w teście, główny system bez zmian).** Skrypt `matlab/test_bez_ograniczen.m`
buduje wariant Mamdaniego z tą samą tabelą reguł dla każdej zmienności (zmienność niczego nie blokuje):

| RSI \ trend | spadkowy | boczny | wzrostowy |
| --- | --- | --- | --- |
| wyprzedany | trzymaj | kup | kup |
| neutralny | sprzedaj | trzymaj | kup |
| wykupiony | sprzedaj | sprzedaj | trzymaj |

Zbiory, operatory i prognoza ANFIS są takie same jak w obecnym systemie. `zbuduj_mamdani` przyjmuje
teraz opcjonalnie własną tabelę reguł; bez argumentu buduje system jak dotąd.

**Efekt.**

| | obecny | bez ograniczeń | kup i trzymaj |
| --- | --- | --- | --- |
| Udział dni kup / trzymaj / sprzedaj (cała historia) | 21 / 77 / 2% | 16 / 69 / 15% | |
| Udział dni kup / trzymaj / sprzedaj (okres testowy) | 13 / 87 / 0% | 5 / 78 / 16% | |
| Portfel ze 100, okres testowy | 62,1 (1 transakcja) | 63,4 (3) | 70,1 |
| Portfel ze 100, cała historia 2020–2026 | 512,4 (21) | 283,5 (33) | 618,9 |
| Scenariusze zgodne z oczekiwaniem | 6 z 6 | 5 z 6 | |

**Wnioski.**

- System bez ograniczeń sprzedaje, ale w złych momentach: w marcu i lipcu 2026 „sprzedaj” pada
  na dołkach, już po spadku (wykres `wykresy/test_bez_ograniczen.png`).
- Na okresie testowym jest minimalnie lepszy (63,4 wobec 62,1), na całej historii wyraźnie gorszy
  (283,5 wobec 512,4). Oba przegrywają z „kup i trzymaj”.
- Przyczyną nie są ograniczenia, tylko spóźnione wejścia: trend liczony ze średniej z 50 dni zmienia
  się, gdy ruch ceny już się wydarzył. Symetryczne reguły tylko dokładają sprzedaż po spadku.
- Przy jednej tabeli dla wszystkich zmienności prognoza ANFIS prawie nie ma wpływu na kierunek decyzji.

**Decyzja.** Obecny system zostaje. Poprawy trzeba szukać w szybszym wejściu trendu (np. średnia
z 20 dni), a nie w zdejmowaniu ograniczeń.

## 5. Szybszy trend: średnia z 10, 20 i 30 dni zamiast 50 (2 grudnia 2026)

**Pytanie.** System kupuje po wzrostach, bo trend ze średniej z 50 dni się spóźnia. Czy szybsza
średnia daje lepsze decyzje?

**Co zmieniono (tylko w teście, główny system bez zmian).** Skrypt `matlab/test_trend.m` liczy trend
jako odległość ceny od średniej z N dni (N = 10, 20, 30, 50) i podaje go do obecnego układu hybrydowego.
Krótsza średnia daje mniejsze odchylenia (odchylenie standardowe trendu w latach uczących: 5,8 dla 10 dni,
8,7 dla 20, 11,0 dla 30, 15,1 dla 50), więc zbiory „spadkowy” i „wzrostowy” rzadziej by się odpalały.
Dlatego każdy wariant sprawdzono też w wersji skalowanej do odchylenia trendu z 50 dni.

**Efekt** (portfel ze 100, bez prowizji; kup i trzymaj: 70,1 w okresie testowym, 618,9 w latach 2020–2026):

| Trend | kup / sprzedaj (% dni) | transakcje 2020–2026 | okres testowy | 2020–2026 |
| --- | --- | --- | --- | --- |
| średnia z 10 dni | 19 / 7 | 47 | **76,7** | 91,4 |
| z 10 dni, skalowany | 22 / 4 | 57 | 75,8 | 300,9 |
| z 20 dni | 17 / 4 | 49 | 71,9 | 210,9 |
| z 20 dni, skalowany | 18 / 2 | 39 | 63,6 | 512,0 |
| z 30 dni | 16 / 2 | 19 | 65,0 | 468,8 |
| z 30 dni, skalowany | 17 / 2 | 23 | 67,3 | **616,8** |
| z 50 dni (obecny) | 21 / 2 | 21 | 62,1 | 512,4 |

**Wnioski.**

- Szybki trend (10 dni) wygrywa w ostatnim roku, nawet z „kup i trzymaj” (76,7 wobec 70,1), ale na całej
  historii jest katastrofą (91 wobec 619). Częste sygnały w spadkowym roku pomogły, w latach wzrostów
  wyrzucały z rynku. Wynik z jednego roku testowego nie wystarcza do wyboru wariantu.
- Najrówniej wypada trend z 30 dni, skalowany: lepszy od obecnego w obu okresach (67,3 wobec 62,1
  i 616,8 wobec 512,4). Na wykresie `wykresy/test_trend.png` jego portfel prawie pokrywa się z „kup i trzymaj”,
  bo system prawie cały czas jest w rynku. Nie pokonuje „kup i trzymaj” w żadnym okresie.
- Obecny trend z 50 dni był lepszy od „kup i trzymaj” tylko w spadkach 2022–2023, kiedy wcześniej wyszedł z rynku.
- Wybór najlepszego z 7 wariantów na tych samych danych zawyża jego wynik. Uczciwie byłoby wybrać
  wariant na danych walidacyjnych i dopiero sprawdzić na testowych.
- Bez prowizji. Warianty z 40–57 transakcjami straciłyby na prowizjach najwięcej.

**Decyzja.** Do ustalenia przez zespół. Szybszy trend nie rozwiązuje problemu: żaden wariant nie pokonuje
„kup i trzymaj” na całej historii. Jeśli zmieniać, to na trend z 30 dni ze skalowaniem; wymagałoby to zmiany
w `python/policz_wskazniki.py`, zakresów trendu w `docs/PLAN.md` i ponownego uruchomienia wszystkich skryptów.
