function T = policz_wskazniki(plikCsv)
% POLICZ_WSKAZNIKI  Wczytuje wskazniki policzone w Pythonie.
%
%   T = policz_wskazniki(plikCsv) wczytuje plik data/wskazniki_1d.csv i zwraca tabele z kolumnami:
%     data        - dzien swiecy (UTC)
%     zamkniecie  - cena zamkniecia [USDT]
%     rsi         - RSI z 14 dni [punkty, 0-100]
%     trend       - odleglosc ceny od sredniej z 50 dni [%]
%     zmiennosc   - ATR z 14 dni podzielony przez cene [%]
%     zakresDnia  - prawdziwy zakres jednego dnia podzielony przez cene [%]
%     wolumenWzgl - wolumen podzielony przez srednia z 20 dni [krotnosc]
%
%   Wskazniki liczy skrypt python/policz_wskazniki.py ze swiec w data/btcusdt_1d.csv.
%   Tam sa wzory i komentarze. Po pobraniu nowych swiec trzeba go uruchomic ponownie:
%       python python/policz_wskazniki.py

    if nargin < 1
        folder = fileparts(mfilename('fullpath'));
        plikCsv = fullfile(folder, '..', 'data', 'wskazniki_1d.csv');
    end

    if ~isfile(plikCsv)
        error(['Brak pliku %s. Uruchom najpierw z glownego folderu repo: ' ...
               'python python/policz_wskazniki.py'], plikCsv);
    end

    S = readtable(plikCsv, 'TextType', 'string');
    T = table(datetime(S.data, 'InputFormat', 'yyyy-MM-dd'), S.zamkniecie, S.rsi, S.trend, ...
        S.zmiennosc, S.zakresDnia, S.wolumenWzgl, ...
        'VariableNames', {'data', 'zamkniecie', 'rsi', 'trend', 'zmiennosc', 'zakresDnia', 'wolumenWzgl'});
end
