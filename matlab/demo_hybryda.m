% DEMO_HYBRYDA  Caly system: ANFIS przewiduje zmiennosc, Mamdani wydaje rekomendacje.
%
% Uruchomienie: otworz folder "matlab" w MATLAB-ie i wpisz  demo_hybryda
% Najpierw trzeba raz uruchomic demo_anfis, ktory zapisuje wyuczony ANFIS do zmiennosc_anfis.fis.
% Wymaga Fuzzy Logic Toolbox.
%
% Skrypt:
%   1. liczy rekomendacje ukladu hybrydowego dla kazdego dnia historii,
%   2. rysuje symulacje w czasie z ostatniego roku,
%   3. porownuje uklad hybrydowy z samym Mamdanim (dzisiejsza zmiennosc zamiast prognozy ANFIS),
%   4. wypisuje rekomendacje na podstawie ostatniego dnia w danych.

clear; close all; clc;

folder = fileparts(mfilename('fullpath'));
folderWykresow = fullfile(folder, 'wykresy');
if ~exist(folderWykresow, 'dir'), mkdir(folderWykresow); end

%% 1. Oba bloki
mamdani = zbuduj_mamdani();
anfisFis = readfis(fullfile(folder, 'zmiennosc_anfis.fis'));

%% 2. Rekomendacja ukladu hybrydowego dla kazdego dnia historii
% Wiersz tabeli T to wieczor dnia decyzji: wszystkie wejscia sa juz wtedy znane.
T = policz_wskazniki();
[T.rekomendacja, T.prognozaAnfis] = rekomendacja_hybrydowa(mamdani, anfisFis, ...
    T.rsi, T.trend, T.zakresDnia, T.zmiennosc, T.wolumenWzgl);

% Dla porownania: sam Mamdani, ktory zamiast prognozy dostaje dzisiejsza srednia z 14 dni.
T.rekomendacjaBezAnfis = evalfis(mamdani, [ ...
    min(max(T.rsi, 0), 100), ...
    min(max(T.trend, -30), 30), ...
    min(max(T.zmiennosc, 0), 15)]);

% Okres testowy ANFIS: wieczory, z ktorych prognoza dotyczy dni testowych.
% ANFIS nie widzial tych dni przy uczeniu, wiec tylko tu porownanie jest uczciwe.
D = przygotuj_dane_anfis();
test = T.data >= D.datyTestowe(1) - days(1) & T.data <= D.datyTestowe(end) - days(1);

%% 3. Symulacja w czasie (ostatni rok)
ostatnie = T(end - 364:end, :);

figure('Name', 'Symulacja w czasie', 'Position', [100 100 1200 700]);
subplot(2, 1, 1);
plot(ostatnie.data, ostatnie.zamkniecie, 'LineWidth', 1.2);
ylabel('cena zamknięcia [USDT]');
xtickformat('MM.yyyy');
title('BTC/USDT, ostatni rok');
grid on;

subplot(2, 1, 2);
area(ostatnie.data, ostatnie.rekomendacja);
ylim([-100 100]);
yline(0, '--');
ylabel('rekomendacja [-100 sprzedaj ... +100 kup]');
xtickformat('MM.yyyy');
title('Rekomendacja układu hybrydowego (ANFIS + Mamdani)');
grid on;
zapisz_wykres(fullfile(folderWykresow, 'symulacja_w_czasie.png'));

%% 4. Uklad hybrydowy a sam Mamdani (okres testowy)
figure('Name', 'Porownanie rekomendacji', 'Position', [100 100 1200 450]);
plot(T.data(test), T.rekomendacjaBezAnfis(test), 'LineWidth', 1.2); hold on;
plot(T.data(test), T.rekomendacja(test), 'LineWidth', 1.2);
yline(0, '--');
ylim([-100 100]);
ylabel('rekomendacja [-100 sprzedaj ... +100 kup]');
legend('Mamdani bez ANFIS', 'układ hybrydowy', 'Location', 'best');
xtickformat('MM.yyyy');
title('Wpływ prognozy ANFIS na rekomendację (okres testowy)');
grid on;
zapisz_wykres(fullfile(folderWykresow, 'hybryda_porownanie.png'));

%% 5. Podsumowanie
fprintf('Uklad hybrydowy, cala historia: %d dni (%s - %s).\n', height(T), string(T.data(1)), string(T.data(end)));
fprintf('  udzial dni: kup %.0f%%, trzymaj %.0f%%, sprzedaj %.0f%%\n', udzialy(T.rekomendacja));
fprintf('  (w latach uczenia ANFIS liczy prognoze na danych, ktore widzial przy uczeniu)\n');
fprintf('Sam Mamdani, cala historia:\n');
fprintf('  udzial dni: kup %.0f%%, trzymaj %.0f%%, sprzedaj %.0f%%\n', udzialy(T.rekomendacjaBezAnfis));

roznica = abs(T.rekomendacja(test) - T.rekomendacjaBezAnfis(test));
fprintf('\nOkres testowy: %d dni.\n', sum(test));
fprintf('  uklad hybrydowy: kup %.0f%%, trzymaj %.0f%%, sprzedaj %.0f%%\n', udzialy(T.rekomendacja(test)));
fprintf('  sam Mamdani:     kup %.0f%%, trzymaj %.0f%%, sprzedaj %.0f%%\n', udzialy(T.rekomendacjaBezAnfis(test)));
fprintf('  srednia roznica rekomendacji: %.1f punktu\n', mean(roznica));
fprintf('  dni z roznica powyzej 20 punktow: %d\n', sum(roznica > 20));
fprintf('  dni z inna decyzja (kup/trzymaj/sprzedaj): %d\n', ...
    sum(decyzja(T.rekomendacja(test)) ~= decyzja(T.rekomendacjaBezAnfis(test))));

ost = T(end, :);
fprintf('\nRekomendacja z ostatniego dnia w danych (%s):\n', string(ost.data));
fprintf('  RSI %.1f, trend %.1f%%, prognoza zmiennosci ANFIS %.2f%% (dzisiejsza srednia z 14 dni %.2f%%)\n', ...
    ost.rsi, ost.trend, ost.prognozaAnfis, ost.zmiennosc);
fprintf('  rekomendacja %.1f, czyli %s\n', ost.rekomendacja, nazwij(ost.rekomendacja));
fprintf('Wykresy zapisane w: %s\n', folderWykresow);

function u = udzialy(r)
% Udzial dni z decyzja kup, trzymaj i sprzedaj, w procentach.
    u = [mean(r > 25), mean(abs(r) <= 25), mean(r < -25)] * 100;
end

function d = decyzja(r)
% Zamienia rekomendacje na liczbe: 1 = kup, 0 = trzymaj, -1 = sprzedaj.
    d = (r > 25) - (r < -25);
end

function nazwa = nazwij(wartosc)
% Progi +/-25 sa umowne i sluza tylko do czytania wynikow, tak jak w demo_mamdani.
    if wartosc > 25
        nazwa = 'kup';
    elseif wartosc < -25
        nazwa = 'sprzedaj';
    else
        nazwa = 'trzymaj';
    end
end
