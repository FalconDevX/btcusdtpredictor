import type { Metadata } from "next";
import { Geist, Geist_Mono, Instrument_Serif } from "next/font/google";
import "./globals.css";

const geist = Geist({ variable: "--font-geist", subsets: ["latin", "latin-ext"] });
const geistMono = Geist_Mono({ variable: "--font-geist-mono", subsets: ["latin", "latin-ext"] });
const instrument = Instrument_Serif({
  variable: "--font-instrument",
  weight: "400",
  subsets: ["latin", "latin-ext"],
});

export const metadata: Metadata = {
  title: "BTC/USDT — podgląd danych",
  description: "Podgląd zakresu danych do projektu FIS: dzienne świece BTC/USDT z Binance.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="pl" className={`${geist.variable} ${geistMono.variable} ${instrument.variable}`}>
      <body className="bg-tlo font-sans text-tekst antialiased">{children}</body>
    </html>
  );
}
