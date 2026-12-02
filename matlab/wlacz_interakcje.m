function wlacz_interakcje(okno)
    osie = findall(okno, 'Type', 'axes');
    trojwymiarowy = false;
    for k = 1:numel(osie)
        enableDefaultInteractivity(osie(k));
        osie(k).Toolbar.Visible = 'on';
        [~, wysokosc] = view(osie(k));
        if wysokosc ~= 90
            trojwymiarowy = true;
        end
    end

    if trojwymiarowy
        rotate3d(okno, 'on');
    end
end
