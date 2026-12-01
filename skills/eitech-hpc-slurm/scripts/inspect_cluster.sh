#!/usr/bin/env bash
# Read-only inventory for the authenticated user's allocation. No submit/cancel.
source /etc/profile
set -uo pipefail
failures=0
run() {
  printf '\nCOMMAND:'
  printf ' %q' "$@"
  printf '\n'
  "$@"
  local status=$?
  if (( status != 0 )); then
    printf 'UNAVAILABLE_OR_FAILED exit=%s\n' "$status" >&2
    failures=$((failures+1))
  fi
}
run date '+%Y-%m-%dT%H:%M:%S%z'
run hostname
run id -un
HPC_USER=$(id -un) || exit 1
run sinfo -N -o '%N %P %t %C %m %e %G'
run scontrol show nodes -o
run scontrol show partition -o
run squeue -u "$HPC_USER" -o '%.18i %.28j %.12T %.10M %.6C %.6D %R'
run sacctmgr show assoc "where" "user=$HPC_USER" format=User,Account,Partition,QOS
if [[ -d /user-storage/01232459hvldc ]]; then
  run df -h /user-storage/01232459hvldc
fi
if command -v quota >/dev/null 2>&1; then run quota -s; fi
printf '\nREAD_ONLY_CHECK_COMPLETE failed_queries=%s\n' "$failures"
(( failures == 0 ))
