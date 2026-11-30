function T = policz_wskazniki(plikCsv)
% POLICZ_WSKAZNIKI  Wczytuje swiece dzienne i liczy wejscia systemu rozmytego.
%
%   T = policz_wskazniki(plikCsv) zwraca tabele z kolumnami:
%     data        - dzien swiecy (UTC)
%     zamkniecie  - cena zamkniecia [USDT]
%     rsi         - RSI z 14 dni [punkty, 0-100]
%     trend       - odleglosc ceny od sredniej z 50 dni [%]
%     zmiennosc   - ATR z 14 dni podzielony przez cene [%]
%     zakresDnia  - prawdziwy zakres jednego dnia podzielony przez cene [%]
%     wolumenWzgl - wolumen podzielony przez srednia z 20 dni [krotnosc]
%
%   Pierwsze 50 dni jest pomijane, bo srednia z 50 dni nie ma tam jeszcze
%   pelnego okna danych.

    if nargin < 1
        folder = fileparts(mfilename('fullpath'));
        plikCsv = fullfile(folder, '..', 'data', 'btcusdt_1d.csv');
    end

    S = readtable(plikCsv, 'TextType', 'string');
    cena = S.zamkniecie;
    najwyzsza = S.max;
    najnizsza = S.min;
    wolumen = S.wolumen_btc;
    n = height(S);

    OKNO_RSI = 14;
    OKNO_ATR = 14;
    OKNO_TRENDU = 50;
    OKNO_WOLUMENU = 20;

    % --- RSI (wygladzanie Wildera) ---------------------------------------
    % RSI porownuje srednia wielkosc dziennych wzrostow ze srednia wielkoscia
    % dziennych spadkow. Ponizej 30 rynek uznaje sie za wyprzedany, powyzej 70
    % za wykupiony.
    zmiana = [0; diff(cena)];
    wzrost = max(zmiana, 0);
    spadek = max(-zmiana, 0);
    srWzrost = nan(n, 1);
    srSpadek = nan(n, 1);
    srWzrost(OKNO_RSI + 1) = mean(wzrost(2:OKNO_RSI + 1));
    srSpadek(OKNO_RSI + 1) = mean(spadek(2:OKNO_RSI + 1));
    for i = OKNO_RSI + 2:n
        srWzrost(i) = (srWzrost(i - 1) * (OKNO_RSI - 1) + wzrost(i)) / OKNO_RSI;
        srSpadek(i) = (srSpadek(i - 1) * (OKNO_RSI - 1) + spadek(i)) / OKNO_RSI;
    end
    rsi = 100 - 100 ./ (1 + srWzrost ./ srSpadek);

    % --- Trend: odleglosc ceny od sredniej kroczacej z 50 dni ------------
    srednia50 = movmean(cena, [OKNO_TRENDU - 1, 0], 'Endpoints', 'fill');
    trend = (cena ./ srednia50 - 1) * 100;

    % --- Zmiennosc: ATR / cena --------------------------------------------
    % Prawdziwy zakres dnia (true range) uwzglednia tez luke wzgledem
    % wczorajszego zamkniecia. ATR to jego srednia z 14 dni.
    wczoraj = [cena(1); cena(1:end - 1)];
    zakres = max([najwyzsza - najnizsza, abs(najwyzsza - wczoraj), abs(najnizsza - wczoraj)], [], 2);
    atr = movmean(zakres, [OKNO_ATR - 1, 0], 'Endpoints', 'fill');
    zmiennosc = atr ./ cena * 100;
    zakresDnia = zakres ./ cena * 100;   % to samo dla pojedynczego dnia, bez usredniania

    % --- Wolumen wzgledny --------------------------------------------------
    sredniWolumen = movmean(wolumen, [OKNO_WOLUMENU - 1, 0], 'Endpoints', 'fill');
    wolumenWzgl = wolumen ./ sredniWolumen;

    T = table(datetime(S.data, 'InputFormat', 'yyyy-MM-dd'), cena, rsi, trend, zmiennosc, zakresDnia, wolumenWzgl, ...
        'VariableNames', {'data', 'zamkniecie', 'rsi', 'trend', 'zmiennosc', 'zakresDnia', 'wolumenWzgl'});
    T = T(OKNO_TRENDU:end, :);
end
