/* Axisymmetric droplet impact on a flat wall with a static contact angle (DI3 Pillar 4, low fidelity CFD).
   Units: D0 = 1, V0 = 1, rho_liquid = 1. Wall at x = 0, axis at y = 0.
   Usage: ./impact Re We theta_deg level gD_over_V2 rho_gas mu_gas [TEND] [theta_rec_deg] [lnLl]
   Dynamic angle (DI3 Week 3): with lnLl > 0 the wall angle follows Cox-Voinov, theta_d^3 = theta^3 +- 9 Ca_cl lnLl,
   using theta_deg when the contact line advances and theta_rec_deg when it recedes (hysteresis). lnLl = 0 keeps the
   static angle theta_deg, identical to the Results 4 runs.
   Output: max over time of the wetted/lamella diameter / D0 (beta_max) on stdout.
   shortcut: no slip wall + static angle, so contact line motion relies on numerical slip (grid dependent); checked by convergence runs. */
#define FILTERED 1
#include "axi.h"
#include "navier-stokes/centered.h"
#include "contact.h"
#include "two-phase.h"
#include "tension.h"
#include "reduced.h"

double Re = 1000, We = 50, theta0 = 160, gst = 0, rg = 1.2e-3, mg = 1e-5;
double thetar = -1, lnLl = 0, thetaw = 160;  // receding angle, Cox-Voinov log ratio, current wall angle (deg)
double rcl = 0, tcl = 0, ucl = 0;            // contact line radius, time of last update, smoothed speed
int LEVEL = 9;
double TEND = 4.;
vector h[];
h.t[left] = contact_angle (thetaw*pi/180.);
u.t[left] = dirichlet (0);
u.n[left] = dirichlet (0);

double betamax = 0, tmax = 0;

int main (int argc, char * argv[])
{
  if (argc > 7) {
    Re = atof(argv[1]); We = atof(argv[2]); theta0 = atof(argv[3]);
    LEVEL = atoi(argv[4]); gst = atof(argv[5]); rg = atof(argv[6]); mg = atof(argv[7]);
    if (argc > 8) TEND = atof(argv[8]);
    if (argc > 9) thetar = atof(argv[9]);
    if (argc > 10) lnLl = atof(argv[10]);
  }
  if (thetar < 0) thetar = theta0;
  thetaw = theta0;
  size (4.);
  init_grid (64);
  rho1 = 1., rho2 = rg;
  mu1 = 1./Re, mu2 = mg;
  f.sigma = 1./We;
  f.height = h;
  G.x = - gst;
  TOLERANCE = 1e-4;
  run();
  printf ("%g %g %g %d %.6f %.4f\n", Re, We, theta0, LEVEL, betamax, tmax);
}

event init (t = 0)
{
  refine (sq(x - 0.56) + sq(y) < sq(0.6) && level < LEVEL);
  fraction (f, sq(0.5) - sq(x - 0.56) - sq(y));
  foreach()
    u.x[] = - f[];
}

event adapt (i++) {
  adapt_wavelet ({f, u.x, u.y}, (double[]){1e-3, 1e-2, 1e-2}, LEVEL);
}

event track (i += 2) {
  double r = 0;
  foreach (reduction(max:r))
    if (f[] > 1e-3 && f[] < 1. - 1e-3 && y + Delta/2. > r)
      r = y + Delta*(f[] - 0.5);
  if (2.*r > betamax) betamax = 2.*r, tmax = t;
  double b = 0, m = 0, mx = 0, top = 0;     // wetted base radius, volume, its first moment in height, highest liquid point
  foreach (reduction(max:b) reduction(+:m) reduction(+:mx) reduction(max:top))
    if (f[] > 1e-3) {
      if (x < Delta && y + Delta*(f[] - 0.5) > b) b = y + Delta*(f[] - 0.5);
      if (x + Delta*(f[] - 0.5) > top) top = x + Delta*(f[] - 0.5);
      m += f[]*dv(); mx += f[]*x*dv();
    }
  // over time: t, spreading diameter D/D0 (these two are read by di3/jobs.py), base diameter, centre of mass height, apex height, wall angle
  fprintf (stderr, "D %g %g %g %g %g %g\n", t, 2.*r, 2.*b, mx/m, top, thetaw);
  if (lnLl > 0 || thetar != theta0) {
    double rc = 0;  // wetted radius: interface cells touching the wall
    foreach (reduction(max:rc))
      if (x < Delta && f[] > 1e-3 && y + Delta/2. > rc) rc = y + Delta*min(f[], 1.);
    if (t > tcl) { ucl = 0.7*ucl + 0.3*(rc - rcl)/(t - tcl); rcl = rc; tcl = t; }
    double ca = fabs(ucl)*We/Re, th = (ucl >= 0 ? theta0 : thetar)*pi/180.;
    double c3 = cube(th) + (ucl >= 0 ? 1. : -1.)*9.*ca*lnLl;
    thetaw = 180./pi*clamp(cbrt(max(c3, 0.)), 1e-3, pi - 1e-3);
  }
}

event logfile (i += 20) { fprintf (stderr, "LOG %d %g %g %d %g rc %g ucl %g thw %g\n", i, t, dt, mgp.i, betamax, rcl, ucl, thetaw); }

event stop (t = TEND) {}
