"""Rysuje po jednym wykresie na wskaznik: jak dziala na prawdziwych danych BTC/USDT.

Wykresy trafiaja do prezentacja/grafiki/wskazniki/ i sa wstawiane na slajdy "jeden wskaznik
na slajd" w Google Slides. Kolory i czcionka (Montserrat) pasuja do ciemnych slajdow.

Dane: data/btcusdt_1d.csv (swiece) i data/wskazniki_1d.csv (wskazniki z python/policz_wskazniki.py).
Okresy wybralismy tak, zeby bylo dobrze widac, co pokazuje dany wskaznik.

Uruchomienie z glownego folderu repo:
    python prezentacja/generuj_przyklady_wskaznikow.py

Wymaga biblioteki matplotlib.
"""

import csv
from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib import font_manager

REPO = Path(__file__).resolve().parent.parent
FOLDER = REPO / "prezentacja" / "grafiki" / "wskazniki"

# Kolory slajdow
TLO = "#141416"
TEKST = "#ECEBE6"
CICHY = "#9A988F"
SIATKA = "#2A2A2E"
ZLOTY = "#C9A24D"
FIOLET = "#9B8CF2"
CZERWONY = "#E0705F"
ZIELONY = "#6FBF8E"

PLIK_CZCIONKI = REPO / "prezentacja" / "fonty" / "Montserrat-Regular.ttf"
font_manager.fontManager.addfont(str(PLIK_CZCIONKI))
matplotlib.rcParams["font.family"] = font_manager.FontProperties(fname=str(PLIK_CZCIONKI)).get_name()
matplotlib.rcParams["font.size"] = 10
matplotlib.rcParams["text.color"] = TEKST
matplotlib.rcParams["axes.labelcolor"] = CICHY
matplotlib.rcParams["xtick.color"] = CICHY
matplotlib.rcParams["ytick.color"] = CICHY
matplotlib.rcParams["axes.edgecolor"] = SIATKA


# ---------- Dane ----------

def wczytaj():
    """Zwraca slownik: data -> wiersz ze swieca i wskaznikami."""
    dni = {}
    with open(REPO / "data" / "btcusdt_1d.csv", encoding="utf-8") as f:
        for w in csv.DictReader(f):
            dni[w["data"]] = {
                "o": float(w["otwarcie"]), "h": float(w["max"]), "l": float(w["min"]),
                "c": float(w["zamkniecie"]), "v": float(w["wolumen_btc"]),
            }
    with open(REPO / "data" / "wskazniki_1d.csv", encoding="utf-8") as f:
        for w in csv.DictReader(f):
            for k in ["rsi", "trend", "zmiennosc", "zakresDnia", "wolumenWzgl"]:
                dni[w["data"]][k] = float(w[k])
    return dni


def srednia_kroczaca(wartosci, okno):
    """Srednia z ostatnich `okno` wartosci (tak jak w python/policz_wskazniki.py)."""
    wynik = []
    for i in range(len(wartosci)):
        if i < okno - 1:
            wynik.append(None)
        else:
            wynik.append(sum(wartosci[i - okno + 1 : i + 1]) / okno)
    return wynik


def okres(dni, od, do):
    """Daty (jako obiekty date) i wiersze z podanego zakresu, wlacznie z koncami."""
    klucze = sorted(k for k in dni if od <= k <= do)
    return [date.fromisoformat(k) for k in klucze], [dni[k] for k in klucze]


# ---------- Wspolny wyglad ----------

def nowy_wykres(wysokosci=(3, 2)):
    fig, osie = plt.subplots(len(wysokosci), 1, figsize=(7.2, 4.3), sharex=True, squeeze=False,
                             gridspec_kw={"height_ratios": wysokosci, "hspace": 0.12})
    osie = list(osie[:, 0])  # zawsze lista osi, takze gdy wykres ma jeden panel
    fig.patch.set_facecolor(TLO)
    for os_ in osie:
        os_.set_facecolor(TLO)
        os_.grid(color=SIATKA, linewidth=0.6)
        for bok in ["top", "right"]:
            os_.spines[bok].set_visible(False)
    osie[-1].xaxis.set_major_formatter(mdates.DateFormatter("%m.%Y"))
    return fig, osie


def tysiace(os_):
    """Opis osi ceny w tysiacach dolarow, np. 95k."""
    os_.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda y, _: f"{y / 1000:.0f}k"))


def zapisz(fig, nazwa):
    fig.savefig(FOLDER / f"{nazwa}.png", dpi=200, facecolor=TLO, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)
    print(f"Zapisano {FOLDER / (nazwa + '.png')}")


# ---------- Wykresy ----------

def rsi(dni):
    daty, w = okres(dni, "2026-03-01", "2026-08-31")
    fig, (gora, dol) = nowy_wykres()
    gora.plot(daty, [x["c"] for x in w], color=TEKST, linewidth=1.4)
    gora.set_ylabel("cena [USDT]")
    tysiace(gora)

    wartosci = [x["rsi"] for x in w]
    dol.plot(daty, wartosci, color=FIOLET, linewidth=1.4)
    dol.axhspan(70, 100, color=CZERWONY, alpha=0.15)
    dol.axhspan(0, 30, color=ZIELONY, alpha=0.15)
    dol.axhline(70, color=CZERWONY, linewidth=0.8, linestyle="--")
    dol.axhline(30, color=ZIELONY, linewidth=0.8, linestyle="--")
    dol.text(daty[2], 85, "wykupiony (powyżej 70)", color=CZERWONY, fontsize=9, va="center")
    dol.text(daty[2], 12, "wyprzedany (poniżej 30)", color=ZIELONY, fontsize=9, va="center")
    dol.set_ylim(0, 100)
    dol.set_ylabel("RSI")

    # Najnizszy RSI w okresie: zaznaczamy go na obu wykresach.
    i = wartosci.index(min(wartosci))
    dol.scatter([daty[i]], [wartosci[i]], color=ZLOTY, zorder=3)
    gora.scatter([daty[i]], [w[i]["c"]], color=ZLOTY, zorder=3)
    gora.annotate(f"RSI {wartosci[i]:.0f}: rynek wyprzedany,\npotem cena odbija",
                  xy=(daty[i], w[i]["c"]), xytext=(daty[i + 8], max(x["c"] for x in w) * 0.93),
                  color=ZLOTY, fontsize=9, arrowprops={"arrowstyle": "-", "color": ZLOTY})
    zapisz(fig, "rsi")


def trend(dni):
    wszystkie = sorted(dni)
    sma = dict(zip(wszystkie, srednia_kroczaca([dni[k]["c"] for k in wszystkie], 50)))
    daty, w = okres(dni, "2026-01-01", "2026-11-29")
    klucze = [d.isoformat() for d in daty]
    cena = [x["c"] for x in w]
    srednia = [sma[k] for k in klucze]

    fig, (gora, dol) = nowy_wykres()
    gora.plot(daty, cena, color=TEKST, linewidth=1.4, label="cena")
    gora.plot(daty, srednia, color=ZLOTY, linewidth=1.4, label="średnia z 50 dni")
    gora.fill_between(daty, cena, srednia, where=[c >= s for c, s in zip(cena, srednia)],
                      color=ZIELONY, alpha=0.2, interpolate=True)
    gora.fill_between(daty, cena, srednia, where=[c < s for c, s in zip(cena, srednia)],
                      color=CZERWONY, alpha=0.2, interpolate=True)
    gora.legend(loc="upper right", frameon=False, labelcolor=TEKST, fontsize=9)
    gora.set_ylabel("cena [USDT]")
    tysiace(gora)

    wartosci = [x["trend"] for x in w]
    kolory = [ZIELONY if t >= 0 else CZERWONY for t in wartosci]
    dol.bar(daty, wartosci, color=kolory, width=1.0)
    dol.axhline(0, color=CICHY, linewidth=0.8)
    dol.set_ylabel("trend [%]")
    dol.set_ylim(min(wartosci) * 1.7, max(wartosci) * 1.7)
    dol.text(daty[3], max(wartosci) * 1.35, "cena nad średnią: trend wzrostowy", color=ZIELONY,
             fontsize=9, va="center")
    dol.text(daty[3], min(wartosci) * 1.4, "cena pod średnią: trend spadkowy", color=CZERWONY,
             fontsize=9, va="center")
    zapisz(fig, "trend")


def zakres_dnia(dni):
    # Ostatni dzien okresu (5 lutego 2026) ma bardzo duzy zakres. Po prawej zostawiamy puste
    # miejsce na opis jego skladnikow.
    daty, w = okres(dni, "2026-01-24", "2026-02-05")
    fig, (os_,) = nowy_wykres((1,))
    for d, x in zip(daty, w):
        kolor = ZIELONY if x["c"] >= x["o"] else CZERWONY
        os_.vlines(d, x["l"], x["h"], color=kolor, linewidth=1.2)
        os_.bar(d, abs(x["c"] - x["o"]), bottom=min(x["o"], x["c"]), color=kolor, width=0.6)
    os_.set_ylabel("cena [USDT]")
    tysiace(os_)

    dzien = daty[1] - daty[0]
    d, x, wczoraj = daty[-1], w[-1], w[-2]["c"]
    os_.hlines([x["h"], x["l"]], d + dzien * 0.4, d + dzien * 1.6, color=ZLOTY, linewidth=1)
    os_.annotate("", xy=(d + dzien * 1.4, x["l"]), xytext=(d + dzien * 1.4, x["h"]),
                 arrowprops={"arrowstyle": "<->", "color": ZLOTY})
    os_.text(d + dzien * 1.9, x["h"], "H: najwyższa cena dnia", color=CICHY, fontsize=9, va="center")
    os_.text(d + dzien * 1.9, x["l"], "L: najniższa cena dnia", color=CICHY, fontsize=9, va="center")
    os_.text(d + dzien * 1.9, (x["h"] + x["l"]) / 2 + (x["h"] - x["l"]) * 0.08,
             f"zakres dnia: {x['zakresDnia']:.1f}% ceny".replace(".", ","),
             color=ZLOTY, fontsize=11, va="center")
    os_.text(d + dzien * 1.9, (x["h"] + x["l"]) / 2 - (x["h"] - x["l"]) * 0.12,
             "liczymy też skok od\nwczorajszego zamknięcia", color=CICHY, fontsize=9, va="center")
    os_.set_xlim(daty[0] - dzien, d + dzien * 9)
    os_.xaxis.set_major_locator(mdates.DayLocator(interval=3))
    os_.xaxis.set_major_formatter(mdates.DateFormatter("%d.%m"))
    zapisz(fig, "zakres_dnia")


def zmiennosc(dni):
    daty, w = okres(dni, "2025-05-01", "2026-03-31")
    fig, (gora, dol) = nowy_wykres()
    gora.plot(daty, [x["c"] for x in w], color=TEKST, linewidth=1.4)
    gora.set_ylabel("cena [USDT]")
    tysiace(gora)

    wartosci = [x["zmiennosc"] for x in w]
    dol.plot(daty, wartosci, color=FIOLET, linewidth=1.4)
    dol.fill_between(daty, 0, wartosci, color=FIOLET, alpha=0.15)
    dol.set_ylabel("zmienność [%]")
    dol.set_ylim(0, max(wartosci) * 1.15)

    # Okres najspokojniejszy i najbardziej nerwowy.
    i_min = wartosci.index(min(wartosci))
    i_max = wartosci.index(max(wartosci))
    dol.annotate(f"spokojnie: {wartosci[i_min]:.1f}% ceny dziennie".replace(".", ","),
                 xy=(daty[i_min], wartosci[i_min]), xytext=(daty[5], max(wartosci) * 0.95),
                 color=ZIELONY, fontsize=9, arrowprops={"arrowstyle": "-", "color": ZIELONY})
    dol.annotate(f"nerwowo: {wartosci[i_max]:.1f}%".replace(".", ","),
                 xy=(daty[i_max], wartosci[i_max]), xytext=(-110, -8), textcoords="offset points",
                 color=CZERWONY, fontsize=9, arrowprops={"arrowstyle": "-", "color": CZERWONY})
    zapisz(fig, "zmiennosc")


def wolumen(dni):
    wszystkie = sorted(dni)
    sr20 = dict(zip(wszystkie, srednia_kroczaca([dni[k]["v"] for k in wszystkie], 20)))
    daty, w = okres(dni, "2026-01-05", "2026-03-15")
    fig, (gora, dol) = nowy_wykres()
    gora.plot(daty, [x["c"] for x in w], color=TEKST, linewidth=1.4)
    gora.set_ylabel("cena [USDT]")
    tysiace(gora)

    wzgl = [x["wolumenWzgl"] for x in w]
    kolory = [ZLOTY if k >= 2 else "#4A4A52" for k in wzgl]
    dol.bar(daty, [x["v"] / 1000 for x in w], color=kolory, width=0.8)
    dol.plot(daty, [sr20[d.isoformat()] / 1000 for d in daty], color=FIOLET, linewidth=1.4,
             label="średnia z 20 dni")
    dol.legend(loc="upper left", frameon=False, labelcolor=TEKST, fontsize=9)
    dol.set_ylabel("wolumen [tys. BTC]")

    i = wzgl.index(max(wzgl))
    dol.annotate(f"{wzgl[i]:.1f} × więcej niż zwykle".replace(".", ","), xy=(daty[i], w[i]["v"] / 1000),
                 xytext=(15, -5), textcoords="offset points", color=ZLOTY, fontsize=9)
    gora.scatter([daty[i]], [w[i]["c"]], color=ZLOTY, zorder=3)
    gora.annotate("ten sam dzień: duży spadek ceny", xy=(daty[i], w[i]["c"]), xytext=(15, 0),
                  textcoords="offset points", color=ZLOTY, fontsize=9, va="center")
    dol.xaxis.set_major_formatter(mdates.DateFormatter("%d.%m"))
    zapisz(fig, "wolumen")


if __name__ == "__main__":
    FOLDER.mkdir(parents=True, exist_ok=True)
    dane = wczytaj()
    rsi(dane)
    trend(dane)
    zakres_dnia(dane)
    zmiennosc(dane)
    wolumen(dane)
