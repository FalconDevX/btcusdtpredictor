function fis = zbuduj_mamdani()
% ZBUDUJ_MAMDANI  Tworzy system Mamdani wydajacy rekomendacje dla BTC/USDT.
%
%   Wejscia:  RSI [0-100], trend [%], zmiennosc [%]
%   Wyjscie:  rekomendacja [-100 = sprzedaj ... +100 = kup]
%
%   To jest SZKIC. Parametry funkcji przynaleznosci i tabela regul sa
%   propozycja wyjsciowa do sprawdzenia na danych i do dyskusji w zespole.
%
%   W ukladzie hybrydowym wejscie "zmiennosc" to prognoza zakresu dnia na jutro z bloku ANFIS
%   (rekomendacja_hybrydowa.m). Sam system Mamdani nie wie, skad pochodzi ta liczba.

    fis = mamfis( ...
        'Name', 'rekomendacja_btc', ...
        'AndMethod', 'min', ...            % AND: liczy sie najslabiej spelniony warunek
        'OrMethod', 'max', ...
        'ImplicationMethod', 'min', ...    % przycinanie zbioru wyjsciowego do sily reguly
        'AggregationMethod', 'max', ...    % laczenie wynikow wszystkich regul
        'DefuzzificationMethod', 'centroid'); % srodek ciezkosci

    % --- Wejscie 1: RSI ---------------------------------------------------
    % Progi 30 i 70 to klasyczne granice wyprzedania i wykupienia.
    fis = addInput(fis, [0 100], 'Name', 'RSI');
    fis = addMF(fis, 'RSI', 'trapmf', [0 0 30 45], 'Name', 'wyprzedany');
    fis = addMF(fis, 'RSI', 'trimf', [30 50 70], 'Name', 'neutralny');
    fis = addMF(fis, 'RSI', 'trapmf', [55 70 100 100], 'Name', 'wykupiony');

    % --- Wejscie 2: trend -------------------------------------------------
    % Odleglosc ceny od sredniej z 50 dni, w procentach.
    fis = addInput(fis, [-30 30], 'Name', 'trend');
    fis = addMF(fis, 'trend', 'trapmf', [-30 -30 -15 0], 'Name', 'spadkowy');
    fis = addMF(fis, 'trend', 'trimf', [-10 0 10], 'Name', 'boczny');
    fis = addMF(fis, 'trend', 'trapmf', [0 15 30 30], 'Name', 'wzrostowy');

    % --- Wejscie 3: zmiennosc ---------------------------------------------
    % ATR z 14 dni jako procent ceny.
    fis = addInput(fis, [0 15], 'Name', 'zmienność');
    fis = addMF(fis, 'zmienność', 'trapmf', [0 0 2 4], 'Name', 'niska');
    fis = addMF(fis, 'zmienność', 'trimf', [2 5 8], 'Name', 'średnia');
    fis = addMF(fis, 'zmienność', 'trapmf', [6 10 15 15], 'Name', 'wysoka');

    % --- Wyjscie: rekomendacja --------------------------------------------
    fis = addOutput(fis, [-100 100], 'Name', 'rekomendacja');
    fis = addMF(fis, 'rekomendacja', 'trapmf', [-100 -100 -60 -10], 'Name', 'sprzedaj');
    fis = addMF(fis, 'rekomendacja', 'trimf', [-40 0 40], 'Name', 'trzymaj');
    fis = addMF(fis, 'rekomendacja', 'trapmf', [10 60 100 100], 'Name', 'kup');

    % --- Baza wiedzy: tabela relacji --------------------------------------
    % Kazda komorka to jedna regula:
    %   JEZELI RSI jest (wiersz) I trend jest (kolumna) I zmiennosc jest (tabela)
    %   TO rekomendacja jest (wartosc komorki).
    %
    % Logika tabeli:
    %   - idziemy z trendem: w trendzie wzrostowym kupujemy, w spadkowym sprzedajemy,
    %   - RSI koryguje moment: nie kupujemy rynku wykupionego, nie sprzedajemy wyprzedanego,
    %   - im wyzsza zmiennosc, tym ostrozniej z kupowaniem.
    %   - w trendzie spadkowym przy neutralnym RSI sprzedajemy tylko wtedy, gdy zmiennosc jest
    %     wysoka. Przy niskiej i sredniej trzymamy: to zmiana ze strojenia (docs/STROJENIE.md),
    %     bo wczesniej system kazal sprzedawac tuz po dolku, gdy cena juz odbijala.
    S = 1;  % sprzedaj
    T = 2;  % trzymaj
    K = 3;  % kup

    %                trend:  spadkowy  boczny  wzrostowy
    tabela(:, :, 1) = [         T        K        K      % RSI wyprzedany     zmiennosc NISKA
                                T        T        K      % RSI neutralny
                                S        S        T ];   % RSI wykupiony

    tabela(:, :, 2) = [         T        K        K      % RSI wyprzedany     zmiennosc SREDNIA
                                T        T        K      % RSI neutralny
                                S        T        T ];   % RSI wykupiony

    tabela(:, :, 3) = [         T        T        T      % RSI wyprzedany     zmiennosc WYSOKA
                                S        T        T      % RSI neutralny
                                S        S        T ];   % RSI wykupiony

    % Zamiana tabeli na liste regul w formacie toolboxa:
    % [RSI trend zmiennosc rekomendacja waga operator], operator 1 = AND.
    reguly = zeros(27, 6);
    nr = 0;
    for z = 1:3
        for r = 1:3
            for t = 1:3
                nr = nr + 1;
                reguly(nr, :) = [r, t, z, tabela(r, t, z), 1, 1];
            end
        end
    end
    fis = addRule(fis, reguly);
end
