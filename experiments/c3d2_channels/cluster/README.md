# Cluster jobs for a channel-resolving 3D impact

Both jobs run cfd/impact3d.c on D400 (water, We 50.8, Re 3206, measured beta_max 2.414 +- 0.013 over 5 repeats) with the
crossed grooves as a Cassie wall pattern, to maximum spread (the run stops itself 0.2 D0/V0 after the wetted diameter last grows).

| Job | Cell | Cells across a groove | Estimated core hours | Suggested cores and wall time | Memory |
|---|---|---|---|---|---|
| job_level9.slurm | 9.8 um | about 4.6 | about 2,600 | 224 cores, about 12 h | about 4.2 GB total |
| job_level10.slurm | 4.9 um | about 9 | about 38,000 | 896 cores, about 43 h | about 17 GB total |

Estimates scale the measured level 6 and 7 costs (x14.8 time and x3.9 memory per level, C3D) and assume good MPI scaling,
which Basilisk usually reaches at these sizes. Needs: Basilisk (third_party/basilisk.tar.gz in this repo), gcc, OpenMPI.
On a 16-core PC the level 9 run would take about 650 h x 4/16 = about 160 h (about a week), if memory allows.
