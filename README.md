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
```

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

Kod bloków ANFIS i Mamdani jeszcze nie istnieje. Ta sekcja zostanie uzupełniona o wymagane środowisko,
biblioteki i kolejność uruchomienia, gdy zespół wybierze narzędzie (MATLAB lub Python).

## Zastrzeżenie

To projekt edukacyjny. System nie jest poradą inwestycyjną.
