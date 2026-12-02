clear; close all; clc;

folder = fileparts(mfilename('fullpath'));
folderWykresow = fullfile(folder, 'wykresy');
mamdani = zbuduj_mamdani();
anfisFis = readfis(fullfile(folder, 'zmiennosc_anfis.fis'));
W = policz_wskazniki();
cena = W.zamkniecie;

rec = rekomendacja_hybrydowa(mamdani, anfisFis, W.rsi, W.trend, W.zakresDnia, W.zmiennosc, W.wolumenWzgl);
recBez = evalfis(mamdani, [min(max(W.rsi, 0), 100), min(max(W.trend, -30), 30), min(max(W.zmiennosc, 0), 15)]);
decyzja = @(r) (r > 25) - (r < -25);
sygnal = decyzja(rec);
sygnalBez = decyzja(recBez);

dni = (find(~isnan(rec) & ~isnan(W.trend), 1):height(W) - 1)';
[pH, wRynkuH] = portfel(sygnal, cena, dni);
pM = portfel(sygnalBez, cena, dni);
pK = cena(dni) / cena(dni(1)) * 100;

fprintf('Cala historia %s - %s, start 100, bez prowizji:\n', string(W.data(dni(1))), string(W.data(dni(end))));
fprintf('  uklad hybrydowy: %.1f   sam Mamdani: %.1f   kup i trzymaj: %.1f\n', pH(end), pM(end), pK(end));
fprintf('  najwiekszy spadek od szczytu: hybryda %.0f%%, kup i trzymaj %.0f%%\n', ...
    najwiekszySpadek(pH), najwiekszySpadek(pK));
fprintf('  czas w rynku (hybryda): %.0f%% dni\n\n', 100 * mean(wRynkuH));

lata = unique(year(W.data(dni)));
fprintf('Rok    BTC     hybryda   w rynku\n');
wynikiLat = zeros(numel(lata), 2);
for k = 1:numel(lata)
    wRoku = find(year(W.data(dni)) == lata(k));
    if k > 1
        wRoku = [wRoku(1) - 1; wRoku];
    end
    zmK = (pK(wRoku(end)) / pK(wRoku(1)) - 1) * 100;
    zmH = (pH(wRoku(end)) / pH(wRoku(1)) - 1) * 100;
    wynikiLat(k, :) = [zmK, zmH];
    fprintf('%d  %+6.0f%%  %+6.0f%%    %3.0f%%\n', lata(k), zmK, zmH, 100 * mean(wRynkuH(wRoku)));
end

ZLOTY = [201 162 77] / 255;
FIOLETOWY = [155 138 240] / 255;
figure('Name', 'System na calej historii', 'Position', [100 100 1200 750]);
subplot(2, 1, 1);
plot(W.data(dni), pK, '--', 'Color', [0.75 0.75 0.75], 'LineWidth', 1.5); hold on;
plot(W.data(dni), pM, 'Color', FIOLETOWY, 'LineWidth', 1.5);
plot(W.data(dni), pH, 'Color', ZLOTY, 'LineWidth', 1.8);
legend(sprintf('kup i trzymaj (%.0f)', pK(end)), sprintf('sam Mamdani (%.0f)', pM(end)), ...
    sprintf('układ hybrydowy (%.0f)', pH(end)), 'Location', 'northwest');
ylabel('portfel (start = 100)');
xtickformat('yyyy');
title('Ile zostaje ze 100 przy słuchaniu systemu, 2020–2026 (bez prowizji)');
grid on;

subplot(2, 1, 2);
b = bar(lata, wynikiLat, 'grouped');
b(1).FaceColor = [0.75 0.75 0.75];
b(2).FaceColor = ZLOTY;
legend('BTC (kup i trzymaj)', 'układ hybrydowy', 'Location', 'northeast');
ylabel('zmiana w roku [%]');
title('Wynik w każdym roku');
grid on;
zapisz_wykres(fullfile(folderWykresow, 'test_lata.png'));

function [w, wRynku] = portfel(sygnal, cena, dni)
    w = zeros(numel(dni), 1);
    wRynku = zeros(numel(dni), 1);
    w(1) = 100;
    stan = 0;
    for k = 1:numel(dni) - 1
        d = dni(k);
        if sygnal(d) == 1
            stan = 1;
        elseif sygnal(d) == -1
            stan = 0;
        end
        wRynku(k) = stan;
        w(k + 1) = w(k) * (1 + stan * (cena(d + 1) / cena(d) - 1));
    end
    wRynku(end) = stan;
end

function s = najwiekszySpadek(w)
    s = 100 * max(1 - w ./ cummax(w));
end
