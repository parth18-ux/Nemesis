% ==============================================================%
% Analysis based on the raw data (t, R) extracted from the images
% ==============================================================%
clc; clear; close all;

% Select the folder where you store the files
datadir  = uigetdir('path for data'); 
filePattern = fullfile(datadir, 'test58_water_fps_371024p73_post_process.xlsx');
files = dir(filePattern);

baseFileName = files.name;
fullFileName = fullfile(datadir, baseFileName);
data = readmatrix(fullFileName);
[nr, nc] = size(data);

figname = extractBefore(baseFileName, '_fps');

R0 = (data(3,2) + data(4,2)) /2 * 10^-6 ;
frps = data(2,2);

time_fit = data(6:end,1); % s,  Marie used fitting to find the t0
R_fit     = data(6:end,2); % m, 

% define the color of symbols to plot
plotColor;


%% properties of fluids

% water
eta   = 1.0 * 10^-3; % Pas, viscosity
gamma = 72 * 10^-3; % N/m
rho   = 0.998 * 10^3; % kg/m3

% % silicone oil, 5cst
% eta   = 4.5 * 10^-3; % Pas, viscosity
% gamma = 20 * 10^-3; % N/m
% rho   = 0.92 * 10^3; % kg/m3

% % silicone oil, 10cst
% eta   = 9.6* 10^-3; % Pas, viscosity
% gamma = 20 * 10^-3; % N/m
% rho   = 0.93 * 10^3; % kg/m3

% % silicone oil, 20cst
% eta   = 19.2* 10^-3; % Pas, viscosity
% gamma = 20 * 10^-3; % N/m
% rho   = 0.95 * 10^3; % kg/m3

% % silicone oil, 50cst
% eta   = 48* 10^-3; % Pas, viscosity
% gamma = 20 * 10^-3; % N/m
% rho   = 0.96 * 10^3; % kg/m3

% % silicone oil, 100cst
% eta   = 97* 10^-3; % Pas, viscosity
% gamma = 20 * 10^-3; % N/m
% rho   = 0.96 * 10^3; % kg/m3

% % silicone oil, 350cst
% eta   = 350* 10^-3; % Pas, viscosity
% gamma = 20 * 10^-3; % N/m
% rho   = 0.968 * 10^3; % kg/m3

% silicone oil, 500 cst
% eta   = 500* 10^-3; % Pas, viscosity
% gamma = 20 * 10^-3; % N/m
% rho   = 0.97 * 10^3; % kg/m3

% % silicone oil, 1000cst
% eta   = 935* 10^-3; % Pas, viscosity
% gamma = 20 * 10^-3; % N/m
% rho   = 0.97 * 10^3; % kg/m3

%%  Plot the radius vs time 
figure(1); clf
plot(time_fit, R_fit, 'o', 'Color', colr);
set(gca, 'XScale', 'log');
set(gca, 'YScale', 'log');
xlabel('\tau = t-t_0 [s]')
ylabel('r(t) [m]')
SettingForFigure 
saveas(gca,[datadir, '/', strcat(figname, '_R_t.fig')]);

% Normalized by inertial time and viscous time
figure(2);clf
plot(time_fit, R_fit/ R0, 'o', 'Color', colr)
set(gca, 'XScale', 'log');
set(gca, 'YScale', 'log');
xlabel('\tau = t-t_0 [s]')
ylabel('r(t) /R_0')
SettingForFigure
grid on
saveas(gca,[datadir, '/', strcat(figname, '_RR0_t.fig')]);

% Scaling normalization
tv = eta*R0/gamma; % viscous time
ti = sqrt(rho*R0^3/gamma);
Oh = eta / sqrt(rho*R0*gamma);

% R/R0 vs ti, inertial regime
figure(3);clf
plot(time_fit/ti,  R_fit /R0, 'o', 'Color', colr)
set(gca, 'XScale', 'log');
set(gca, 'YScale', 'log');
xlabel('t/t_i')
ylabel('r(t)/R_0')
SettingForFigure 
hold on
x = linspace(1e-4, 2, 1000);
y = 1.62*x.^(1/2);
y2 = 1.09*x.^(1/2);
plot(x,y, 'LineWidth', 1.2)
plot(x,y2, 'LineWidth', 1.2)
legend('{exp}', '{y = 1.62*x^{1/2}}', '{y = 1.09*x^{1/2}}')
saveas(gca,[datadir, '/', strcat(figname, '_RR0_tti.fig')]);

% R/R0 versus t/tv
figure(4);clf
plot(time_fit./ tv,   R_fit/R0, 'o', 'Color', colr);
set(gca, 'XScale', 'log');
set(gca, 'YScale', 'log');
xlabel('t/t_v')
ylabel('r(t)/R_0')
SettingForFigure 
hold on
x = linspace(1e-2, 2, 1000);
y = 1*x;
plot(x,y, 'LineWidth', 1.2)
legend('{exp}', '{y = x}')
grid on
text(1,1, strcat( 'Oh = ', num2str(Oh)));
saveas(gca,[datadir, '/', strcat(figname, '_RR0_ttv.fig')]);

% Plot using our crossover scaling
A = 0.71; % the prefactor
t = time_fit;
P = (t./tv).^(-2) .* (t./ti);
P_sq = sqrt(P);

XX = P_sq ./ (A + P_sq ) .* (t/tv); 
YY = R_fit / R0;

figure(6);clf
plot(XX, YY, 'o' , 'Color', colr)
set(gca, 'XScale', 'log')
set(gca, 'YScale', 'log')
xlabel('$\sqrt{P} / (A + \sqrt{P}) * (t/tv)$', Interpreter='latex');
ylabel('R/R_0')
SettingForFigure

% Theory
xt = logspace(-3, 0 ,3000);
yt = xt;
hold on
plot(xt, yt, 'r-', 'LineWidth', 1.5)
saveas(gca,[datadir, '/', strcat(figname, '_crossover_A0p71.fig')]);


% Re number with the neck growth
Re_delta      = rho*R_fit.^2*gamma ./ (R0*eta^2);
figure;
plot(time_fit, Re_delta, 'o', 'Color', colr)
set(gca, 'XScale', 'log')
set(gca, 'YScale', 'log')
xlabel('Time [s]');
ylabel('Re')
SettingForFigure
saveas(gca,[datadir, '/', strcat(figname, '_Re_t.fig')]);


%% Plot our experimental data using our crossover scaling with log. term correction.

R = R_fit;

P2 = (-1/pi * t./tv .* log(t ./ tv)) .^(-2) .* (t./ti);
P_sq2 = sqrt(P2);

XX2 = P_sq2 ./ (A + P_sq2 ) .* ( - 1/pi * t./tv .* log(t ./ tv)); 
YY2 = R ./ R0;

figure;
plot(XX2, YY2, 'o', 'Color', colr )
set(gca, 'XScale', 'log')
set(gca, 'YScale', 'log')
xlabel('$\sqrt{P} / (A + \sqrt{P}) * (-1/\pi t/tv * ln(t/tv))$', Interpreter='latex');
ylabel('R/R_0')
SettingForFigure
% Theory
xt = logspace(-3, 0 ,2000);
yt = xt;
hold on
plot(xt, yt, 'r-', 'LineWidth', 1.5)

% Select the range to plot using the logarithmic corrections
% find the range of data in YY direction to perform deviation
yy1 = 0.01;
yy2 = 0.29;
[~, idx_yy1] = min(abs(YY2 - yy1));
[~, idx_yy2] = min(abs(YY2 - yy2));

XX3 = XX2(idx_yy1 : idx_yy2);
YY3 = YY2(idx_yy1 : idx_yy2);

figure;
plot(XX3, YY3, 'o', 'Color', colr )
set(gca, 'XScale', 'log')
set(gca, 'YScale', 'log')
xlabel('$\sqrt{P} / (A + \sqrt{P}) * (-1/\pi t/tv * ln(t/tv))$', Interpreter='latex');
ylabel('R/R_0')
SettingForFigure
% Theory
xt = logspace(-3, 0 ,2000);
yt = xt;
hold on
plot(xt, yt, 'r-', 'LineWidth', 1.5)
saveas(gca,[datadir, '/', strcat(figname, '_crossover_logCorrection_A0p71.fig')]);


%%
% deviation between our crossover and experimental data
% find the range of data in XX direction to perform deviation
dat_start = XX(1); 
dat_end  = XX(end);

[~, idx_start] = min(abs(xt - dat_start));
[~, idx_end] = min(abs(xt - dat_end));

xt2 = xt(idx_start : idx_end);
yt2 = yt(idx_start : idx_end);

% Set desired common length
A_m = [xt2', yt2']; % our theory scaling
B_m = [XX, YY];

% Interpolate the experimental/simulation data set and compared to theory
% Be careful the lengths of A_m and B_m
B_vq = interp1(B_m(:,1), B_m(:,2), A_m(:,1), 'linear');
    
figure % show the interpolation 
plot(B_m(:,1), B_m(:,2), 'o'); hold on
plot(A_m(:,1), B_vq, '^');
plot(A_m(:,1), A_m(:,2), 's')
legend('exp', 'interpolation', 'theory')
set(gca, 'XScale', 'log')
set(gca, 'YScale', 'log')

 ttt = A_m(:,2); 
 Dev = B_vq - ttt; % the difference 

figure
plot(A_m(:,1), Dev ./ ttt, '-', 'Color', colr);
set(gca, 'XScale', 'log')
xlabel('$\sqrt{P} / (A + \sqrt{P}) * (t/tv)$', Interpreter='latex');
ylabel('Deviation')
SettingForFigure
saveas(gca,[datadir, '/', strcat(figname, '_crossover_deviation_relative.fig')]);


