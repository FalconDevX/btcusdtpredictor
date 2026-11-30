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
- **Język:** dokumentacja, komentarze i komunikaty commitów po polsku.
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

- `matlab/` — system rozmyty. Zespół wybrał MATLAB z Fuzzy Logic Toolbox. Szczegóły niżej.

Prezentacja (PPTX) dojdzie później, w folderze `prezentacja/`.

## System rozmyty w MATLAB-ie

Cały kod systemu rozmytego leży w jednym folderze `matlab/`, żeby dało się go uruchomić bez ustawiania ścieżek.

| Plik | Co robi |
| --- | --- |
| `policz_wskazniki.m` | Wczytuje `data/btcusdt_1d.csv` i liczy RSI, trend, zmienność i wolumen względny. |
| `zbuduj_mamdani.m` | Tworzy system Mamdani: 3 wejścia, 1 wyjście, 27 reguł zapisanych jako tabela relacji. |
| `demo_mamdani.m` | Buduje system, liczy scenariusze, rysuje funkcje przynależności, powierzchnie i symulację w czasie. |

Stan na dziś:

- Blok Mamdani to **szkic**. Parametry funkcji przynależności i tabela reguł są propozycją wyjściową.
- `policz_wskazniki.m` jest uruchomiony i sprawdzony na danych (2476 dni, bez pustych wartości).
- `zbuduj_mamdani.m` i `demo_mamdani.m` **nie były jeszcze uruchomione**, bo na komputerze, na którym powstały,
  nie było zainstalowanego Fuzzy Logic Toolbox. Pierwsze uruchomienie może wymagać poprawek.
- Bloku ANFIS jeszcze nie ma. Do czasu jego powstania wejście „zmienność” dostaje dzisiejszą zmienność.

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
- Blok ANFIS dodaj jako osobne pliki w tym samym folderze (`zbuduj_anfis.m`, `demo_anfis.m`) i podłącz jego
  wyjście jako wejście „zmienność” systemu Mamdani.

## Co jest do zrobienia

Kolejność pracy wynika z `docs/PLAN.md`:

1. Rozstrzygnąć otwarte decyzje.
2. Pobrać dane i policzyć wskaźniki.
3. Zbudować i wyuczyć blok ANFIS.
4. Zbudować blok Mamdani i połączyć go z ANFIS.
5. Przygotować scenariusze, wykresy i porównania.
6. Przygotować prezentację na szablonie i demo.
