// Pobiera dzienne świece BTC/USDT z publicznego API Binance i zapisuje je do CSV.
// Uruchomienie:  node data/pobierz_swiece.mjs
// Wymaga Node 18+ (wbudowany fetch). Nie potrzebuje klucza API ani bibliotek.

import { writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const SYMBOL = "BTCUSDT";
const INTERWAL = "1d";
const START = Date.UTC(2020, 0, 1); // 1 stycznia 2020, 00:00 UTC
const DZIEN_MS = 24 * 60 * 60 * 1000;
const LIMIT = 1000; // maksimum świec na jedno zapytanie
const ADRES = "https://api.binance.com/api/v3/klines";

const folder = dirname(fileURLToPath(import.meta.url));
const plikCsv = join(folder, "btcusdt_1d.csv");

async function pobierzPorcje(odMs) {
  const url = `${ADRES}?symbol=${SYMBOL}&interval=${INTERWAL}&startTime=${odMs}&limit=${LIMIT}`;
  const odpowiedz = await fetch(url);
  if (!odpowiedz.ok) {
    throw new Error(`Binance zwrócił błąd ${odpowiedz.status}: ${await odpowiedz.text()}`);
  }
  return odpowiedz.json();
}

const teraz = Date.now();
const swiece = [];
let od = START;

while (od < teraz) {
  const porcja = await pobierzPorcje(od);
  if (porcja.length === 0) break;
  swiece.push(...porcja);
  od = porcja[porcja.length - 1][0] + DZIEN_MS;
  if (porcja.length < LIMIT) break;
}

// Świeca dzienna zamyka się o 00:00 UTC. Ostatnia może być jeszcze otwarta, więc ją pomijamy.
// Pole nr 6 to czas zamknięcia świecy w milisekundach.
const zamkniete = swiece.filter((s) => s[6] < teraz);

const naglowek = "data,otwarcie,max,min,zamkniecie,wolumen_btc,wolumen_usdt,liczba_transakcji";
const wiersze = zamkniete.map((s) => {
  const data = new Date(s[0]).toISOString().slice(0, 10);
  return [data, s[1], s[2], s[3], s[4], s[5], s[7], s[8]].join(",");
});

writeFileSync(plikCsv, [naglowek, ...wiersze].join("\n") + "\n", "utf8");

console.log(`Zapisano ${wiersze.length} świec do ${plikCsv}`);
console.log(`Zakres: ${wiersze[0].slice(0, 10)} – ${wiersze[wiersze.length - 1].slice(0, 10)}`);
