clear; close all; clc;

folder = fileparts(mfilename('fullpath'));
folderWykresow = fullfile(folder, 'wykresy');
if ~exist(folderWykresow, 'dir'), mkdir(folderWykresow); end

fis = zbuduj_mamdani();
writeFIS(fis, fullfile(folder, 'rekomendacja_btc.fis'));
fprintf('System "%s": %d wejscia, %d wyjscie, %d regul.\n\n', ...
    fis.Name, numel(fis.Inputs), numel(fis.Outputs), numel(fis.Rules));

scenariusze = {
      25    12      2.0      'dolek w trendzie wzrostowym'         'kup'
      50     0      3.0      'rynek boczny, spokojny'              'trzymaj'
      80   -12      3.0      'odbicie w trendzie spadkowym'        'sprzedaj'
      75    18      2.5      'silna hossa, rynek wykupiony'        'trzymaj'
      45   -20      9.0      'krach, wysoka zmiennosc'             'sprzedaj'
      30    10     11.0      'wzrost przy bardzo wysokiej zmiennosci' 'trzymaj'
    };

wejscia = cell2mat(scenariusze(:, 1:3));
wynik = evalfis(fis, wejscia);

tabelaScenariuszy = table(wejscia(:, 1), wejscia(:, 2), wejscia(:, 3), round(wynik, 1), ...
    string(arrayfun(@nazwij, wynik, 'UniformOutput', false)), string(scenariusze(:, 5)), string(scenariusze(:, 4)), ...
    'VariableNames', {'RSI', 'trend', 'zmiennosc', 'rekomendacja', 'odczyt', 'oczekiwane', 'opis'});
disp(tabelaScenariuszy);

figure('Name', 'Funkcje przynaleznosci', 'Position', [100 100 1100 700]);
zmienne = [fis.Inputs, fis.Outputs];
typy = ["input", "input", "input", "output"];
numery = [1 2 3 1];
jednostki = ["punkty", "%", "%", "punkty"];
for k = 1:4
    subplot(2, 2, k);
    plotmf(fis, typy(k), numery(k));
    title(zmienne(k).Name);
    xlabel(sprintf('%s [%s]', zmienne(k).Name, jednostki(k)));
    ylabel('stopień przynależności');
end
zapisz_wykres(fullfile(folderWykresow, 'funkcje_przynaleznosci.png'));

pary = [1 2; 1 3; 2 3];
stale = [50 0 3];
figure('Name', 'Powierzchnie wnioskowania', 'Position', [100 100 1700 560]);
katy = [45 26; 135 26; -135 26];
for k = 1:3
    subplot(1, 3, k);
    opcje = gensurfOptions('InputIndex', pary(k, :), 'ReferenceInputs', stale, 'NumGridPoints', 45);
    gensurf(fis, opcje);
    powierzchnia = findobj(gca, 'Type', 'surface');
    set(powierzchnia, 'FaceColor', 'interp', 'EdgeColor', [1 1 1], 'EdgeAlpha', 0.07);
    view(katy(k, 1), katy(k, 2));
    zlim([-80 80]);
    clim([-70 70]);
    title(sprintf('%s i %s', fis.Inputs(pary(k, 1)).Name, fis.Inputs(pary(k, 2)).Name));
end
zapisz_wykres(fullfile(folderWykresow, 'powierzchnie.png'));

fprintf('\nWykresy zapisane w: %s\n', folderWykresow);
fprintf('Symulacja na danych historycznych jest w demo_hybryda (Mamdani dostaje tam prognoze z ANFIS).\n');

function nazwa = nazwij(wartosc)
    if wartosc > 25
        nazwa = 'kup';
    elseif wartosc < -25
        nazwa = 'sprzedaj';
    else
        nazwa = 'trzymaj';
    end
end

