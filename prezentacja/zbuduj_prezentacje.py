"""Buduje prezentację projektu na szablonie prowadzącej.

Uruchomienie z głównego folderu repozytorium:
    python prezentacja/generuj_grafiki.py      (grafiki pomocnicze)
    python prezentacja/zbuduj_prezentacje.py   (plik PPTX)

Wynik: prezentacja/Prezentacja_FIS_BTCUSDT.pptx
Wymaga bibliotek python-pptx i Pillow.

Skrypt bierze z szablonu rozmiar slajdu, a wszystkie slajdy rysuje od nowa we własnym stylu:
czarne tło, szeryfowe tytuły, złote akcenty, fiolet dla bloku ANFIS.
Wykresy pochodzą z matlab/wykresy/ i prezentacja/grafiki/.

Liczby na slajdach pochodzą z uruchomienia demo_mamdani, demo_anfis i demo_hybryda w MATLAB-ie.
Po strojeniu systemu trzeba je tutaj poprawić i zbudować prezentację ponownie.
"""

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt
from lxml import etree

REPO = Path(__file__).resolve().parent.parent
SZABLON = REPO / "requirements" / "Szablon_prezentacji_projekt_FIS_2026-2027.pptx"
WYNIK = REPO / "prezentacja" / "Prezentacja_FIS_BTCUSDT.pptx"

# Repozytorium jest publiczne, więc nazwisk nie trzymamy w kodzie. Jeśli obok skryptu leży plik
# zespol.txt (trzy wiersze, po jednym nazwisku; plik jest w .gitignore), prezentacja z nazwiskami
# zapisuje się pod osobną nazwą, która też jest w .gitignore.
PLIK_ZESPOLU = REPO / "prezentacja" / "zespol.txt"
if PLIK_ZESPOLU.exists():
    ZESPOL = [w.strip() for w in PLIK_ZESPOLU.read_text(encoding="utf-8").splitlines() if w.strip()][:3]
    WYNIK = REPO / "prezentacja" / "Prezentacja_FIS_BTCUSDT_zespol.pptx"
else:
    ZESPOL = ["[Imię i nazwisko]"] * 3
WYKRESY = REPO / "matlab" / "wykresy"
GRAFIKI = REPO / "prezentacja" / "grafiki"

# Styl: czarne tło, szeryfowe tytuły, złoto i fiolet (jak w podglądzie danych projektu).
TLO = RGBColor(0x0B, 0x0B, 0x0C)
KARTA = RGBColor(0x14, 0x14, 0x16)
KRAWEDZ = RGBColor(0x2C, 0x2C, 0x31)
NAGLOWEK_TABELI = RGBColor(0x1E, 0x1E, 0x22)
JASNY_TEKST = RGBColor(0xEC, 0xEB, 0xE6)
CICHY = RGBColor(0x9A, 0x98, 0x8F)
ZLOTO = RGBColor(0xC9, 0xA2, 0x4D)
FIOLET = RGBColor(0x9B, 0x8A, 0xF0)

# Nazwy używane niżej przy slajdach. Wszystkie akcenty są złote, tylko blok ANFIS jest fioletowy.
GRANAT = JASNY_TEKST
SZARY = CICHY
BIALY = KARTA
KORAL = MORSKI = ZIELEN = ZLOTO

CZCIONKA = "Inter"
CZCIONKA_TYTULOW = "DM Serif Display"

# Marginesy. Treść slajdów jest opisana niżej w „starym” układzie (od 0,65 do 12,70 cala
# w poziomie i od 1,70 do 6,80 w pionie). Te funkcje przeliczają ją na układ z marginesem
# 1 cala po bokach i wyraźnym odstępem od góry i dołu.
MARGINES = 1.0
SKALA_X = (13.333 - 2 * MARGINES) / 12.05
GORA_TRESCI, DOL_TRESCI = 1.95, 6.6
SKALA_Y = (DOL_TRESCI - GORA_TRESCI) / 5.1
PRZELICZAJ = True


def poziomo(x, w):
    if not PRZELICZAJ:
        return x, w
    return MARGINES + (x - 0.65) * SKALA_X, w * SKALA_X


def pionowo(y, h):
    if not PRZELICZAJ or y < 1.6:
        return y, h
    return GORA_TRESCI + (y - 1.7) * SKALA_Y, h * SKALA_Y
STOPKA = "Projekt FIS    Inżynieria wiedzy i systemy ekspertowe"


def tekst(slajd, x, y, w, h, wiersze, rozmiar=16, kolor=JASNY_TEKST, gruby=False,
          wyrownanie=PP_ALIGN.LEFT, odstep=8, srodek=False, czcionka=CZCIONKA):
    """Pole tekstowe. `wiersze` to napis albo lista; element listy może być krotką (napis, gruby)."""
    (x, w), (y, h) = poziomo(x, w), pionowo(y, h)
    pole = slajd.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    ramka = pole.text_frame
    ramka.word_wrap = True
    ramka.margin_left = ramka.margin_right = Inches(0.05)
    ramka.margin_top = ramka.margin_bottom = Inches(0.03)
    if srodek:
        ramka.vertical_anchor = MSO_ANCHOR.MIDDLE
    if isinstance(wiersze, str):
        wiersze = [wiersze]
    for nr, wiersz in enumerate(wiersze):
        napis, czy_gruby = wiersz if isinstance(wiersz, tuple) else (wiersz, gruby)
        akapit = ramka.paragraphs[0] if nr == 0 else ramka.add_paragraph()
        akapit.alignment = wyrownanie
        akapit.space_after = Pt(odstep)
        fragment = akapit.add_run()
        fragment.text = napis
        fragment.font.name = czcionka
        fragment.font.size = Pt(rozmiar)
        fragment.font.bold = czy_gruby
        fragment.font.color.rgb = kolor
    return pole


def prostokat(slajd, x, y, w, h, kolor, zaokraglony=False):
    """Prostokąt. Zaokrąglony jest kartą: dostaje cienką krawędź, żeby odcinał się od tła."""
    (x, w), (y, h) = poziomo(x, w), pionowo(y, h)
    ksztalt = MSO_SHAPE.ROUNDED_RECTANGLE if zaokraglony else MSO_SHAPE.RECTANGLE
    figura = slajd.shapes.add_shape(ksztalt, Inches(x), Inches(y), Inches(w), Inches(h))
    figura.fill.solid()
    figura.fill.fore_color.rgb = kolor
    figura.shadow.inherit = False
    if zaokraglony:
        figura.line.color.rgb = KRAWEDZ
        figura.line.width = Pt(0.75)
        figura.adjustments[0] = min(0.5, 0.14 / min(w, h))
    else:
        figura.line.fill.background()
    return figura


def karta(slajd, x, y, w, h, naglowek=None, wiersze=None, rozmiar=16, kolor_naglowka=ZLOTO):
    """Ciemna karta z opcjonalnym nagłówkiem i treścią."""
    prostokat(slajd, x, y, w, h, KARTA, zaokraglony=True)
    gora = y + 0.34
    if naglowek:
        tekst(slajd, x + 0.42, gora, w - 0.84, 0.35, naglowek, rozmiar=11, kolor=kolor_naglowka, gruby=True)
        gora += 0.55
    if wiersze:
        tekst(slajd, x + 0.42, gora, w - 0.84, y + h - gora - 0.25, wiersze, rozmiar=rozmiar)


def obraz(slajd, plik, x, y, w, h):
    """Wstawia obraz w całości, wyśrodkowany w podanym polu, bez zmiany proporcji."""
    (x, w), (y, h) = poziomo(x, w), pionowo(y, h)
    szer_px, wys_px = Image.open(plik).size
    skala = min(w / szer_px, h / wys_px)
    szer, wys = szer_px * skala, wys_px * skala
    slajd.shapes.add_picture(str(plik), Inches(x + (w - szer) / 2), Inches(y + (h - wys) / 2),
                             width=Inches(szer), height=Inches(wys))


def tabela(slajd, x, y, szerokosci, wiersze, rozmiar=13, wys_wiersza=0.5, do_prawej=()):
    """Prawdziwa tabela: pierwszy wiersz to nagłówek, pierwsza kolumna jest pogrubiona."""
    x, _ = poziomo(x, 0)
    y, wys_wiersza = pionowo(y, wys_wiersza)
    szerokosci = [szer * (SKALA_X if PRZELICZAJ else 1) for szer in szerokosci]
    figura = slajd.shapes.add_table(len(wiersze), len(szerokosci), Inches(x), Inches(y),
                                    Inches(sum(szerokosci)), Inches(wys_wiersza * len(wiersze)))
    siatka = figura.table
    # Wyłączamy wbudowany styl tabeli (białe linie i paski); krawędzie rysujemy sami.
    wlasciwosci = figura._element.graphic.graphicData.tbl.tblPr
    wlasciwosci.set("firstRow", "0")
    wlasciwosci.set("bandRow", "0")
    identyfikator = wlasciwosci.find(qn("a:tableStyleId"))
    if identyfikator is not None:
        identyfikator.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"  # „Bez stylu, bez siatki”
    for k, szer in enumerate(szerokosci):
        siatka.columns[k].width = Inches(szer)
    for w, wiersz in enumerate(wiersze):
        siatka.rows[w].height = Inches(wys_wiersza)
        for k, napis in enumerate(wiersz):
            komorka = siatka.cell(w, k)
            komorka.fill.solid()
            komorka.fill.fore_color.rgb = NAGLOWEK_TABELI if w == 0 else KARTA
            komorka.vertical_anchor = MSO_ANCHOR.MIDDLE
            komorka.margin_left = komorka.margin_right = Inches(0.12)
            akapit = komorka.text_frame.paragraphs[0]
            akapit.alignment = PP_ALIGN.RIGHT if k in do_prawej else PP_ALIGN.LEFT
            fragment = akapit.add_run()
            fragment.text = napis
            fragment.font.name = CZCIONKA
            fragment.font.size = Pt(rozmiar)
            fragment.font.bold = w == 0 or k == 0
            fragment.font.color.rgb = ZLOTO if w == 0 else JASNY_TEKST
            dolna_krawedz(komorka)
    return figura


def dolna_krawedz(komorka):
    """Cienka linia pod komórką; pozostałe krawędzie są wyłączone."""
    wlasciwosci = komorka._tc.get_or_add_tcPr()
    for bok in ("a:lnL", "a:lnR", "a:lnT"):
        linia = etree.SubElement(wlasciwosci, qn(bok), w="0")
        etree.SubElement(linia, qn("a:noFill"))
    linia = etree.SubElement(wlasciwosci, qn("a:lnB"), w="9525", cap="flat", cmpd="sng", algn="ctr")
    wypelnienie = etree.SubElement(linia, qn("a:solidFill"))
    etree.SubElement(wypelnienie, qn("a:srgbClr"), val="2C2C31")
    etree.SubElement(linia, qn("a:prstDash"), val="solid")
    # Schemat wymaga, żeby linie stały przed wypełnieniem komórki.
    for element in list(wlasciwosci):
        if element.tag == qn("a:solidFill"):
            wlasciwosci.remove(element)
            wlasciwosci.append(element)


def nowy_slajd(prezentacja):
    slajd = prezentacja.slides.add_slide(prezentacja.slide_layouts[6])  # układ pusty
    for symbol in list(slajd.placeholders):
        symbol._element.getparent().remove(symbol._element)
    slajd.background.fill.solid()
    slajd.background.fill.fore_color.rgb = TLO
    return slajd


def slajd_tresci(prezentacja, numer, tytul, etykieta, kolor_etykiety=ZLOTO):
    """Slajd treści: złoty numer i nazwa części, pod nimi tytuł szeryfowy, na dole stopka."""
    slajd = nowy_slajd(prezentacja)
    # Pola tekstowe mają 0,05 cala wewnętrznego marginesu, stąd przesunięcie w lewo o tyle samo.
    tekst(slajd, 0.60, 0.62, 0.6, 0.3, f"{numer:02d}", rozmiar=11, kolor=ZLOTO, gruby=True, odstep=0)
    tekst(slajd, 1.05, 0.62, 8.0, 0.3, etykieta, rozmiar=11, kolor=CICHY, gruby=True, odstep=0)
    tekst(slajd, 0.60, 0.95, 12.1, 0.75, tytul, rozmiar=27, kolor=JASNY_TEKST, odstep=0, czcionka=CZCIONKA_TYTULOW)
    tekst(slajd, 0.65, 7.2, 12.05, 0.25, STOPKA, rozmiar=8, kolor=CICHY, wyrownanie=PP_ALIGN.RIGHT, odstep=0)
    return slajd


def zbuduj():
    prezentacja = Presentation(str(SZABLON))
    # Usuwamy slajdy-instrukcje z szablonu; zostaje jego rozmiar i motyw.
    lista = prezentacja.slides._sldIdLst
    for wpis in list(lista):
        prezentacja.part.drop_rel(wpis.rId)
        lista.remove(wpis)

    # 1. Tytuł i zespół ------------------------------------------------------------
    global PRZELICZAJ
    PRZELICZAJ = False  # slajd tytułowy ma własny układ, podany wprost
    s = nowy_slajd(prezentacja)
    tekst(s, 0.95, 0.9, 6.0, 0.3, "PROJEKT FIS", rozmiar=12, kolor=ZLOTO, gruby=True, odstep=0)
    tekst(s, 0.95, 1.35, 11.4, 2.3, "Hybrydowy system rozmyty ANFIS–Mamdani wspomagający decyzje inwestycyjne na rynku BTC/USDT",
          rozmiar=36, kolor=JASNY_TEKST, odstep=0, czcionka=CZCIONKA_TYTULOW)
    tekst(s, 0.95, 3.6, 11.2, 0.4, "System wnioskowania rozmytego (FIS)", rozmiar=16, kolor=CICHY, odstep=0)
    tekst(s, 0.95, 4.4, 5.0, 0.3, "ZESPÓŁ", rozmiar=11, kolor=ZLOTO, gruby=True, odstep=0)
    tekst(s, 0.95, 4.8, 5.0, 1.6, ZESPOL, rozmiar=18)
    karta(s, 6.4, 4.25, 5.93, 2.2, "CEL SYSTEMU",
          ["Raz dziennie podpowiada inwestorowi, czy zwiększyć, utrzymać czy zmniejszyć pozycję w BTC.",
           "Wynik: rekomendacja od −100 (sprzedaj) do +100 (kup)."], rozmiar=14)
    tekst(s, 0.95, 6.75, 11.4, 0.3, "Inżynieria wiedzy i systemy ekspertowe    rok akademicki 2026/2027",
          rozmiar=10, kolor=CICHY, odstep=0)
    PRZELICZAJ = True

    # 2. Problem i zastosowanie -----------------------------------------------------
    s = slajd_tresci(prezentacja, 2, "Inwestor potrzebuje jednej czytelnej wskazówki dziennie", "PROBLEM I ZASTOSOWANIE")
    karta(s, 0.65, 1.7, 5.85, 5.1, "PROBLEM, UŻYTKOWNIK, DECYZJA", [
        ("Problem", True),
        "Wskaźniki techniczne dają sprzeczne sygnały, a sztywne progi typu „RSI powyżej 70” zmieniają decyzję skokowo.",
        ("Użytkownik", True),
        "Inwestor indywidualny, który decyduje raz dziennie, po zamknięciu świecy.",
        ("Decyzja", True),
        "Zwiększyć, utrzymać czy zmniejszyć pozycję w BTC.",
    ], rozmiar=17)
    karta(s, 6.85, 1.7, 5.85, 5.1, "DLACZEGO LOGIKA ROZMYTA", [
        "• Wiedza analityków jest opisowa: „rynek wyprzedany”, „trend silny”, „zmienność wysoka”.",
        "• Granice tych pojęć są płynne: RSI 69 i RSI 71 to prawie ta sama sytuacja.",
        "• Reguły da się przeczytać i uzasadnić, więc inwestor wie, skąd wzięła się rekomendacja.",
        "• Zamiast skoku na jednym progu jest przejście: wynik zmienia się na pewnym odcinku wartości.",
    ], rozmiar=17, kolor_naglowka=MORSKI)

    # 3. Wejścia i wyjścia -----------------------------------------------------------
    s = slajd_tresci(prezentacja, 3, "Pięć wskaźników ze świec, jedno wyjście: rekomendacja", "WEJŚCIA I WYJŚCIE", MORSKI)
    tabela(s, 0.65, 1.7, [3.1, 1.6, 1.5, 3.9, 1.95], [
        ["Zmienna", "Zakres", "Jednostka", "Jak ją pozyskujemy", "Trafia do"],
        ["RSI z 14 dni", "0 do 100", "punkty", "z cen zamknięcia", "Mamdani"],
        ["Trend", "−30 do +30", "%", "cena względem średniej z 50 dni", "Mamdani"],
        ["Średnia zmienność", "0 do 15", "% ceny", "średni zakres dnia z 14 dni (ATR)", "ANFIS"],
        ["Zakres dnia", "0 do 20", "% ceny", "maksimum minus minimum dnia", "ANFIS"],
        ["Wolumen względny", "0 do 5", "krotność", "wolumen względem średniej z 20 dni", "ANFIS"],
        ["Prognoza zmienności", "0 do 15", "% ceny", "wyjście bloku ANFIS", "Mamdani"],
        ["Rekomendacja (wyjście)", "−100 do +100", "punkty", "wyjście systemu Mamdani", "inwestor"],
    ], rozmiar=13, wys_wiersza=0.55)
    tekst(s, 0.65, 6.3, 12.0, 0.6,
          "Dane: 2525 świec dziennych BTC/USDT z publicznego API giełdy Binance, od 1 stycznia 2020 do 29 listopada 2026, bez luk. "
          "Wszystkie wejścia są obserwowalne: liczymy je wprost z cen i wolumenu.", rozmiar=12, kolor=SZARY)

    # 4. Typ i architektura FIS -------------------------------------------------------
    s = slajd_tresci(prezentacja, 4, "ANFIS przewiduje zmienność, Mamdani wydaje rekomendację", "TYP I ARCHITEKTURA FIS", FIOLET)
    prostokat(s, 0.65, 1.7, 12.05, 3.6, BIALY, zaokraglony=True)
    obraz(s, GRAFIKI / "architektura.png", 0.9, 1.8, 11.55, 3.4)
    kolumny = [
        ("Mamdani", "Wiedza o rynku jest opisowa, a wynik ma dać się przeczytać i uzasadnić."),
        ("ANFIS", "Zmienności nie opiszemy regułami z głowy, ale grupuje się ona w czasie, więc da się jej nauczyć z danych."),
        ("Połączenie", "Prognoza ANFIS jest trzecim wejściem systemu Mamdani."),
    ]
    for nr, (naglowek, zdanie) in enumerate(kolumny):
        tekst(s, 0.65 + nr * 4.1, 5.5, 3.85, 1.5, [(naglowek, True), zdanie], rozmiar=14, odstep=4)

    # 5. Zbiory rozmyte ---------------------------------------------------------------
    s = slajd_tresci(prezentacja, 5, "Trzy zbiory na zmienną: dwa trapezy i trójkąt", "ZMIENNE LINGWISTYCZNE I ZBIORY", ZIELEN)
    prostokat(s, 0.65, 1.7, 7.6, 5.1, BIALY, zaokraglony=True)
    obraz(s, WYKRESY / "funkcje_przynaleznosci.png", 0.8, 1.85, 7.3, 4.8)
    karta(s, 8.55, 1.7, 4.15, 5.1, "PARAMETRY FUNKCJI", [
        ("RSI [punkty]", True),
        "wyprzedany [0 0 30 45], neutralny [30 50 70], wykupiony [55 70 100 100]",
        ("Trend [%]", True),
        "spadkowy [−30 −30 −15 0], boczny [−10 0 10], wzrostowy [0 15 30 30]",
        ("Zmienność [%]", True),
        "niska [0 0 2 4], średnia [2 5 8], wysoka [6 10 15 15]",
        ("Rekomendacja", True),
        "sprzedaj [−100 −100 −60 −10], trzymaj [−40 0 40], kup [10 60 100 100]",
    ], rozmiar=12, kolor_naglowka=ZIELEN)

    # 6. Baza wiedzy ------------------------------------------------------------------
    s = slajd_tresci(prezentacja, 6, "27 reguł: trend prowadzi, RSI koryguje, zmienność hamuje", "ROZMYTA BAZA WIEDZY")
    prostokat(s, 0.65, 1.7, 12.05, 3.75, BIALY, zaokraglony=True)
    obraz(s, GRAFIKI / "baza_regul.png", 0.9, 1.8, 11.55, 3.55)
    tekst(s, 0.65, 5.6, 12.05, 1.4, [
        "Przykład: JEŻELI RSI jest wyprzedany I trend jest wzrostowy I zmienność jest niska TO rekomendacja jest kup.",
        "Operatory: I = minimum, implikacja = minimum, agregacja = maksimum, wyostrzanie = środek ciężkości.",
        "Źródło wiedzy: zasady analizy technicznej (podążanie za trendem, RSI jako sygnał wykupienia i wyprzedania).",
    ], rozmiar=13, odstep=5)

    # 7. Implementacja i demo -----------------------------------------------------------
    s = slajd_tresci(prezentacja, 7, "Python liczy wskaźniki, MATLAB buduje i uczy system", "IMPLEMENTACJA I DEMO", MORSKI)
    karta(s, 0.65, 1.7, 5.85, 5.1, "ŚRODOWISKO I PLIKI", [
        "Python 3 (bez dodatkowych bibliotek) oraz MATLAB R2026b z Fuzzy Logic Toolbox.",
        ("policz_wskazniki.py", True), "liczy wskaźniki ze świec dziennych",
        ("zbuduj_mamdani.m", True), "tworzy system Mamdani z tabeli relacji",
        ("zbuduj_anfis.m", True), "tworzy i uczy blok ANFIS",
        ("demo_mamdani.m, demo_anfis.m, demo_hybryda.m", True), "scenariusze, uczenie ANFIS, cały układ",
    ], rozmiar=14)
    karta(s, 6.85, 1.7, 5.85, 5.1, "DEMO NA ŻYWO", [
        "1. Uruchamiamy demo_mamdani: tabela sześciu scenariuszy i wykresy.",
        "2. Otwieramy rekomendacja_btc.fis w Fuzzy Logic Designer i zmieniamy wejścia w podglądzie reguł.",
        "3. Uruchamiamy demo_anfis: uczenie i błąd prognozy.",
        "4. Uruchamiamy demo_hybryda: rekomendacja układu ANFIS + Mamdani na dziś.",
        "Kod i dane: github.com/FalconDevX/btcusdtpredictor",
    ], rozmiar=16, kolor_naglowka=MORSKI)

    # 8. Scenariusze ------------------------------------------------------------------
    s = slajd_tresci(prezentacja, 8, "Sześć scenariuszy, każdy z oczekiwaną rekomendacją", "SCENARIUSZE WNIOSKOWANIA", ZIELEN)
    tabela(s, 0.65, 1.7, [4.6, 1.1, 1.3, 1.6, 1.75, 1.7], [
        ["Scenariusz", "RSI", "Trend", "Zmienność", "Rekomendacja", "Odczyt"],
        ["Dołek w trendzie wzrostowym", "25", "+12%", "2,0%", "+64,6", "kup"],
        ["Rynek boczny, spokojny", "50", "0%", "3,0%", "0,0", "trzymaj"],
        ["Odbicie w trendzie spadkowym", "80", "−12%", "3,0%", "−61,4", "sprzedaj"],
        ["Silna hossa, rynek wykupiony", "75", "+18%", "2,5%", "0,0", "trzymaj"],
        ["Krach, wysoka zmienność", "45", "−20%", "9,0%", "−64,1", "sprzedaj"],
        ["Wzrost przy bardzo wysokiej zmienności", "30", "+10%", "11,0%", "0,0", "trzymaj"],
    ], rozmiar=14, wys_wiersza=0.58, do_prawej=(1, 2, 3, 4))
    tekst(s, 0.65, 6.0, 12.0, 0.9, [
        "Wszystkie sześć wyników zgadza się z oczekiwaniem. System nie kupuje rynku wykupionego i wstrzymuje się przy bardzo wysokiej zmienności.",
        "Odczyt słowny: powyżej +25 „kup”, poniżej −25 „sprzedaj”, pomiędzy „trzymaj” (progi umowne).",
    ], rozmiar=12, kolor=SZARY, odstep=4)

    # 9. Trendy i powierzchnie -----------------------------------------------------------
    s = slajd_tresci(prezentacja, 9, "Płaskie strefy decyzji i strome przejścia między nimi", "ANALIZA TRENDÓW", FIOLET)
    prostokat(s, 0.65, 1.7, 12.05, 4.25, BIALY, zaokraglony=True)
    obraz(s, WYKRESY / "powierzchnie.png", 0.8, 1.8, 11.75, 4.05)
    tekst(s, 0.65, 6.1, 12.05, 0.9, [
        "Płasko tam, gdzie działa jedna reguła, stromo tam, gdzie zbiory na siebie nachodzą (do 13 punktów na 1% zakresu wejścia). Rekomendacja rośnie z trendem, spada przy wykupionym RSI.",
        "Trzecie wejście jest na każdym wykresie stałe: RSI 50, trend 0%, zmienność 3%.",
    ], rozmiar=12, kolor=SZARY, odstep=4)

    # 10. Symulacja w czasie --------------------------------------------------------------
    s = slajd_tresci(prezentacja, 10, "ANFIS + Mamdani najczęściej każe trzymać: 77% dni", "SYMULACJA W CZASIE", MORSKI)
    prostokat(s, 0.65, 1.7, 8.4, 5.1, BIALY, zaokraglony=True)
    obraz(s, WYKRESY / "symulacja_w_czasie.png", 0.8, 1.85, 8.1, 4.8)
    karta(s, 9.35, 1.7, 3.35, 5.1, "CO WIDAĆ", [
        "2476 dni, Mamdani z prognozą ANFIS: kup 21%, trzymaj 77%, sprzedaj 2%.",
        "W ostatnim roku przy spadkach system każe trzymać, a nie sprzedawać: ani jednego „sprzedaj”.",
        "System reaguje z opóźnieniem, bo trend liczymy ze średniej z 50 dni.",
    ], rozmiar=15, kolor_naglowka=MORSKI)

    # 11. ANFIS ---------------------------------------------------------------------------
    s = slajd_tresci(prezentacja, 11, "ANFIS bije prognozy naiwne, ale uczenie nic nie daje", "OCENA BLOKU ANFIS", FIOLET)
    prostokat(s, 0.65, 1.7, 5.9, 4.1, BIALY, zaokraglony=True)
    obraz(s, GRAFIKI / "bledy_prognozy.png", 0.8, 1.85, 5.6, 3.8)
    prostokat(s, 6.8, 1.7, 5.9, 4.1, BIALY, zaokraglony=True)
    obraz(s, WYKRESY / "anfis_przebieg_uczenia.png", 6.95, 1.85, 5.6, 3.8)
    tekst(s, 0.65, 5.95, 12.05, 1.1, [
        "Podział w czasie, bez losowania: 1732 dni uczących, 371 walidacyjnych, 372 testowe (ostatni rok).",
        "Błąd 1,86 jest niższy niż w prognozach naiwnych (2,19 i 1,98), ale minimalnie wyższy niż w regresji liniowej (1,84).",
        "Najlepsza jest epoka 1 z 60: błąd uczący stoi w miejscu, a walidacyjny powoli rośnie.",
    ], rozmiar=12, kolor=SZARY, odstep=4)

    # 12. Ocena i strojenie ------------------------------------------------------------------
    s = slajd_tresci(prezentacja, 12, "Prognoza ANFIS prawie nie zmienia decyzji systemu", "OCENA POPRAWNOŚCI I STROJENIE")
    karta(s, 0.65, 1.7, 3.85, 5.1, "CO DZIAŁA", [
        "• 6 z 6 scenariuszy zgodnych z oczekiwaniem.",
        "• Powierzchnie zgodne z intuicją i wiedzą z analizy technicznej.",
        "• ANFIS lepszy od obu prognoz naiwnych na danych, których nie widział.",
    ], rozmiar=15, kolor_naglowka=ZIELEN)
    karta(s, 4.75, 1.7, 3.85, 5.1, "OGRANICZENIA", [
        "• Wersja z ANFIS różni się od wersji bez niego średnio o 1,3 punktu.",
        "• Uczenie ANFIS nie poprawia modelu po pierwszej epoce.",
        "• Trend wychodzi poza zakres ±30% w 110 z 2476 dni i jest przycinany.",
        "• System nie uwzględnia prowizji ani wiadomości z rynku.",
    ], rozmiar=15)
    karta(s, 8.85, 1.7, 3.85, 5.1, "PLAN STROJENIA", [
        "• Zawęzić zbiory zmienności w Mamdani, żeby prognoza realnie wpływała na wynik.",
        "• Sprawdzić inne ustawienia ANFIS: liczbę zbiorów i krok uczenia.",
        "• Poszerzyć zakres trendu albo zmienić sposób jego liczenia.",
        "Strojenie nie zostało jeszcze wykonane.",
    ], rozmiar=15, kolor_naglowka=FIOLET)

    # 13. Wnioski i podział pracy ---------------------------------------------------------------
    s = slajd_tresci(prezentacja, 13, "Uzasadnialne reguły dają czytelną rekomendację", "WNIOSKI I PODZIAŁ PRACY", ZIELEN)
    karta(s, 0.65, 1.7, 5.85, 5.1, "NAJWAŻNIEJSZY WNIOSEK", [
        "Cel został osiągnięty: system zamienia trzy liczby na jedną rekomendację, a każdą decyzję da się wytłumaczyć regułą.",
        "ANFIS przewiduje zmienność lepiej niż prognozy naiwne, ale rady systemu nie dały przewagi nad trzymaniem BTC (62 wobec 70 ze 100 w roku testowym).",
        "Odbiorca: inwestor indywidualny. System jest wsparciem decyzji, a nie poradą inwestycyjną.",
    ], rozmiar=16, kolor_naglowka=ZIELEN)
    karta(s, 6.85, 1.7, 5.85, 5.1, "PODZIAŁ PRACY", [
        *[f"{osoba}: [zakres odpowiedzialności]" for osoba in
          (ZESPOL if PLIK_ZESPOLU.exists() else ["Osoba 1", "Osoba 2", "Osoba 3"])],
        ("Narzędzia generatywne", True),
        "Claude (Anthropic): pisanie i debugowanie kodu, wykresy, redakcja materiałów. Zespół sprawdził wyniki i odpowiada za całość.",
    ], rozmiar=16, kolor_naglowka=MORSKI)

    prezentacja.save(str(WYNIK))
    print("Zapisano", WYNIK, "- slajdów:", len(prezentacja.slides))


if __name__ == "__main__":
    zbuduj()
