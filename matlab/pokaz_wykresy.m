function pokaz_wykresy(wzorzec)
    if nargin == 0
        wzorzec = '*';
    end

    folder = fullfile(fileparts(mfilename('fullpath')), 'wykresy');
    pliki = dir(fullfile(folder, [char(wzorzec) '.fig']));
    if isempty(pliki)
        error('Brak plikow %s.fig w %s. Najpierw uruchom demo_mamdani, demo_anfis, demo_hybryda albo rysuj_dzwony.', ...
            char(wzorzec), folder);
    end

    for k = 1:numel(pliki)
        okno = openfig(fullfile(folder, pliki(k).name), 'new', 'visible');
        okno.Name = pliki(k).name;
        wlacz_interakcje(okno);
    end
    fprintf('Otwarto %d wykresow. Kolko myszy przybliza, przeciaganie przesuwa albo obraca wykres 3D.\n', numel(pliki));
end
