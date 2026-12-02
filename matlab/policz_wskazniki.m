function T = policz_wskazniki(plikCsv)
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

