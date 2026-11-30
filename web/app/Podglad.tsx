"use client";

import {
  useCallback,
  useEffect,
  useId,
  useMemo,
  useRef,
  useState,
} from "react";
import type { Kontrola, Swieca } from "@/lib/swiece";

// ---------- Pomocnicze: formatowanie ----------

const MIESIACE = [
  "sty",
  "lut",
  "mar",
  "kwi",
  "maj",
  "cze",
  "lip",
  "sie",
  "wrz",
  "paź",
  "lis",
  "gru",
];

function liczba(n: number, miejsca = 0) {
  const [calosc, ulamek] = n.toFixed(miejsca).split(".");
  const zGrupami = calosc.replace(/\B(?=(\d{3})+(?!\d))/g, " ");
  return ulamek ? `${zGrupami},${ulamek}` : zGrupami;
}

function dataPl(d: string) {
  const [rok, mies, dzien] = d.split("-");
  return `${+dzien} ${MIESIACE[+mies - 1]} ${rok}`;
}

function wolumenKrotko(v: number) {
  if (v >= 1e6) return `${liczba(v / 1e6, v % 1e6 === 0 ? 0 : 1)} mln`;
  return v >= 1000
    ? `${liczba(v / 1000, v % 1000 === 0 ? 0 : 1)} tys.`
    : liczba(v);
}

// ---------- Pomocnicze: skale i podziałki ----------

function tickiLiniowe(min: number, max: number, ile = 5) {
  const surowyKrok = (max - min) / ile;
  const potega = 10 ** Math.floor(Math.log10(surowyKrok));
  const r = surowyKrok / potega;
  const krok = (r >= 5 ? 5 : r >= 2 ? 2 : 1) * potega;
  const wynik: number[] = [];
  for (let v = Math.ceil(min / krok) * krok; v <= max; v += krok) wynik.push(v);
  return wynik;
}

function tickiLog(min: number, max: number) {
  const wynik: number[] = [];
  for (let p = 10 ** Math.floor(Math.log10(min)); p <= max; p *= 10) {
    for (const m of [1, 2, 5])
      if (m * p >= min && m * p <= max) wynik.push(m * p);
  }
  return wynik;
}

function tickiDat(dane: Swieca[], maks: number) {
  const dni =
    (Date.parse(dane[dane.length - 1].d) - Date.parse(dane[0].d)) / 86400000;
  const tryb = dni > 800 ? "rok" : dni > 70 ? "miesiac" : "dzien";
  const kandydaci: { i: number; etykieta: string }[] = [];
  dane.forEach((s, i) => {
    const [rok, mies, dzien] = s.d.split("-");
    const poprzednia = i > 0 ? dane[i - 1].d : "";
    if (tryb === "rok") {
      if (poprzednia && poprzednia.slice(0, 4) !== rok)
        kandydaci.push({ i, etykieta: rok });
    } else if (tryb === "miesiac") {
      if (poprzednia && poprzednia.slice(0, 7) !== s.d.slice(0, 7)) {
        kandydaci.push({
          i,
          etykieta: `${MIESIACE[+mies - 1]} ${rok.slice(2)}`,
        });
      }
    } else {
      kandydaci.push({ i, etykieta: `${+dzien} ${MIESIACE[+mies - 1]}` });
    }
  });
  const coKtory = Math.max(1, Math.ceil(kandydaci.length / Math.max(1, maks)));
  return kandydaci.filter((_, k) => k % coKtory === 0);
}

// ---------- Łączenie świec dziennych w tygodniowe lub miesięczne ----------

type SwiecaWykresu = Swieca & { etykieta?: string };
type Okres = "dzien" | "tydzien" | "miesiac";

const MAKS_SWIEC = 200; // więcej świec na wykresie zlewa się w plamę

function dobierzOkres(liczbaDni: number): Okres {
  if (liczbaDni <= MAKS_SWIEC) return "dzien";
  if (liczbaDni / 7 <= MAKS_SWIEC) return "tydzien";
  return "miesiac";
}

function polaczSwiece(dane: Swieca[], okres: Okres): SwiecaWykresu[] {
  if (okres === "dzien") return dane;
  // Tydzień liczymy od poniedziałku (1 stycznia 1970 był czwartkiem, stąd przesunięcie o 3 dni).
  const klucz = (s: Swieca) =>
    okres === "miesiac"
      ? s.d.slice(0, 7)
      : String(Math.floor((Date.parse(s.d) / 86400000 + 3) / 7));
  const wynik: SwiecaWykresu[] = [];
  let ostatniKlucz = "";
  let ostatniDzien = "";
  for (const s of dane) {
    const k = klucz(s);
    if (k !== ostatniKlucz) {
      wynik.push({ ...s });
      ostatniKlucz = k;
    } else {
      const w = wynik[wynik.length - 1];
      w.h = Math.max(w.h, s.h); // maksimum okresu
      w.l = Math.min(w.l, s.l); // minimum okresu
      w.c = s.c; // zamknięcie ostatniego dnia
      w.v += s.v; // wolumen się sumuje
    }
    ostatniDzien = s.d;
    const w = wynik[wynik.length - 1];
    const [rok, mies] = w.d.split("-");
    w.etykieta =
      okres === "miesiac"
        ? `${MIESIACE[+mies - 1]} ${rok}`
        : `${dataPl(w.d)} – ${dataPl(ostatniDzien)}`;
  }
  return wynik;
}

function useSzerokosc<T extends HTMLElement>() {
  const ref = useRef<T>(null);
  const [szerokosc, ustaw] = useState(900);
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const obserwator = new ResizeObserver(([wpis]) =>
      ustaw(Math.round(wpis.contentRect.width)),
    );
    obserwator.observe(el);
    return () => obserwator.disconnect();
  }, []);
  return [ref, szerokosc] as const;
}

const MARGINES = { l: 64, p: 16, g: 12, d: 26 };

// ---------- Wykres ceny: świece albo linia zamknięcia ----------

function WykresCeny({
  dane,
  log,
  wskazany,
  onWskaz,
  liczbaDni,
  onPrzybliz,
  onPrzesun,
  onCalyZakres,
}: {
  dane: SwiecaWykresu[];
  log: boolean;
  wskazany: number | null;
  onWskaz: (i: number | null) => void;
  liczbaDni: number; // ile dni obejmuje widoczny zakres
  onPrzybliz: (wspolczynnik: number, kotwica: number) => void;
  onPrzesun: (dni: number) => void;
  onCalyZakres: () => void;
}) {
  const [ref, W] = useSzerokosc<HTMLDivElement>();
  const svgRef = useRef<SVGSVGElement>(null);
  const ciagniecie = useRef<{ x: number; reszta: number } | null>(null);
  const [chwyt, ustawChwyt] = useState(false);
  // Rozciągnięcie osi ceny: 1 = dopasowana do danych, mniej = rozciągnięta, więcej = ściśnięta.
  const [skalaY, ustawSkaleY] = useState(1);
  const ciagniecieOsi = useRef<number | null>(null);
  const idPola = useId();
  const zmienSkaleY = (wspolczynnik: number) =>
    ustawSkaleY((stara) => Math.min(8, Math.max(0.1, stara * wspolczynnik)));
  const H = 340;
  const n = dane.length;
  const poleW = Math.max(10, W - MARGINES.l - MARGINES.p);
  const poleH = H - MARGINES.g - MARGINES.d;
  const krok = poleW / n;
  const swiecowy = krok >= 2.5; // na bardzo wąskim ekranie świece zastępuje linia

  // Zdarzenie kółka podpinamy ręcznie, bo tylko wtedy da się zatrzymać przewijanie strony.
  useEffect(() => {
    const svg = svgRef.current;
    if (!svg) return;
    function kolko(e: WheelEvent) {
      e.preventDefault();
      const pole = svg!.getBoundingClientRect();
      // Kursor nad panelem osi ceny: kółko rozciąga i ściska oś pionową.
      if (e.clientX - pole.left < MARGINES.l) {
        ustawSkaleY((stara) =>
          Math.min(8, Math.max(0.1, stara * Math.exp(e.deltaY * 0.0015))),
        );
        return;
      }
      const kotwica = Math.min(
        1,
        Math.max(0, (e.clientX - pole.left - MARGINES.l) / poleW),
      );
      const wPoziomie = Math.abs(e.deltaX) > Math.abs(e.deltaY) || e.shiftKey;
      if (wPoziomie) {
        const ruch = e.deltaX || e.deltaY;
        onPrzesun(
          Math.sign(ruch) *
            Math.max(1, Math.round((Math.abs(ruch) / poleW) * liczbaDni)),
        );
      } else {
        onPrzybliz(Math.exp(e.deltaY * 0.0015), kotwica);
      }
    }
    svg.addEventListener("wheel", kolko, { passive: false });
    return () => svg.removeEventListener("wheel", kolko);
  }, [poleW, liczbaDni, onPrzybliz, onPrzesun]);

  const { min, max } = useMemo(() => {
    let lo = Infinity;
    let hi = -Infinity;
    for (const s of dane) {
      if (s.l < lo) lo = s.l;
      if (s.h > hi) hi = s.h;
    }
    const zapas = log ? 1.04 : 1;
    const dodatek = log ? 0 : (hi - lo) * 0.05;
    return {
      min: Math.max(lo / zapas - dodatek, 1),
      max: hi * zapas + dodatek,
    };
  }, [dane, log]);

  // Oś liczymy w przestrzeni skali (zwykłej albo logarytmicznej) i rozciągamy wokół jej środka.
  const f = (v: number) => (log ? Math.log(v) : v);
  const odwrotnaF = (u: number) => (log ? Math.exp(u) : u);
  const srodek = (f(min) + f(max)) / 2;
  const polowa = ((f(max) - f(min)) / 2) * skalaY;
  const fDol = srodek - polowa;
  const fGora = srodek + polowa;
  const y = (v: number) =>
    MARGINES.g + (1 - (f(v) - fDol) / (fGora - fDol)) * poleH;
  const x = (i: number) => MARGINES.l + (i + 0.5) * krok;

  const widoczneMin = odwrotnaF(fDol);
  const widoczneMax = odwrotnaF(fGora);
  const tickiLogarytmiczne = log ? tickiLog(widoczneMin, widoczneMax) : [];
  // Przy mocno rozciągniętej osi logarytmicznej okrągłych wartości jest za mało, więc bierzemy zwykłe.
  const tickiY = (
    tickiLogarytmiczne.length >= 3
      ? tickiLogarytmiczne
      : tickiLiniowe(widoczneMin, widoczneMax)
  ).filter((t) => t > 0);
  const tickiX = tickiDat(dane, Math.floor(poleW / 90));
  const linia = swiecowy
    ? ""
    : dane
        .map(
          (s, i) => `${i ? "L" : "M"}${x(i).toFixed(1)},${y(s.c).toFixed(1)}`,
        )
        .join("");
  const szerKorpusu = Math.max(1, Math.min(krok - 2, 14));
  const w = wskazany !== null && wskazany < n ? dane[wskazany] : null;

  function ruch(e: React.PointerEvent<SVGRectElement>) {
    const pole = e.currentTarget.getBoundingClientRect();
    const i = Math.floor(((e.clientX - pole.left) / pole.width) * n);
    onWskaz(Math.min(n - 1, Math.max(0, i)));
  }

  return (
    <div className="wykres" ref={ref}>
      <svg
        ref={svgRef}
        width={W}
        height={H}
        role="img"
        aria-label="Wykres ceny BTC/USDT w wybranym zakresie"
      >
        <defs>
          <clipPath id={idPola}>
            <rect x={MARGINES.l} y={MARGINES.g} width={poleW} height={poleH} />
          </clipPath>
        </defs>

        {/* Panel osi ceny: kółko lub przeciągnięcie w pionie zmienia skalę, dwuklik ją przywraca. */}
        <rect
          className="panel-osi"
          x={0}
          y={MARGINES.g - 8}
          width={MARGINES.l - 6}
          height={poleH + 16}
          rx={8}
          onPointerDown={(e) => {
            e.currentTarget.setPointerCapture(e.pointerId);
            ciagniecieOsi.current = e.clientY;
          }}
          onPointerMove={(e) => {
            if (ciagniecieOsi.current === null) return;
            zmienSkaleY(Math.exp((e.clientY - ciagniecieOsi.current) * 0.006));
            ciagniecieOsi.current = e.clientY;
          }}
          onPointerUp={() => (ciagniecieOsi.current = null)}
          onPointerCancel={() => (ciagniecieOsi.current = null)}
          onDoubleClick={() => ustawSkaleY(1)}
        >
          <title>
            Oś ceny: kółko lub przeciągnięcie zmienia skalę, dwuklik przywraca
          </title>
        </rect>

        {tickiY.map((t) => (
          <g key={t}>
            <line
              className="siatka"
              x1={MARGINES.l}
              x2={W - MARGINES.p}
              y1={y(t)}
              y2={y(t)}
            />
            <text
              className="os"
              x={MARGINES.l - 8}
              y={y(t)}
              textAnchor="end"
              dominantBaseline="middle"
            >
              {liczba(t)}
            </text>
          </g>
        ))}
        {tickiX.map((t) => (
          <text
            key={t.i}
            className="os"
            x={x(t.i)}
            y={H - 8}
            textAnchor="middle"
          >
            {t.etykieta}
          </text>
        ))}
        <line
          className="podstawa"
          x1={MARGINES.l}
          x2={W - MARGINES.p}
          y1={H - MARGINES.d}
          y2={H - MARGINES.d}
        />

        <g clipPath={`url(#${idPola})`}>
          {swiecowy ? (
            dane.map((s, i) => {
              const wzrost = s.c >= s.o;
              const gora = y(Math.max(s.o, s.c));
              const dol = y(Math.min(s.o, s.c));
              return (
                <g key={s.d} className={wzrost ? "wzrost" : "spadek"}>
                  <line x1={x(i)} x2={x(i)} y1={y(s.h)} y2={y(s.l)} />
                  <rect
                    x={x(i) - szerKorpusu / 2}
                    y={gora}
                    width={szerKorpusu}
                    height={Math.max(1, dol - gora)}
                  />
                </g>
              );
            })
          ) : (
            <path className="linia" d={linia} />
          )}
        </g>

        {w && wskazany !== null && (
          <g>
            <line
              className="celownik"
              x1={x(wskazany)}
              x2={x(wskazany)}
              y1={MARGINES.g}
              y2={H - MARGINES.d}
            />
            {!swiecowy && (
              <circle className="punkt" cx={x(wskazany)} cy={y(w.c)} r={4} />
            )}
          </g>
        )}
        <rect
          x={MARGINES.l}
          y={MARGINES.g}
          width={poleW}
          height={poleH}
          fill="transparent"
          style={{ cursor: chwyt ? "grabbing" : "grab" }}
          onPointerDown={(e) => {
            e.currentTarget.setPointerCapture(e.pointerId);
            ciagniecie.current = { x: e.clientX, reszta: 0 };
            ustawChwyt(true);
            onWskaz(null);
          }}
          onPointerMove={(e) => {
            const c = ciagniecie.current;
            if (!c) return ruch(e);
            // Przesunięcie w pikselach przeliczamy na dni; ułamki zbieramy do następnego ruchu.
            c.reszta -= ((e.clientX - c.x) / poleW) * liczbaDni;
            c.x = e.clientX;
            const cale = Math.trunc(c.reszta);
            if (cale !== 0) {
              c.reszta -= cale;
              onPrzesun(cale);
            }
          }}
          onPointerUp={() => {
            ciagniecie.current = null;
            ustawChwyt(false);
          }}
          onPointerCancel={() => {
            ciagniecie.current = null;
            ustawChwyt(false);
          }}
          onPointerLeave={() => onWskaz(null)}
          onDoubleClick={onCalyZakres}
        />
      </svg>

      {w && wskazany !== null && (
        <div
          className="dymek"
          style={
            x(wskazany) > W - 230
              ? { right: W - x(wskazany) + 12 }
              : { left: x(wskazany) + 12 }
          }
        >
          <strong>{w.etykieta ?? dataPl(w.d)}</strong>
          <dl>
            <dt>Otwarcie</dt>
            <dd>{liczba(w.o, 2)}</dd>
            <dt>Maksimum</dt>
            <dd>{liczba(w.h, 2)}</dd>
            <dt>Minimum</dt>
            <dd>{liczba(w.l, 2)}</dd>
            <dt>Zamknięcie</dt>
            <dd>{liczba(w.c, 2)}</dd>
            <dt>Zmiana</dt>
            <dd>
              {w.c >= w.o ? "▲ +" : "▼ −"}
              {liczba(Math.abs((w.c / w.o - 1) * 100), 2)}%
            </dd>
            <dt>Wolumen</dt>
            <dd>{liczba(w.v)} BTC</dd>
          </dl>
        </div>
      )}
    </div>
  );
}

// ---------- Wykres wolumenu ----------

function WykresWolumenu({
  dane,
  wskazany,
  onWskaz,
}: {
  dane: SwiecaWykresu[];
  wskazany: number | null;
  onWskaz: (i: number | null) => void;
}) {
  const [ref, W] = useSzerokosc<HTMLDivElement>();
  const H = 130;
  const n = dane.length;
  const poleW = Math.max(10, W - MARGINES.l - MARGINES.p);
  const poleH = H - MARGINES.g - MARGINES.d;
  const krok = poleW / n;
  const max = useMemo(() => Math.max(...dane.map((s) => s.v)), [dane]);
  const y = (v: number) => MARGINES.g + (1 - v / max) * poleH;
  const szer = Math.max(1, krok >= 4 ? krok - 2 : krok);
  const ticki = tickiLiniowe(0, max, 2).filter((t) => t > 0);

  function ruch(e: React.PointerEvent<SVGRectElement>) {
    const pole = e.currentTarget.getBoundingClientRect();
    const i = Math.floor(((e.clientX - pole.left) / pole.width) * n);
    onWskaz(Math.min(n - 1, Math.max(0, i)));
  }

  return (
    <div className="wykres" ref={ref}>
      <svg
        width={W}
        height={H}
        role="img"
        aria-label="Wykres dziennego wolumenu w BTC w wybranym zakresie"
      >
        {ticki.map((t) => (
          <g key={t}>
            <line
              className="siatka"
              x1={MARGINES.l}
              x2={W - MARGINES.p}
              y1={y(t)}
              y2={y(t)}
            />
            <text
              className="os"
              x={MARGINES.l - 8}
              y={y(t)}
              textAnchor="end"
              dominantBaseline="middle"
            >
              {wolumenKrotko(t)}
            </text>
          </g>
        ))}
        {dane.map((s, i) => (
          <rect
            key={s.d}
            className={i === wskazany ? "slupek slupek-wskazany" : "slupek"}
            x={MARGINES.l + i * krok + (krok - szer) / 2}
            y={y(s.v)}
            width={szer}
            height={Math.max(0, H - MARGINES.d - y(s.v))}
          />
        ))}
        <line
          className="podstawa"
          x1={MARGINES.l}
          x2={W - MARGINES.p}
          y1={H - MARGINES.d}
          y2={H - MARGINES.d}
        />
        <rect
          x={MARGINES.l}
          y={MARGINES.g}
          width={poleW}
          height={poleH}
          fill="transparent"
          onPointerMove={ruch}
          onPointerLeave={() => onWskaz(null)}
        />
      </svg>
    </div>
  );
}

// ---------- Przegląd całego pliku z zaznaczonym zakresem ----------

function Przeglad({
  dane,
  od,
  doo,
  onZakres,
}: {
  dane: Swieca[];
  od: number;
  doo: number;
  onZakres: (od: number, doo: number) => void;
}) {
  const [ref, W] = useSzerokosc<HTMLDivElement>();
  const [przeciaganie, ustawPrzeciaganie] = useState<[number, number] | null>(
    null,
  );
  const H = 96;
  const n = dane.length;
  const poleW = Math.max(10, W - MARGINES.l - MARGINES.p);
  const gora = 8;
  const poleH = H - gora - MARGINES.d;

  const { min, max } = useMemo(() => {
    const ceny = dane.map((s) => s.c);
    return { min: Math.min(...ceny), max: Math.max(...ceny) };
  }, [dane]);

  const x = (i: number) => MARGINES.l + (i / (n - 1)) * poleW;
  const y = (v: number) =>
    gora +
    (1 - (Math.log(v) - Math.log(min)) / (Math.log(max) - Math.log(min))) *
      poleH;
  const linia = useMemo(
    () =>
      dane
        .map(
          (s, i) => `${i ? "L" : "M"}${x(i).toFixed(1)},${y(s.c).toFixed(1)}`,
        )
        .join(""),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [dane, W],
  );

  const indeks = (e: React.PointerEvent<SVGSVGElement>) => {
    const pole = e.currentTarget.getBoundingClientRect();
    const i = Math.round(
      ((e.clientX - pole.left - MARGINES.l) / poleW) * (n - 1),
    );
    return Math.min(n - 1, Math.max(0, i));
  };

  const [a, b] = przeciaganie
    ? [Math.min(...przeciaganie), Math.max(...przeciaganie)]
    : [od, doo];
  const lata = tickiDat(dane, 20);

  return (
    <div className="wykres przeglad" ref={ref}>
      <svg
        width={W}
        height={H}
        role="img"
        aria-label="Cały zakres danych; przeciągnij, żeby wybrać okres"
        onPointerDown={(e) => {
          e.currentTarget.setPointerCapture(e.pointerId);
          const i = indeks(e);
          ustawPrzeciaganie([i, i]);
        }}
        onPointerMove={(e) => {
          if (przeciaganie) ustawPrzeciaganie([przeciaganie[0], indeks(e)]);
        }}
        onPointerUp={() => {
          if (przeciaganie && Math.abs(przeciaganie[1] - przeciaganie[0]) >= 5)
            onZakres(a, b);
          ustawPrzeciaganie(null);
        }}
      >
        <rect
          className="okno"
          x={x(a)}
          y={gora}
          width={Math.max(2, x(b) - x(a))}
          height={poleH}
        />
        <path className="linia linia-cienka" d={linia} />
        <line
          className="krawedz"
          x1={x(a)}
          x2={x(a)}
          y1={gora}
          y2={gora + poleH}
        />
        <line
          className="krawedz"
          x1={x(b)}
          x2={x(b)}
          y1={gora}
          y2={gora + poleH}
        />
        <line
          className="podstawa"
          x1={MARGINES.l}
          x2={W - MARGINES.p}
          y1={H - MARGINES.d}
          y2={H - MARGINES.d}
        />
        {lata.map((t) => (
          <text
            key={t.i}
            className="os"
            x={x(t.i)}
            y={H - 8}
            textAnchor="middle"
          >
            {t.etykieta}
          </text>
        ))}
      </svg>
    </div>
  );
}

// ---------- Cały podgląd ----------

export default function Podglad({
  swiece,
  kontrole,
  dniOpoznienia,
}: {
  swiece: Swieca[];
  kontrole: Kontrola[];
  dniOpoznienia: number;
}) {
  const ostatni = swiece.length - 1;
  const [zakres, ustawZakres] = useState<[number, number]>([0, ostatni]);
  const [log, ustawLog] = useState(false);
  const [wskazany, ustawWskazany] = useState<number | null>(null);
  const [tabelaOtwarta, ustawTabele] = useState(false);

  const [od, doo] = zakres;
  const dane = useMemo(() => swiece.slice(od, doo + 1), [swiece, od, doo]);
  const n = dane.length;

  function wybierz(a: number, b: number) {
    ustawWskazany(null);
    ustawZakres([
      Math.max(0, Math.min(a, b)),
      Math.min(ostatni, Math.max(a, b)),
    ]);
  }

  function wybierzDaty(dataOd: string, dataDo: string) {
    const a = swiece.findIndex((s) => s.d >= dataOd);
    let b = ostatni;
    while (b > 0 && swiece[b].d > dataDo) b--;
    if (a !== -1 && b >= a) wybierz(a, b);
  }

  const MIN_DNI = 14; // najmniejszy zakres, do którego da się przybliżyć

  // Przesuwa widoczny zakres o podaną liczbę dni (ujemna = w lewo), bez zmiany jego długości.
  const przesun = useCallback(
    (dni: number) => {
      ustawWskazany(null);
      ustawZakres(([a, b]) => {
        const d = Math.max(-a, Math.min(ostatni - b, dni));
        return d === 0 ? [a, b] : [a + d, b + d];
      });
    },
    [ostatni],
  );

  // Zmienia długość zakresu. Kotwica (0–1) to miejsce pod kursorem, które zostaje na swoim miejscu.
  const przybliz = useCallback(
    (wspolczynnik: number, kotwica: number) => {
      ustawWskazany(null);
      ustawZakres(([a, b]) => {
        const dlugosc = b - a + 1;
        const nowa = Math.max(
          MIN_DNI,
          Math.min(ostatni + 1, Math.round(dlugosc * wspolczynnik)),
        );
        if (nowa === dlugosc) return [a, b];
        const dzienPodKursorem = a + kotwica * (dlugosc - 1);
        const poczatek = Math.round(dzienPodKursorem - kotwica * (nowa - 1));
        const nowyOd = Math.max(0, Math.min(ostatni + 1 - nowa, poczatek));
        return [nowyOd, nowyOd + nowa - 1];
      });
    },
    [ostatni],
  );

  const lata = useMemo(
    () => [...new Set(swiece.map((s) => s.d.slice(0, 4)))],
    [swiece],
  );
  const skroty: { nazwa: string; a: number; b: number }[] = [
    { nazwa: "Cały zakres", a: 0, b: ostatni },
    { nazwa: "Ostatnie 90 dni", a: Math.max(0, ostatni - 89), b: ostatni },
    { nazwa: "Ostatnie 12 mies.", a: Math.max(0, ostatni - 364), b: ostatni },
    ...lata.map((rok) => ({
      nazwa: rok,
      a: swiece.findIndex((s) => s.d.startsWith(rok)),
      b: swiece.findLastIndex((s) => s.d.startsWith(rok)),
    })),
  ];

  const zamkniecia = dane.map((s) => s.c);
  const najnizsze = Math.min(...zamkniecia);
  const najwyzsze = Math.max(...zamkniecia);
  const liczbaProblemow = kontrole.reduce(
    (suma, k) => suma + k.znalezione.length,
    0,
  );
  const okres = dobierzOkres(n);
  const swieceWykresu = useMemo(() => polaczSwiece(dane, okres), [dane, okres]);
  const nazwaOkresu = {
    dzien: "dzienne",
    tydzien: "tygodniowe",
    miesiac: "miesięczne",
  }[okres];
  const nazwaWolumenu = {
    dzien: "dzienny",
    tydzien: "tygodniowy",
    miesiac: "miesięczny",
  }[okres];

  // Proponowany w planie podział chronologiczny: 70% uczenie, 15% walidacja, 15% test.
  const nUcz = Math.floor(n * 0.7);
  const nWal = Math.floor(n * 0.15);
  const podzial = [
    { nazwa: "Uczenie (70%)", a: 0, b: nUcz - 1 },
    { nazwa: "Walidacja (15%)", a: nUcz, b: nUcz + nWal - 1 },
    { nazwa: "Test (15%)", a: nUcz + nWal, b: n - 1 },
  ].filter((p) => p.b >= p.a);

  // Powtarzające się zestawy klas Tailwinda.
  const karta = "min-w-0 rounded-2xl border border-kreska bg-pow p-5";
  const etykieta =
    "font-mono text-[11px] uppercase tracking-[0.16em] text-cichy";
  const pigulka =
    "cursor-pointer rounded-full border border-kreska px-3.5 py-1.5 text-[13px] text-cichy transition-colors " +
    "hover:border-white/25 hover:text-tekst focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-zloto " +
    "aria-pressed:border-zloto/60 aria-pressed:bg-zloto/10 aria-pressed:text-zloto";
  const poleDaty =
    "rounded-full border border-kreska bg-transparent px-3 py-1.5 font-mono text-[12px] text-tekst " +
    "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-zloto";
  const tytul = "font-display text-2xl leading-tight";
  const opis = "flex items-center gap-2 text-[13px] text-cichy";
  const th =
    "pb-2 pr-3 text-left font-mono text-[11px] font-normal uppercase tracking-[0.12em] text-cichy";
  const td = "border-t border-kreska py-2.5 pr-3 align-top text-sm";
  const tdLiczba = `${td} text-right font-mono text-[13px] tabular-nums`;
  const duzaLiczba = "mt-2 font-display text-4xl leading-none";

  return (
    <>
      {dniOpoznienia > 0 && (
        <p
          role="status"
          className="rounded-2xl border border-zle/40 bg-pow px-5 py-3 text-sm text-zle"
        >
          ⚠ Plik nie ma ostatnich {dniOpoznienia} dni. Odśwież dane:{" "}
          <code>node data/pobierz_swiece.mjs</code>
        </p>
      )}
      <section
        className="flex flex-wrap items-center justify-between gap-x-6 gap-y-3"
        aria-label="Wybór zakresu"
      >
        <div className="flex flex-wrap gap-1.5">
          {skroty.map((s) => (
            <button
              key={s.nazwa}
              type="button"
              className={pigulka}
              aria-pressed={s.a === od && s.b === doo}
              onClick={() => wybierz(s.a, s.b)}
            >
              {s.nazwa}
            </button>
          ))}
        </div>
        <div className="flex flex-wrap items-center gap-3">
          <label className={`flex items-center gap-2 ${etykieta}`}>
            Od
            <input
              type="date"
              className={poleDaty}
              value={swiece[od].d}
              min={swiece[0].d}
              max={swiece[doo].d}
              onChange={(e) =>
                e.target.value && wybierzDaty(e.target.value, swiece[doo].d)
              }
            />
          </label>
          <label className={`flex items-center gap-2 ${etykieta}`}>
            Do
            <input
              type="date"
              className={poleDaty}
              value={swiece[doo].d}
              min={swiece[od].d}
              max={swiece[ostatni].d}
              onChange={(e) =>
                e.target.value && wybierzDaty(swiece[od].d, e.target.value)
              }
            />
          </label>
          <div
            className="flex gap-1.5"
            role="group"
            aria-label="Skala osi ceny"
          >
            <button
              type="button"
              className={pigulka}
              aria-pressed={!log}
              onClick={() => ustawLog(false)}
            >
              Liniowa
            </button>
            <button
              type="button"
              className={pigulka}
              aria-pressed={log}
              onClick={() => ustawLog(true)}
            >
              Logarytmiczna
            </button>
          </div>
        </div>
      </section>

      <section
        className="grid grid-cols-1 gap-px overflow-hidden rounded-2xl border border-kreska bg-kreska sm:grid-cols-3"
        aria-label="Podsumowanie zakresu"
      >
        <div className="bg-pow p-5">
          <p className={etykieta}>Świece w zakresie</p>
          <p className={duzaLiczba}>{liczba(n)}</p>
          <p className="mt-2 text-[13px] text-cichy">
            z {liczba(swiece.length)} w pliku
          </p>
        </div>
        <div className="bg-pow p-5">
          <p className={etykieta}>Okres</p>
          <p className="mt-2 font-display text-2xl leading-[1.5]">
            {dataPl(dane[0].d)} – {dataPl(dane[n - 1].d)}
          </p>
          <p className="mt-2 text-[13px] text-cichy">
            świece dzienne, czas UTC
          </p>
        </div>
        <div className="bg-pow p-5">
          <p className={etykieta}>Zamknięcie w zakresie</p>
          <p className="mt-2 font-display text-2xl leading-[1.5]">
            {liczba(najnizsze)} – {liczba(najwyzsze)}
          </p>
          <p className="mt-2 text-[13px] text-cichy">
            najniższe i najwyższe, USDT
          </p>
        </div>
      </section>

      <section className={karta}>
        <div className="mb-3 flex flex-wrap items-baseline justify-between gap-x-6 gap-y-1">
          <h2 className={tytul}>Cena, świece {nazwaOkresu}</h2>
          <p className={opis}>
            <span className="inline-block size-2.5 rounded-[2px] bg-zloto" />{" "}
            wzrost (zamknięcie ≥ otwarcie)
            <span className="ml-3 inline-block size-2.5 rounded-[2px] bg-fiolet" />{" "}
            spadek
          </p>
        </div>
        <WykresCeny
          dane={swieceWykresu}
          log={log}
          wskazany={wskazany}
          onWskaz={ustawWskazany}
          liczbaDni={n}
          onPrzybliz={przybliz}
          onPrzesun={przesun}
          onCalyZakres={() => wybierz(0, ostatni)}
        />
        <h3 className={`mb-1 mt-5 ${etykieta}`}>
          Wolumen {nazwaWolumenu} (BTC)
        </h3>
        <WykresWolumenu
          dane={swieceWykresu}
          wskazany={wskazany}
          onWskaz={ustawWskazany}
        />
      </section>

      <section className={karta}>
        <div className="mb-3 flex flex-wrap items-baseline justify-between gap-x-6 gap-y-1">
          <h2 className={tytul}>Cały plik</h2>
          <p className={opis}>
            Przeciągnij po wykresie, żeby wybrać okres. Skala logarytmiczna.
          </p>
        </div>
        <Przeglad dane={swiece} od={od} doo={doo} onZakres={wybierz} />
      </section>

      <div
        className={`grid grid-cols-1 gap-5 ${liczbaProblemow ? "lg:grid-cols-2" : ""}`}
      >
        <section className={karta}>
          <h2 className={tytul}>Podział wybranego zakresu</h2>
          <p className={`mb-4 mt-1 ${opis}`}>
            Chronologicznie, bez losowania. Proporcje z planu projektu.
          </p>
          <table className="w-full border-collapse">
            <thead>
              <tr>
                <th className={th}>Część</th>
                <th className={th}>Od</th>
                <th className={th}>Do</th>
                <th className={`${th} text-right`}>Dni</th>
              </tr>
            </thead>
            <tbody>
              {podzial.map((p) => (
                <tr key={p.nazwa}>
                  <td className={td}>{p.nazwa}</td>
                  <td className={td}>{dataPl(dane[p.a].d)}</td>
                  <td className={td}>{dataPl(dane[p.b].d)}</td>
                  <td className={tdLiczba}>{liczba(p.b - p.a + 1)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>

        {liczbaProblemow > 0 && (
          <section className={karta}>
            <h2 className={tytul}>Problemy w pliku z danymi</h2>
            <table className="mt-4 w-full border-collapse">
              <tbody>
                {kontrole
                  .filter((k) => k.znalezione.length > 0)
                  .map((k) => (
                    <tr key={k.nazwa}>
                      <td className={td}>
                        {k.nazwa}
                        <span className="block text-[12px] text-cichy">
                          {k.opis}
                        </span>
                      </td>
                      <td className={`${td} text-zle`}>
                        ⚠ {k.znalezione.length}:{" "}
                        {k.znalezione.slice(0, 5).join("; ")}
                        {k.znalezione.length > 5 ? " …" : ""}
                      </td>
                    </tr>
                  ))}
              </tbody>
            </table>
          </section>
        )}
      </div>

      <details
        className={karta}
        onToggle={(e) => ustawTabele(e.currentTarget.open)}
      >
        <summary className="cursor-pointer font-display text-xl focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-zloto">
          Tabela danych z wybranego zakresu
          <span className="ml-2 font-mono text-[12px] text-cichy">
            {liczba(n)} wierszy
          </span>
        </summary>
        {tabelaOtwarta && (
          <div className="mt-4 max-h-[420px] overflow-auto">
            <table className="w-full border-collapse">
              <thead>
                <tr>
                  {[
                    "Data",
                    "Otwarcie",
                    "Maksimum",
                    "Minimum",
                    "Zamknięcie",
                    "Wolumen (BTC)",
                  ].map((k, i) => (
                    <th
                      key={k}
                      className={`sticky top-0 bg-pow ${th} ${i ? "text-right" : ""}`}
                    >
                      {k}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {[...dane].reverse().map((s) => (
                  <tr key={s.d}>
                    <td className={`${td} font-mono text-[13px]`}>{s.d}</td>
                    <td className={tdLiczba}>{liczba(s.o, 2)}</td>
                    <td className={tdLiczba}>{liczba(s.h, 2)}</td>
                    <td className={tdLiczba}>{liczba(s.l, 2)}</td>
                    <td className={tdLiczba}>{liczba(s.c, 2)}</td>
                    <td className={tdLiczba}>{liczba(s.v)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </details>
    </>
  );
}
