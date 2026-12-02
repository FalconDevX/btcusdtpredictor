# btcusdtpredictor

Rozmyty system wspomagania decyzji inwestycyjnej dla pary BTC/USDT. Projekt zaliczeniowy z przedmiotu
„Inżynieria wiedzy i systemy ekspertowe” (Projekt FIS, AGH, rok 2026/2027).

System składa się z dwóch bloków:

- **ANFIS** przewiduje zmienność rynku na kolejny dzień na podstawie danych historycznych.
- **Mamdani** łączy tę prognozę z RSI i trendem i zwraca rekomendację od −100 (sprzedaj) do +100 (kup).

## Dokumenty

- [Plan projektu](docs/PLAN.md) — temat, zmienne, oba bloki, kroki budowy i otwarte decyzje.
- [Wytyczne prowadzącej](requirements/Wytyczne_projekt_FIS_2026-2027.pdf) — wymagania i kryteria oceny.
- [Instrukcje dla Claude](CLAUDE.md) — zasady pracy dla asystentów AI używanych przez zespół.

## Dane

- `data/btcusdt_1d.csv` — dzienne świece BTC/USDT od 1 stycznia 2020, pobrane z publicznego API Binance
  (`https://api.binance.com/api/v3/klines`, bez klucza API). Daty to początek świecy w czasie UTC.
- `data/pobierz_swiece.mjs` — skrypt, który pobiera dane od nowa i nadpisuje plik CSV.

Odświeżenie danych (wymaga Node 18 lub nowszego):

```
node data/pobierz_swiece.mjs
python python/policz_wskazniki.py
```

- `data/wskazniki_1d.csv` — wskaźniki policzone ze świec przez `python/policz_wskazniki.py`
  (od 19 lutego 2020, bo średnia z 50 dni potrzebuje pełnego okna).

## Podgląd danych

W folderze `web/` jest aplikacja Next.js, która pokazuje pobrane dane: wykres ceny i wolumenu, wybór okresu,
proponowany podział na część uczącą, walidacyjną i testową oraz kontrolę braków w pliku.

```
cd web
npm install
npm run dev
```

Potem otwórz http://localhost:3000.

Wersja online: https://btcusdtpredictor.vercel.app. Vercel buduje ją automatycznie z folderu `web/`
po każdym wypchnięciu zmian na gałąź `main`. Pokazuje dane z pliku CSV w repo, więc żeby je odświeżyć,
trzeba uruchomić skrypt pobierający i wypchnąć nowy plik.

## Uruchomienie systemu rozmytego

Potrzebne są dwa narzędzia:

- Python 3 (wystarczy biblioteka standardowa) liczy wskaźniki ze świec,
- MATLAB z dodatkiem Fuzzy Logic Toolbox (projekt powstaje w wersji R2026b) buduje system Mamdani,
  uczy ANFIS i rysuje wykresy.

1. Z głównego folderu repo uruchom `python python/policz_wskazniki.py`. Skrypt czyta
   `data/btcusdt_1d.csv` i zapisuje RSI, trend, zmienność, zakres dnia i wolumen względny do
   `data/wskazniki_1d.csv`. Gotowy plik jest w repo, więc ten krok jest potrzebny dopiero po
   pobraniu nowych świec.
2. Otwórz w MATLAB-ie folder `matlab/`.
3. Wpisz w oknie poleceń `demo_mamdani`.
4. Wpisz `demo_anfis`.
5. Wpisz `demo_hybryda`.

`demo_mamdani` buduje system Mamdani, wypisuje tabelę scenariuszy i rysuje funkcje przynależności oraz
powierzchnie wnioskowania. System zapisuje w pliku `matlab/rekomendacja_btc.fis`, który można otworzyć
w aplikacji Fuzzy Logic Designer.

`demo_anfis` uczy blok ANFIS (prognoza jutrzejszej zmienności), porównuje go z prognozami naiwnymi
i zapisuje wyuczony system do `matlab/zmiennosc_anfis.fis`.

`demo_hybryda` uruchamia cały system: dla każdego dnia ANFIS przewiduje zmienność na jutro, a Mamdani
dostaje tę prognozę razem z RSI i trendem i zwraca rekomendację (funkcja `rekomendacja_hybrydowa.m`).
Skrypt rysuje symulację na danych historycznych, porównuje układ z samym Mamdanim na okresie testowym,
sprawdza, czy słuchanie rekomendacji opłaciłoby się w porównaniu z „kup i trzymaj”, i wypisuje rekomendację
dla ostatniego dnia w danych. Potrzebuje pliku `zmiennosc_anfis.fis`, więc
uruchamia się go po `demo_anfis`.

Wszystkie wykresy trafiają do `matlab/wykresy/`. Dodatkowo `rysuj_dzwony` rysuje zbiory rozmyte ANFIS
(krzywe Gaussa) z odczytem przynależności dla ostatniego dnia danych testowych.

Każdy wykres zapisuje się dwa razy: jako obrazek `.png` na slajdy i jako plik `.fig`, który można
otworzyć w MATLAB-ie i oglądać dalej. Okna otwarte przez skrypty zostają interaktywne: kółko myszy
przybliża, przeciąganie przesuwa wykres, a na powierzchniach 3D przeciąganie obraca widok. Wykresy
zapisane wcześniej otwiera `pokaz_wykresy` (wszystkie) albo np. `pokaz_wykresy powierzchnie` lub
`pokaz_wykresy anfis_*` (wybrane). Działa to także po uruchomieniu skryptów przez `matlab -batch`.

## Prezentacja

Plik `prezentacja/Prezentacja_FIS_BTCUSDT.pptx` powstaje ze skryptu (wymaga Pythona z bibliotekami
`python-pptx`, `Pillow` i `matplotlib`):

```
python prezentacja/generuj_grafiki.py
python prezentacja/zbuduj_prezentacje.py
```

`python prezentacja/generuj_wzory.py` rysuje wzory wskaźników z ułamkami (`prezentacja/grafiki/wzory/`)
czcionką Montserrat, której plik leży w `prezentacja/fonty/` (licencja SIL OFL).
`python prezentacja/generuj_przyklady_wskaznikow.py` rysuje po jednym wykresie na wskaźnik z przykładem
jego działania na prawdziwych danych (`prezentacja/grafiki/wskazniki/`).

Z opcją `--pokaz` (np. `python prezentacja/generuj_przyklady_wskaznikow.py --pokaz`) skrypty
`generuj_grafiki.py` i `generuj_przyklady_wskaznikow.py` zapisują obrazki jak zwykle, a potem otwierają
wykresy w oknach, w których można je przybliżać i przesuwać.

## Zastrzeżenie

To projekt edukacyjny. System nie jest poradą inwestycyjną.
