function fis = zbuduj_mamdani(tabela)
    fis = mamfis( ...
        'Name', 'rekomendacja_btc', ...
        'AndMethod', 'min', ...
        'OrMethod', 'max', ...
        'ImplicationMethod', 'min', ...
        'AggregationMethod', 'max', ...
        'DefuzzificationMethod', 'centroid');

    fis = addInput(fis, [0 100], 'Name', 'RSI');
    fis = addMF(fis, 'RSI', 'trapmf', [0 0 30 45], 'Name', 'wyprzedany');
    fis = addMF(fis, 'RSI', 'trimf', [30 50 70], 'Name', 'neutralny');
    fis = addMF(fis, 'RSI', 'trapmf', [55 70 100 100], 'Name', 'wykupiony');

    fis = addInput(fis, [-30 30], 'Name', 'trend');
    fis = addMF(fis, 'trend', 'trapmf', [-30 -30 -15 0], 'Name', 'spadkowy');
    fis = addMF(fis, 'trend', 'trimf', [-10 0 10], 'Name', 'boczny');
    fis = addMF(fis, 'trend', 'trapmf', [0 15 30 30], 'Name', 'wzrostowy');

    fis = addInput(fis, [0 15], 'Name', 'zmienność');
    fis = addMF(fis, 'zmienność', 'trapmf', [0 0 2 4], 'Name', 'niska');
    fis = addMF(fis, 'zmienność', 'trimf', [2 5 8], 'Name', 'średnia');
    fis = addMF(fis, 'zmienność', 'trapmf', [6 10 15 15], 'Name', 'wysoka');

    fis = addOutput(fis, [-100 100], 'Name', 'rekomendacja');
    fis = addMF(fis, 'rekomendacja', 'trapmf', [-100 -100 -60 -10], 'Name', 'sprzedaj');
    fis = addMF(fis, 'rekomendacja', 'trimf', [-40 0 40], 'Name', 'trzymaj');
    fis = addMF(fis, 'rekomendacja', 'trapmf', [10 60 100 100], 'Name', 'kup');

    S = 1;
    T = 2;
    K = 3;

    if nargin == 0
        tabela(:, :, 1) = [     T        K        K
                                T        T        K
                                S        S        T ];

        tabela(:, :, 2) = [     T        K        K
                                T        T        K
                                S        T        T ];

        tabela(:, :, 3) = [     T        T        T
                                S        T        T
                                S        S        T ];
    end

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

