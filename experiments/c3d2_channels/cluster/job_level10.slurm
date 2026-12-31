#!/bin/bash
# C3D2: one channel-resolving 3D impact (D400, water, We 50.8, Re 3206) at level 10 (4.9 um cells; about 9 cells across a
# 45 um groove). Cost from the measured scaling (C3D): about 38,000 core hours (x14.8 per level),
# so about 43 h on 900 cores. Memory about 17 GB in total. Checkpoints every 0.05 D0/V0 allow restarts.
#SBATCH --job-name=di3-c3d2-l10
#SBATCH --nodes=16
#SBATCH --ntasks-per-node=56
#SBATCH --time=24:00:00
#SBATCH --mem-per-cpu=500M
#SBATCH --output=c3d2_l10_%j.log
module load gcc openmpi   # site specific
export BASILISK=$HOME/basilisk/src PATH=$PATH:$BASILISK
CC99='mpicc -std=c99' qcc -O2 -D_MPI=1 -disable-dimensions ../../../cfd/impact3d.c -o impact3d_mpi -lm
# Re We theta level wall_layer TEND pitch groove checkpoint
srun ./impact3d_mpi 3206 50.8 166.6 10 0.05 1.5 0.1603 0.01804 ckpt_l10.dump > result_l10.txt 2> trace_l10.txt
