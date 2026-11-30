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


def ramka(ax, x, y, w, h, tytul, opis="", kolor=SZARY, tlo=TLO, gruba=False, tekst=1.0):
    """Prostokąt z tytułem i opcjonalnym opisem pod spodem."""
    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0,rounding_size=0.12",
            linewidth=2.2 if gruba else 1.3, edgecolor=kolor, facecolor=tlo,
        )
    )
    srodek_y = y + h / 2 + (0.16 * tekst if opis else 0)
    ax.text(x + w / 2, srodek_y, tytul, ha="center", va="center", fontsize=13 * tekst, fontweight="bold")
    if opis:
        ax.text(x + w / 2, srodek_y - 0.36 * tekst, opis, ha="center", va="center", fontsize=10.5 * tekst, color=SZARY)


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


def wejscia_wyjscia():
    """Przepływ zmiennych: skąd pochodzą, jaki mają zakres i jednostkę, dokąd trafiają."""
    fig, ax = plt.subplots(figsize=(16.4, 5.6))
    ax.set_xlim(0, 16.4)
    ax.set_ylim(0, 5.6)
    ax.axis("off")
    T = 1.25  # powiększenie tekstu w ramkach

    ramka(ax, 0.1, 2.25, 2.5, 1.2, "Świece dzienne", "Binance, 2525 dni", tekst=1.1)

    # Pięć wskaźników: nazwa, zakres z jednostką i sposób pozyskania.
    zmienne = [
        ("RSI z 14 dni", "0 do 100 punktów", "z cen zamknięcia", 4.5),
        ("Trend", "−30 do +30%", "cena względem średniej z 50 dni", 3.45),
        ("Zakres dnia", "0 do 20% ceny", "maksimum minus minimum dnia", 2.25),
        ("Średnia zmienność", "0 do 15% ceny", "średni zakres dnia z 14 dni", 1.2),
        ("Wolumen względny", "0 do 5 razy", "względem średniej z 20 dni", 0.15),
    ]
    for nazwa, zakres, zrodlo, y in zmienne:
        ax.add_patch(
            FancyBboxPatch((3.25, y), 5.3, 0.9, boxstyle="round,pad=0,rounding_size=0.08",
                           linewidth=0.9, edgecolor=JASNY, facecolor="#1E1E22")
        )
        ax.text(3.45, y + 0.6, nazwa, ha="left", va="center", fontsize=14.5, fontweight="bold")
        ax.text(8.35, y + 0.6, zakres, ha="right", va="center", fontsize=13, color=ZLOTO)
        ax.text(3.45, y + 0.25, zrodlo, ha="left", va="center", fontsize=11.5, color=SZARY)
        strzalka(ax, (8.55, y + 0.45), (9.25, y + 0.45) if y < 3 else (11.8, y + 0.45))

    # Od świec do wskaźników: wspólny pień i osobna strzałka do każdego wskaźnika.
    srodki = [y + 0.45 for _, _, _, y in zmienne]
    ax.plot([2.6, 2.9], [2.85, 2.85], color=SZARY, linewidth=1.3)
    ax.plot([2.9, 2.9], [min(srodki), max(srodki)], color=SZARY, linewidth=1.3)
    for srodek in srodki:
        strzalka(ax, (2.9, srodek), (3.25, srodek))

    ramka(ax, 9.25, 0.3, 1.9, 2.7, "ANFIS", "uczy się\nz danych", kolor=FIOLET, tlo="#211E33", gruba=True, tekst=T)
    ramka(ax, 11.8, 3.3, 1.9, 2.2, "Mamdani", "27 reguł", kolor=ZLOTO, tlo="#2A2415", gruba=True, tekst=T)
    ramka(ax, 13.45, 0.7, 2.85, 1.6, "Rekomendacja", "−100 do +100\npunktów", tekst=T)

    # Prognoza z ANFIS trafia do Mamdani jako trzecie wejście.
    ax.plot([11.15, 12.75], [1.65, 1.65], color=SZARY, linewidth=1.3)
    strzalka(ax, (12.75, 1.65), (12.75, 3.3))
    ax.text(11.28, 1.78, "prognoza", ha="left", va="bottom", fontsize=12, color=SZARY)
    ax.text(11.28, 1.52, "0 do 15% ceny", ha="left", va="top", fontsize=12, color=ZLOTO)

    # Wynik systemu.
    ax.plot([13.7, 14.85], [4.4, 4.4], color=SZARY, linewidth=1.3)
    strzalka(ax, (14.85, 4.4), (14.85, 2.3))
    ax.text(15.0, 3.35, "dla\ninwestora", ha="left", va="center", fontsize=12, color=SZARY)

    fig.savefig(FOLDER / "wejscia_wyjscia.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def wskazniki():
    """Pięć wskaźników: jak je liczymy i co znaczą."""
    import textwrap

    karty = [
        ("RSI z 14 dni", "100 − 100/(1 + W/S)",
         "W i S to średni dzienny wzrost i średni dzienny spadek ceny z 14 dni.",
         "Siła ostatnich wzrostów względem spadków. Poniżej 30 rynek jest wyprzedany, powyżej 70 wykupiony.",
         "Mamdani", ZLOTO),
        ("Trend", "(cena/średnia − 1) · 100%",
         "Średnia to cena zamknięcia uśredniona z 50 dni.",
         "O ile procent cena jest nad swoją średnią albo pod nią. Plus to trend wzrostowy, minus spadkowy.",
         "Mamdani", ZLOTO),
        ("Zakres dnia", "(maks − min)/cena · 100%",
         "Liczymy też lukę względem wczorajszego zamknięcia.",
         "Jak szeroko cena wahała się w ciągu jednego dnia. To miara nerwowości rynku.",
         "ANFIS", FIOLET),
        ("Średnia zmienność", "średni zakres z 14 dni",
         "W analizie technicznej nazywa się ATR.",
         "Typowe dzienne wahanie z ostatnich dwóch tygodni. Wysoka wartość oznacza większe ryzyko.",
         "ANFIS", FIOLET),
        ("Wolumen względny", "wolumen/średni wolumen",
         "Średni wolumen liczymy z 20 dni.",
         "Czy handluje się więcej niż zwykle. Powyżej 1 ruch ceny jest mocniej potwierdzony.",
         "ANFIS", FIOLET),
    ]
    szer, odstep, wys = 3.05, 0.22, 5.6
    fig, ax = plt.subplots(figsize=(5 * szer + 4 * odstep + 0.2, wys + 0.2))
    ax.set_xlim(0, 5 * szer + 4 * odstep + 0.2)
    ax.set_ylim(0, wys + 0.2)
    ax.axis("off")

    for nr, (nazwa, wzor, objasnienie, znaczenie, cel, kolor) in enumerate(karty):
        x = 0.1 + nr * (szer + odstep)
        ax.add_patch(
            FancyBboxPatch((x, 0.1), szer, wys, boxstyle="round,pad=0,rounding_size=0.1",
                           linewidth=0.9, edgecolor=JASNY, facecolor="#1E1E22")
        )
        lewo = x + 0.22
        ax.text(lewo, wys - 0.35, nazwa, ha="left", va="center", fontsize=13.5, fontweight="bold")
        ax.text(lewo, wys - 0.85, "JAK LICZYMY", ha="left", va="center", fontsize=8.5, color=SZARY)
        ax.text(lewo, wys - 1.2, wzor, ha="left", va="center", fontsize=10, color=ZLOTO, family="DejaVu Sans Mono")
        ax.text(lewo, wys - 1.5, "\n".join(textwrap.wrap(objasnienie, 25)), ha="left", va="top",
                fontsize=10.5, color=SZARY, linespacing=1.35)
        ax.plot([lewo, x + szer - 0.22], [wys - 2.7, wys - 2.7], color=JASNY, linewidth=0.8)
        ax.text(lewo, wys - 3.0, "CO ZNACZY", ha="left", va="center", fontsize=8.5, color=SZARY)
        ax.text(lewo, wys - 3.25, "\n".join(textwrap.wrap(znaczenie, 22)), ha="left", va="top",
                fontsize=11.5, linespacing=1.35)
        ax.text(lewo, 0.42, "trafia do", ha="left", va="center", fontsize=9.5, color=SZARY)
        ax.text(lewo + 0.85, 0.42, cel, ha="left", va="center", fontsize=10.5, color=kolor, fontweight="bold")

    fig.savefig(FOLDER / "wskazniki.png", dpi=200, bbox_inches="tight")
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
    wejscia_wyjscia()
    wskazniki()
    baza_regul()
    bledy_prognozy()
    print("Zapisano grafiki w", FOLDER)
