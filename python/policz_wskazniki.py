"""Liczy wskazniki ze swiec dziennych BTC/USDT i zapisuje je do pliku CSV.

Wejscie:  data/btcusdt_1d.csv   (swiece dzienne z Binance)
Wyjscie:  data/wskazniki_1d.csv (jeden wiersz na dzien)

Kolumny wyniku:
    data        - dzien swiecy (UTC)
    zamkniecie  - cena zamkniecia [USDT]
    rsi         - RSI z 14 dni [punkty, 0-100]
    trend       - odleglosc ceny od sredniej z 50 dni [%]
    zmiennosc   - ATR z 14 dni podzielony przez cene [%]
    zakresDnia  - prawdziwy zakres jednego dnia podzielony przez cene [%]
    wolumenWzgl - wolumen podzielony przez srednia z 20 dni [krotnosc]

Pierwsze 49 dni jest pomijane, bo srednia z 50 dni nie ma tam jeszcze pelnego okna danych.
Plik wynikowy wczytuje MATLAB (matlab/policz_wskazniki.m), ktory buduje i uczy system rozmyty.

Uruchomienie z glownego folderu repo:
    python python/policz_wskazniki.py

Skrypt uzywa tylko biblioteki standardowej Pythona.
"""

import csv
import math
from pathlib import Path

FOLDER_REPO = Path(__file__).resolve().parent.parent
PLIK_SWIEC = FOLDER_REPO / "data" / "btcusdt_1d.csv"
PLIK_WYNIKU = FOLDER_REPO / "data" / "wskazniki_1d.csv"

OKNO_RSI = 14
OKNO_ATR = 14
OKNO_TRENDU = 50
OKNO_WOLUMENU = 20

BRAK = math.nan  # wartosc dla dni, w ktorych okno nie ma jeszcze pelnych danych


def wczytaj_swiece(plik):
    """Zwraca listy: daty, ceny zamkniecia, maksima, minima i wolumeny."""
    daty, zamkniecie, najwyzsza, najnizsza, wolumen = [], [], [], [], []
    with open(plik, newline="", encoding="utf-8") as f:
        for wiersz in csv.DictReader(f):
            daty.append(wiersz["data"])
            zamkniecie.append(float(wiersz["zamkniecie"]))
            najwyzsza.append(float(wiersz["max"]))
            najnizsza.append(float(wiersz["min"]))
            wolumen.append(float(wiersz["wolumen_btc"]))
    return daty, zamkniecie, najwyzsza, najnizsza, wolumen


def srednia_kroczaca(wartosci, okno):
    """Srednia z ostatnich `okno` dni, liczac z dniem biezacym.

    Dopoki nie ma pelnego okna danych, zwraca BRAK.
    """
    wynik = []
    for i in range(len(wartosci)):
        if i < okno - 1:
            wynik.append(BRAK)
        else:
            ostatnie = wartosci[i - okno + 1 : i + 1]
            wynik.append(sum(ostatnie) / okno)
    return wynik


def policz_rsi(cena, okno):
    """RSI z wygladzaniem Wildera.

    RSI porownuje srednia wielkosc dziennych wzrostow ze srednia wielkoscia dziennych spadkow.
    Ponizej 30 rynek uznaje sie za wyprzedany, powyzej 70 za wykupiony.
    """
    n = len(cena)

    # Zmiana ceny wzgledem poprzedniego dnia, rozdzielona na wzrosty i spadki.
    wzrost = [0.0] * n
    spadek = [0.0] * n
    for i in range(1, n):
        zmiana = cena[i] - cena[i - 1]
        wzrost[i] = max(zmiana, 0.0)
        spadek[i] = max(-zmiana, 0.0)

    sr_wzrost = [BRAK] * n
    sr_spadek = [BRAK] * n

    # Pierwsza srednia to zwykla srednia z pierwszych `okno` zmian (dni 1..okno).
    sr_wzrost[okno] = sum(wzrost[1 : okno + 1]) / okno
    sr_spadek[okno] = sum(spadek[1 : okno + 1]) / okno

    # Kolejne srednie: 13/14 poprzedniej sredniej plus 1/14 dzisiejszej wartosci.
    for i in range(okno + 1, n):
        sr_wzrost[i] = (sr_wzrost[i - 1] * (okno - 1) + wzrost[i]) / okno
        sr_spadek[i] = (sr_spadek[i - 1] * (okno - 1) + spadek[i]) / okno

    rsi = [BRAK] * n
    for i in range(okno, n):
        if sr_spadek[i] == 0:
            rsi[i] = 100.0  # same wzrosty: RSI osiaga maksimum
        else:
            rsi[i] = 100 - 100 / (1 + sr_wzrost[i] / sr_spadek[i])
    return rsi


def policz_wskazniki():
    daty, cena, najwyzsza, najnizsza, wolumen = wczytaj_swiece(PLIK_SWIEC)
    n = len(cena)

    # --- RSI ------------------------------------------------------------------
    rsi = policz_rsi(cena, OKNO_RSI)

    # --- Trend: odleglosc ceny od sredniej kroczacej z 50 dni ------------------
    srednia50 = srednia_kroczaca(cena, OKNO_TRENDU)
    trend = [(cena[i] / srednia50[i] - 1) * 100 for i in range(n)]

    # --- Zmiennosc: ATR / cena ---------------------------------------------------
    # Prawdziwy zakres dnia (true range) uwzglednia tez luke wzgledem wczorajszego
    # zamkniecia. ATR to jego srednia z 14 dni.
    zakres = []
    for i in range(n):
        wczoraj = cena[i - 1] if i > 0 else cena[0]
        zakres.append(max(najwyzsza[i] - najnizsza[i],
                          abs(najwyzsza[i] - wczoraj),
                          abs(najnizsza[i] - wczoraj)))
    atr = srednia_kroczaca(zakres, OKNO_ATR)
    zmiennosc = [atr[i] / cena[i] * 100 for i in range(n)]
    zakres_dnia = [zakres[i] / cena[i] * 100 for i in range(n)]  # to samo dla jednego dnia

    # --- Wolumen wzgledny ----------------------------------------------------------
    sredni_wolumen = srednia_kroczaca(wolumen, OKNO_WOLUMENU)
    wolumen_wzgl = [wolumen[i] / sredni_wolumen[i] for i in range(n)]

    # Zapis od dnia, w ktorym srednia z 50 dni ma pelne okno.
    with open(PLIK_WYNIKU, "w", newline="", encoding="utf-8") as f:
        zapis = csv.writer(f)
        zapis.writerow(["data", "zamkniecie", "rsi", "trend", "zmiennosc", "zakresDnia", "wolumenWzgl"])
        for i in range(OKNO_TRENDU - 1, n):
            zapis.writerow([daty[i], repr(cena[i]), repr(rsi[i]), repr(trend[i]),
                            repr(zmiennosc[i]), repr(zakres_dnia[i]), repr(wolumen_wzgl[i])])

    print(f"Zapisano {n - OKNO_TRENDU + 1} dni do {PLIK_WYNIKU}")


if __name__ == "__main__":
    policz_wskazniki()
