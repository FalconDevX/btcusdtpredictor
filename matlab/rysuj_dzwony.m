% RYSUJ_DZWONY  Rysuje zbiory rozmyte ANFIS (krzywe Gaussa) z odczytem dla jednego dnia.
%
%   Wczytuje wyuczony system zmiennosc_anfis.fis (zapisuje go demo_anfis) i ostatni dzien
%   danych testowych. Dla kazdego wejscia rysuje oba zbiory, niski i wysoki, na szerszej osi,
%   zeby bylo widac caly ksztalt dzwonu. Szary pas to zakres, w ktorym leza dane uczace.
%   Przerywana kreska to wartosc z wybranego dnia, a kropki to stopnie przynaleznosci,
%   ktore evalfis liczy w pierwszej warstwie.
%
%   Wynik: wykresy/anfis_dzwony.png (trzy wejscia razem)
%          wykresy/anfis_dzwon_1.png, _2.png, _3.png (kazde wejscie osobno)
%
%   Uruchomienie z folderu matlab/:  matlab -batch "rysuj_dzwony"
%   Najpierw trzeba raz uruchomic demo_anfis, zeby powstal plik .fis.

folder = fileparts(mfilename('fullpath'));
folderWykresow = fullfile(folder, 'wykresy');
fis = readfis(fullfile(folder, 'zmiennosc_anfis.fis'));
D = przygotuj_dane_anfis();

% Ostatni wiersz danych testowych: wejscia z jednego dnia, prognoza na dzien nastepny.
x = D.testowe(end, 1:3);
dzienWejsc = D.datyTestowe(end) - 1;
dzienTekst = string(dzienWejsc, 'd MMMM yyyy', 'pl_PL');

nazwyZbiorow = {'niski', 'wysoki'};
ZLOTO = [201 162 77] / 255;

% Najpierw jeden wykres ze wszystkimi wejsciami, potem kazde wejscie osobno.
for tryb = 0:3
    if tryb == 0
        figure('Position', [100 100 1500 460]);
        wejscia = 1:3;
    else
        figure('Position', [100 100 760 460]);
        wejscia = tryb;
    end

    for i = wejscia
        if tryb == 0
            subplot(1, 3, i);
        end
        zbiory = fis.Inputs(i).MembershipFunctions;
        zakresDanych = fis.Inputs(i).Range;

        % Os szersza niz dane o 2,5 szerokosci krzywej z kazdej strony: widac caly dzwon.
        sigma = zbiory(1).Parameters(1);
        osX = linspace(zakresDanych(1) - 2.5 * sigma, zakresDanych(2) + 2.5 * sigma, 600);

        % Szary pas: tu leza dane uczace.
        fill([zakresDanych(1) zakresDanych(2) zakresDanych(2) zakresDanych(1)], [0 0 1.25 1.25], ...
            [0.5 0.5 0.5], 'FaceAlpha', 0.12, 'EdgeColor', 'none');
        hold on;

        for j = 1:2
            p = zbiory(j).Parameters;           % [szerokosc sigma, srodek c]
            plot(osX, gaussmf(osX, p), 'LineWidth', 2.2);
            text(p(2), 1.02, {nazwyZbiorow{j}, sprintf('środek %.2f', p(2))}, ...
                'HorizontalAlignment', 'center', 'VerticalAlignment', 'bottom', 'FontSize', 10);
        end

        % Wartosc z wybranego dnia i odczyt przynaleznosci.
        xline(x(i), '--', 'Color', [0.85 0.85 0.85], 'LineWidth', 1.2);
        for j = 1:2
            mu = gaussmf(x(i), zbiory(j).Parameters);
            plot(x(i), mu, 'o', 'MarkerSize', 7, 'MarkerFaceColor', ZLOTO, 'MarkerEdgeColor', ZLOTO);
            text(x(i), mu, sprintf('  %s = %.2f', nazwyZbiorow{j}, mu), 'FontSize', 11, ...
                'Color', ZLOTO, 'VerticalAlignment', 'middle');
        end

        hold off;
        ylim([0 1.25]);
        yticks(0:0.2:1);
        xlim([osX(1) osX(end)]);
        xlabel(D.opisyWejsc{i});
        ylabel('stopień przynależności');
        title(sprintf('%s: x = %.2f', D.opisyWejsc{i}, x(i)));
    end

    if tryb == 0
        sgtitle(sprintf('Zbiory rozmyte ANFIS i odczyt dla %s (szary pas = zakres danych uczących)', dzienTekst));
        zapisz_wykres(fullfile(folderWykresow, 'anfis_dzwony.png'));
    else
        zapisz_wykres(fullfile(folderWykresow, sprintf('anfis_dzwon_%d.png', tryb)));
    end
end

fprintf('Zapisano wykresy dzwonow dla dnia %s.\n', dzienTekst);
