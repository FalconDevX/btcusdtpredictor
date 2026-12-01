"""Rysuje wzory wskaznikow jako obrazki z prawdziwymi ulamkami.

Obrazki trafiaja do prezentacja/grafiki/wzory/ i sa wstawiane na slajd z tabela wskaznikow
w Google Slides. Tlo jest przezroczyste, a kolor tekstu jasny, bo slajdy maja ciemne tlo.

Uruchomienie z glownego folderu repo:
    python prezentacja/generuj_wzory.py

Wymaga biblioteki matplotlib (wzory sa zapisane w skladni LaTeX, ktora rysuje matplotlib).
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

FOLDER = Path(__file__).resolve().parent / "grafiki" / "wzory"
KOLOR_TEKSTU = "#ECEBE6"
ROZMIAR = 22

# Wzory piszemy czcionka Montserrat, taka jak w calej prezentacji.
# Plik czcionki (licencja SIL OFL) lezy w repo, wiec nie trzeba jej instalowac.
PLIK_CZCIONKI = Path(__file__).resolve().parent / "fonty" / "Montserrat-Regular.ttf"
font_manager.fontManager.addfont(str(PLIK_CZCIONKI))
NAZWA_CZCIONKI = font_manager.FontProperties(fname=str(PLIK_CZCIONKI)).get_name()
matplotlib.rcParams["mathtext.fontset"] = "custom"
matplotlib.rcParams["mathtext.rm"] = NAZWA_CZCIONKI
matplotlib.rcParams["mathtext.it"] = NAZWA_CZCIONKI
matplotlib.rcParams["mathtext.bf"] = NAZWA_CZCIONKI + ":bold"

# Nazwa pliku -> wzor. Wzory odpowiadaja kodowi w python/policz_wskazniki.py.
WZORY = {
    "rsi": r"$100 - \dfrac{100}{1 + \dfrac{\mathrm{śr.}\,\mathrm{wzrost}}{\mathrm{śr.}\,\mathrm{spadek}}}$",
    "trend": r"$\left(\dfrac{\mathrm{cena}}{\mathrm{SMA}_{50}} - 1\right) \cdot 100\%$",
    "zmiennosc": r"$\dfrac{\mathrm{ATR}_{14}}{\mathrm{cena}} \cdot 100\%$",
    "zakres_dnia": r"$\dfrac{\max(H - L,\ |H - C_{wcz}|,\ |L - C_{wcz}|)}{\mathrm{cena}} \cdot 100\%$",
    "wolumen": r"$\dfrac{V}{\mathrm{średnia}\ V_{20}}$",
}


def narysuj(nazwa, wzor):
    fig = plt.figure(figsize=(0.01, 0.01))
    fig.text(0, 0, wzor, fontsize=ROZMIAR, color=KOLOR_TEKSTU)
    plik = FOLDER / f"{nazwa}.png"
    fig.savefig(plik, dpi=300, transparent=True, bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)
    print(f"Zapisano {plik}")


if __name__ == "__main__":
    FOLDER.mkdir(parents=True, exist_ok=True)
    for nazwa, wzor in WZORY.items():
        narysuj(nazwa, wzor)
