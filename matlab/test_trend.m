clear; close all; clc;

folder = fileparts(mfilename('fullpath'));
folderWykresow = fullfile(folder, 'wykresy');
mamdani = zbuduj_mamdani();
anfisFis = readfis(fullfile(folder, 'zmiennosc_anfis.fis'));
W = policz_wskazniki();
cena = W.zamkniecie;

D = przygotuj_dane_anfis();
test = W.data >= D.datyTestowe(1) - days(1) & W.data <= D.datyTestowe(end) - days(1);
dniTestu = find(test);
wszystkie = (1:height(W) - 1)';
uczace = W.data < D.datyWalidacyjne(1);

decyzja = @(r) (r > 25) - (r < -25);

OKNA = [10 20 30 50];
wyniki = table();
krzyweTestu = zeros(numel(dniTestu), 0);
krzyweCale = zeros(numel(wszystkie), 0);

for N = OKNA
    srednia = movmean(cena, [N - 1 0]);
    trendN = (cena ./ srednia - 1) * 100;
    if N == 50
        trendN = W.trend;
    end

    for skalowany = [false true]
        if skalowany && N == 50
            continue
        end
        trendWejscie = trendN;
        if skalowany
            trendWejscie = trendN * std(W.trend(uczace)) / std(trendN(uczace));
        end

        rec = rekomendacja_hybrydowa(mamdani, anfisFis, W.rsi, trendWejscie, W.zakresDnia, W.zmiennosc, W.wolumenWzgl);
        sygnal = decyzja(rec);

        pTest = portfel(sygnal, cena, dniTestu);
        pCala = portfel(sygnal, cena, wszystkie);

        if skalowany
            opis = sprintf('SMA %d, skalowany', N);
        else
            opis = sprintf('SMA %d', N);
        end
        wiersz = table(string(opis), round(100 * mean(sygnal == 1)), round(100 * mean(sygnal == -1)), ...
            liczTransakcje(sygnal, wszystkie), pTest(end), pCala(end), ...
            'VariableNames', {'trend', 'kupProc', 'sprzedajProc', 'transakcje', 'portfelTest', 'portfelCala'});
        wyniki = [wyniki; wiersz];

        if (N == 10 && ~skalowany) || (N == 30 && skalowany) || N == 50
            krzyweTestu(:, end + 1) = pTest;
            krzyweCale(:, end + 1) = pCala;
        end
    end
end

kupTrzymajTest = cena(dniTestu(end)) / cena(dniTestu(1)) * 100;
kupTrzymajCala = cena(wszystkie(end)) / cena(wszystkie(1)) * 100;
disp(wyniki);
fprintf('kup i trzymaj: okres testowy %.1f, cala historia %.1f\n', kupTrzymajTest, kupTrzymajCala);
fprintf('odchylenie trendu (lata uczace): SMA50 %.2f\n', std(W.trend(uczace)));
for N = OKNA(1:end - 1)
    srednia = movmean(cena, [N - 1 0]);
    trendN = (cena ./ srednia - 1) * 100;
    fprintf('  SMA%d %.2f\n', N, std(trendN(uczace)));
end

KOLORY = {[0.45 0.80 0.75], [201 162 77] / 255, [155 138 240] / 255};
NAZWY = {'trend z 10 dni', 'trend z 30 dni (skalowany)', 'trend z 50 dni (obecny)'};

figure('Name', 'Szybszy trend', 'Position', [100 100 1200 750]);
subplot(2, 1, 1);
plot(W.data(dniTestu), cena(dniTestu) / cena(dniTestu(1)) * 100, '--', 'Color', [0.75 0.75 0.75], 'LineWidth', 1.5); hold on;
for k = 1:3
    plot(W.data(dniTestu), krzyweTestu(:, k), 'Color', KOLORY{k}, 'LineWidth', 1.8);
end
legend(['kup i trzymaj', NAZWY], 'Location', 'best');
ylabel('portfel (start = 100)');
xtickformat('MM.yyyy');
title('Okres testowy (ostatni rok), bez prowizji');
grid on;

subplot(2, 1, 2);
semilogy(W.data(wszystkie), cena(wszystkie) / cena(wszystkie(1)) * 100, '--', 'Color', [0.75 0.75 0.75], 'LineWidth', 1.5); hold on;
for k = 1:3
    semilogy(W.data(wszystkie), krzyweCale(:, k), 'Color', KOLORY{k}, 'LineWidth', 1.8);
end
ylabel('portfel (start = 100, skala log.)');
xtickformat('yyyy');
title('Cała historia 2020–2026, bez prowizji');
grid on;
zapisz_wykres(fullfile(folderWykresow, 'test_trend.png'));

function w = portfel(sygnal, cena, dni)
    w = zeros(numel(dni), 1);
    w(1) = 100;
    wRynku = 0;
    for k = 1:numel(dni) - 1
        d = dni(k);
        if sygnal(d) == 1
            wRynku = 1;
        elseif sygnal(d) == -1
            wRynku = 0;
        end
        w(k + 1) = w(k) * (1 + wRynku * (cena(d + 1) / cena(d) - 1));
    end
end

function n = liczTransakcje(sygnal, dni)
    n = 0;
    wRynku = 0;
    for k = 1:numel(dni) - 1
        s = sygnal(dni(k));
        if s == 1 && wRynku == 0
            wRynku = 1;
            n = n + 1;
        elseif s == -1 && wRynku == 1
            wRynku = 0;
            n = n + 1;
        end
    end
end
