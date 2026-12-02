clear; close all; clc;

folder = fileparts(mfilename('fullpath'));
folderWykresow = fullfile(folder, 'wykresy');
if ~exist(folderWykresow, 'dir'), mkdir(folderWykresow); end

rmse = @(prognoza, prawda) sqrt(mean((prognoza - prawda) .^ 2));

D = przygotuj_dane_anfis();
fprintf('Dane: %d dni uczacych, %d walidacyjnych, %d testowych.\n', ...
    size(D.uczace, 1), size(D.walidacyjne, 1), size(D.testowe, 1));

[anfisFis, przebieg] = zbuduj_anfis(D, 60);
writeFIS(anfisFis, fullfile(folder, 'zmiennosc_anfis.fis'));

[~, najlepszaEpoka] = min(przebieg.bladWalidacyjny);
fprintf('Najmniejszy blad walidacyjny w epoce %d z %d.\n\n', najlepszaEpoka, numel(przebieg.bladWalidacyjny));

figure('Name', 'Przebieg uczenia', 'Position', [100 100 900 450]);
plot(przebieg.bladUczacy, 'LineWidth', 1.5); hold on;
plot(przebieg.bladWalidacyjny, 'LineWidth', 1.5);
xline(najlepszaEpoka, '--');
xlabel('epoka'); ylabel('błąd RMSE [punkty procentowe]');
legend('dane uczące', 'dane walidacyjne', 'wybrana epoka', 'Location', 'best');
title('Uczenie ANFIS');
grid on;
zapisz_wykres(fullfile(folderWykresow, 'anfis_przebieg_uczenia.png'));

figure('Name', 'Funkcje przynaleznosci ANFIS', 'Position', [100 100 1300 600]);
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
zapisz_wykres(fullfile(folderWykresow, 'anfis_funkcje_przynaleznosci.png'));

wejsciaTest = D.testowe(:, 1:3);
prawda = D.testowe(:, 4);
prognoza = evalfis(anfisFis, wejsciaTest);

naiwnaDzis = wejsciaTest(:, 1);
naiwnaSrednia = wejsciaTest(:, 2);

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
plot(D.datyTestowe, prawda, 'Color', [0.45 0.45 0.45]); hold on;
plot(D.datyTestowe, prognoza, 'LineWidth', 1.8, 'Color', [201 162 77] / 255);
ylabel('zakres dnia [% ceny]');
legend('rzeczywisty', 'prognoza ANFIS', 'Location', 'best');
xtickformat('MM.yyyy');
title('Prognoza zmienności na danych testowych');
grid on;
zapisz_wykres(fullfile(folderWykresow, 'anfis_prognoza_test.png'));

figure('Name', 'Powierzchnia ANFIS', 'Position', [100 100 700 500]);
gensurf(anfisFis, gensurfOptions('InputIndex', [1 2]));
xlabel(D.opisyWejsc{1}); ylabel(D.opisyWejsc{2}); zlabel('prognoza zakresu jutro [% ceny]');
title('Prognoza w zależności od zakresu dziś i średniej z 14 dni');
zapisz_wykres(fullfile(folderWykresow, 'anfis_powierzchnia.png'));

fprintf('Wykresy zapisane w: %s\n', folderWykresow);
fprintf('Polaczenie z systemem Mamdani: uruchom demo_hybryda.\n');

