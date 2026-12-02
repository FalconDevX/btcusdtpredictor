# Instrukcje dla Claude

To repo zespołowego projektu zaliczeniowego (3 osoby) z przedmiotu „Inżynieria wiedzy i systemy ekspertowe”:
rozmyty system wspomagania decyzji dla BTC/USDT, zbudowany jako hybryda ANFIS + Mamdani.

## Zanim cokolwiek zrobisz

1. Przeczytaj `docs/PLAN.md`. To ustalony plan projektu: temat, zmienne, oba bloki i kroki budowy.
2. Przeczytaj `requirements/Wytyczne_projekt_FIS_2026-2027.pdf`. To wymagania prowadzącej i kryteria oceny.
3. Sprawdź `git log` i aktualny stan plików, żeby nie robić czegoś, co już jest zrobione.

## Zasady pracy

- **Wytyczne są nadrzędne.** Każda zmiana ma dać się przypisać do punktu z sekcji 3 wytycznych. Jeśli plan
  i wytyczne się rozjeżdżają, powiedz o tym, zamiast po cichu wybierać.
- **Zespół musi wszystko rozumieć.** Każda osoba może dostać pytanie o dowolny element. Pisz prosty,
  czytelny kod i tłumacz decyzje prostymi słowami. Żadnych sztuczek, których nie da się wyjaśnić na obronie.
- **Nie rozstrzygaj otwartych decyzji sam.** Lista jest na końcu `docs/PLAN.md` (m.in. MATLAB czy Python).
  Zapytaj osobę, z którą pracujesz, a po decyzji odhacz ją w planie.
- **Nie zmieniaj ustaleń po cichu.** Zmiana zmiennych, zakresów, zbiorów, reguł albo architektury wymaga
  aktualizacji `docs/PLAN.md` w tym samym commicie.
- **Notuj strojenie.** Wytyczne (3.4) wymagają pokazania, co zmieniono i z jakim efektem. Każdą zmianę
  zbiorów, reguł lub uczenia dopisz do `docs/STROJENIE.md` (utwórz przy pierwszym wpisie): co, dlaczego, efekt.
- **Nie wymyślaj wyników.** Liczby, wykresy i wnioski muszą pochodzić z uruchomionego kodu. Parametry
  w planie oznaczone jako przykładowe trzeba zweryfikować na danych.
- **Dane muszą być odtwarzalne.** Skrypt pobierający świece z Binance i wynikowy CSV trzymamy w repo,
  ze wskazaniem źródła i zakresu dat.
- **Projekt musi się uruchamiać.** Po każdej zmianie sprawdź, że całość działa od zera według README,
  i aktualizuj README, gdy zmienia się sposób uruchomienia.
- **Bez komentarzy w kodzie.** Kod nie ma komentarzy (decyzja zespołu z 2 grudnia 2026). Wyjaśnienia
  trafiają do README, `docs/` i prezentacji. Wyjątkiem są dyrektywy narzędzi, np. `eslint-disable`.
- **Język:** dokumentacja i komunikaty commitów po polsku.
- **Git:** pracuj na gałęziach i commituj małymi krokami. Nie nadpisuj historii na `main`.
  Repo jest publiczne, więc nie commituj kluczy API ani danych osobowych.

## Struktura repo

- `requirements/` — wytyczne i szablon prezentacji od prowadzącej. Nie edytuj.
- `docs/PLAN.md` — plan projektu i otwarte decyzje.
- `README.md` — instrukcja uruchomienia (wymagana do oddania).
- `data/` — plik `btcusdt_1d.csv` (świece dzienne od 2020-01-01) i skrypt `pobierz_swiece.mjs`, który go odtwarza.
- `web/` — aplikacja Next.js z podglądem danych (Tailwind, wykresy rysowane ręcznie w SVG). To narzędzie
  pomocnicze, nie część systemu rozmytego. Zanim zmienisz tam kod, przeczytaj `web/AGENTS.md`:
  ta wersja Next.js różni się od starszych.

- `python/` — `policz_wskazniki.py` liczy wskaźniki ze świec i zapisuje `data/wskazniki_1d.csv`.
  Tylko biblioteka standardowa Pythona.
- `matlab/` — system rozmyty: Mamdani, uczenie ANFIS i wykresy w MATLAB-ie z Fuzzy Logic Toolbox.
  Wskaźniki wczytuje z pliku policzonego w Pythonie. Szczegóły niżej.

- `prezentacja/` — prezentacja na szablonie prowadzącej. `zbuduj_prezentacje.py` tworzy plik
  `Prezentacja_FIS_BTCUSDT.pptx` (15 slajdów i 6 w dodatku na pytania), a `generuj_grafiki.py` rysuje schemat architektury,
  tabele reguł i wykres błędów. Liczby na slajdach są wpisane w skrypcie: po każdym strojeniu systemu
  trzeba je poprawić i zbudować prezentację ponownie. Na slajdach zostały do uzupełnienia nazwiska
  i podział pracy.

## System rozmyty w MATLAB-ie

Cały kod systemu rozmytego leży w jednym folderze `matlab/`, żeby dało się go uruchomić bez ustawiania ścieżek.

| Plik | Co robi |
| --- | --- |
| `policz_wskazniki.m` | Wczytuje `data/wskazniki_1d.csv` (RSI, trend, zmienność, zakres dnia, wolumen względny), policzony przez `python/policz_wskazniki.py`. |
| `zbuduj_mamdani.m` | Tworzy system Mamdani: 3 wejścia, 1 wyjście, 27 reguł zapisanych jako tabela relacji. |
| `demo_mamdani.m` | Buduje system, liczy scenariusze, rysuje funkcje przynależności i powierzchnie. |
| `przygotuj_dane_anfis.m` | Buduje tabelę uczącą (3 wejścia, cel = jutrzejszy zakres dnia) i dzieli ją chronologicznie 70/15/15. |
| `zbuduj_anfis.m` | Tworzy system początkowy (`genfis`, 8 reguł) i uczy go (`anfis`, uczenie hybrydowe z walidacją). |
| `demo_anfis.m` | Uczy ANFIS, rysuje przebieg uczenia i prognozę, porównuje z prognozami naiwnymi, zapisuje `zmiennosc_anfis.fis`. |
| `rekomendacja_hybrydowa.m` | Układ hybrydowy: ANFIS przewiduje zmienność na jutro, Mamdani dostaje ją z RSI i trendem i zwraca rekomendację. |
| `demo_hybryda.m` | Cały system: symulacja na historii, porównanie z samym Mamdanim na okresie testowym, rekomendacja dla ostatniego dnia. |
| `rysuj_dzwony.m` | Rysuje zbiory ANFIS (krzywe Gaussa) z odczytem przynależności dla ostatniego dnia testowego. |
| `zapisz_wykres.m` | Nadaje wykresowi styl prezentacji, zapisuje go jako `.png` i `.fig` i włącza przybliżanie oraz obracanie. |
| `wlacz_interakcje.m` | Włącza w oknie przybliżanie i przesuwanie, a na wykresach 3D obracanie myszą. |
| `pokaz_wykresy.m` | Otwiera zapisane pliki `.fig` z `wykresy/` (wszystkie albo według wzorca, np. `pokaz_wykresy anfis_*`). |

Stan na 1 grudnia 2026 (wszystkie skrypty uruchomione w MATLAB-ie R2026b z Fuzzy Logic Toolbox):

- Oba bloki działają. Wykonane strojenie i sprawdzone ustawienia są opisane w `docs/STROJENIE.md`.
- **Mamdani:** wszystkie 6 scenariuszy z `demo_mamdani` daje oczekiwany odczyt.
- **Układ hybrydowy** (`demo_hybryda`, od 1 grudnia 2026 to główny przebieg): Mamdani dostaje prognozę
  zmienności z ANFIS. Na całej historii „kup” 21% dni, „trzymaj” 77%, „sprzedaj” 2% (sam Mamdani: 20/76/4).
- **Rady systemu się nie opłacają:** na okresie testowym słuchanie układu daje 62,1 ze 100, a „kup i trzymaj”
  70,1 (`demo_hybryda`, sekcja 6, wykres `ocena_strategii.png`). Prezentacja mówi o tym wprost.
- **ANFIS:** błąd RMSE na danych testowych 1,86 punktu procentowego. To lepiej niż prognozy naiwne
  („jutro = dziś” 2,19; „jutro = średnia z 14 dni” 1,98), ale minimalnie gorzej niż zwykła regresja
  liniowa (1,84).
- **Uczenie prawie nic nie zmienia:** najlepsza jest epoka 1, błąd uczący stoi w miejscu, a walidacyjny
  powoli rośnie. Model jest w praktyce dopasowaniem z pierwszego kroku (najmniejsze kwadraty).
  To jest główny temat do strojenia: liczba zbiorów, krok uczenia, inne wejścia.
- **Hybryda prawie nie zmienia rekomendacji:** średnia różnica między wersją z ANFIS i bez niego to
  1,5 punktu, a różnica powyżej 20 punktów wystąpiła w 8 z 372 dni testowych (inna decyzja w 10 dniach). Zbiory zmiennej
  „zmiennosc” są szerokie, więc prognoza zwykle wpada w ten sam zbiór co dzisiejsza średnia.
- Wykresy z ostatniego uruchomienia są w `matlab/wykresy/`, a systemy w plikach `.fis` w folderze `matlab/`.

Zasady dla tego folderu:

- Wymagany jest MATLAB z Fuzzy Logic Toolbox. Uruchamianie z wiersza poleceń:
  `matlab -batch "demo_mamdani"` z folderu `matlab/`.
- Bazę wiedzy zmieniaj tylko w tabeli relacji w `zbuduj_mamdani.m`. Lista reguł generuje się z niej sama,
  więc tabela na slajdzie i reguły w systemie zawsze są zgodne.
- Nazwy zmiennych i zbiorów rozmytych są po polsku bez znaków diakrytycznych (np. `zmiennosc`, `wzrostowy`),
  bo pojawiają się na wykresach wklejanych do polskiej prezentacji.
- Każdą zmianę zbiorów lub reguł zapisz w `docs/STROJENIE.md` i uruchom ponownie `demo_mamdani`,
  żeby sprawdzić, czy scenariusze nadal dają oczekiwany wynik.
- Pisz prosty kod: pętle i jawne wzory zamiast skrótów, których nie da się wytłumaczyć na obronie.
- Kolejność uruchamiania: po zmianie świec lub wzorów wskaźników najpierw `python python/policz_wskazniki.py`
  z głównego folderu repo, potem `demo_mamdani`, `demo_anfis`, a na końcu `demo_hybryda` (czyta
  `zmiennosc_anfis.fis` zapisany przez `demo_anfis` i liczy rekomendacje całego układu).
- Podział danych jest chronologiczny. Nie zmieniaj go na losowy: model uczyłby się wtedy na przyszłości.

## Co jest do zrobienia

Kolejność pracy wynika z `docs/PLAN.md`:

1. Rozstrzygnąć otwarte decyzje.
2. Pobrać dane i policzyć wskaźniki.
3. Zbudować i wyuczyć blok ANFIS.
4. Zbudować blok Mamdani i połączyć go z ANFIS.
5. Przygotować scenariusze, wykresy i porównania.
6. Przygotować prezentację na szablonie i demo.
