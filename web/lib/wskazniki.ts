import type { Swieca } from "./swiece";

export type Wskazniki = {
  sma: number | null;
  rsi: number | null;
  trend: number | null;
  zm: number | null;
  wol: number | null;
};

const OKNO_RSI = 14;
const OKNO_ATR = 14;
const OKNO_TRENDU = 50;
const OKNO_WOLUMENU = 20;

function sredniaKroczaca(wartosci: number[], okno: number): (number | null)[] {
  const wynik: (number | null)[] = [];
  let suma = 0;
  for (let i = 0; i < wartosci.length; i++) {
    suma += wartosci[i];
    if (i >= okno) suma -= wartosci[i - okno];
    wynik.push(i >= okno - 1 ? suma / okno : null);
  }
  return wynik;
}

export function policzWskazniki(swiece: Swieca[]): Wskazniki[] {
  const n = swiece.length;
  const ceny = swiece.map((s) => s.c);

  const rsi: (number | null)[] = new Array(n).fill(null);
  let srWzrost = 0;
  let srSpadek = 0;
  for (let i = 1; i < n; i++) {
    const zmiana = ceny[i] - ceny[i - 1];
    const wzrost = Math.max(zmiana, 0);
    const spadek = Math.max(-zmiana, 0);
    if (i <= OKNO_RSI) {
      srWzrost += wzrost / OKNO_RSI;
      srSpadek += spadek / OKNO_RSI;
    } else {
      srWzrost = (srWzrost * (OKNO_RSI - 1) + wzrost) / OKNO_RSI;
      srSpadek = (srSpadek * (OKNO_RSI - 1) + spadek) / OKNO_RSI;
    }
    if (i >= OKNO_RSI) rsi[i] = srSpadek === 0 ? 100 : 100 - 100 / (1 + srWzrost / srSpadek);
  }

  const zakresy = swiece.map((s, i) => {
    const wczoraj = i > 0 ? ceny[i - 1] : s.c;
    return Math.max(s.h - s.l, Math.abs(s.h - wczoraj), Math.abs(s.l - wczoraj));
  });

  const sma = sredniaKroczaca(ceny, OKNO_TRENDU);
  const atr = sredniaKroczaca(zakresy, OKNO_ATR);
  const sredniWolumen = sredniaKroczaca(
    swiece.map((s) => s.v),
    OKNO_WOLUMENU,
  );

  return swiece.map((s, i) => {
    const srednia = sma[i];
    const zakres = atr[i];
    const wolumen = sredniWolumen[i];
    return {
      sma: srednia,
      rsi: rsi[i],
      trend: srednia === null ? null : (s.c / srednia - 1) * 100,
      zm: zakres === null ? null : (zakres / s.c) * 100,
      wol: wolumen === null || wolumen === 0 ? null : s.v / wolumen,
    };
  });
}

export const GRANICE = {
  rsi: [38.6, 61.4],
  trend: [-6, 6],
  zm: [3.2, 7.1],
} as const;

export function zbiorRsi(v: number) {
  return v < GRANICE.rsi[0] ? "oversold" : v > GRANICE.rsi[1] ? "overbought" : "neutral";
}

export function zbiorTrendu(v: number) {
  return v < GRANICE.trend[0] ? "downtrend" : v > GRANICE.trend[1] ? "uptrend" : "sideways";
}

export function zbiorZmiennosci(v: number) {
  return v < GRANICE.zm[0] ? "low" : v > GRANICE.zm[1] ? "high" : "medium";
}

