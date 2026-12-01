#!/bin/bash
#SBATCH --partition=GPU_fcp1
#SBATCH --account=prj_149_1
#SBATCH --qos=qos_prj_149_1
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --gres=gpu:A100:1
#SBATCH --time=01:00:00
#SBATCH --job-name=pytorch-work
#SBATCH --output=pytorch-%j.out
#SBATCH --error=pytorch-%j.err
set -euo pipefail
: "${SLURM_JOB_ID:?Submit with sbatch}"
if [[ $# -lt 1 ]]; then
  echo 'Usage: sbatch slurm_gpu.sh /absolute/path/train.py [arguments...]' >&2
  exit 2
fi
export OMP_NUM_THREADS="$SLURM_CPUS_PER_TASK"
export OPENBLAS_NUM_THREADS="$SLURM_CPUS_PER_TASK"
exec /user-storage/01232459hvldc/software/envs/pytorch-2.9.1-cu126/bin/python -u "$@"
