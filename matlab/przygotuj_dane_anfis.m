function D = przygotuj_dane_anfis()
    T = policz_wskazniki();

    MAKS_ZAKRES = 20;
    zakresDnia = min(T.zakresDnia, MAKS_ZAKRES);

    wejscia = [zakresDnia, T.zmiennosc, T.wolumenWzgl];
    cel = zakresDnia;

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
    D.nazwyWejsc = {'zakres_dzis', 'srednia_14dni', 'wolumen_wzgl'};
    D.opisyWejsc = {'zakres dziś [% ceny]', 'średnia z 14 dni [% ceny]', 'wolumen względny [krotność]'};
end

