import path from "node:path";
import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  cacheComponents: true,
  partialPrefetching: true,
  // Plik z danymi leży poza folderem web/ (w ../data). Te dwa ustawienia sprawiają,
  // że trafia on do paczki wdrażanej na serwer, a nie tylko działa lokalnie.
  outputFileTracingRoot: path.join(__dirname, ".."),
  outputFileTracingIncludes: {
    "/": ["../data/btcusdt_1d.csv"],
  },
};

export default nextConfig;
