---
title: "SLURM: a job script template and the commands that matter"
date: 2026-12-01
category: Computational Materials
tags: [HPC, SLURM, Quantum ESPRESSO, LAMMPS]
status: draft
summary: "A minimal sbatch script for MPI codes such as pw.x or LAMMPS, plus the handful of commands for checking, cancelling and accounting jobs."
---

Every cluster is slightly different. Module names, partitions and accounts come from your cluster's documentation, so treat everything in `< >` below as a placeholder. [[TODO: add notes specific to the cluster you use]]

## A job script

```bash
#!/bin/bash
#SBATCH --job-name=relax
#SBATCH --partition=<partition>
#SBATCH --account=<account>
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=32
#SBATCH --cpus-per-task=1
#SBATCH --time=04:00:00
#SBATCH --output=%x-%j.out        # %x = job name, %j = job id

module purge
module load <compiler> <mpi> <quantum-espresso>

export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK

srun pw.x -nk 4 -in relax.in > relax.out
```

For LAMMPS, swap the last line for something like `srun lmp -in in.md`. A GPU-accelerated MLIP run will need `--gres=gpu:<n>` (or your cluster's equivalent) and a LAMMPS build that includes the potential.

## Commands

| What | Command |
|---|---|
| submit | `sbatch job.sh` |
| my jobs | `squeue -u $USER` |
| why is it pending? | `squeue -u $USER -o "%.10i %.20j %.8T %.20R"` |
| cancel | `scancel <jobid>` |
| what did it use? | `sacct -j <jobid> --format=JobID,Elapsed,MaxRSS,State` |
| interactive session | `srun --pty -p <partition> -n 1 -t 00:30:00 bash` |

## Habits that save time

- Run a tiny version on a short-time debug partition before requesting the big allocation.
- Ask for slightly more time than the job needs, not much more. Shorter requests usually start sooner.
- Write outputs to scratch and copy the results back. Don't keep everything in `$HOME`.
- Put the git commit of your input-generating scripts into the job's output file, so every result can be traced back.
