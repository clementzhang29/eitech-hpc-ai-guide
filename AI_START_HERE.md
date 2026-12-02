# 给 AI 助手的入口说明

当用户要求“连接学校超算、查资源、提交任务、安装环境、查看作业或传输结果”时，先读取本文件，再读取 `skills/eitech-hpc-slurm/SKILL.md` 的相关章节。

首次使用请看 `docs/clients.md` 和 `docs/prompts.md`，知识入口为 `KNOWLEDGE_BASE.md`。先列出实际读到的文件和执行权限；“加载技能”不是永久训练模型，没有 SSH/网络/账号时不能声称已操作服务器。下载入口及校验在 `docs/download-and-install.md`。

## 固定执行原则

1. 先确认当前时间、SSH 主机、用户名、工作目录和授权的 account/partition/QOS。
2. 先只读查询资源与现有作业，不凭历史快照假定资源可用。
3. 计算、安装、编译和大规模后处理通过 `sbatch`/`srun`，不要在登录节点直接运行。
4. 提交前运行 `bash -n`，建立日志目录，保存脚本、配置、输入清单和 JobID。
5. 提交响应不确定时先查 `squeue`/`sacct`，不能盲目重复提交。
6. 依赖链使用 `afterok`；上游失败时先排错，不用 `afterany` 强行放行。
7. 只有 Slurm 成功且应用输出验收通过，才报告任务完成。
8. 用户电脑关机或 SSH 断开不影响已经提交的 Slurm 作业；但 AI 不能虚构“持续监控”已经设置。

## 最小操作流

```bash
ssh -p 6777 USER@hpcssh.eitech.edu.cn
source /etc/profile
bash /path/to/inspect_cluster.sh
mkdir -p "$RUN_DIR/logs"
bash -n job.sbatch
sbatch --parsable --partition=已核实分区 --account=已核实账户 --qos=已核实QOS job.sbatch
squeue -j JOBID
sacct -j JOBID --format=JobID,State,ExitCode,Elapsed,AllocCPUS,MaxRSS,NodeList
```

## 文件分工

| 文件 | 用途 |
|---|---|
| `skills/eitech-hpc-slurm/SKILL.md` | AI 完整操作技能和安全边界 |
| `scripts/inspect_cluster.sh` | 只读查询节点、分区、作业、账户和存储 |
| `templates/single-process.sbatch` | 单进程/多线程作业模板 |
| `pytorch/README.md` | 已验证的 PyTorch 环境和 GPU 提交方式 |
| `pytorch/slurm_gpu.sh` | 1 张 GPU 的 PyTorch 作业模板 |
| `references/troubleshooting.md` | 常见状态、失败原因与处理原则 |
| `references/file-transfer.md` | scp/rsync/sftp 的安全用法 |

## 不应做的事

不要把密码写在脚本或仓库；不要 SSH 到未分配的计算节点；不要把 `df` 的全局剩余空间当成个人配额；不要把 `COMPLETED` 当成科学结果正确；不要用手工标志文件掩盖失败；不要为了“充分利用”而默认申请整节点。
