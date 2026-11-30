function zapisz_wykres(plik)
% ZAPISZ_WYKRES  Nadaje biezacemu wykresowi styl prezentacji i zapisuje go do pliku PNG.
%
%   Styl: ciemne tlo takie jak karty na slajdach, zloto i fiolet jako kolory serii.
%   Na powierzchniach 3D kolor ma znaczenie: fiolet = sprzedaj, szary = trzymaj, zloto = kup.

    TLO = [20 20 22] / 255;
    ZLOTO = [201 162 77] / 255;
    FIOLET = [155 138 240] / 255;
    SZARY = [150 150 146] / 255;

    okno = gcf;
    theme(okno, 'dark');
    okno.Color = TLO;
    % Kolejnosc ma znaczenie na wykresach zbiorow: pierwszy zbior (niski, sprzedaj) jest fioletowy,
    % srodkowy szary, ostatni (wysoki, kup) zloty.
    colororder(okno, [FIOLET; SZARY; ZLOTO]);

    % Mapa kolorow dla powierzchni: plynne przejscie fiolet -> szary -> zloto.
    n = 128;
    dol = [linspace(FIOLET(1), 0.30, n)', linspace(FIOLET(2), 0.30, n)', linspace(FIOLET(3), 0.32, n)'];
    gora = [linspace(0.30, ZLOTO(1), n)', linspace(0.30, ZLOTO(2), n)', linspace(0.32, ZLOTO(3), n)'];
    colormap(okno, [dol; gora]);

    osie = findall(okno, 'Type', 'axes');
    for k = 1:numel(osie)
        osie(k).Color = TLO;
        osie(k).FontSize = 12;
        osie(k).GridAlpha = 0.18;
    end

    linie = findall(okno, 'Type', 'line');
    for k = 1:numel(linie)
        linie(k).LineWidth = max(linie(k).LineWidth, 1.8);
    end

    exportgraphics(okno, plik, 'Resolution', 200, 'BackgroundColor', TLO);
end
