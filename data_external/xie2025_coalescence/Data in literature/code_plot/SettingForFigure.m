
% set ticks
ax = gca;
ax.BoxStyle = 'full';
ax.Box = 'on';
ax.LineWidth = 0.9;
ax.TickLength=[0.015 0.2];
ax.XMinorTick = 'on';
ax.YMinorTick = 'on';
ax.XColor = 'k'; ax.YColor = 'k';
ax.FontSize = 13;
ax.FontName = 'Aril';
ax.FontWeight = 'normal';    

% set labels
ax.XLabel.FontName = 'Aril'; ax.YLabel.FontName = 'Aril';
ax.XLabel.FontSize = 15; ax.YLabel.FontSize = 15;
ax.XLabel.FontWeight = 'normal'; ax.YLabel.FontWeight = 'normal'; 
ax.XLabel.Color = 'k'; ax.YLabel.Color = 'k';
%ax.LabelFontSizeMultiplier=1.2;
%ax.XLabel.Interpreter = 'latex'; ax.YLabel.Interpreter = 'latex';

% set size and aspect ratio
width=550;
height=400;
set(gcf, 'Units', 'Inches', 'Position', [1 2 4 3],...
    'PaperUnits', 'Inches', 'PaperSize', [8.27 11.69]);

%pbaspect([4 3 1]);






