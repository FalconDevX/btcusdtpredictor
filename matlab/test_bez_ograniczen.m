clear; close all; clc;

folder = fileparts(mfilename('fullpath'));
folderWykresow = fullfile(folder, 'wykresy');

S = 1;
T = 2;
K = 3;
prosta = [  T   K   K
            S   T   K
            S   S   T ];
tabela = cat(3, prosta, prosta, prosta);

obecny = zbuduj_mamdani();
nowy = zbuduj_mamdani(tabela);
nowy.Name = 'rekomendacja_bez_ograniczen';
writeFIS(nowy, fullfile(folder, 'rekomendacja_bez_ograniczen.fis'));
anfisFis = readfis(fullfile(folder, 'zmiennosc_anfis.fis'));

W = policz_wskazniki();
recObecny = rekomendacja_hybrydowa(obecny, anfisFis, W.rsi, W.trend, W.zakresDnia, W.zmiennosc, W.wolumenWzgl);
recNowy = rekomendacja_hybrydowa(nowy, anfisFis, W.rsi, W.trend, W.zakresDnia, W.zmiennosc, W.wolumenWzgl);

D = przygotuj_dane_anfis();
test = W.data >= D.datyTestowe(1) - days(1) & W.data <= D.datyTestowe(end) - days(1);
dniTestu = find(test);
wszystkie = (1:height(W) - 1)';

decyzja = @(r) (r > 25) - (r < -25);
udzialy = @(r) round([mean(r > 25), mean(abs(r) <= 25), mean(r < -25)] * 100);

fprintf('Udzial dni kup / trzymaj / sprzedaj:\n');
fprintf('  obecny, cala historia: %s   okres testowy: %s\n', mat2str(udzialy(recObecny)), mat2str(udzialy(recObecny(test))));
fprintf('  nowy,   cala historia: %s   okres testowy: %s\n', mat2str(udzialy(recNowy)), mat2str(udzialy(recNowy(test))));

for okres = {'testowy', 'cala historia'}
    if strcmp(okres{1}, 'testowy')
        dni = dniTestu;
    else
        dni = wszystkie;
    end
    pO = portfel(decyzja(recObecny), W.zamkniecie, dni);
    pN = portfel(decyzja(recNowy), W.zamkniecie, dni);
    kt = W.zamkniecie(dni) / W.zamkniecie(dni(1)) * 100;
    fprintf('\nPortfel ze 100, okres %s (%s - %s):\n', okres{1}, string(W.data(dni(1))), string(W.data(dni(end))));
    fprintf('  obecny system:        %.1f (transakcji: %d)\n', pO(end), liczTransakcje(decyzja(recObecny), dni));
    fprintf('  bez ograniczen:       %.1f (transakcji: %d)\n', pN(end), liczTransakcje(decyzja(recNowy), dni));
    fprintf('  kup i trzymaj:        %.1f\n', kt(end));
    if strcmp(okres{1}, 'testowy')
        wartosci = [kt, pO, pN];
    end
end

scenariusze = [25 12 2.0; 50 0 3.0; 80 -12 3.0; 75 18 2.5; 45 -20 9.0; 30 10 11.0];
fprintf('\nScenariusze (obecny / nowy):\n');
wynikO = evalfis(obecny, scenariusze);
wynikN = evalfis(nowy, scenariusze);
for k = 1:size(scenariusze, 1)
    fprintf('  RSI %2.0f trend %+3.0f zm %4.1f:  %6.1f / %6.1f\n', scenariusze(k, :), wynikO(k), wynikN(k));
end

ostatnie = height(W) - 364:height(W);
kup = ostatnie(recNowy(ostatnie) > 25);
sprzedaj = ostatnie(recNowy(ostatnie) < -25);
ZLOTY = [201 162 77] / 255;
FIOLETOWY = [155 138 240] / 255;

figure('Name', 'System bez ograniczen', 'Position', [100 100 1200 750]);
subplot(2, 1, 1);
plot(W.data(ostatnie), W.zamkniecie(ostatnie), 'Color', [0.75 0.75 0.75], 'LineWidth', 1.2); hold on;
plot(W.data(kup), W.zamkniecie(kup), 'o', 'MarkerSize', 5, 'MarkerFaceColor', ZLOTY, 'MarkerEdgeColor', ZLOTY);
plot(W.data(sprzedaj), W.zamkniecie(sprzedaj), 'o', 'MarkerSize', 5, 'MarkerFaceColor', FIOLETOWY, 'MarkerEdgeColor', FIOLETOWY);
legend('cena', sprintf('„kup” (%d dni)', numel(kup)), sprintf('„sprzedaj” (%d dni)', numel(sprzedaj)), 'Location', 'northeast');
ylabel('cena zamknięcia [USDT]');
xlim([W.data(ostatnie(1)) W.data(ostatnie(end))]);
xtickformat('MM.yyyy');
title('System bez ograniczeń: decyzje w ostatnim roku');
grid on;

subplot(2, 1, 2);
plot(W.data(dniTestu), wartosci(:, 1), '--', 'Color', [0.75 0.75 0.75], 'LineWidth', 1.5); hold on;
plot(W.data(dniTestu), wartosci(:, 2), 'Color', FIOLETOWY, 'LineWidth', 1.8);
plot(W.data(dniTestu), wartosci(:, 3), 'Color', ZLOTY, 'LineWidth', 1.8);
legend('kup na początku i trzymaj', 'obecny system', 'system bez ograniczeń', 'Location', 'best');
ylabel('wartość portfela (start = 100)');
xtickformat('MM.yyyy');
title('Ile zostaje ze 100 (okres testowy, bez prowizji)');
grid on;
zapisz_wykres(fullfile(folderWykresow, 'test_bez_ograniczen.png'));

function w = portfel(sygnal, cena, dni)
    w = zeros(numel(dni), 1);
    w(1) = 100;
    wRynku = 0;
    for k = 1:numel(dni) - 1
        d = dni(k);
        if sygnal(d) == 1
            wRynku = 1;
        elseif sygnal(d) == -1
            wRynku = 0;
        end
        w(k + 1) = w(k) * (1 + wRynku * (cena(d + 1) / cena(d) - 1));
    end
end

function n = liczTransakcje(sygnal, dni)
    n = 0;
    wRynku = 0;
    for k = 1:numel(dni) - 1
        s = sygnal(dni(k));
        if s == 1 && wRynku == 0
            wRynku = 1;
            n = n + 1;
        elseif s == -1 && wRynku == 1
            wRynku = 0;
            n = n + 1;
        end
    end
end
