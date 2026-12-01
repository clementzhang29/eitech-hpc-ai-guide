# Repository operating contract

Read `AI_START_HERE.md`, then `skills/eitech-hpc-slurm/SKILL.md` before operating the cluster. The user request defines scope; documentation is not authorization to submit paid jobs, cancel jobs, publish services or remove data.

- Query live associations and resource status before selecting partition/account/QOS/GRES. Historical examples are not current allocations.
- Queries remain read-only. Heavy computing, builds, installs and analysis use Slurm.
- Use exact job IDs and per-run directories. After an ambiguous submission response, inspect the queue before retrying.
- Keep credentials outside this repository and outside prompts, command arguments and logs. Do not disable host-key verification.
- Do not claim scientific correctness from scheduler completion. Verify required application outputs.
- Preserve existing workloads, environments and results unless the user asks to change them.
- Run `python3 scripts/check_repository.py` after editing this reference. The check does not submit any cluster job.
- Record significant changes in `CHANGELOG.md`. Keep evidence dates explicit; never present the November 2026 PyTorch test as a current availability check.

For Windows clients use Xshell for SSH and Xftp/WinSCP for transfers. On macOS/Linux use SSH/SFTP/rsync. Actual credentials are supplied separately by the owner.
