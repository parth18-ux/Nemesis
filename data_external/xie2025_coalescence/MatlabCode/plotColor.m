
% color for data set
if  double(contains(baseFileName, 'water')) == 1
      colr = [0.242200000000000,0.150400000000000,0.660300000000000];

elseif double(contains(baseFileName, '5cSt')) == 1
       colr = [0.281275000000000,0.297812500000000,0.939137500000000];

elseif double(contains(baseFileName, '10cSt')) == 1
       colr = [0.202100000000000,0.478800000000000,0.991100000000000];
 
elseif double(contains(baseFileName, '20cSt')) == 1
       colr = [0.130037500000000,0.639112500000000,0.891825000000000];

elseif double(contains(baseFileName, '50cSt')) == 1
       colr = [0.0704000000000000,0.745700000000000,0.725800000000000];

elseif double(contains(baseFileName, '100cSt')) == 1
       colr = [0.359412500000000,0.801787500000000,0.462925000000000];     

elseif double(contains(baseFileName, '350cSt')) == 1
       colr = [0.785800000000000,0.757275000000000,0.159850000000000];     

elseif double(contains(baseFileName, '500cSt')) == 1
       colr = [0.994762500000000,0.792237500000000,0.200725000000000];   


elseif double(contains(baseFileName, '1000cSt')) == 1
       colr = [0.976900000000000,0.983900000000000,0.0805000000000000];   

end

