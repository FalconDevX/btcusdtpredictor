function [rekomendacja, prognozaZmiennosci] = rekomendacja_hybrydowa(mamdani, anfisFis, rsi, trend, zakresDnia, zmiennosc, wolumenWzgl)
% REKOMENDACJA_HYBRYDOWA  Uklad hybrydowy: ANFIS przewiduje zmiennosc, Mamdani wydaje rekomendacje.
%
%   [rekomendacja, prognozaZmiennosci] = rekomendacja_hybrydowa(mamdani, anfisFis, ...
%       rsi, trend, zakresDnia, zmiennosc, wolumenWzgl)
%
%   Wszystkie wejscia pochodza z jednego wieczoru (dnia decyzji) i moga byc wektorami
%   (jeden wiersz = jeden dzien):
%     rsi, trend              - wskazniki dla systemu Mamdani
%     zakresDnia, zmiennosc,
%     wolumenWzgl             - wskazniki dla bloku ANFIS
%
%   Krok 1. ANFIS dostaje dzisiejszy zakres dnia, srednia z 14 dni i wolumen wzgledny
%           i zwraca prognoze zakresu dnia na jutro [% ceny].
%   Krok 2. Mamdani dostaje RSI, trend i te prognoze jako wejscie "zmiennosc"
%           i zwraca rekomendacje od -100 (sprzedaj) do +100 (kup).

    % Krok 1: prognoza ANFIS. Kazde wejscie przycinamy do zakresu z danych uczacych
    % (zapisanego w pliku .fis), bo ANFIS nie widzial wartosci spoza niego.
    % Zakres dnia ma tam gorna granice 20%, tak jak przy uczeniu (przygotuj_dane_anfis.m).
    wejsciaAnfis = [zakresDnia, zmiennosc, wolumenWzgl];
    for i = 1:3
        granice = anfisFis.Inputs(i).Range;
        wejsciaAnfis(:, i) = min(max(wejsciaAnfis(:, i), granice(1)), granice(2));
    end
    prognozaZmiennosci = evalfis(anfisFis, wejsciaAnfis);

    % Krok 2: rekomendacja Mamdani. Wartosci spoza zakresow zmiennych przycinamy do granic
    % (np. trend +45% liczymy jak +30%).
    wejsciaMamdani = [ ...
        min(max(rsi, 0), 100), ...
        min(max(trend, -30), 30), ...
        min(max(prognozaZmiennosci, 0), 15)];
    rekomendacja = evalfis(mamdani, wejsciaMamdani);
end
