/* 3D droplet impact on a wall, quarter domain by symmetry (experiments/c3d_cost and c3d2_channels).
   Units: D0 = 1, V0 = 1, rho_liquid = 1. Wall at z = 0 (Basilisk "back"); symmetry planes x = 0 and y = 0 (default boundaries).
   Usage: ./impact3d Re We theta_deg level wall_layer TEND [pitch groove] [checkpoint_file]
   wall_layer: cells with z < wall_layer under the drop footprint (radius < wetted radius + 0.2) are kept at the finest level.
   pitch, groove (in D0): crossed grooves of that width every pitch, centred on x = k pitch and y = k pitch; in the Cassie state
   the grooves are shear free and the plateaus no slip. pitch = 0 gives a plain no-slip wall.
   Prints: level, wall seconds, steps, last dt, max cells, wetted beta_max (cells touching the wall) and the widest liquid
   diameter at any height (what a side-view camera measures, as in cfd/impact.c), each with its time.
   Note: the first C3D cost runs (PR 28) put the wall conditions on the y = 0 face by mistake; see C3D2_REPORT.md. */
#include "grid/octree.h"
#include "navier-stokes/centered.h"
#include "contact.h"
#include "two-phase.h"
#include "tension.h"

double Re = 3000, We = 50, theta0 = 165, layer = 0.05, TEND = 0.3, pitch = 0, groove = 0;
int LEVEL = 6;
long maxcells = 0; int nsteps = 0; double lastdt = 0;
double betamax = 0, tbeta = 0, rfoot = 0.3, spreadmax = 0, tspread = 0;  // wetted diameter, and widest liquid at any height
char ckpt[256] = "";
vector h[];
h.t[back] = contact_angle (theta0*pi/180.);
h.r[back] = contact_angle (theta0*pi/180.);

#define GROOVE (pitch > 0 && (fmod(fabs(x) + groove/2., pitch) < groove || fmod(fabs(y) + groove/2., pitch) < groove))
u.n[back] = dirichlet (0);
u.t[back] = GROOVE ? neumann (0) : dirichlet (0);
u.r[back] = GROOVE ? neumann (0) : dirichlet (0);

int main (int argc, char * argv[])
{
  if (argc > 6) {
    Re = atof(argv[1]); We = atof(argv[2]); theta0 = atof(argv[3]);
    LEVEL = atoi(argv[4]); layer = atof(argv[5]); TEND = atof(argv[6]);
  }
  if (argc > 8) pitch = atof(argv[7]), groove = atof(argv[8]);
  if (argc > 9) strncpy (ckpt, argv[9], 255);
  size (2.);
  init_grid (16);
  rho1 = 1., rho2 = 1.2e-3;
  mu1 = 1./Re, mu2 = 1.8e-5*1000./(1.e-3*Re);  // air/water viscosity ratio
  f.sigma = 1./We;
  f.height = h;
  TOLERANCE = 1e-4;
  run();
  printf ("level %d seconds %.1f steps %d dt %g maxcells %ld betamax_wetted %.4f t %.4f spread_any %.4f t %.4f\n", LEVEL, perf.t, nsteps, lastdt, maxcells, betamax, tbeta, spreadmax, tspread);
}

event init (t = 0)
{
  if (!*ckpt || !restore (file = ckpt)) {
    refine (((sq(x) + sq(y) + sq(z - 0.56) < sq(0.6)) || (z < layer && sq(x) + sq(y) < sq(rfoot))) && level < LEVEL);
    fraction (f, sq(0.5) - sq(x) - sq(y) - sq(z - 0.56));
    foreach()
      u.z[] = - f[];
  }
}

event adapt (i++) {
  adapt_wavelet ({f, u.x, u.y, u.z}, (double[]){1e-3, 1e-2, 1e-2, 1e-2}, LEVEL);
  refine (z < layer && sq(x) + sq(y) < sq(rfoot) && level < LEVEL);
  long n = 0;
  foreach (reduction(+:n)) n++;
  if (n > maxcells) maxcells = n;
  nsteps = i; lastdt = dt;
}

event track (i += 5) {
  double r = 0, ra = 0;
  foreach (reduction(max:r) reduction(max:ra)) if (f[] > 1e-3) {
    double rr = sqrt(sq(x) + sq(y));
    if (z < Delta && rr > r) r = rr;
    if (rr > ra) ra = rr;
  }
  if (2.*r > betamax) betamax = 2.*r, tbeta = t;
  if (2.*ra > spreadmax) spreadmax = 2.*ra, tspread = t;
  rfoot = max(rfoot, max(r, ra) + 0.2);
  fprintf (stderr, "D %g %g %g\n", t, 2.*r, 2.*ra);
}

event checkpoint (t += 0.05) { if (*ckpt) dump (file = ckpt); }

event logfile (i += 20) { fprintf (stderr, "LOG %d t %g dt %g wall %.1f cells %ld beta %g\n", i, t, dt, perf.t, maxcells, betamax); }

event stop (t = TEND) {}
event maxspread (t += 0.05) { if (t > 0.3 && t - max(tbeta, tspread) > 0.2) return 1; }  // stop 0.2 D0/V0 after either diameter last grew
