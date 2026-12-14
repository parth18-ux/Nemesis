%% Xia 2019 PNAS theory
% use the analytic solution from Xia 2019 PNAS to generate the parameter
% space (t*, R*)
close all; clear;
clc;

R_star = logspace(-4, 5, 2000);
t_star  = sqrt(pi)/4 .* R_star + sqrt(pi)/8 * (R_star.*sqrt(8*R_star.^2/pi + 1) + sqrt(pi)/(2*sqrt(2)) * asinh(2*sqrt(2)*R_star/sqrt(pi)) );

figure
plot(t_star, R_star, 'r-', 'LineWidth', 1.5)
set(gca, 'XScale', 'log')
set(gca, 'YScale', 'log')
xlabel('t^*')
ylabel('R^*')
SettingForFigure

P = 1./ (sqrt(2) * t_star);
Oh = 0.1;

A = 0.71; % fitting parameter
XX_xia = sqrt(P)./(A+sqrt(P)) .* t_star  * sqrt(2);% * Oh;
YY_xia = R_star * sqrt(2); % * Oh ;

figure
plot(XX_xia, YY_xia, '-')
set(gca, 'XScale', 'log')
set(gca, 'YScale', 'log')
xlabel('$\sqrt{P} / (A + \sqrt{P}) * (t/tv)$', Interpreter='latex');
ylabel('R/R_0')
SettingForFigure

% Our scaling law
x_our = logspace(-3, 1 ,500);
y_our = x_our;
hold on
plot(x_our, y_our, 'r-', 'LineWidth', 1.5)

% deviation, with our scaling as zero reference
% find the range of data in XX direction to perform deviation
dat_start = x_our(1); 
dat_end  = x_our(end);

[~, idx_start] = min(abs(XX_xia - dat_start));
[~, idx_end] = min(abs(XX_xia - dat_end));

XX_xia_cut = XX_xia(idx_start : idx_end);
YY_xia_cut = YY_xia(idx_start : idx_end);

% Set desired common length
A_m = [XX_xia_cut', YY_xia_cut']; % Xia theory
B_m = [x_our', y_our'];

% Desired number of points for fair comparison
    B_vq = interp1(B_m(:,1), B_m(:,2), A_m(:,1), 'linear');
    figure
    plot(B_m(:,1), B_m(:,2), 'o'); hold on
    plot(A_m(:,1), B_vq, '^');
    plot(A_m(:,1), A_m(:,2), '-');
    set(gca, 'XScale', 'log')
    set(gca, 'YScale', 'log')

    Dev = A_m(:,2) - B_vq;

    figure
    plot(A_m(:,1), Dev ./ B_vq, '-');
    set(gca, 'XScale', 'log')
    xlabel('$\sqrt{P} / (A + \sqrt{P}) * (t/tv)$', Interpreter='latex');
    ylabel('Deviation-relative-ourScaleZero')
    SettingForFigure
   % saveas(gca,[datadir, '/', strcat(figname, '_crossover_deviation_ourScaleZero.fig')]);

    Dev2 = B_vq - A_m(:,2);

    figure
    plot(A_m(:,1), Dev2 ./ A_m(:,2), '-');
    set(gca, 'XScale', 'log')
    xlabel('$\sqrt{P} / (A + \sqrt{P}) * (t/tv)$', Interpreter='latex');
    ylabel('Deviation-relative-xiaScaleZero')
    SettingForFigure
   % saveas(gca,[datadir, '/', strcat(figname, '_crossover_deviation_xiaScaleZero.fig')]);




%% Thoroddsen data from JFM2005

clear; close all; 
clc
datadir  = uigetdir('C:\Users\kxie\OneDrive - UvA\Coalescence_KM\Articles\Drop_drop_crossover\Figdraft\crossover_deviation_compare\Thoroddsen_JFM_2005'); 
filePattern = fullfile(datadir, 'Fig13_alcohol.txt');
files = dir(filePattern);
baseFileName = files.name;
fullFileName = fullfile(datadir, baseFileName);
dataall = importdata(fullFileName);

Rt = dataall.data(1,3) * 10^-3; % m
Rb = dataall.data(1,4) * 10^-3; % m
Ravg = (Rt + Rb)/2; 
time = dataall.data(:,1) * 10^-3; % s
R     = dataall.data(:,2) * Ravg; % m;
R0 = Ravg;

% liquid properties
% 98% alcohol + 2% water
eta   = 1.161 * 10^-3; % Pas, viscosity
gamma = 27 * 10^-3; % N/m
rho   = 0.794 *10^3; % kg/m3

% Scaling normalization
tv = eta*R0/gamma; % viscous time
ti = sqrt(rho*R0^3/gamma);
t = time;

Oh = eta / sqrt(rho*R0*gamma);

% Normalize the data using crossover function
A = 0.71;
P = (t/tv).^(-2) .* (t/ti);
P_sq = sqrt(P);

XX_thor = P_sq ./ (A + P_sq) .* (t/tv); 
YY_thor = R/R0;

figure 
plot(XX_thor, YY_thor, 's' )
set(gca, 'XScale', 'log')
set(gca, 'YScale', 'log')
xlabel('$\sqrt{P} / (A + \sqrt{P}) * (t/tv)$', Interpreter='latex');
ylabel('R/R_0')
SettingForFigure

% Our scaling law
x_our = logspace(-3, 1 ,500);
y_our = x_our;
hold on
plot(x_our, y_our, 'r-', 'LineWidth', 1.5)

% deviation calculation
% find the range of data in XX direction to perform deviation

dat_start = XX_thor(1); 
dat_end  = XX_thor(end);

[~, idx_start] = min(abs(x_our - dat_start));
[~, idx_end] = min(abs(x_our - dat_end));

x_our_cut = x_our(idx_start : idx_end);
y_our_cut = y_our(idx_start : idx_end);

% Set desired common length
A_m = [x_our_cut', y_our_cut']; % our theory scaling
B_m = [XX_thor, YY_thor];

    B_vq = interp1(B_m(:,1), B_m(:,2), A_m(:,1), 'linear');
    %A_vq(1) = y_our_cut(1);

    figure
    plot(A_m(:,1), A_m(:,2), '-'); hold on
    plot(B_m(:,1), B_m(:,2), '^')
    plot(A_m(:,1), B_vq, 's')
    set(gca, 'XScale', 'log')
    set(gca, 'YScale', 'log')

    Dev = B_vq - A_m(:,2);
    figure
    plot(A_m(:,1), Dev ./ A_m(:,2), '-');
    set(gca, 'XScale', 'log')
    xlabel('$\sqrt{P} / (A + \sqrt{P}) * (t/tv)$', Interpreter='latex');
    ylabel('Deviation-relative-ourScaleZero')
    SettingForFigure


% Deviation using Xia theory as the zero reference
R_star = logspace(-4, 5, 2000);
t_star  = sqrt(pi)/4 .* R_star + sqrt(pi)/8 * (R_star.*sqrt(8*R_star.^2/pi + 1) + sqrt(pi)/(2*sqrt(2)) * asinh(2*sqrt(2)*R_star/sqrt(pi)) );

figure
plot(t_star, R_star, 'r-', 'LineWidth', 1.5)
set(gca, 'XScale', 'log')
set(gca, 'YScale', 'log')
xlabel('t^*')
ylabel('R^*')
SettingForFigure

P = 1./ (sqrt(2) * t_star);
Oh = 0.1;

XX_xia = sqrt(P)./(A+sqrt(P)) .* t_star  * sqrt(2);% * Oh;
YY_xia = R_star * sqrt(2); % * Oh ;

figure
plot(XX_xia, YY_xia, '-')
set(gca, 'XScale', 'log')
set(gca, 'YScale', 'log')
xlabel('$\sqrt{P} / (A + \sqrt{P}) * (t/tv)$', Interpreter='latex');
ylabel('R/R0')
SettingForFigure


dat_start = XX_thor(1); 
dat_end  = XX_thor(end);

[~, idx_start] = min(abs(XX_xia - dat_start));
[~, idx_end] = min(abs(XX_xia - dat_end));

XX_xia_cut = XX_xia(idx_start : idx_end);
YY_xia_cut = YY_xia(idx_start : idx_end);

% Set desired common length
A_m = [XX_xia_cut', YY_xia_cut']; % Xia theory scaling
B_m = [XX_thor, YY_thor];

 A_vq = interp1(A_m(:,1), A_m(:,2), B_m(:,1), 'linear');
 A_vq(1) = YY_xia_cut(1);

    figure
    plot(A_m(:,1), A_m(:,2), '-'); hold on
    plot(B_m(:,1), B_m(:,2), '^')
    plot(B_m(:,1), A_vq, 's')
    set(gca, 'XScale', 'log')
    set(gca, 'YScale', 'log')

Dev2 = B_m(:,2) - A_vq;
    figure
    plot(B_m(:,1), Dev2 ./ A_vq, 's');
    set(gca, 'XScale', 'log')
    xlabel('$\sqrt{P} / (A + \sqrt{P}) * (t/tv)$', Interpreter='latex');
    ylabel('Deviation-relative-xiaScaleZero')
    SettingForFigure
%%  Paulsen data from PRL 2011
clear; close all;
clc;
datadir  = uigetdir('C:\Users\kxie\OneDrive - UvA\Coalescence_KM\Articles\Drop_drop_crossover\Figdraft\crossover_deviation_compare\Paulsen_PRL_2011'); 
filePattern = fullfile(datadir, 'Fig2b_inset_11mPas.txt');
files = dir(filePattern);
baseFileName = files.name;
fullFileName = fullfile(datadir, baseFileName);
data = readmatrix(fullFileName);

figname  = extractBefore(baseFileName, '.txt');
time = data(:,1) ; %s
R     = data(:,2); % m;

% % %liquid properties
% % % water + glycerol 11 mPas
eta   = 11 * 10^-3; % Pas, viscosity
gamma = 52.1 * 10^-3; % N/m
rho        = 1.213 *10^3; % kg/m3
R0         = 2*10^-3; % m

% show the Radius vs time
figure%(1); clf
plot(time, R, 'o'); hold on
% x1 = logspace(-7,0,1000);
% y1 = x1; 
% plot(x1,y1, 'k-', 'LineWidth', 1.2);
set(gca, 'XScale', 'log')
set(gca, 'YScale', 'log')
xlabel('t [s]');
ylabel('R [m]')
SettingForFigure

tv = eta*R0/gamma; % viscous time
ti  = sqrt(rho*R0^3/gamma);
Oh = eta / sqrt(rho*R0*gamma);

t = time;

% crossover function
A = 0.71;
P = (t/tv).^(-2) .* (t/ti);
P_sq = sqrt(P);

XX_Paulsen = P_sq ./ (A + P_sq ) .* (t/tv); 
YY_Paulsen = R/R0;

figure 
plot(XX_Paulsen, YY_Paulsen, 'x' )
set(gca, 'XScale', 'log')
set(gca, 'YScale', 'log')
xlabel('$\sqrt{P} / (A + \sqrt{P}) * (t/tv)$', Interpreter='latex');
ylabel('R/R_0')
SettingForFigure


% Our scaling law
x_our  = logspace(-4, 1 ,500);
y_our  = x_our;
hold on
plot(x_our, y_our, 'r-', 'LineWidth', 1.5)

% deviation calculation
% find the range of data in XX direction to perform deviation

dat_start = XX_Paulsen(1); 
dat_end  = XX_Paulsen(end);

[~, idx_start] = min(abs(x_our - dat_start));
[~, idx_end] = min(abs(x_our - dat_end));

x_our_cut = x_our(idx_start : idx_end);
y_our_cut = y_our(idx_start : idx_end);

% Set desired common length
A_m = [x_our_cut', y_our_cut']; % our theory scaling
B_m = [XX_Paulsen, YY_Paulsen];

    A_vq = interp1(A_m(:,1), A_m(:,2), B_m(:,1), 'linear');
    A_vq(1) = y_our_cut(1);
    figure
    plot(A_m(:,1), A_m(:,2), 'o'); hold on
    plot(B_m(:,1), A_vq, '^')
    plot(B_m(:,1), B_m(:,2), 's')
    set(gca, 'XScale', 'log')
    set(gca, 'YScale', 'log')

    Dev = B_m(:,2) - A_vq;

    figure
    plot(B_m(:,1), Dev ./ A_vq, 'o');
    set(gca, 'XScale', 'log')
    xlabel('$\sqrt{P} / (A + \sqrt{P}) * (t/tv)$', Interpreter='latex');
    ylabel('Deviation-relative-ourScaleZero')
    SettingForFigure
   
% Deviation using Xia theory as the zero reference
R_star = logspace(-4, 5, 2000);
t_star  = sqrt(pi)/4 .* R_star + sqrt(pi)/8 * (R_star.*sqrt(8*R_star.^2/pi + 1) + sqrt(pi)/(2*sqrt(2)) * asinh(2*sqrt(2)*R_star/sqrt(pi)) );

figure
plot(t_star, R_star, 'r-', 'LineWidth', 1.5)
set(gca, 'XScale', 'log')
set(gca, 'YScale', 'log')
xlabel('t^*')
ylabel('R^*')
SettingForFigure

P = 1./ (sqrt(2) * t_star);
Oh = 0.1;

XX_xia = sqrt(P)./(A+sqrt(P)) .* t_star  * sqrt(2);% * Oh;
YY_xia = R_star * sqrt(2); % * Oh ;

figure
plot(XX_xia, YY_xia, '-')
set(gca, 'XScale', 'log')
set(gca, 'YScale', 'log')
xlabel('$\sqrt{P} / (A + \sqrt{P}) * (t/tv)$', Interpreter='latex');
ylabel('R/R0')
SettingForFigure


dat_start = XX_Paulsen(1); 
dat_end  = XX_Paulsen(end);

[~, idx_start] = min(abs(XX_xia - dat_start));
[~, idx_end] = min(abs(XX_xia - dat_end));

XX_xia_cut = XX_xia(idx_start : idx_end);
YY_xia_cut = YY_xia(idx_start : idx_end);

% Set desired common length
A_m = [XX_xia_cut', YY_xia_cut']; % Xia theory scaling
B_m = [XX_Paulsen, YY_Paulsen];

 A_vq = interp1(A_m(:,1), A_m(:,2), B_m(:,1), 'linear');
 A_vq(1) = YY_xia_cut(1);

    figure
    plot(A_m(:,1), A_m(:,2), '-'); hold on
    plot(B_m(:,1), B_m(:,2), '^')
    plot(B_m(:,1), A_vq, 's')
    set(gca, 'XScale', 'log')
    set(gca, 'YScale', 'log')

Dev2 = B_m(:,2) - A_vq;
    figure
    plot(B_m(:,1), Dev2 ./ A_vq, 's');
    set(gca, 'XScale', 'log')
    xlabel('$\sqrt{P} / (A + \sqrt{P}) * (t/tv)$', Interpreter='latex');
    ylabel('Deviation-relative-xiaScaleZero')
    SettingForFigure


%%  Anthony data from PR Fluids 2020
clear; close all; 
clc
datadir  = uigetdir('C:\Users\kxie\OneDrive - UvA\Coalescence_KM\Articles\Drop_drop_crossover\Figdraft\crossover_deviation_compare\Anthony 2020'); 
filePattern = fullfile(datadir, 'fig7_Oh20.txt');
files = dir(filePattern);
baseFileName = files.name;
fullFileName = fullfile(datadir, baseFileName);
data = readmatrix(fullFileName);

% Oh = 0.001;
% Oh = 0.3;
% Oh = 3;
Oh = 20;
t_tv      = data(:,1) ; %
R_R0   = data(:,2); % 

t_ti       = t_tv * Oh; 

% crossover function
A = 0.71;
P = (t_tv).^(-2) .* (t_ti);
P_sq = sqrt(P);

XX_Anthony = P_sq ./ (A + P_sq ) .* (t_tv); 
YY_Anthony = R_R0;

figure 
plot(XX_Anthony, YY_Anthony, '-', 'LineWidth', 1.5)
set(gca, 'XScale', 'log')
set(gca, 'YScale', 'log')
xlabel('$\sqrt{P} / (A + \sqrt{P}) * (t/tv)$', Interpreter='latex');
ylabel('R/R_0')
SettingForFigure

% Our scaling law
x_our  = logspace(-4, 1 ,500);
y_our  = x_our ;
hold on
plot(x_our, y_our , 'r-', 'LineWidth', 1.5)

% deviation calculation, using our scale as zero reference
% find the range of data in XX direction to perform deviation

dat_start = XX_Anthony(1); 
dat_end  = XX_Anthony(end);

[~, idx_start] = min(abs(x_our - dat_start));
[~, idx_end] = min(abs(x_our - dat_end));

x_our_cut = x_our(idx_start : idx_end);
y_our_cut = y_our(idx_start : idx_end);

% Set desired common length
A_m = [x_our_cut', y_our_cut']; % our theory scaling
B_m = [XX_Anthony, YY_Anthony];

% Desired number of points for fair comparison
    B_vq = interp1(B_m(:,1), B_m(:,2), A_m(:,1), 'linear');
    figure
    plot(B_m(:,1), B_m(:,2), 'o'); hold on
    plot(A_m(:,1), B_vq, '^');
    plot(A_m(:,1), A_m(:,2), 's')
    set(gca, 'XScale', 'log')
    set(gca, 'YScale', 'log')

    ttt = A_m(:,2);
    Dev = B_vq - ttt;

    figure
    plot(A_m(:,1), Dev ./ ttt, '-');
    set(gca, 'XScale', 'log')
    %set(gca, 'YScale', 'log')
    xlabel('$\sqrt{P} / (A + \sqrt{P}) * (t/tv)$', Interpreter='latex');
    ylabel('Deviation-relative-ourScaleZero')
    SettingForFigure

% Deviation using Xia theory as the zero reference
R_star = logspace(-4, 5, 2000);
t_star  = sqrt(pi)/4 .* R_star + sqrt(pi)/8 * (R_star.*sqrt(8*R_star.^2/pi + 1) + sqrt(pi)/(2*sqrt(2)) * asinh(2*sqrt(2)*R_star/sqrt(pi)) );

figure
plot(t_star, R_star, 'r-', 'LineWidth', 1.5)
set(gca, 'XScale', 'log')
set(gca, 'YScale', 'log')
xlabel('t^*')
ylabel('R^*')
SettingForFigure

P = 1./ (sqrt(2) * t_star);
Oh = 0.1;

XX_xia = sqrt(P)./(A+sqrt(P)) .* t_star  * sqrt(2);% * Oh;
YY_xia = R_star * sqrt(2); % * Oh ;

figure
plot(XX_xia, YY_xia, '-')
set(gca, 'XScale', 'log')
set(gca, 'YScale', 'log')
xlabel('$\sqrt{P} / (A + \sqrt{P}) * (t/tv)$', Interpreter='latex');
ylabel('R/R0')
SettingForFigure


dat_start = XX_Anthony(1); 
dat_end  = XX_Anthony(end);

[~, idx_start] = min(abs(XX_xia - dat_start));
[~, idx_end] = min(abs(XX_xia - dat_end));

XX_xia_cut = XX_xia(idx_start : idx_end);
YY_xia_cut = YY_xia(idx_start : idx_end);

% Set desired common length
A_m = [XX_xia_cut', YY_xia_cut']; % Xia theory scaling
B_m = [XX_Anthony, YY_Anthony];

 B_vq = interp1(B_m(:,1), B_m(:,2), A_m(:,1), 'linear');

    figure
    plot(A_m(:,1), A_m(:,2), '-'); hold on
    plot(B_m(:,1), B_m(:,2), '^')
    plot(A_m(:,1), B_vq, 's')
    set(gca, 'XScale', 'log')
    set(gca, 'YScale', 'log')

Dev2 = B_vq - A_m(:,2);
    figure
    plot(A_m(:,1), Dev2 ./ A_m(:,2), '-');
    set(gca, 'XScale', 'log')
    xlabel('$\sqrt{P} / (A + \sqrt{P}) * (t/tv)$', Interpreter='latex');
    ylabel('Deviation-relative-xiaScaleZero')
    SettingForFigure


