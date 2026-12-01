#!/usr/bin/env bash
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=01:00:00
# Supply verified partition/account/qos/chdir/output/error at sbatch submission.
# For one process only; this is not an MPI launcher.
source /etc/profile
set -euo pipefail
: "${SLURM_JOB_ID:?Submit this script through sbatch}"
export OMP_NUM_THREADS="${SLURM_CPUS_PER_TASK:-1}"
export MKL_NUM_THREADS="$OMP_NUM_THREADS"
export OPENBLAS_NUM_THREADS="$OMP_NUM_THREADS"
if (( $# == 0 )); then printf 'Missing executable and arguments\n' >&2; exit 2; fi
exec "$@"
