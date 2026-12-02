function [fis, przebieg] = zbuduj_anfis(D, liczbaEpok)
    if nargin < 2
        liczbaEpok = 60;
    end

    opcjeStartu = genfisOptions('GridPartition');
    opcjeStartu.NumMembershipFunctions = [2 2 2];
    opcjeStartu.InputMembershipFunctionType = "gaussmf";
    opcjeStartu.OutputMembershipFunctionType = "linear";

    poczatkowy = genfis(D.uczace(:, 1:3), D.uczace(:, 4), opcjeStartu);

    poczatkowy = nazwij(poczatkowy, D.nazwyWejsc);

    opcjeUczenia = anfisOptions( ...
        'InitialFIS', poczatkowy, ...
        'EpochNumber', liczbaEpok, ...
        'ValidationData', D.walidacyjne, ...
        'OptimizationMethod', 1, ...
        'DisplayANFISInformation', 0, ...
        'DisplayErrorValues', 0, ...
        'DisplayStepSize', 0, ...
        'DisplayFinalResults', 0);

    [~, bladUczacy, ~, fis, bladWalidacyjny] = anfis(D.uczace, opcjeUczenia);

    przebieg.poczatkowy = poczatkowy;
    przebieg.bladUczacy = bladUczacy;
    przebieg.bladWalidacyjny = bladWalidacyjny;
end

function fis = nazwij(fis, nazwyWejsc)
    nazwyZbiorow = {'niski', 'wysoki'};
    for i = 1:3
        fis.Inputs(i).Name = nazwyWejsc{i};
        for j = 1:2
            fis.Inputs(i).MembershipFunctions(j).Name = nazwyZbiorow{j};
        end
    end
    fis.Outputs(1).Name = 'zakres_jutro';
end

