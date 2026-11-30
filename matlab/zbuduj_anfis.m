function [fis, przebieg] = zbuduj_anfis(D, liczbaEpok)
% ZBUDUJ_ANFIS  Tworzy i uczy system ANFIS przewidujacy jutrzejsza zmiennosc.
%
%   [fis, przebieg] = zbuduj_anfis(D, liczbaEpok)
%     D          - dane z przygotuj_dane_anfis
%     liczbaEpok - ile razy algorytm przechodzi przez caly zbior uczacy (domyslnie 60)
%
%   fis      - wyuczony system z epoki o najmniejszym bledzie walidacyjnym
%   przebieg - struktura do wykresow:
%                poczatkowy       - system przed uczeniem
%                bladUczacy       - blad RMSE na danych uczacych w kolejnych epokach
%                bladWalidacyjny  - blad RMSE na danych walidacyjnych w kolejnych epokach
%
%   Wymaga Fuzzy Logic Toolbox.

    if nargin < 2
        liczbaEpok = 60;
    end

    % --- Krok 1: system poczatkowy -----------------------------------------
    % Podzial siatkowy: kazde wejscie dostaje 2 zbiory rozmyte (niski, wysoki),
    % a reguly to wszystkie kombinacje: 2 x 2 x 2 = 8 regul.
    % Parametrow jest 44: 3 wejscia x 2 zbiory x 2 parametry funkcji Gaussa = 12,
    % plus 8 regul x 4 wspolczynniki wzoru liniowego = 32.
    opcjeStartu = genfisOptions('GridPartition');
    opcjeStartu.NumMembershipFunctions = [2 2 2];
    opcjeStartu.InputMembershipFunctionType = "gaussmf";
    opcjeStartu.OutputMembershipFunctionType = "linear";   % konkluzje Sugeno pierwszego rzedu

    poczatkowy = genfis(D.uczace(:, 1:3), D.uczace(:, 4), opcjeStartu);

    % Czytelne nazwy zamiast domyslnych in1, in2, in1mf1...
    % Nadajemy je PRZED uczeniem. Zmiana nazw w juz wyuczonym systemie psuje jego reguly
    % (blad na danych testowych rosnie wtedy z 1,86 do 5,25), wiec po uczeniu nazw nie ruszamy.
    poczatkowy = nazwij(poczatkowy, D.nazwyWejsc);

    % --- Krok 2: uczenie hybrydowe -----------------------------------------
    % W kazdej epoce:
    %   przebieg w przod  - wspolczynniki wzorow liniowych metoda najmniejszych kwadratow,
    %   przebieg wstecz   - parametry funkcji przynaleznosci metoda gradientowa.
    % Dane walidacyjne nie biora udzialu w uczeniu. Sluza do wykrycia przeuczenia.
    opcjeUczenia = anfisOptions( ...
        'InitialFIS', poczatkowy, ...
        'EpochNumber', liczbaEpok, ...
        'ValidationData', D.walidacyjne, ...
        'OptimizationMethod', 1, ...            % 1 = uczenie hybrydowe
        'DisplayANFISInformation', 0, ...
        'DisplayErrorValues', 0, ...
        'DisplayStepSize', 0, ...
        'DisplayFinalResults', 0);

    [~, bladUczacy, ~, fis, bladWalidacyjny] = anfis(D.uczace, opcjeUczenia);

    % Czwarte wyjscie funkcji anfis to system z tej epoki, w ktorej blad walidacyjny
    % byl najmniejszy. Bierzemy wlasnie jego, a nie system z ostatniej epoki.

    przebieg.poczatkowy = poczatkowy;
    przebieg.bladUczacy = bladUczacy;
    przebieg.bladWalidacyjny = bladWalidacyjny;
end

function fis = nazwij(fis, nazwyWejsc)
% Nadaje wejsciom, zbiorom i wyjsciu nazwy techniczne (poprawne identyfikatory MATLAB-a).
    nazwyZbiorow = {'niski', 'wysoki'};
    for i = 1:3
        fis.Inputs(i).Name = nazwyWejsc{i};
        for j = 1:2
            fis.Inputs(i).MembershipFunctions(j).Name = nazwyZbiorow{j};
        end
    end
    fis.Outputs(1).Name = 'zakres_jutro';
end
