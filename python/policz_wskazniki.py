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

BRAK = math.nan


def wczytaj_swiece(plik):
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
    wynik = []
    for i in range(len(wartosci)):
        if i < okno - 1:
            wynik.append(BRAK)
        else:
            ostatnie = wartosci[i - okno + 1 : i + 1]
            wynik.append(sum(ostatnie) / okno)
    return wynik


def policz_rsi(cena, okno):
    n = len(cena)

    wzrost = [0.0] * n
    spadek = [0.0] * n
    for i in range(1, n):
        zmiana = cena[i] - cena[i - 1]
        wzrost[i] = max(zmiana, 0.0)
        spadek[i] = max(-zmiana, 0.0)

    sr_wzrost = [BRAK] * n
    sr_spadek = [BRAK] * n

    sr_wzrost[okno] = sum(wzrost[1 : okno + 1]) / okno
    sr_spadek[okno] = sum(spadek[1 : okno + 1]) / okno

    for i in range(okno + 1, n):
        sr_wzrost[i] = (sr_wzrost[i - 1] * (okno - 1) + wzrost[i]) / okno
        sr_spadek[i] = (sr_spadek[i - 1] * (okno - 1) + spadek[i]) / okno

    rsi = [BRAK] * n
    for i in range(okno, n):
        if sr_spadek[i] == 0:
            rsi[i] = 100.0
        else:
            rsi[i] = 100 - 100 / (1 + sr_wzrost[i] / sr_spadek[i])
    return rsi


def policz_wskazniki():
    daty, cena, najwyzsza, najnizsza, wolumen = wczytaj_swiece(PLIK_SWIEC)
    n = len(cena)

    rsi = policz_rsi(cena, OKNO_RSI)

    srednia50 = srednia_kroczaca(cena, OKNO_TRENDU)
    trend = [(cena[i] / srednia50[i] - 1) * 100 for i in range(n)]

    zakres = []
    for i in range(n):
        wczoraj = cena[i - 1] if i > 0 else cena[0]
        zakres.append(max(najwyzsza[i] - najnizsza[i],
                          abs(najwyzsza[i] - wczoraj),
                          abs(najnizsza[i] - wczoraj)))
    atr = srednia_kroczaca(zakres, OKNO_ATR)
    zmiennosc = [atr[i] / cena[i] * 100 for i in range(n)]
    zakres_dnia = [zakres[i] / cena[i] * 100 for i in range(n)]

    sredni_wolumen = srednia_kroczaca(wolumen, OKNO_WOLUMENU)
    wolumen_wzgl = [wolumen[i] / sredni_wolumen[i] for i in range(n)]

    with open(PLIK_WYNIKU, "w", newline="", encoding="utf-8") as f:
        zapis = csv.writer(f)
        zapis.writerow(["data", "zamkniecie", "rsi", "trend", "zmiennosc", "zakresDnia", "wolumenWzgl"])
        for i in range(OKNO_TRENDU - 1, n):
            zapis.writerow([daty[i], repr(cena[i]), repr(rsi[i]), repr(trend[i]),
                            repr(zmiennosc[i]), repr(zakres_dnia[i]), repr(wolumen_wzgl[i])])

    print(f"Zapisano {n - OKNO_TRENDU + 1} dni do {PLIK_WYNIKU}")


if __name__ == "__main__":
    policz_wskazniki()

