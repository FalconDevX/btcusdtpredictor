import { Suspense } from "react";
import { connection } from "next/server";
import { wczytajSwiece } from "@/lib/swiece";
import Podglad from "./Podglad";

// Część strony zależna od pliku CSV. `connection()` sprawia, że plik jest czytany
// przy każdym odświeżeniu strony, a nie raz podczas budowania aplikacji.
async function Dane() {
  await connection();
  const wynik = wczytajSwiece();

  if (!wynik.ok) {
    return (
      <p role="alert" className="rounded-2xl border border-zle/40 bg-pow p-5 text-zle">
        ⚠ {wynik.blad}
      </p>
    );
  }

  return (
    <>
      <p className="-mt-1 text-sm text-cichy">
        Świece dzienne z Binance · plik{" "}
        <code className="font-mono text-[12px] text-tekst">{wynik.plik}</code> · pobrano {wynik.zmodyfikowano}
      </p>
      <Podglad swiece={wynik.swiece} kontrole={wynik.kontrole} dniOpoznienia={wynik.dniOpoznienia} />
    </>
  );
}

export default function Strona() {
  return (
    <main className="mx-auto flex max-w-6xl flex-col gap-5 px-5 pb-24 pt-12">
      <header className="border-b border-kreska pb-7">
        <p className="font-mono text-[11px] uppercase tracking-[0.2em] text-zloto">
          Projekt FIS · podgląd danych
        </p>
        <h1 className="mt-3 font-display text-6xl leading-none tracking-tight">
          BTC<span className="px-1 text-cichy">/</span>USDT
        </h1>
      </header>

      <Suspense fallback={<p className="text-sm text-cichy">Wczytywanie danych…</p>}>
        <Dane />
      </Suspense>
    </main>
  );
}
