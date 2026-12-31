#!/bin/bash
# C3D2: one channel-resolving 3D impact (D400, water, We 50.8, Re 3206) at level 9 (9.8 um cells; about 4.6 cells across a
# 45 um groove). Cost from the measured scaling (C3D): about 2,600 core hours on 4 cores of one node,
# so about 12 h on 220 cores. Memory about 4.2 GB in total. Checkpoints every 0.05 D0/V0 allow restarts.
#SBATCH --job-name=di3-c3d2-l9
#SBATCH --nodes=4
#SBATCH --ntasks-per-node=56
#SBATCH --time=16:00:00
#SBATCH --mem-per-cpu=500M
#SBATCH --output=c3d2_l9_%j.log
module load gcc openmpi   # site specific
export BASILISK=$HOME/basilisk/src PATH=$PATH:$BASILISK
CC99='mpicc -std=c99' qcc -O2 -D_MPI=1 -disable-dimensions ../../../cfd/impact3d.c -o impact3d_mpi -lm
# Re We theta level wall_layer TEND pitch groove checkpoint
srun ./impact3d_mpi 3206 50.8 166.6 9 0.05 1.5 0.1603 0.01804 ckpt_l9.dump > result_l9.txt 2> trace_l9.txt
