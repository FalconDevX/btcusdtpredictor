"""Rysuje grafiki do prezentacji, których nie tworzy MATLAB.

Uruchomienie z głównego folderu repozytorium:
    python prezentacja/generuj_grafiki.py

Wyniki trafiają do prezentacja/grafiki/. Wymaga biblioteki matplotlib.

Liczby na wykresie błędów pochodzą z ostatniego uruchomienia `demo_anfis` w MATLAB-ie.
Po każdym strojeniu trzeba je tutaj poprawić ręcznie.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

FOLDER = Path(__file__).parent / "grafiki"
FOLDER.mkdir(exist_ok=True)

# Kolory wspólne dla całej prezentacji.
TLO = "#141416"  # tło kart na slajdach
ATRAMENT = "#ECEBE6"
SZARY = "#9A988F"
JASNY = "#34343A"
ZLOTO = "#C9A24D"  # Mamdani, „kup”
FIOLET = "#9B8AF0"  # ANFIS, „sprzedaj”

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 12, "text.color": ATRAMENT,
    "axes.labelcolor": SZARY, "xtick.color": ATRAMENT, "ytick.color": ATRAMENT,
    "figure.facecolor": TLO, "axes.facecolor": TLO, "savefig.facecolor": TLO,
})


def ramka(ax, x, y, w, h, tytul, opis="", kolor=SZARY, tlo=TLO, gruba=False):
    """Prostokąt z tytułem i opcjonalnym opisem pod spodem."""
    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0,rounding_size=0.12",
            linewidth=2.2 if gruba else 1.3, edgecolor=kolor, facecolor=tlo,
        )
    )
    srodek_y = y + h / 2 + (0.16 if opis else 0)
    ax.text(x + w / 2, srodek_y, tytul, ha="center", va="center", fontsize=13, fontweight="bold")
    if opis:
        ax.text(x + w / 2, srodek_y - 0.36, opis, ha="center", va="center", fontsize=10.5, color=SZARY)


def strzalka(ax, poczatek, koniec, styl="arc3"):
    ax.add_patch(
        FancyArrowPatch(
            poczatek, koniec, arrowstyle="-|>", mutation_scale=14, linewidth=1.3,
            color=SZARY, connectionstyle=styl, shrinkA=0, shrinkB=0,
        )
    )


def architektura():
    fig, ax = plt.subplots(figsize=(11.5, 4.3))
    ax.set_xlim(0, 11.5)
    ax.set_ylim(0, 4.3)
    ax.axis("off")

    ramka(ax, 0.1, 1.65, 2.0, 1.0, "Świece dzienne", "Binance, od 2020")
    ramka(ax, 2.6, 0.2, 2.5, 3.9, "", "")
    ax.text(3.85, 3.75, "Wskaźniki", ha="center", va="center", fontsize=13, fontweight="bold")
    nazwy = ["RSI z 14 dni", "trend", "zakres dnia", "średnia zmienność", "wolumen względny"]
    wysokosci = [3.05, 2.5, 1.65, 1.1, 0.55]
    for nazwa, y in zip(nazwy, wysokosci):
        ax.add_patch(
            FancyBboxPatch((2.8, y - 0.2), 2.1, 0.4, boxstyle="round,pad=0,rounding_size=0.08",
                           linewidth=0.8, edgecolor=JASNY, facecolor="#1E1E22")
        )
        ax.text(3.85, y, nazwa, ha="center", va="center", fontsize=11)

    ramka(ax, 5.8, 0.35, 1.9, 1.5, "ANFIS", "uczy się z danych\n8 reguł", kolor=FIOLET, tlo="#211E33", gruba=True)
    ramka(ax, 8.6, 2.3, 2.7, 1.45, "Mamdani", "27 reguł eksperckich\nśrodek ciężkości", kolor=ZLOTO, tlo="#2A2415", gruba=True)
    ramka(ax, 9.3, 0.35, 2.0, 1.1, "Rekomendacja", "od −100 do +100")

    strzalka(ax, (2.1, 2.15), (2.6, 2.15))
    strzalka(ax, (5.1, 3.05), (8.6, 3.05))
    strzalka(ax, (5.1, 2.5), (8.6, 2.5))
    for y in (1.65, 1.1, 0.55):
        strzalka(ax, (5.1, y), (5.8, y))
    # Prognoza z ANFIS: w prawo, a potem w górę do systemu Mamdani.
    ax.plot([7.7, 8.95], [1.1, 1.1], color=SZARY, linewidth=1.3)
    strzalka(ax, (8.95, 1.1), (8.95, 2.3))
    strzalka(ax, (10.3, 2.3), (10.3, 1.45))

    ax.text(6.85, 3.15, "RSI i trend wprost", ha="center", va="bottom", fontsize=10.5, color=SZARY)
    ax.text(7.8, 1.2, "prognoza\nzmienności", ha="left", va="bottom", fontsize=10.5, color=SZARY)

    fig.savefig(FOLDER / "architektura.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def baza_regul():
    # Te same tabele co w matlab/zbuduj_mamdani.m: S = sprzedaj, T = trzymaj, K = kup.
    tabele = {
        "zmienność NISKA": ["TKK", "STK", "SST"],
        "zmienność ŚREDNIA": ["TKK", "STK", "STT"],
        "zmienność WYSOKA": ["TTT", "STT", "SST"],
    }
    wiersze = ["wyprzedany", "neutralny", "wykupiony"]
    kolumny = ["spadkowy", "boczny", "wzrostowy"]
    slowa = {"S": "sprzedaj", "T": "trzymaj", "K": "kup"}
    tla = {"S": FIOLET, "T": "#26262B", "K": ZLOTO}
    litery = {"S": "#141416", "T": SZARY, "K": "#141416"}

    fig, osie = plt.subplots(1, 3, figsize=(10, 3.3))
    for nr, (ax, (tytul, tabela)) in enumerate(zip(osie, tabele.items())):
        ax.set_xlim(0, 3)
        ax.set_ylim(0, 3)
        ax.set_aspect("equal")
        for w in range(3):
            for k in range(3):
                znak = tabela[w][k]
                ax.add_patch(plt.Rectangle((k + 0.04, 2 - w + 0.04), 0.92, 0.92, facecolor=tla[znak], edgecolor="none"))
                ax.text(k + 0.5, 2 - w + 0.5, slowa[znak], ha="center", va="center", fontsize=11,
                        color=litery[znak], fontweight="bold" if znak != "T" else "normal")
        ax.set_xticks([0.5, 1.5, 2.5], kolumny, fontsize=10.5)
        ax.set_yticks([2.5, 1.5, 0.5], wiersze if nr == 0 else ["", "", ""], fontsize=10.5)
        ax.xaxis.tick_top()
        ax.tick_params(length=0)
        for bok in ax.spines.values():
            bok.set_visible(False)
        ax.set_xlabel(tytul, fontsize=12, fontweight="bold", labelpad=10)
        if nr == 0:
            ax.set_ylabel("RSI", fontsize=11, color=SZARY)
        ax.set_title("trend", fontsize=11, color=SZARY, pad=22)
    fig.tight_layout()
    fig.savefig(FOLDER / "baza_regul.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def bledy_prognozy():
    metody = ["jutro tak jak dziś", "jutro jak średnio\nprzez 14 dni", "ANFIS", "regresja liniowa"]
    rmse = [2.19, 1.98, 1.86, 1.84]
    kolory = [JASNY, JASNY, FIOLET, JASNY]

    fig, ax = plt.subplots(figsize=(6.2, 3.4))
    pozycje = range(len(metody))
    ax.barh(pozycje, rmse, color=kolory, height=0.6)
    for p, wartosc in zip(pozycje, rmse):
        ax.text(wartosc + 0.04, p, f"{wartosc:.2f}".replace(".", ","), va="center", fontsize=13,
                fontweight="bold" if p == 2 else "normal")
    ax.set_yticks(pozycje, metody, fontsize=12)
    ax.invert_yaxis()
    ax.set_xlim(0, 2.6)
    ax.set_xticks([])
    ax.tick_params(length=0)
    for bok in ("top", "right", "bottom"):
        ax.spines[bok].set_visible(False)
    ax.spines["left"].set_color(JASNY)
    ax.set_xlabel("błąd RMSE na danych testowych [punkty procentowe]", fontsize=11, color=SZARY)
    fig.tight_layout()
    fig.savefig(FOLDER / "bledy_prognozy.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    architektura()
    baza_regul()
    bledy_prognozy()
    print("Zapisano grafiki w", FOLDER)
