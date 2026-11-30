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
