/* 3D droplet impact on a flat wall, quarter domain by symmetry: cost check only (experiments/c3d_cost/PREREG.md).
   Units: D0 = 1, V0 = 1, rho_liquid = 1. Wall at z = 0; symmetry planes x = 0 and y = 0 (Basilisk default boundaries).
   Usage: ./impact3d Re We theta_deg level wall_layer TEND
   wall_layer: cells with z < wall_layer are kept at the finest level (a textured wall needs that everywhere under the drop).
   Prints: level, wall seconds, steps, last dt, max cells, beta_max (2 x largest wetted radius). */
#include "grid/octree.h"
#include "navier-stokes/centered.h"
#include "contact.h"
#include "two-phase.h"
#include "tension.h"

double Re = 3000, We = 50, theta0 = 165, layer = 0.05, TEND = 0.3;
int LEVEL = 6;
long maxcells = 0; int nsteps = 0; double lastdt = 0;
double betamax = 0;
vector h[];
h.t[bottom] = contact_angle (theta0*pi/180.);
h.r[bottom] = contact_angle (theta0*pi/180.);
u.n[bottom] = dirichlet (0);
u.t[bottom] = dirichlet (0);
u.r[bottom] = dirichlet (0);

int main (int argc, char * argv[])
{
  if (argc > 6) {
    Re = atof(argv[1]); We = atof(argv[2]); theta0 = atof(argv[3]);
    LEVEL = atoi(argv[4]); layer = atof(argv[5]); TEND = atof(argv[6]);
  }
  size (2.);
  init_grid (16);
  rho1 = 1., rho2 = 1.2e-3;
  mu1 = 1./Re, mu2 = 1.8e-5*1000./(1.e-3*Re);  // air/water viscosity ratio
  f.sigma = 1./We;
  f.height = h;
  TOLERANCE = 1e-4;
  run();
  printf ("level %d seconds %.1f steps %d dt %g maxcells %ld betamax %.4f\n", LEVEL, perf.t, nsteps, lastdt, maxcells, betamax);
}

event init (t = 0)
{
  refine (((sq(x) + sq(y) + sq(z - 0.56) < sq(0.6)) || z < layer) && level < LEVEL);
  fraction (f, sq(0.5) - sq(x) - sq(y) - sq(z - 0.56));
  foreach()
    u.z[] = - f[];
}

event adapt (i++) {
  adapt_wavelet ({f, u.x, u.y, u.z}, (double[]){1e-3, 1e-2, 1e-2, 1e-2}, LEVEL);
  refine (z < layer && level < LEVEL);
  long n = 0;
  foreach (reduction(+:n)) n++;
  if (n > maxcells) maxcells = n;
  nsteps = i; lastdt = dt;
}

event track (i += 5) {
  double r = 0;
  foreach (reduction(max:r))
    if (z < Delta && f[] > 1e-3 && sqrt(sq(x) + sq(y)) > r) r = sqrt(sq(x) + sq(y));
  if (2.*r > betamax) betamax = 2.*r;
}

event logfile (i += 20) { fprintf (stderr, "LOG %d t %g dt %g wall %.1f cells %ld\n", i, t, dt, perf.t, maxcells); }

event stop (t = TEND) {}
