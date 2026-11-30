% DEMO_ANFIS  Uczy blok ANFIS, ocenia go i laczy z systemem Mamdani.
%
% Uruchomienie: otworz folder "matlab" w MATLAB-ie i wpisz  demo_anfis
% Wymaga Fuzzy Logic Toolbox.
%
% Wykresy zapisuja sie do folderu matlab/wykresy (do wklejenia na slajdy).

clear; close all; clc;

folder = fileparts(mfilename('fullpath'));
folderWykresow = fullfile(folder, 'wykresy');
if ~exist(folderWykresow, 'dir'), mkdir(folderWykresow); end

rmse = @(prognoza, prawda) sqrt(mean((prognoza - prawda) .^ 2));

%% 1. Dane i uczenie
D = przygotuj_dane_anfis();
fprintf('Dane: %d dni uczacych, %d walidacyjnych, %d testowych.\n', ...
    size(D.uczace, 1), size(D.walidacyjne, 1), size(D.testowe, 1));

[anfisFis, przebieg] = zbuduj_anfis(D, 60);
writeFIS(anfisFis, fullfile(folder, 'zmiennosc_anfis.fis'));

[~, najlepszaEpoka] = min(przebieg.bladWalidacyjny);
fprintf('Najmniejszy blad walidacyjny w epoce %d z %d.\n\n', najlepszaEpoka, numel(przebieg.bladWalidacyjny));

%% 2. Przebieg uczenia: blad uczacy i walidacyjny
figure('Name', 'Przebieg uczenia', 'Position', [100 100 900 450]);
theme(gcf, 'light');   % jasne tlo, zeby wykres pasowal do slajdow
plot(przebieg.bladUczacy, 'LineWidth', 1.5); hold on;
plot(przebieg.bladWalidacyjny, 'LineWidth', 1.5);
xline(najlepszaEpoka, '--');
xlabel('epoka'); ylabel('błąd RMSE [punkty procentowe]');
legend('dane uczące', 'dane walidacyjne', 'wybrana epoka', 'Location', 'best');
title('Uczenie ANFIS');
grid on;
exportgraphics(gcf, fullfile(folderWykresow, 'anfis_przebieg_uczenia.png'), 'Resolution', 200);

%% 3. Funkcje przynaleznosci przed uczeniem i po nim
figure('Name', 'Funkcje przynaleznosci ANFIS', 'Position', [100 100 1300 600]);
theme(gcf, 'light');   % jasne tlo, zeby wykres pasowal do slajdow
for i = 1:3
    subplot(2, 3, i);
    plotmf(przebieg.poczatkowy, 'input', i);
    title('przed uczeniem');
    xlabel(D.opisyWejsc{i}); ylabel('stopień przynależności');
    subplot(2, 3, i + 3);
    plotmf(anfisFis, 'input', i);
    title('po uczeniu');
    xlabel(D.opisyWejsc{i}); ylabel('stopień przynależności');
end
exportgraphics(gcf, fullfile(folderWykresow, 'anfis_funkcje_przynaleznosci.png'), 'Resolution', 200);

%% 4. Ocena na danych testowych
% Dane testowe to najnowsze 15% dni. Model nie widzial ich ani w uczeniu, ani w walidacji.
wejsciaTest = D.testowe(:, 1:3);
prawda = D.testowe(:, 4);
prognoza = evalfis(anfisFis, wejsciaTest);

% Punkty odniesienia, ktore nie wymagaja zadnego modelu:
naiwnaDzis = wejsciaTest(:, 1);      % "jutro bedzie tak jak dzis"
naiwnaSrednia = wejsciaTest(:, 2);   % "jutro bedzie tak jak srednio przez ostatnie 14 dni"

wyniki = table( ...
    ["ANFIS"; "jutro = dzis"; "jutro = srednia z 14 dni"], ...
    [rmse(prognoza, prawda); rmse(naiwnaDzis, prawda); rmse(naiwnaSrednia, prawda)], ...
    'VariableNames', {'metoda', 'RMSE_test'});
disp(wyniki);

if wyniki.RMSE_test(1) < min(wyniki.RMSE_test(2:3))
    fprintf('ANFIS jest lepszy od obu prognoz naiwnych.\n\n');
else
    fprintf('UWAGA: ANFIS nie pobil prognoz naiwnych. To trzeba opisac we wnioskach jako ograniczenie.\n\n');
end

figure('Name', 'Prognoza na danych testowych', 'Position', [100 100 1200 450]);
theme(gcf, 'light');   % jasne tlo, zeby wykres pasowal do slajdow
plot(D.datyTestowe, prawda, 'Color', [0.6 0.6 0.6]); hold on;
plot(D.datyTestowe, prognoza, 'LineWidth', 1.5);
ylabel('zakres dnia [% ceny]');
legend('rzeczywisty', 'prognoza ANFIS', 'Location', 'best');
xtickformat('MM.yyyy');
title('Prognoza zmienności na danych testowych');
grid on;
exportgraphics(gcf, fullfile(folderWykresow, 'anfis_prognoza_test.png'), 'Resolution', 200);

%% 5. Powierzchnia wyuczonego modelu
figure('Name', 'Powierzchnia ANFIS', 'Position', [100 100 700 500]);
theme(gcf, 'light');   % jasne tlo, zeby wykres pasowal do slajdow
gensurf(anfisFis, gensurfOptions('InputIndex', [1 2]));
xlabel(D.opisyWejsc{1}); ylabel(D.opisyWejsc{2}); zlabel('prognoza zakresu jutro [% ceny]');
title('Prognoza w zależności od zakresu dziś i średniej z 14 dni');
exportgraphics(gcf, fullfile(folderWykresow, 'anfis_powierzchnia.png'), 'Resolution', 200);

%% 6. Uklad hybrydowy: prognoza ANFIS jako wejscie "zmiennosc" systemu Mamdani
% Porownujemy dwie wersje na okresie testowym:
%   A. Mamdani dostaje dzisiejsza srednia zmiennosc (bez ANFIS),
%   B. Mamdani dostaje prognoze ANFIS na jutro (uklad hybrydowy).
mamdani = zbuduj_mamdani();
T = policz_wskazniki();

% Dane testowe opisuja PROGNOZE na dzien d, zrobiona wieczorem dnia d-1.
% RSI i trend bierzemy wiec z dnia d-1, czyli z tego samego wieczoru.
[~, wiersz] = ismember(D.datyTestowe, T.data);
dzienDecyzji = wiersz - 1;

przytnij = @(x, dol, gora) min(max(x, dol), gora);
rsi = przytnij(T.rsi(dzienDecyzji), 0, 100);
trend = przytnij(T.trend(dzienDecyzji), -30, 30);

rekBezAnfis = evalfis(mamdani, [rsi, trend, przytnij(T.zmiennosc(dzienDecyzji), 0, 15)]);
rekHybryda = evalfis(mamdani, [rsi, trend, przytnij(prognoza, 0, 15)]);

figure('Name', 'Porownanie rekomendacji', 'Position', [100 100 1200 450]);
theme(gcf, 'light');   % jasne tlo, zeby wykres pasowal do slajdow
plot(D.datyTestowe, rekBezAnfis, 'LineWidth', 1.2); hold on;
plot(D.datyTestowe, rekHybryda, 'LineWidth', 1.2);
yline(0, '--');
ylim([-100 100]);
ylabel('rekomendacja [-100 sprzedaj ... +100 kup]');
legend('Mamdani bez ANFIS', 'układ hybrydowy', 'Location', 'best');
xtickformat('MM.yyyy');
title('Wpływ prognozy ANFIS na rekomendację (okres testowy)');
grid on;
exportgraphics(gcf, fullfile(folderWykresow, 'hybryda_porownanie.png'), 'Resolution', 200);

roznica = abs(rekHybryda - rekBezAnfis);
fprintf('Uklad hybrydowy a Mamdani bez ANFIS (okres testowy, %d dni):\n', numel(roznica));
fprintf('  srednia roznica rekomendacji: %.1f punktu\n', mean(roznica));
fprintf('  dni z roznica powyzej 20 punktow: %d\n', sum(roznica > 20));
fprintf('Wykresy zapisane w: %s\n', folderWykresow);
