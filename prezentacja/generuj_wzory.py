"""Rysuje wzory wskaznikow jako obrazki z prawdziwymi ulamkami.

Obrazki trafiaja do prezentacja/grafiki/wzory/ i sa wstawiane na slajd z tabela wskaznikow
w Google Slides. Tlo jest przezroczyste, a kolor tekstu jasny, bo slajdy maja ciemne tlo.

Jak to dziala: kazdy kawalek tekstu (np. licznik albo "· 100%") rysujemy osobno jako maly
obrazek, a potem skladamy je recznie: ulamek to licznik, odstep, kreska, odstep, mianownik.
Dzieki temu odstep miedzy kreska a tekstem jest staly i tekst nie nachodzi na kreske.

Uruchomienie z glownego folderu repo:
    python prezentacja/generuj_wzory.py

Wymaga bibliotek matplotlib i Pillow.
"""

from io import BytesIO
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from PIL import Image, ImageDraw

FOLDER = Path(__file__).resolve().parent / "grafiki" / "wzory"
KOLOR = (236, 235, 230, 255)  # jasny tekst na ciemne slajdy
DPI = 300
ROZMIAR = 20                  # rozmiar zwyklego tekstu [pt]
ROZMIAR_MALY = 15             # rozmiar tekstu w ulamku wewnatrz ulamka [pt]
ODSTEP = 14                   # odstep miedzy kreska ulamkowa a tekstem [px]
GRUBOSC_KRESKI = 5            # [px]
ODSTEP_POZIOMY = 18           # odstep miedzy kawalkami w jednej linii [px]

# Wzory piszemy czcionka Montserrat, taka jak w calej prezentacji.
# Plik czcionki (licencja SIL OFL) lezy w repo, wiec nie trzeba jej instalowac.
PLIK_CZCIONKI = Path(__file__).resolve().parent / "fonty" / "Montserrat-Regular.ttf"
font_manager.fontManager.addfont(str(PLIK_CZCIONKI))
NAZWA_CZCIONKI = font_manager.FontProperties(fname=str(PLIK_CZCIONKI)).get_name()
matplotlib.rcParams["mathtext.fontset"] = "custom"
matplotlib.rcParams["mathtext.rm"] = NAZWA_CZCIONKI
matplotlib.rcParams["mathtext.it"] = NAZWA_CZCIONKI
matplotlib.rcParams["font.family"] = NAZWA_CZCIONKI


# ---------- Kawalki wzoru ----------
# Kazdy kawalek to para (obrazek, os), gdzie "os" to wysokosc w pikselach od gory obrazka,
# na ktorej lezy kreska ulamkowa. Po tej osi wyrownujemy kawalki ustawione obok siebie.

def tekst(napis, rozmiar=ROZMIAR):
    """Rysuje jeden kawalek tekstu. Indeksy dolne zapisujemy jak w LaTeX-u, np. $SMA_{50}$."""
    fig = plt.figure(figsize=(0.01, 0.01))
    fig.text(0, 0, napis, fontsize=rozmiar, color="#ECEBE6")
    bufor = BytesIO()
    fig.savefig(bufor, dpi=DPI, transparent=True, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    obraz = Image.open(bufor).convert("RGBA")
    os_y = obraz.height // 2  # tekst wyrownujemy srodkiem do kreski ulamkowej
    return obraz, os_y


def ulamek(licznik, mianownik):
    """Sklada ulamek: licznik nad kreska, mianownik pod nia, oba wysrodkowane."""
    gora, _ = licznik
    dol, _ = mianownik
    szerokosc = max(gora.width, dol.width) + 2 * ODSTEP
    wysokosc = gora.height + ODSTEP + GRUBOSC_KRESKI + ODSTEP + dol.height
    obraz = Image.new("RGBA", (szerokosc, wysokosc), (0, 0, 0, 0))

    obraz.alpha_composite(gora, ((szerokosc - gora.width) // 2, 0))
    y_kreski = gora.height + ODSTEP
    ImageDraw.Draw(obraz).rectangle(
        [0, y_kreski, szerokosc - 1, y_kreski + GRUBOSC_KRESKI - 1], fill=KOLOR
    )
    obraz.alpha_composite(dol, ((szerokosc - dol.width) // 2, y_kreski + GRUBOSC_KRESKI + ODSTEP))
    return obraz, y_kreski + GRUBOSC_KRESKI // 2


def obok(*kawalki):
    """Ustawia kawalki w jednej linii, wyrownane do wspolnej osi (kreski ulamkowej)."""
    nad_osia = max(os_y for _, os_y in kawalki)
    pod_osia = max(obraz.height - os_y for obraz, os_y in kawalki)
    szerokosc = sum(obraz.width for obraz, _ in kawalki) + ODSTEP_POZIOMY * (len(kawalki) - 1)
    wynik = Image.new("RGBA", (szerokosc, nad_osia + pod_osia), (0, 0, 0, 0))
    x = 0
    for obraz, os_y in kawalki:
        wynik.alpha_composite(obraz, (x, nad_osia - os_y))
        x += obraz.width + ODSTEP_POZIOMY
    return wynik, nad_osia


# ---------- Wzory ----------
# Odpowiadaja kodowi w python/policz_wskazniki.py.

def wzory():
    sto_procent = tekst("· 100%")
    return {
        # RSI = 100 - 100 / (1 + sredni wzrost / sredni spadek)
        "rsi": obok(
            tekst("100 −"),
            ulamek(
                tekst("100"),
                obok(tekst("1 +"), ulamek(tekst("śr. wzrost", ROZMIAR_MALY),
                                          tekst("śr. spadek", ROZMIAR_MALY))),
            ),
        ),
        # Trend = (cena / SMA50 - 1) * 100% = (cena - SMA50) / SMA50 * 100%
        "trend": obok(ulamek(tekst("cena − $SMA_{50}$"), tekst("$SMA_{50}$")), sto_procent),
        # Zmiennosc = ATR14 / cena * 100%
        "zmiennosc": obok(ulamek(tekst("$ATR_{14}$"), tekst("cena")), sto_procent),
        # Zakres dnia = prawdziwy zakres / cena * 100%
        "zakres_dnia": obok(
            ulamek(tekst("max(H − L, |H − $C_{wcz}$|, |L − $C_{wcz}$|)"), tekst("cena")),
            sto_procent,
        ),
        # Wolumen wzgledny = wolumen / srednia wolumenu z 20 dni
        "wolumen": ulamek(tekst("V"), tekst("średnia $V_{20}$")),
    }


if __name__ == "__main__":
    FOLDER.mkdir(parents=True, exist_ok=True)
    for nazwa, (obraz, _) in wzory().items():
        plik = FOLDER / f"{nazwa}.png"
        obraz.save(plik, dpi=(DPI, DPI))
        print(f"Zapisano {plik}")
