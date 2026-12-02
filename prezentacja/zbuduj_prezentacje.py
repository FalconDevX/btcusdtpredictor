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

PLIK_ZESPOLU = REPO / "prezentacja" / "zespol.txt"
if PLIK_ZESPOLU.exists():
    ZESPOL = [w.strip() for w in PLIK_ZESPOLU.read_text(encoding="utf-8").splitlines() if w.strip()][:3]
    WYNIK = REPO / "prezentacja" / "Prezentacja_FIS_BTCUSDT_zespol.pptx"
else:
    ZESPOL = ["[Imię i nazwisko]"] * 3
WYKRESY = REPO / "matlab" / "wykresy"
GRAFIKI = REPO / "prezentacja" / "grafiki"

TLO = RGBColor(0x0B, 0x0B, 0x0C)
KARTA = RGBColor(0x14, 0x14, 0x16)
KRAWEDZ = RGBColor(0x2C, 0x2C, 0x31)
NAGLOWEK_TABELI = RGBColor(0x1E, 0x1E, 0x22)
JASNY_TEKST = RGBColor(0xEC, 0xEB, 0xE6)
CICHY = RGBColor(0x9A, 0x98, 0x8F)
ZLOTO = RGBColor(0xC9, 0xA2, 0x4D)
FIOLET = RGBColor(0x9B, 0x8A, 0xF0)

GRANAT = JASNY_TEKST
SZARY = CICHY
BIALY = KARTA
KORAL = MORSKI = ZIELEN = ZLOTO

CZCIONKA = "Inter"
CZCIONKA_TYTULOW = "DM Serif Display"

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
    prostokat(slajd, x, y, w, h, KARTA, zaokraglony=True)
    gora = y + 0.34
    if naglowek:
        tekst(slajd, x + 0.42, gora, w - 0.84, 0.35, naglowek, rozmiar=11, kolor=kolor_naglowka, gruby=True)
        gora += 0.55
    if wiersze:
        tekst(slajd, x + 0.42, gora, w - 0.84, y + h - gora - 0.25, wiersze, rozmiar=rozmiar)


def obraz(slajd, plik, x, y, w, h):
    (x, w), (y, h) = poziomo(x, w), pionowo(y, h)
    szer_px, wys_px = Image.open(plik).size
    skala = min(w / szer_px, h / wys_px)
    szer, wys = szer_px * skala, wys_px * skala
    slajd.shapes.add_picture(str(plik), Inches(x + (w - szer) / 2), Inches(y + (h - wys) / 2),
                             width=Inches(szer), height=Inches(wys))


def tabela(slajd, x, y, szerokosci, wiersze, rozmiar=13, wys_wiersza=0.5, do_prawej=()):
    x, _ = poziomo(x, 0)
    y, wys_wiersza = pionowo(y, wys_wiersza)
    szerokosci = [szer * (SKALA_X if PRZELICZAJ else 1) for szer in szerokosci]
    figura = slajd.shapes.add_table(len(wiersze), len(szerokosci), Inches(x), Inches(y),
                                    Inches(sum(szerokosci)), Inches(wys_wiersza * len(wiersze)))
    siatka = figura.table
    wlasciwosci = figura._element.graphic.graphicData.tbl.tblPr
    wlasciwosci.set("firstRow", "0")
    wlasciwosci.set("bandRow", "0")
    identyfikator = wlasciwosci.find(qn("a:tableStyleId"))
    if identyfikator is not None:
        identyfikator.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"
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
    wlasciwosci = komorka._tc.get_or_add_tcPr()
    for bok in ("a:lnL", "a:lnR", "a:lnT"):
        linia = etree.SubElement(wlasciwosci, qn(bok), w="0")
        etree.SubElement(linia, qn("a:noFill"))
    linia = etree.SubElement(wlasciwosci, qn("a:lnB"), w="9525", cap="flat", cmpd="sng", algn="ctr")
    wypelnienie = etree.SubElement(linia, qn("a:solidFill"))
    etree.SubElement(wypelnienie, qn("a:srgbClr"), val="2C2C31")
    etree.SubElement(linia, qn("a:prstDash"), val="solid")
    for element in list(wlasciwosci):
        if element.tag == qn("a:solidFill"):
            wlasciwosci.remove(element)
            wlasciwosci.append(element)


def nowy_slajd(prezentacja):
    slajd = prezentacja.slides.add_slide(prezentacja.slide_layouts[6])
    for symbol in list(slajd.placeholders):
        symbol._element.getparent().remove(symbol._element)
    slajd.background.fill.solid()
    slajd.background.fill.fore_color.rgb = TLO
    return slajd


def slajd_tresci(prezentacja, numer, tytul, etykieta, kolor_etykiety=ZLOTO):
    slajd = nowy_slajd(prezentacja)
    tekst(slajd, 0.60, 0.62, 0.6, 0.3, f"{numer:02d}", rozmiar=11, kolor=ZLOTO, gruby=True, odstep=0)
    tekst(slajd, 1.05, 0.62, 8.0, 0.3, etykieta, rozmiar=11, kolor=CICHY, gruby=True, odstep=0)
    tekst(slajd, 0.60, 0.95, 12.1, 0.75, tytul, rozmiar=27, kolor=JASNY_TEKST, odstep=0, czcionka=CZCIONKA_TYTULOW)
    tekst(slajd, 0.65, 7.2, 12.05, 0.25, STOPKA, rozmiar=8, kolor=CICHY, wyrownanie=PP_ALIGN.RIGHT, odstep=0)
    return slajd


def zbuduj():
    prezentacja = Presentation(str(SZABLON))
    lista = prezentacja.slides._sldIdLst
    for wpis in list(lista):
        prezentacja.part.drop_rel(wpis.rId)
        lista.remove(wpis)

    global PRZELICZAJ
    PRZELICZAJ = False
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

    licznik = iter(range(2, 100))

    s = slajd_tresci(prezentacja, next(licznik), "Inwestor potrzebuje jednej czytelnej wskazówki dziennie", "PROBLEM I ZASTOSOWANIE")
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

    s = slajd_tresci(prezentacja, next(licznik), "Pięć wskaźników ze świec, jedno wyjście: rekomendacja", "WEJŚCIA I WYJŚCIE", MORSKI)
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

    s = slajd_tresci(prezentacja, next(licznik), "ANFIS przewiduje zmienność, Mamdani wydaje rekomendację", "TYP I ARCHITEKTURA FIS", FIOLET)
    prostokat(s, 0.65, 1.7, 12.05, 3.6, BIALY, zaokraglony=True)
    obraz(s, GRAFIKI / "architektura.png", 0.9, 1.8, 11.55, 3.4)
    kolumny = [
        ("Mamdani", "Wiedza o rynku jest opisowa, a wynik ma dać się przeczytać i uzasadnić."),
        ("ANFIS", "Kierunku ceny nie da się przewidzieć, ale zmienność tak: nerwowe dni przychodzą seriami, więc model uczy się jej z danych."),
        ("Połączenie", "Prognoza zmienności na jutro jest trzecim wejściem systemu Mamdani i uruchamia reguły ostrożności."),
    ]
    for nr, (naglowek, zdanie) in enumerate(kolumny):
        tekst(s, 0.65 + nr * 4.1, 5.5, 3.85, 1.5, [(naglowek, True), zdanie], rozmiar=14, odstep=4)

    s = slajd_tresci(prezentacja, next(licznik), "Trzy zbiory na zmienną: dwa trapezy i trójkąt", "ZMIENNE LINGWISTYCZNE I ZBIORY", ZIELEN)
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

    s = slajd_tresci(prezentacja, next(licznik), "ANFIS: dwa dzwony na wejście i 8 reguł z wzorem liniowym", "ZMIENNE LINGWISTYCZNE I ZBIORY", FIOLET)
    prostokat(s, 0.65, 1.7, 12.05, 3.0, BIALY, zaokraglony=True)
    obraz(s, WYKRESY / "anfis_dzwony.png", 0.8, 1.78, 11.75, 2.85)
    karta(s, 0.65, 4.9, 3.85, 1.9, "ZBIORY", [
        "Krzywe Gaussa, po dwie na wejście: niski i wysoki. Środki na krańcach danych, szerokość σ 8,35 / 6,90 / 1,98.",
    ], rozmiar=12, kolor_naglowka=FIOLET)
    karta(s, 4.75, 4.9, 3.85, 1.9, "REGUŁY", [
        "2 × 2 × 2 = 8 reguł Sugeno. Wynik reguły: p·zakres + q·średnia + r·wolumen + s. Razem 44 parametry.",
    ], rozmiar=12, kolor_naglowka=FIOLET)
    karta(s, 8.85, 4.9, 3.85, 1.9, "UCZENIE", [
        "Hybrydowe: wzory metodą najmniejszych kwadratów, zbiory gradientem. 60 epok, wybór po błędzie walidacyjnym.",
    ], rozmiar=12, kolor_naglowka=FIOLET)

    s = slajd_tresci(prezentacja, next(licznik), "27 reguł: trend prowadzi, RSI koryguje, zmienność hamuje", "ROZMYTA BAZA WIEDZY")
    prostokat(s, 0.65, 1.7, 12.05, 3.75, BIALY, zaokraglony=True)
    obraz(s, GRAFIKI / "baza_regul.png", 0.9, 1.8, 11.55, 3.55)
    tekst(s, 0.65, 5.6, 12.05, 1.4, [
        "Przykład: JEŻELI RSI jest wyprzedany I trend jest wzrostowy I zmienność jest niska TO rekomendacja jest kup.",
        "Operatory: I = minimum, implikacja = minimum, agregacja = maksimum, wyostrzanie = środek ciężkości.",
        "Źródło wiedzy: zasady analizy technicznej (podążanie za trendem, RSI jako sygnał wykupienia i wyprzedania, ostrożność przy dużej zmienności).",
    ], rozmiar=13, odstep=5)

    s = slajd_tresci(prezentacja, next(licznik), "Python liczy wskaźniki, MATLAB buduje i uczy system", "IMPLEMENTACJA I DEMO", MORSKI)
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
        "Wykresy obracamy i przybliżamy po otwarciu: pokaz_wykresy.",
        "Kod i dane: github.com/FalconDevX/btcusdtpredictor",
    ], rozmiar=15, kolor_naglowka=MORSKI)

    s = slajd_tresci(prezentacja, next(licznik), "Sześć scenariuszy, każdy z oczekiwaną rekomendacją", "SCENARIUSZE WNIOSKOWANIA", ZIELEN)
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

    s = slajd_tresci(prezentacja, next(licznik), "Płaskie strefy decyzji i strome przejścia między nimi", "ANALIZA TRENDÓW", FIOLET)
    prostokat(s, 0.65, 1.7, 12.05, 4.25, BIALY, zaokraglony=True)
    obraz(s, WYKRESY / "powierzchnie.png", 0.8, 1.8, 11.75, 4.05)
    tekst(s, 0.65, 6.1, 12.05, 0.9, [
        "Płasko tam, gdzie działa jedna reguła, stromo tam, gdzie zbiory na siebie nachodzą (do 13 punktów na 1% zakresu wejścia). Rekomendacja rośnie z trendem, spada przy wykupionym RSI.",
        "Trzecie wejście jest na każdym wykresie stałe: RSI 50, trend 0%, zmienność 3%.",
    ], rozmiar=12, kolor=SZARY, odstep=4)

    s = slajd_tresci(prezentacja, next(licznik), "ANFIS bije prognozy naiwne, ale uczenie nic nie daje", "OCENA BLOKU ANFIS", FIOLET)
    prostokat(s, 0.65, 1.7, 5.9, 4.1, BIALY, zaokraglony=True)
    obraz(s, GRAFIKI / "bledy_prognozy.png", 0.8, 1.85, 5.6, 3.8)
    prostokat(s, 6.8, 1.7, 5.9, 4.1, BIALY, zaokraglony=True)
    obraz(s, WYKRESY / "anfis_przebieg_uczenia.png", 6.95, 1.85, 5.6, 3.8)
    tekst(s, 0.65, 5.95, 12.05, 1.1, [
        "Podział w czasie, bez losowania: 1732 dni uczących, 371 walidacyjnych, 372 testowe (ostatni rok).",
        "Błąd 1,86 jest niższy niż w prognozach naiwnych (2,19 i 1,98), ale minimalnie wyższy niż w regresji liniowej (1,84): zależność jest prawie liniowa.",
        "Najlepsza jest epoka 1 z 60: już pierwsze dopasowanie metodą najmniejszych kwadratów jest najlepsze, dalsze uczenie tylko dopasowuje się do szumu.",
    ], rozmiar=12, kolor=SZARY, odstep=4)

    s = slajd_tresci(prezentacja, next(licznik), "System kupuje z opóźnieniem i prawie nie sprzedaje", "SYMULACJA W CZASIE", MORSKI)
    prostokat(s, 0.65, 1.7, 8.4, 5.1, BIALY, zaokraglony=True)
    obraz(s, WYKRESY / "symulacja_w_czasie.png", 0.8, 1.85, 8.1, 4.8)
    karta(s, 9.35, 1.7, 3.35, 5.1, "CO WIDAĆ", [
        "Ostatni rok: „kup” w 47 dniach, „sprzedaj” w żadnym.",
        "„Kup” pada po wzrostach: dzień po szczycie 14.01 i jeszcze w trakcie spadków w czerwcu i listopadzie.",
        "Powód: trend liczymy ze średniej z 50 dni, która spóźnia się za ceną. Cała historia: kup 21%, trzymaj 77%, sprzedaj 2%.",
    ], rozmiar=13, kolor_naglowka=MORSKI)

    s = slajd_tresci(prezentacja, next(licznik), "Prognoza ANFIS zmienia decyzję w 10 z 372 dni", "OCENA POPRAWNOŚCI")
    prostokat(s, 0.65, 1.7, 8.4, 5.1, BIALY, zaokraglony=True)
    obraz(s, WYKRESY / "hybryda_porownanie.png", 0.8, 1.85, 8.1, 4.8)
    karta(s, 9.35, 1.7, 3.35, 5.1, "CO WIDAĆ", [
        "Z ANFIS i bez niego rekomendacja różni się średnio o 1,5 punktu; białe kółka to dni z inną decyzją.",
        "ANFIS najczęściej łagodzi „sprzedaj”, gdy przewiduje spokojniejszy rynek.",
        "Portfel ze 100: 62,1 z ANFIS, 61,7 bez, 70,1 przy „kup i trzymaj”.",
        "Działa: 6 z 6 scenariuszy, ANFIS lepszy od prognoz naiwnych.",
    ], rozmiar=13, kolor_naglowka=MORSKI)

    s = slajd_tresci(prezentacja, next(licznik), "Strojenie: co zmieniliśmy i z jakim efektem", "STROJENIE", FIOLET)
    tabela(s, 0.65, 1.7, [4.9, 7.15], [
        ["Zmiana", "Efekt"],
        ["Reguła „RSI neutralny i trend spadkowy”: sprzedaj tylko przy wysokiej zmienności",
         "„sprzedaj” w 4% dni zamiast 15%; po nim cena średnio spada (−0,8% w 30 dni), wcześniej rosła. Zostaje w systemie."],
        ["ANFIS: 3 zbiory na wejście i dłuższe uczenie",
         "przeuczenie: błąd testowy 1,87–2,37 zamiast 1,86, więc zostały 2 zbiory i 8 reguł"],
        ["Test: ANFIS przewiduje zmienność na tydzień zamiast na jutro",
         "lepsza prognoza i działające uczenie, ale decyzje prawie bez zmian (dodatek, slajd 19)"],
        ["Test: reguły bez ograniczeń, kupuj i sprzedawaj według trendu",
         "sprzedaje na dołkach, wynik 2020–2026 gorszy: 284 zamiast 512 (dodatek, slajd 20)"],
        ["Test: trend ze średniej z 10, 20 lub 30 dni zamiast 50",
         "wynik zależy od okresu; żaden wariant nie bije „kup i trzymaj” na całej historii (dodatek, slajd 21)"],
    ], rozmiar=12, wys_wiersza=0.72)
    tekst(s, 0.65, 6.3, 12.05, 0.6,
          "Każdą zmianę i jej efekt opisuje docs/STROJENIE.md. Testy nie zmieniają głównego systemu: osobne skrypty test_*.m w folderze matlab.",
          rozmiar=12, kolor=SZARY)

    s = slajd_tresci(prezentacja, next(licznik), "Uzasadnialne reguły dają czytelną rekomendację", "WNIOSKI I PODZIAŁ PRACY", ZIELEN)
    prostokat(s, 0.65, 1.7, 5.85, 2.55, BIALY, zaokraglony=True)
    obraz(s, WYKRESY / "ocena_strategii.png", 0.75, 1.75, 5.65, 2.45)
    karta(s, 0.65, 4.45, 5.85, 2.35, "NAJWAŻNIEJSZY WNIOSEK", [
        "Każdą decyzję da się wytłumaczyć regułą, ale rady systemu nie pokonały „kup i trzymaj” (62 wobec 70 ze 100 w roku testowym).",
        "Testy szybszego trendu i reguł bez ograniczeń pokazały, że same wskaźniki ceny nie wystarczą. System wspiera decyzję, nie jest poradą inwestycyjną.",
    ], rozmiar=12, kolor_naglowka=ZIELEN)
    karta(s, 6.85, 1.7, 5.85, 5.1, "PODZIAŁ PRACY", [
        *[f"{osoba}: [zakres odpowiedzialności]" for osoba in
          (ZESPOL if PLIK_ZESPOLU.exists() else ["Osoba 1", "Osoba 2", "Osoba 3"])],
        ("Narzędzia generatywne", True),
        "Claude (Anthropic): pisanie i debugowanie kodu, wykresy, redakcja materiałów. Zespół sprawdził wyniki i odpowiada za całość.",
    ], rozmiar=16, kolor_naglowka=MORSKI)

    s = slajd_tresci(prezentacja, next(licznik), "Każdy wskaźnik to prosty wzór na cenach i wolumenie", "DODATEK: WSKAŹNIKI", MORSKI)
    prostokat(s, 0.65, 1.7, 12.05, 4.35, BIALY, zaokraglony=True)
    obraz(s, GRAFIKI / "wskazniki.png", 0.8, 1.8, 11.75, 4.15)
    tekst(s, 0.65, 6.2, 12.05, 0.8, [
        "Wszystkie wejścia są względne (procent ceny, krotność średniej), więc mają podobny zakres w 2020 i w 2026 roku, choć cena BTC wzrosła kilkukrotnie.",
        "Wskaźniki liczy python/policz_wskazniki.py i zapisuje do data/wskazniki_1d.csv.",
    ], rozmiar=12, kolor=SZARY, odstep=4)

    s = slajd_tresci(prezentacja, next(licznik), "Czego nauczył się ANFIS: prognoza rośnie z dzisiejszą zmiennością", "DODATEK: BLOK ANFIS", FIOLET)
    prostokat(s, 0.65, 1.7, 7.6, 5.1, BIALY, zaokraglony=True)
    obraz(s, WYKRESY / "anfis_powierzchnia.png", 0.8, 1.85, 7.3, 4.8)
    karta(s, 8.55, 1.7, 4.15, 5.1, "JAK CZYTAĆ", [
        "Oś pionowa to prognoza zakresu dnia na jutro, wolumen jest stały.",
        "Tam, gdzie są dane (zakres dziś bliski średniej), prognoza rośnie razem z oboma wejściami: po nerwowych dniach przychodzą nerwowe dni.",
        "W rogach, gdzie danych nie ma, wzory liniowe dają bzdury, nawet −40%. Dlatego wejścia przycinamy do zakresu z uczenia, a prognozę do 0–15%.",
    ], rozmiar=13, kolor_naglowka=FIOLET)

    s = slajd_tresci(prezentacja, next(licznik), "Prognoza trafia w poziom zmienności, nie w pojedyncze skoki", "DODATEK: BLOK ANFIS", FIOLET)
    prostokat(s, 0.65, 1.7, 12.05, 3.95, BIALY, zaokraglony=True)
    obraz(s, WYKRESY / "anfis_prognoza_test.png", 0.8, 1.8, 11.75, 3.75)
    tekst(s, 0.65, 5.85, 12.05, 1.2, [
        "Ostatni rok, którego model nie widział przy uczeniu. Prognoza (złota) idzie za poziomem zmienności: rośnie w nerwowych okresach, spada w spokojnych.",
        "Pojedynczych skoków nie przewiduje (luty: 17,5% w rzeczywistości, prognoza do 10%) i reaguje na nie dopiero następnego dnia.",
        "Zakres jednego dnia to w dużej części szum, dlatego błąd nie może spaść dużo niżej.",
    ], rozmiar=12, kolor=SZARY, odstep=4)

    s = slajd_tresci(prezentacja, next(licznik), "Test: prognoza na tydzień jest lepsza, decyzje prawie te same", "DODATEK: TESTY STROJENIA", FIOLET)
    prostokat(s, 0.65, 1.7, 12.05, 3.95, BIALY, zaokraglony=True)
    obraz(s, WYKRESY / "test_horyzont_7.png", 0.8, 1.8, 11.75, 3.75)
    tekst(s, 0.65, 5.85, 12.05, 1.2, [
        "Cel ANFIS: średni zakres dnia w najbliższych 7 dniach. Błąd 1,27 wobec 1,38 dla średniej z 14 dni i 1,28 dla regresji, więc ANFIS wygrywa z regresją.",
        "Uczenie zaczyna działać: najlepsza epoka 56 zamiast 1. Decyzja zmienia się jednak tylko w 15 dniach z 371.",
        "Portfel przy decyzji raz w tygodniu zależy od dnia startu (63–83 ze 100), więc z jednego roku nie da się go uczciwie ocenić.",
    ], rozmiar=12, kolor=SZARY, odstep=4)

    s = slajd_tresci(prezentacja, next(licznik), "Test: bez hamulców system sprzedaje na dołkach", "DODATEK: TESTY STROJENIA", FIOLET)
    prostokat(s, 0.65, 1.7, 7.6, 5.1, BIALY, zaokraglony=True)
    obraz(s, WYKRESY / "test_bez_ograniczen.png", 0.8, 1.85, 7.3, 4.8)
    karta(s, 8.55, 1.7, 4.15, 5.1, "CO SPRAWDZILIŚMY", [
        "Jedna symetryczna tabela reguł dla każdej zmienności: trend wzrostowy kup, spadkowy sprzedaj, RSI przesuwa decyzję.",
        "„Sprzedaj” w 15% dni zamiast 2%, ale fioletowe kropki leżą na dołkach: luty–marzec i czerwiec–lipiec.",
        "Ostatni rok: 63,4 wobec 62,1. Lata 2020–2026: 284 wobec 512 (kup i trzymaj 619).",
    ], rozmiar=13, kolor_naglowka=FIOLET)

    s = slajd_tresci(prezentacja, next(licznik), "Test: szybszy trend wygrywa jeden rok, przegrywa całą historię", "DODATEK: TESTY STROJENIA", FIOLET)
    prostokat(s, 0.65, 1.7, 7.6, 5.1, BIALY, zaokraglony=True)
    obraz(s, WYKRESY / "test_trend.png", 0.8, 1.85, 7.3, 4.8)
    karta(s, 8.55, 1.7, 4.15, 5.1, "PORTFEL ZE 100", [
        ("Ostatni rok / 2020–2026", True),
        "średnia z 10 dni: 76,7 / 91",
        "z 30 dni, skalowana: 67,3 / 617",
        "z 50 dni (obecna): 62,1 / 512",
        "kup i trzymaj: 70,1 / 619",
        "Szybki trend pomógł w spadkowym roku, ale w latach wzrostów ciągle wyrzucał z rynku.",
    ], rozmiar=13, kolor_naglowka=FIOLET)

    prezentacja.save(str(WYNIK))
    print("Zapisano", WYNIK, "- slajdów:", len(prezentacja.slides))


if __name__ == "__main__":
    zbuduj()

