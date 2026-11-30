% DEMO_MAMDANI  Buduje system Mamdani, sprawdza go na scenariuszach i rysuje wykresy.
%
% Uruchomienie: otworz folder "matlab" w MATLAB-ie i wpisz  demo_mamdani
% Wymaga Fuzzy Logic Toolbox.
%
% Wykresy zapisuja sie do folderu matlab/wykresy (do wklejenia na slajdy).

clear; close all; clc;

folder = fileparts(mfilename('fullpath'));
folderWykresow = fullfile(folder, 'wykresy');
if ~exist(folderWykresow, 'dir'), mkdir(folderWykresow); end

%% 1. Budowa systemu
fis = zbuduj_mamdani();
writeFIS(fis, fullfile(folder, 'rekomendacja_btc.fis'));  % plik do otwarcia w Fuzzy Logic Designer
fprintf('System "%s": %d wejscia, %d wyjscie, %d regul.\n\n', ...
    fis.Name, numel(fis.Inputs), numel(fis.Outputs), numel(fis.Rules));

%% 2. Scenariusze reczne: wejscia, wynik i oczekiwane zachowanie
scenariusze = {
    % RSI  trend  zmiennosc  opis                                  oczekiwane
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

%% 3. Funkcje przynaleznosci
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

%% 4. Powierzchnie wnioskowania
% Kazda powierzchnia pokazuje rekomendacje dla dwoch wejsc; trzecie jest stale.
pary = [1 2; 1 3; 2 3];
stale = [50 0 3];  % RSI neutralny, trend boczny, zmiennosc srednia
figure('Name', 'Powierzchnie wnioskowania', 'Position', [100 100 1700 560]);
% Kat widoku kazdej powierzchni: [obrot, wysokosc]. Dobrany tak, zeby niskie wartosci (sprzedaj)
% byly z przodu, a wysokie (kup) z tylu i nic sie nie zaslanialo.
katy = [45 26; 135 26; -135 26];
for k = 1:3
    subplot(1, 3, k);
    % Gesta siatka (45 x 45 punktow) daje gladka powierzchnie. Domyslne 15 x 15 wyglada kanciasto.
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

%% 5. Symulacja w czasie na danych historycznych
T = policz_wskazniki();

% Wartosci spoza zakresu zmiennych sa przycinane do granic (np. trend +45% liczymy jak +30%).
wejsciaHist = [ ...
    min(max(T.rsi, 0), 100), ...
    min(max(T.trend, -30), 30), ...
    min(max(T.zmiennosc, 0), 15)];
T.rekomendacja = evalfis(fis, wejsciaHist);

ostatnie = T(end - 364:end, :);  % ostatni rok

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
title('Rekomendacja systemu Mamdani');
grid on;
zapisz_wykres(fullfile(folderWykresow, 'symulacja_w_czasie.png'));

%% 6. Podsumowanie symulacji
fprintf('\nDane historyczne: %d dni (%s - %s).\n', height(T), string(T.data(1)), string(T.data(end)));
fprintf('Udzial dni: kup %.0f%%, trzymaj %.0f%%, sprzedaj %.0f%%.\n', ...
    mean(T.rekomendacja > 25) * 100, mean(abs(T.rekomendacja) <= 25) * 100, mean(T.rekomendacja < -25) * 100);
fprintf('Wejscia poza zakresem (przyciete): trend %d dni, zmiennosc %d dni.\n', ...
    sum(abs(T.trend) > 30), sum(T.zmiennosc > 15));
fprintf('Wykresy zapisane w: %s\n', folderWykresow);

function nazwa = nazwij(wartosc)
% Zamienia liczbe na slowo. Progi +/-25 sa umowne i sluza tylko do czytania wynikow.
    if wartosc > 25
        nazwa = 'kup';
    elseif wartosc < -25
        nazwa = 'sprzedaj';
    else
        nazwa = 'trzymaj';
    end
end
