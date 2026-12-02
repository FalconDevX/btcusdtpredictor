function [rekomendacja, prognozaZmiennosci] = rekomendacja_hybrydowa(mamdani, anfisFis, rsi, trend, zakresDnia, zmiennosc, wolumenWzgl)
    wejsciaAnfis = [zakresDnia, zmiennosc, wolumenWzgl];
    for i = 1:3
        granice = anfisFis.Inputs(i).Range;
        wejsciaAnfis(:, i) = min(max(wejsciaAnfis(:, i), granice(1)), granice(2));
    end
    prognozaZmiennosci = evalfis(anfisFis, wejsciaAnfis);

    wejsciaMamdani = [ ...
        min(max(rsi, 0), 100), ...
        min(max(trend, -30), 30), ...
        min(max(prognozaZmiennosci, 0), 15)];
    rekomendacja = evalfis(mamdani, wejsciaMamdani);
end

