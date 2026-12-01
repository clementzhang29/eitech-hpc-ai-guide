# Slurm 状态与排错速查

## 状态

| 状态 | 含义与动作 |
|---|---|
| `PENDING` | 等待资源、优先级、配额或依赖；查看 `Reason`，不要重复提交。 |
| `RUNNING` | 作业已分配资源；用应用日志中的时间步、epoch 或分片数衡量进度。 |
| `COMPLETED 0:0` | 进程正常退出，仍需检查输出是否完整、科学验收是否通过。 |
| `FAILED` | 查看 stderr、退出码、输入路径和应用日志。 |
| `OUT_OF_MEMORY` | 结合 `MaxRSS` 与应用行为调整内存或并行策略。 |
| `TIMEOUT` | 检查是否有 checkpoint；确认可恢复后再重投。 |
| `Dependency` | 等待上游成功。 |
| `DependencyNeverSatisfied` | 上游失败/取消，需要建立新的依赖链。 |
| `DRAIN/DOWN` | 节点不可调度；查 `scontrol show node` 的 Reason，联系管理员，不自行改状态。 |

## 推荐命令

```bash
squeue -u "$USER" -o '%.18i %.28j %.12T %.10M %.6C %.6D %R'
scontrol show job JOBID
sacct -j JOBID --format=JobID,JobName,State,ExitCode,Elapsed,AllocCPUS,AllocTRES,MaxRSS,NodeList
sstat --helpformat
sstat -j JOBID.batch --format=JobID,MaxRSS,AveRSS,MaxVMSize,AveCPU,MaxDiskRead,MaxDiskWrite
```

`Elapsed` 不一定是 `sstat` 的有效字段，应从 `sacct` 或 `squeue` 获取。`.batch` 统计可能不覆盖所有 MPI rank；缺失统计值不要当作 0。

## 应用验收

Slurm 退出成功只表示进程退出码正常。还要检查：输入清单、预期文件数、时间范围、缺失时次、数值有限性、日志中的 `FATAL`/MPI 异常，以及应用自己的质量门禁。科学结果不能用人工创建的 `SUCCESS` 标记代替验证。
