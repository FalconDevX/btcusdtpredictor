// Wczytuje świece z pliku CSV (../data/btcusdt_1d.csv) i sprawdza, czy danych nie brakuje.
// Ten kod działa tylko po stronie serwera.

import { existsSync, readFileSync, statSync } from "node:fs";
import path from "node:path";

export type Swieca = {
  d: string; // data w formacie RRRR-MM-DD (początek świecy, UTC)
  o: number; // cena otwarcia
  h: number; // cena maksymalna
  l: number; // cena minimalna
  c: number; // cena zamknięcia
  v: number; // wolumen w BTC
};

export type Kontrola = {
  nazwa: string;
  opis: string;
  znalezione: string[]; // pusta lista = wszystko w porządku
};

export type WynikWczytania =
  | { ok: false; plik: string; blad: string }
  | {
      ok: true;
      plik: string;
      zmodyfikowano: string;
      swiece: Swieca[];
      kontrole: Kontrola[];
      dniOpoznienia: number;
    };

const DZIEN_MS = 24 * 60 * 60 * 1000;
const PLIK = path.join(process.cwd(), "..", "data", "btcusdt_1d.csv");

export function wczytajSwiece(): WynikWczytania {
  const plik = "data/btcusdt_1d.csv";
  if (!existsSync(PLIK)) {
    return { ok: false, plik, blad: "The data file is missing. Run: node data/pobierz_swiece.mjs" };
  }

  const linie = readFileSync(PLIK, "utf8").trim().split(/\r?\n/).slice(1);
  const swiece: Swieca[] = [];
  const zleWiersze: string[] = [];

  linie.forEach((linia, nr) => {
    const pola = linia.split(",");
    const [o, h, l, c, v] = pola.slice(1, 6).map(Number);
    const poprawna =
      pola.length >= 6 &&
      /^\d{4}-\d{2}-\d{2}$/.test(pola[0]) &&
      [o, h, l, c, v].every((x) => Number.isFinite(x));
    if (poprawna) swiece.push({ d: pola[0], o, h, l, c, v });
    else zleWiersze.push(`row ${nr + 2}`);
  });

  if (swiece.length === 0) {
    return { ok: false, plik, blad: "The data file is empty or has the wrong format." };
  }

  const luki: string[] = [];
  const duplikaty: string[] = [];
  const zleCeny: string[] = [];
  const zerowyWolumen: string[] = [];

  swiece.forEach((s, i) => {
    if (i > 0) {
      const roznica = Math.round((Date.parse(s.d) - Date.parse(swiece[i - 1].d)) / DZIEN_MS);
      if (roznica > 1) luki.push(`${swiece[i - 1].d} → ${s.d} (${roznica - 1} days missing)`);
      if (roznica < 1) duplikaty.push(s.d);
    }
    const cenySpojne = s.l > 0 && s.h >= Math.max(s.o, s.c) && s.l <= Math.min(s.o, s.c);
    if (!cenySpojne) zleCeny.push(s.d);
    if (s.v === 0) zerowyWolumen.push(s.d);
  });

  const kontrole: Kontrola[] = [
    { nazwa: "Date gaps", opis: "Every day should have its own candle.", znalezione: luki },
    { nazwa: "Repeated dates", opis: "The same date must not appear twice.", znalezione: duplikaty },
    { nazwa: "Unreadable rows", opis: "Rows with empty or non-numeric fields.", znalezione: zleWiersze },
    {
      nazwa: "Inconsistent prices",
      opis: "High must be the highest and low the lowest price of the day.",
      znalezione: zleCeny,
    },
    { nazwa: "Zero volume", opis: "A day without trading means an exchange outage.", znalezione: zerowyWolumen },
  ];

  // Ostatnia pełna świeca to wczorajsza (dzisiejsza jeszcze się nie zamknęła).
  const dzis = Math.floor(Date.now() / DZIEN_MS) * DZIEN_MS;
  const ostatnia = Date.parse(swiece[swiece.length - 1].d);
  const dniOpoznienia = Math.max(0, Math.round((dzis - DZIEN_MS - ostatnia) / DZIEN_MS));

  return {
    ok: true,
    plik,
    zmodyfikowano: statSync(PLIK).mtime.toISOString().slice(0, 10),
    swiece,
    kontrole,
    dniOpoznienia,
  };
}
