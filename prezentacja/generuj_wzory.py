from io import BytesIO
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from PIL import Image, ImageDraw

FOLDER = Path(__file__).resolve().parent / "grafiki" / "wzory"
KOLOR = (236, 235, 230, 255)
DPI = 300
ROZMIAR = 20
ROZMIAR_MALY = 15
ODSTEP = 14
GRUBOSC_KRESKI = 5
ODSTEP_POZIOMY = 18

PLIK_CZCIONKI = Path(__file__).resolve().parent / "fonty" / "Montserrat-Regular.ttf"
font_manager.fontManager.addfont(str(PLIK_CZCIONKI))
NAZWA_CZCIONKI = font_manager.FontProperties(fname=str(PLIK_CZCIONKI)).get_name()
matplotlib.rcParams["mathtext.fontset"] = "custom"
matplotlib.rcParams["mathtext.rm"] = NAZWA_CZCIONKI
matplotlib.rcParams["mathtext.it"] = NAZWA_CZCIONKI
matplotlib.rcParams["font.family"] = NAZWA_CZCIONKI


def tekst(napis, rozmiar=ROZMIAR):
    fig = plt.figure(figsize=(0.01, 0.01))
    fig.text(0, 0, napis, fontsize=rozmiar, color="#ECEBE6")
    bufor = BytesIO()
    fig.savefig(bufor, dpi=DPI, transparent=True, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    obraz = Image.open(bufor).convert("RGBA")
    os_y = obraz.height // 2
    return obraz, os_y


def ulamek(licznik, mianownik):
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
    nad_osia = max(os_y for _, os_y in kawalki)
    pod_osia = max(obraz.height - os_y for obraz, os_y in kawalki)
    szerokosc = sum(obraz.width for obraz, _ in kawalki) + ODSTEP_POZIOMY * (len(kawalki) - 1)
    wynik = Image.new("RGBA", (szerokosc, nad_osia + pod_osia), (0, 0, 0, 0))
    x = 0
    for obraz, os_y in kawalki:
        wynik.alpha_composite(obraz, (x, nad_osia - os_y))
        x += obraz.width + ODSTEP_POZIOMY
    return wynik, nad_osia


def wzory():
    sto_procent = tekst("· 100%")
    return {
        "rsi": obok(
            tekst("100 −"),
            ulamek(
                tekst("100"),
                obok(tekst("1 +"), ulamek(tekst("śr. wzrost", ROZMIAR_MALY),
                                          tekst("śr. spadek", ROZMIAR_MALY))),
            ),
        ),
        "trend": obok(ulamek(tekst("cena − $SMA_{50}$"), tekst("$SMA_{50}$")), sto_procent),
        "zmiennosc": obok(ulamek(tekst("$ATR_{14}$"), tekst("cena")), sto_procent),
        "zakres_dnia": obok(
            ulamek(tekst("max(H − L, |H − $C_{wcz}$|, |L − $C_{wcz}$|)"), tekst("cena")),
            sto_procent,
        ),
        "wolumen": ulamek(tekst("V"), tekst("średnia $V_{20}$")),
    }


if __name__ == "__main__":
    FOLDER.mkdir(parents=True, exist_ok=True)
    for nazwa, (obraz, _) in wzory().items():
        plik = FOLDER / f"{nazwa}.png"
        obraz.save(plik, dpi=(DPI, DPI))
        print(f"Zapisano {plik}")

