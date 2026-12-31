/* Effective slip length of a crossed-groove Cassie texture: one period in 3D (experiments/c3d2_channels/PREREG.md).
   Units: period L = 1, lid speed 1, mu = rho = 1 (Re = 1, Stokes regime). Periodic in x and z; wall at y = 0 (bottom),
   moving lid at y = 1 (top), moving along x. Bottom: no slip on the square plateau of side s centred in the cell, shear free on the grooves.
   Usage: ./slipcell s level [lid_t lid_r]  (s = plateau side / period)
   Prints: s level b (effective slip length / period, from the plane-averaged velocity of the first two cell layers). */
#include "grid/multigrid3D.h"
#include "navier-stokes/centered.h"

double s = 0.55;
int LEVEL = 6;
double LIDT = 1, LIDR = 0;  // set by a check run so that the lid moves along x

#define PLATEAU (fabs(x - 0.5) < s/2. && fabs(z - 0.5) < s/2.)  // wall normal is y in Basilisk (bottom/top)
u.t[bottom] = PLATEAU ? dirichlet(0) : neumann(0);
u.r[bottom] = PLATEAU ? dirichlet(0) : neumann(0);
u.n[bottom] = dirichlet(0);
u.t[top] = dirichlet(LIDT);
u.r[top] = dirichlet(LIDR);
u.n[top] = dirichlet(0);

int main (int argc, char * argv[])
{
  if (argc > 2) s = atof(argv[1]), LEVEL = atoi(argv[2]);
  if (argc > 4) LIDT = atof(argv[3]), LIDR = atof(argv[4]);
  periodic (right);
  periodic (front);
  init_grid (1 << LEVEL);
  const face vector muc[] = {1., 1., 1.};
  mu = muc;
  DT = 0.02;
  TOLERANCE = 1e-5;
  run();
}

double plane (int k) {  // mean u.x over the k-th cell layer above the wall
  double sum = 0; int n = 0; double h = 1./(1 << LEVEL);
  foreach (reduction(+:sum) reduction(+:n))
    if (y > (k + 0.25)*h && y < (k + 0.75)*h) sum += u.x[], n++;
  return sum/n;
}

event stop (t = 4.) {
  double mx = 0, mz = 0; foreach (reduction(max:mx) reduction(max:mz)) { if (fabs(u.x[]) > mx) mx = fabs(u.x[]); if (fabs(u.z[]) > mz) mz = fabs(u.z[]); }
  fprintf (stderr, "max|ux| %g max|uz| %g\n", mx, mz);
  double h = 1./(1 << LEVEL), u0 = plane(0), u1 = plane(1);
  double g = (u1 - u0)/h, uw = u0 - g*h/2.;   // linear extrapolation of the averaged profile to the wall
  printf ("%g %d %.5f %.5f\n", s, LEVEL, uw/g, g);
}
