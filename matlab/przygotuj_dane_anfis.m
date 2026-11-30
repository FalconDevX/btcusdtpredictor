function D = przygotuj_dane_anfis()
% PRZYGOTUJ_DANE_ANFIS  Buduje tabele uczaca dla bloku ANFIS i dzieli ja w czasie.
%
%   ANFIS ma przewidziec, jak nerwowy bedzie rynek JUTRO.
%
%   Wejscia (znane dzis wieczorem):
%     1. zakresDnia  - dzisiejszy zakres dnia [% ceny]
%     2. zmiennosc   - srednia zakresu z 14 dni, czyli ATR [% ceny]
%     3. wolumenWzgl - dzisiejszy wolumen wzgledem sredniej z 20 dni [krotnosc]
%   Cel:
%     jutrzejszy zakres dnia [% ceny]
%
%   Podzial jest chronologiczny (bez losowania): 70% najstarszych dni na uczenie,
%   15% na walidacje, 15% najnowszych na test. Losowy podzial bylby bledem,
%   bo model uczylby sie na dniach pozniejszych niz te, na ktorych jest sprawdzany.
%
%   Zwraca strukture D z polami:
%     uczace, walidacyjne, testowe - macierze [wejscie1 wejscie2 wejscie3 cel]
%     datyUczace, datyWalidacyjne, datyTestowe - dzien, ktorego dotyczy PROGNOZA
%     nazwyWejsc - nazwy techniczne trzech wejsc
%     opisyWejsc - opisy tych wejsc do pokazania na wykresach

    T = policz_wskazniki();

    % Pojedyncze skrajne dni (np. krach 12 marca 2020 z zakresem 74%) rozciagnelyby
    % zbiory rozmyte na wartosci, ktore prawie nigdy nie wystepuja. Przycinamy je.
    MAKS_ZAKRES = 20;   % [%]
    zakresDnia = min(T.zakresDnia, MAKS_ZAKRES);

    wejscia = [zakresDnia, T.zmiennosc, T.wolumenWzgl];
    cel = zakresDnia;

    % Wiersz i: wejscia z dnia i, cel z dnia i+1. Ostatni dzien nie ma jeszcze celu.
    X = wejscia(1:end - 1, :);
    y = cel(2:end);
    daty = T.data(2:end);

    n = size(X, 1);
    nUczace = floor(0.70 * n);
    nWalidacyjne = floor(0.15 * n);

    zakresU = 1:nUczace;
    zakresW = nUczace + 1:nUczace + nWalidacyjne;
    zakresT = nUczace + nWalidacyjne + 1:n;

    D.uczace = [X(zakresU, :), y(zakresU)];
    D.walidacyjne = [X(zakresW, :), y(zakresW)];
    D.testowe = [X(zakresT, :), y(zakresT)];
    D.datyUczace = daty(zakresU);
    D.datyWalidacyjne = daty(zakresW);
    D.datyTestowe = daty(zakresT);
    % Nazwy techniczne musza byc poprawnymi identyfikatorami MATLAB-a (bez spacji),
    % bo inaczej systemu nie da sie zapisac do pliku .fis. Opisy trafiaja na wykresy.
    D.nazwyWejsc = {'zakres_dzis', 'srednia_14dni', 'wolumen_wzgl'};
    D.opisyWejsc = {'zakres dziś [% ceny]', 'średnia z 14 dni [% ceny]', 'wolumen względny [krotność]'};
end
