# Plan projektu: rozmyty system wspomagania decyzji dla BTC/USDT

Projekt zaliczeniowy z przedmiotu „Inżynieria wiedzy i systemy ekspertowe” (Projekt FIS, rok 2026/2027).
Wymagania prowadzącej są w `requirements/Wytyczne_projekt_FIS_2026-2027.pdf`.

Ten plan to propozycja wyjściowa. Zakresy zmiennych, parametry funkcji przynależności i podział danych
trzeba sprawdzić na danych, zanim trafią na slajdy.

## Temat

Rozmyty system wspomagania decyzji inwestycyjnej dla pary BTC/USDT, a nie sama predykcja ceny.

- Użytkownik: inwestor indywidualny, który raz dziennie decyduje, czy zwiększyć, utrzymać czy zmniejszyć pozycję.
- Wyjście: rekomendacja od −100 (sprzedaj) do +100 (kup).

Dlaczego nie czysta predykcja ceny: wytyczne wymagają problemu decyzyjnego lub sterowania (3.1), wyjścia
z realnym wpływem na decyzję (3.1) i reguł, które da się zinterpretować semantycznie (3.2). Prognoza ceny
to regresja, a wyuczony ANFIS ma liniowe konkluzje trudne do obrony „na logikę”.

## Układ hybrydowy

Dwa bloki: ANFIS szacuje, jak nerwowy będzie rynek jutro, a Mamdani na tej podstawie wydaje rekomendację.

1. Ze świec dziennych liczymy wskaźniki: RSI, trend, zmienność i wolumen względny (skrypt w Pythonie).
2. ANFIS dostaje dzisiejszy zakres dnia, średnią zakresu z 14 dni (ATR) i wolumen względny. Zwraca przewidywany zakres dnia na jutro w % ceny.
3. Mamdani dostaje RSI, trend i przewidywaną zmienność z ANFIS. Zwraca rekomendację od −100 do +100.
4. Inwestor odczytuje rekomendację i decyduje o pozycji.

W kodzie oba bloki łączy funkcja `matlab/rekomendacja_hybrydowa.m`, a cały układ uruchamia `matlab/demo_hybryda.m`.

| Blok | Wejścia | Wyjście | Skąd wiedza |
| --- | --- | --- | --- |
| ANFIS | zakres dnia dziś, średnia zakresu z 14 dni, wolumen względny | przewidywany zakres dnia na jutro (% ceny) | dane historyczne |
| Mamdani | RSI, trend, przewidywana zmienność | rekomendacja (−100 do +100) | reguły z analizy technicznej |

## Zmienne

| Zmienna | Zakres | Jednostka | Zbiory rozmyte | Jak pozyskać |
| --- | --- | --- | --- | --- |
| RSI (14 dni) | 0–100 | punkty | wyprzedany, neutralny, wykupiony | z cen zamknięcia |
| Zmienność (ATR 14 dni / cena) | 0–15 | % | niska, średnia, wysoka | z cen max, min i zamknięcia |
| Trend (odległość ceny od średniej z 50 dni) | −30 do +30 | % | spadkowy, boczny, wzrostowy | z cen zamknięcia |
| Wolumen względny (wolumen / średnia z 20 dni) | 0–5 | krotność | niski, typowy, wysoki | z wolumenu świec |
| Rekomendacja (wyjście) | −100 do +100 | punkty | sprzedaj, trzymaj, kup | wynik defuzyfikacji |

Dane: dzienne świece BTC/USDT z publicznego API giełdy Binance. Plik CSV i odnośnik do źródła muszą być w repo.

## Blok Mamdani

Jak działa wnioskowanie:

1. **Rozmywanie.** Każda liczba wejściowa dostaje stopnie przynależności od 0 do 1 do swoich zbiorów.
2. **Ocena przesłanek.** AND to minimum, OR to maksimum. Wynik to siła odpalenia reguły.
3. **Implikacja.** Zbiór wyjściowy reguły jest przycinany do wysokości równej sile odpalenia.
4. **Agregacja.** Przycięte zbiory ze wszystkich reguł łączymy operatorem maksimum.
5. **Wyostrzanie.** Z połączonego kształtu liczymy środek ciężkości. To jest rekomendacja.

Przykładowe reguły:

1. JEŻELI RSI jest wyprzedany I trend jest wzrostowy I zmienność jest niska TO kup.
2. JEŻELI RSI jest wykupiony I trend jest spadkowy TO sprzedaj.
3. JEŻELI trend jest wzrostowy I zmienność jest wysoka TO trzymaj.
4. JEŻELI RSI jest neutralny I trend jest boczny TO trzymaj.

Trzy wejścia po trzy zbiory dają maksymalnie 27 reguł. W praktyce wystarczy 15–20, zapisanych w tabeli relacji.

Kroki budowy:

1. Zdefiniować trzy wejścia i wyjście jako zmienne lingwistyczne: nazwa, zakres, jednostka.
2. Dla każdej zmiennej wybrać 3 zbiory rozmyte: trapezy na skrajach, trójkąty w środku.
3. Ustawić parametry funkcji na podstawie histogramów danych i znanych progów, np. RSI 30 i 70.
4. Zapisać reguły w tabeli relacji.
5. Sprawdzić, czy każda kombinacja wejść odpala co najmniej jedną regułę i czy reguły sobie nie przeczą.
6. Wybrać operatory: AND = minimum, implikacja = minimum, agregacja = maksimum, defuzyfikacja = środek ciężkości.
7. Przetestować scenariusze skrajne i typowe, obejrzeć powierzchnie 3D.
8. Poprawić zbiory lub reguły tam, gdzie wynik kłóci się z intuicją, i zanotować, co zmieniono i z jakim efektem.

## Blok ANFIS

ANFIS to system rozmyty typu Sugeno zapisany jako sieć neuronowa. Wynikiem reguły jest wzór liniowy,
a zbiory i współczynniki dobiera algorytm uczenia.

Pięć warstw: rozmywanie, siła reguł (iloczyn), normalizacja, konkluzje liniowe, suma.

Uczenie hybrydowe, dwa przebiegi w każdej epoce:

- **W przód:** funkcje przynależności zamrożone, współczynniki wzorów wyznacza metoda najmniejszych kwadratów.
- **Wstecz:** współczynniki zamrożone, błąd przesuwa parametry funkcji przynależności metodą gradientową.

Kroki budowy:

1. Pobrać świece dzienne i policzyć zmienność oraz wolumen względny dla każdego dnia.
2. Zbudować tabelę uczącą: zakres dnia dziś, średnia zakresu z 14 dni, wolumen względny, cel = zakres następnego dnia.
   Celem jest zakres pojedynczego dnia, a nie średnia z 14 dni, bo średnia zmienia się tak wolno, że prognoza
   „jutro tak jak dziś” byłaby prawie bezbłędna i ANFIS nic by nie wnosił.
3. Usunąć wiersze z brakami i sprawdzić wartości odstające.
4. Podzielić dane chronologicznie, bez losowania: np. 70% uczenie, 15% walidacja, 15% test.
5. Utworzyć początkowy system: 3 wejścia po 2 zbiory, podział siatkowy (8 reguł, 44 parametry przy funkcjach Gaussa).
6. Uczyć przez kilkadziesiąt epok, śledząc błąd uczący i walidacyjny.
7. Wybrać model z epoki o najmniejszym błędzie walidacyjnym.
8. Policzyć RMSE na danych testowych i porównać z prognozami naiwnymi: „jutro tak jak dziś” (RMSE 2,19)
   i „jutro tak jak średnio przez 14 dni” (RMSE 1,98).
9. Pokazać funkcje przynależności przed uczeniem i po nim oraz powierzchnię 3D.
10. Podłączyć wyjście ANFIS jako trzecie wejście systemu Mamdani. Zrobione 1 grudnia 2026: symulacja na historii
    i rekomendacja na dziś liczą się w układzie hybrydowym (`demo_hybryda.m`).

## Analiza do pokazania (punkt 3.4 wytycznych)

- Scenariusze z historii: hossa, krach, rynek boczny, z wejściami, wyjściem i oczekiwanym zachowaniem.
- Powierzchnie 3D systemu Mamdani i wyuczonego ANFIS.
- Wykres błędu uczącego i walidacyjnego w kolejnych epokach.
- Prognoza zmienności na tle rzeczywistej na danych testowych, z RMSE modelu i naiwnej prognozy.
- Porównanie rekomendacji z blokiem ANFIS i bez niego (Mamdani dostaje wtedy dzisiejszą zmienność).

## Ryzyka

- **Niestacjonarność:** cena wychodzi poza zakres danych uczących, dlatego wejścia są względne, a ANFIS przewiduje zmienność, nie cenę.
- **Błądzenie losowe:** kierunku ceny nie da się wiarygodnie przewidzieć, dlatego celem ANFIS jest zmienność.
- **Przeuczenie:** mało wejść i zbiorów w ANFIS, podział chronologiczny, wybór modelu po błędzie walidacyjnym.
- System jest wsparciem decyzji, a nie gwarancją zysku. To trafia do wniosków jako ograniczenie.

## Wyniki pierwszego uruchomienia (30 listopada 2026)

- Mamdani: 6 z 6 scenariuszy zgodnych z oczekiwaniem; na historii „kup” 16% dni, „trzymaj” 69%, „sprzedaj” 15%.
- ANFIS: RMSE na teście 1,86 (prognozy naiwne 2,19 i 1,98; regresja liniowa 1,84).
- Najlepsza epoka uczenia to pierwsza: dalsze uczenie nie poprawia modelu.
- Prognoza ANFIS zmienia rekomendację średnio o 1,3 punktu, czyli prawie wcale.

## Wyniki układu hybrydowego (1 grudnia 2026)

Po strojeniu reguły (`docs/STROJENIE.md`) i podłączeniu ANFIS do Mamdaniego (`demo_hybryda.m`):

- Cała historia (2476 dni): „kup” 21% dni, „trzymaj” 77%, „sprzedaj” 2%. Sam Mamdani z dzisiejszą zmiennością:
  20%, 76%, 4%. W latach 2020–2024 ANFIS liczy prognozę na danych, na których się uczył.
- Okres testowy (372 dni, ANFIS ich nie widział): układ hybrydowy 13% / 87% / 0%, sam Mamdani 11% / 88% / 1%.
  Średnia różnica rekomendacji 1,5 punktu, różnica powyżej 20 punktów w 8 dniach, inna decyzja w 10 dniach.
- Czy rady się opłacają (okres testowy, start 100, bez prowizji; po „kup” wchodzimy w BTC, po „sprzedaj”
  wychodzimy): układ hybrydowy 62,1, sam Mamdani 61,7, „kup na początku i trzymaj” 70,1. Po sygnale „kup” cena
  zmieniała się w 30 dni średnio o −5,3% (41 sygnałów), a przeciętnie o −1,4%. Rekomendacje nie dają przewagi nad
  pasywnym trzymaniem, co trafia do wniosków jako ograniczenie.

Wnioski do strojenia: sprawdzić inne ustawienia uczenia ANFIS i zawęzić zbiory zmiennej „zmienność”
w systemie Mamdani, żeby prognoza miała realny wpływ na decyzję. Każdą próbę zapisać w `docs/STROJENIE.md`.

## Otwarte decyzje zespołu

- [x] Narzędzie: Python liczy wskaźniki ze świec (`python/policz_wskazniki.py`, zapisuje
      `data/wskazniki_1d.csv`), a MATLAB z Fuzzy Logic Toolbox buduje system Mamdani, uczy ANFIS
      i rysuje wykresy (kod w `matlab/`). Decyzja z 1 grudnia 2026; wcześniej wszystko było w MATLAB-ie.
      Wytyczne (3.3) pozwalają na MATLAB lub wybrany język, więc podział na dwa narzędzia jest dozwolony.
- [ ] Zakres zmiennej „trend”: w danych wychodzi poza ±30% w 110 z 2476 dni (skrajnie od −48% do +75%).
      Zostawić przycinanie do ±30% czy poszerzyć zakres?
- [ ] Potwierdzić u prowadzącej, że układ z dwoma blokami (ANFIS + Mamdani) jest w porządku.
- [ ] Wyjście jako rekomendacja (−100 do +100) czy wielkość pozycji (0–100% kapitału)?
- [x] Interwał i okres danych: świece dzienne od 1 stycznia 2020 (plik `data/btcusdt_1d.csv`).
- [ ] Podział na część uczącą, walidacyjną i testową (propozycja: 70/15/15, chronologicznie).
- [ ] Podział pracy między trzy osoby.

## Co trzeba oddać (punkt 5 wytycznych)

1. Prezentacja PPTX, 9–15 slajdów, maksymalnie 10 minut, z demo.
2. Komplet plików źródłowych.
3. Dane lub odnośniki do źródeł.
4. README z instrukcją uruchomienia.
