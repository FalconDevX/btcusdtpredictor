clear; close all; clc;

folder = fileparts(mfilename('fullpath'));
folderWykresow = fullfile(folder, 'wykresy');
mamdani = zbuduj_mamdani();
T = policz_wskazniki();

rmse = @(p, y) sqrt(mean((p - y) .^ 2));
decyzja = @(r) (r > 25) - (r < -25);

HORYZONTY = [1 7];
wyniki = table();

for H = HORYZONTY
    MAKS_ZAKRES = 20;
    zakresDnia = min(T.zakresDnia, MAKS_ZAKRES);
    wejscia = [zakresDnia, T.zmiennosc, T.wolumenWzgl];

    n = height(T) - H;
    X = wejscia(1:n, :);
    y = zeros(n, 1);
    for k = 1:n
        y(k) = mean(zakresDnia(k + 1:k + H));
    end

    nU = floor(0.70 * n);
    nW = floor(0.15 * n);
    iU = 1:nU;
    iW = nU + 1:nU + nW;
    iT = nU + nW + 1:n;

    D.uczace = [X(iU, :), y(iU)];
    D.walidacyjne = [X(iW, :), y(iW)];
    D.testowe = [X(iT, :), y(iT)];
    D.nazwyWejsc = {'zakres_dzis', 'srednia_14dni', 'wolumen_wzgl'};

    [fis, przebieg] = zbuduj_anfis(D, 60);
    [~, epoka] = min(przebieg.bladWalidacyjny);

    prognoza = evalfis(fis, X(iT, :));
    A = [ones(nU, 1), X(iU, :)];
    wsp = A \ y(iU);
    regresja = [ones(numel(iT), 1), X(iT, :)] * wsp;

    dni = iT(:);
    rekZ = evalfis(mamdani, [min(max(T.rsi(dni), 0), 100), min(max(T.trend(dni), -30), 30), min(max(prognoza, 0), 15)]);
    rekBez = evalfis(mamdani, [min(max(T.rsi(dni), 0), 100), min(max(T.trend(dni), -30), 30), min(max(T.zmiennosc(dni), 0), 15)]);

    cena = T.zamkniecie;
    pDzienZ = portfel(decyzja(rekZ), cena, dni, 1);
    pDzienBez = portfel(decyzja(rekBez), cena, dni, 1);
    tydzZ = zeros(7, 1);
    tydzBez = zeros(7, 1);
    for przesuniecie = 0:6
        tydzZ(przesuniecie + 1) = portfel(decyzja(rekZ), cena, dni, 7, przesuniecie);
        tydzBez(przesuniecie + 1) = portfel(decyzja(rekBez), cena, dni, 7, przesuniecie);
    end
    fprintf('H = %d, decyzja co tydzien, 7 dni startu:\n  z ANFIS:  %s\n  bez ANFIS: %s\n', ...
        H, mat2str(round(tydzZ', 1)), mat2str(round(tydzBez', 1)));
    pTydzZ = mean(tydzZ);
    pTydzBez = mean(tydzBez);
    kupTrzymaj = cena(dni(end)) / cena(dni(1)) * 100;

    wiersz = table(H, numel(iT), epoka, rmse(prognoza, y(iT)), rmse(X(iT, 1), y(iT)), rmse(X(iT, 2), y(iT)), ...
        rmse(regresja, y(iT)), mean(abs(rekZ - rekBez)), sum(decyzja(rekZ) ~= decyzja(rekBez)), ...
        pDzienZ, pDzienBez, pTydzZ, pTydzBez, kupTrzymaj, ...
        'VariableNames', {'horyzont', 'dniTestu', 'epoka', 'ANFIS', 'jakDzis', 'srednia14', 'regresja', ...
        'sredniaRoznicaRek', 'innaDecyzja', 'portfelZ_codziennie', 'portfelBez_codziennie', ...
        'portfelZ_coTydzien', 'portfelBez_coTydzien', 'kupITrzymaj'});
    wyniki = [wyniki; wiersz];

    if H == 7
        figure('Name', 'ANFIS na tydzien', 'Position', [100 100 1200 450]);
        plot(T.data(dni), y(iT), 'Color', [0.45 0.45 0.45]); hold on;
        plot(T.data(dni), X(iT, 2), 'Color', [155 138 240] / 255, 'LineWidth', 1.2);
        plot(T.data(dni), prognoza, 'Color', [201 162 77] / 255, 'LineWidth', 1.8);
        ylabel('średni zakres dnia w kolejnych 7 dniach [% ceny]');
        legend('rzeczywisty', 'średnia z ostatnich 14 dni', 'prognoza ANFIS', 'Location', 'best');
        xtickformat('MM.yyyy');
        title(sprintf('ANFIS na tydzień do przodu (test): RMSE %.2f, średnia z 14 dni %.2f', ...
            rmse(prognoza, y(iT)), rmse(X(iT, 2), y(iT))));
        grid on;
        zapisz_wykres(fullfile(folderWykresow, 'test_horyzont_7.png'));
    end
end

format short g;
disp(wyniki(:, 1:9));
disp(wyniki(:, [1 10:14]));

function w = portfel(sygnal, cena, dni, coIle, przesuniecie)
    if nargin < 5
        przesuniecie = 0;
    end
    w = zeros(numel(dni), 1);
    w(1) = 100;
    wRynku = 0;
    for k = 1:numel(dni) - 1
        d = dni(k);
        if mod(k - 1 - przesuniecie, coIle) == 0
            if sygnal(k) == 1
                wRynku = 1;
            elseif sygnal(k) == -1
                wRynku = 0;
            end
        end
        w(k + 1) = w(k) * (1 + wRynku * (cena(d + 1) / cena(d) - 1));
    end
    w = w(end);
end
