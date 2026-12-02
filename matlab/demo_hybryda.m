clear; close all; clc;

folder = fileparts(mfilename('fullpath'));
folderWykresow = fullfile(folder, 'wykresy');
if ~exist(folderWykresow, 'dir'), mkdir(folderWykresow); end

mamdani = zbuduj_mamdani();
anfisFis = readfis(fullfile(folder, 'zmiennosc_anfis.fis'));

T = policz_wskazniki();
[T.rekomendacja, T.prognozaAnfis] = rekomendacja_hybrydowa(mamdani, anfisFis, ...
    T.rsi, T.trend, T.zakresDnia, T.zmiennosc, T.wolumenWzgl);

T.rekomendacjaBezAnfis = evalfis(mamdani, [ ...
    min(max(T.rsi, 0), 100), ...
    min(max(T.trend, -30), 30), ...
    min(max(T.zmiennosc, 0), 15)]);

D = przygotuj_dane_anfis();
test = T.data >= D.datyTestowe(1) - days(1) & T.data <= D.datyTestowe(end) - days(1);

ostatnie = T(end - 364:end, :);

ZLOTY = [201 162 77] / 255;
FIOLETOWY = [155 138 240] / 255;
dniKup = ostatnie.rekomendacja > 25;
dniSprzedaj = ostatnie.rekomendacja < -25;
zakresDat = [ostatnie.data(1) ostatnie.data(end)];

figure('Name', 'Symulacja w czasie', 'Position', [100 100 1200 700]);
gora = subplot(2, 1, 1);
plot(ostatnie.data, ostatnie.zamkniecie, 'Color', [0.75 0.75 0.75], 'LineWidth', 1.2); hold on;
plot(ostatnie.data(dniKup), ostatnie.zamkniecie(dniKup), 'o', 'MarkerSize', 5, ...
    'MarkerFaceColor', ZLOTY, 'MarkerEdgeColor', ZLOTY);
plot(ostatnie.data(dniSprzedaj), ostatnie.zamkniecie(dniSprzedaj), 'o', 'MarkerSize', 5, ...
    'MarkerFaceColor', FIOLETOWY, 'MarkerEdgeColor', FIOLETOWY);
ylabel('cena zamknięcia [USDT]');
legend('cena', sprintf('dzień z „kup” (%d)', sum(dniKup)), sprintf('dzień z „sprzedaj” (%d)', sum(dniSprzedaj)), ...
    'Location', 'northeast');
xlim(zakresDat);
xtickformat('MM.yyyy');
title('BTC/USDT, ostatni rok, z decyzjami układu hybrydowego');
grid on;

dol = subplot(2, 1, 2);
area(ostatnie.data, ostatnie.rekomendacja, 'FaceColor', [0.45 0.45 0.45], 'EdgeColor', [0.75 0.75 0.75]); hold on;
yline(25, '--', 'próg kup', 'Color', ZLOTY, 'LineWidth', 1.5, 'LabelHorizontalAlignment', 'left');
yline(-25, '--', 'próg sprzedaj', 'Color', FIOLETOWY, 'LineWidth', 1.5, 'LabelHorizontalAlignment', 'left');
ylim([-60 80]);
xlim(zakresDat);
ylabel('rekomendacja [pkt]');
xtickformat('MM.yyyy');
title('Rekomendacja: powyżej +25 „kup”, poniżej −25 „sprzedaj”, pomiędzy „trzymaj”');
grid on;
linkaxes([gora dol], 'x');
zapisz_wykres(fullfile(folderWykresow, 'symulacja_w_czasie.png'));

dniTest = T.data(test);
bezAnfis = T.rekomendacjaBezAnfis(test);
zAnfis = T.rekomendacja(test);
roznicaTest = zAnfis - bezAnfis;
innaDecyzja = decyzja(zAnfis) ~= decyzja(bezAnfis);
zakresDat = [dniTest(1) dniTest(end)];

figure('Name', 'Porownanie rekomendacji', 'Position', [100 100 1200 700]);
gora = subplot(3, 1, [1 2]);
plot(dniTest, bezAnfis, 'Color', [155 138 240] / 255, 'LineWidth', 2.4); hold on;
plot(dniTest, zAnfis, 'Color', [201 162 77] / 255, 'LineWidth', 1.2);
yline([-25 25], ':', {'próg sprzedaj', 'próg kup'}, 'Color', [0.6 0.6 0.6], 'LabelHorizontalAlignment', 'left');
plot(dniTest(innaDecyzja), zAnfis(innaDecyzja), 'o', 'MarkerSize', 9, 'LineWidth', 1.5, 'Color', [1 1 1]);
ylim([-50 70]);
xlim(zakresDat);
ylabel('rekomendacja [pkt]');
legend('Mamdani bez ANFIS', 'układ hybrydowy (z ANFIS)', '', '', 'inna decyzja', 'Location', 'northwest');
xtickformat('MM.yyyy');
title(sprintf('Wpływ prognozy ANFIS na rekomendację: inna decyzja w %d z %d dni testowych', ...
    sum(innaDecyzja), numel(innaDecyzja)));
grid on;

dol = subplot(3, 1, 3);
bar(dniTest, roznicaTest, 1, 'FaceColor', [201 162 77] / 255, 'EdgeColor', 'none'); hold on;
plot(dniTest(innaDecyzja), roznicaTest(innaDecyzja), 'o', 'MarkerSize', 9, 'LineWidth', 1.5, 'Color', [1 1 1]);
yline(0, '-', 'Color', [0.6 0.6 0.6]);
xlim(zakresDat);
ylabel('różnica [pkt]');
xtickformat('MM.yyyy');
title(sprintf('Różnica: z ANFIS minus bez ANFIS (średnio %.1f pkt, powyżej 20 pkt w %d dniach)', ...
    mean(abs(roznicaTest)), sum(abs(roznicaTest) > 20)));
grid on;
linkaxes([gora dol], 'x');
zapisz_wykres(fullfile(folderWykresow, 'hybryda_porownanie.png'));

fprintf('Uklad hybrydowy, cala historia: %d dni (%s - %s).\n', height(T), string(T.data(1)), string(T.data(end)));
fprintf('  udzial dni: kup %.0f%%, trzymaj %.0f%%, sprzedaj %.0f%%\n', udzialy(T.rekomendacja));
fprintf('  (w latach uczenia ANFIS liczy prognoze na danych, ktore widzial przy uczeniu)\n');
fprintf('Sam Mamdani, cala historia:\n');
fprintf('  udzial dni: kup %.0f%%, trzymaj %.0f%%, sprzedaj %.0f%%\n', udzialy(T.rekomendacjaBezAnfis));

roznica = abs(T.rekomendacja(test) - T.rekomendacjaBezAnfis(test));
fprintf('\nOkres testowy: %d dni.\n', sum(test));
fprintf('  uklad hybrydowy: kup %.0f%%, trzymaj %.0f%%, sprzedaj %.0f%%\n', udzialy(T.rekomendacja(test)));
fprintf('  sam Mamdani:     kup %.0f%%, trzymaj %.0f%%, sprzedaj %.0f%%\n', udzialy(T.rekomendacjaBezAnfis(test)));
fprintf('  srednia roznica rekomendacji: %.1f punktu\n', mean(roznica));
fprintf('  dni z roznica powyzej 20 punktow: %d\n', sum(roznica > 20));
fprintf('  dni z inna decyzja (kup/trzymaj/sprzedaj): %d\n', ...
    sum(decyzja(T.rekomendacja(test)) ~= decyzja(T.rekomendacjaBezAnfis(test))));

dniTestu = find(test);
wartoscHybryda = portfel(decyzja(T.rekomendacja), T.zamkniecie, dniTestu);
wartoscBezAnfis = portfel(decyzja(T.rekomendacjaBezAnfis), T.zamkniecie, dniTestu);
wartoscKupITrzymaj = T.zamkniecie(dniTestu) / T.zamkniecie(dniTestu(1)) * 100;

fprintf('\nCzy rekomendacje sie oplacaja (okres testowy, start 100, bez prowizji):\n');
fprintf('  sluchanie ukladu hybrydowego: %.1f\n', wartoscHybryda(end));
fprintf('  sluchanie samego Mamdaniego:  %.1f\n', wartoscBezAnfis(end));
fprintf('  kup na poczatku i trzymaj:    %.1f\n', wartoscKupITrzymaj(end));

HORYZONT = 30;
nazwySygnalow = {'kup', 'trzymaj', 'sprzedaj'};
wartosciSygnalow = [1 0 -1];
zmiany = nan(numel(T.zamkniecie), 1);
for d = 1:numel(T.zamkniecie) - HORYZONT
    zmiany(d) = (T.zamkniecie(d + HORYZONT) / T.zamkniecie(d) - 1) * 100;
end
sygnal = decyzja(T.rekomendacja);
for k = 1:3
    ktore = test & sygnal == wartosciSygnalow(k) & ~isnan(zmiany);
    if sum(ktore) == 0
        fprintf('  po "%s": brak sygnalow w okresie testowym\n', nazwySygnalow{k});
    else
        fprintf('  po "%s": srednio %.1f%% w %d dni (%d sygnalow)\n', nazwySygnalow{k}, mean(zmiany(ktore)), HORYZONT, sum(ktore));
    end
end
ktore = test & ~isnan(zmiany);
fprintf('  wszystkie dni: srednio %.1f%% w %d dni\n', mean(zmiany(ktore)), HORYZONT);

figure('Name', 'Ocena strategii', 'Position', [100 100 1200 500]);
plot(T.data(dniTestu), wartoscKupITrzymaj, '--', 'LineWidth', 1.5); hold on;
plot(T.data(dniTestu), wartoscBezAnfis, 'LineWidth', 1.8);
plot(T.data(dniTestu), wartoscHybryda, 'LineWidth', 1.8);
ylabel('wartość portfela (start = 100)');
legend('kup na początku i trzymaj', 'sam Mamdani', 'układ hybrydowy', 'Location', 'best');
xtickformat('MM.yyyy');
title('Ile zostaje ze 100 przy słuchaniu systemu (okres testowy, bez prowizji)');
grid on;
zapisz_wykres(fullfile(folderWykresow, 'ocena_strategii.png'));

ost = T(end, :);
fprintf('\nRekomendacja z ostatniego dnia w danych (%s):\n', string(ost.data));
fprintf('  RSI %.1f, trend %.1f%%, prognoza zmiennosci ANFIS %.2f%% (dzisiejsza srednia z 14 dni %.2f%%)\n', ...
    ost.rsi, ost.trend, ost.prognozaAnfis, ost.zmiennosc);
fprintf('  rekomendacja %.1f, czyli %s\n', ost.rekomendacja, nazwij(ost.rekomendacja));
fprintf('Wykresy zapisane w: %s\n', folderWykresow);

function u = udzialy(r)
    u = [mean(r > 25), mean(abs(r) <= 25), mean(r < -25)] * 100;
end

function wartosc = portfel(sygnal, cena, dni)
    wartosc = zeros(numel(dni), 1);
    wartosc(1) = 100;
    wRynku = 0;
    for k = 1:numel(dni) - 1
        d = dni(k);
        if sygnal(d) == 1
            wRynku = 1;
        elseif sygnal(d) == -1
            wRynku = 0;
        end
        zmianaCeny = cena(d + 1) / cena(d) - 1;
        wartosc(k + 1) = wartosc(k) * (1 + wRynku * zmianaCeny);
    end
end

function d = decyzja(r)
    d = (r > 25) - (r < -25);
end

function nazwa = nazwij(wartosc)
    if wartosc > 25
        nazwa = 'kup';
    elseif wartosc < -25
        nazwa = 'sprzedaj';
    else
        nazwa = 'trzymaj';
    end
end

