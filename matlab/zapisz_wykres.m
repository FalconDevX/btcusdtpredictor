function zapisz_wykres(plik)
    TLO = [20 20 22] / 255;
    ZLOTO = [201 162 77] / 255;
    FIOLET = [155 138 240] / 255;
    SZARY = [150 150 146] / 255;

    okno = gcf;
    theme(okno, 'dark');
    okno.Color = TLO;
    colororder(okno, [FIOLET; SZARY; ZLOTO]);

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

    [folderPliku, nazwa] = fileparts(plik);
    savefig(okno, fullfile(folderPliku, [nazwa '.fig']));

    wlacz_interakcje(okno);
end

