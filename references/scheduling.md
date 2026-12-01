# CPU/GPU 分配与作业提交

## 资源含义

`--nodes` 是节点数，`--ntasks` 是进程/rank 数，`--cpus-per-task` 是每个 task 的 CPU 数。单进程 Python 程序应为 1 task，多申请 task 不会自动并行。纯 MPI 通常每个 rank 使用 1 核；混合模式还需设置线程数。GPU 程序需要显式分配 GPU，并将模型和数据移到 CUDA 设备。

`sinfo` 的 `%C` 表示已分配/空闲/其他/总 CPU，不是实际 CPU 百分比。`%G` 显示 GPU 总配置；空闲 GPU 应结合 `scontrol show nodes -o` 的 `CfgTRES`、`AllocTRES` 与分区规则判断。不要在未获得 GPU 分配时直接登录 GPU 节点测试。

## 历史配置（2026-11-26 核对，使用前重查）

| 用途 | Partition | Account | QOS | 额外资源 |
|---|---|---|---|---|
| 普通 CPU | CPU_fcp1 | prj_149_2 | qos_prj_149_2 | 按实际程序设核数 |
| 13 号 CPU | node13_fcp1 | prj_149_3 | qos_prj_149_3 | 不默认占满节点 |
| GPU | GPU_fcp1 | prj_149_1 | qos_prj_149_1 | 测试使用 `--gres=gpu:A100:1` |

这些账户属于历史用户授权，不代表其他学校用户具有相同权限。13 号节点当时为 192 CPU；具体 CPU 拓扑与可调度核数需要现场核实。单节点整机内存不能通过增加另一节点“相加”供一个进程使用。

## 提交示例

在超算上进入仓库，核查上述历史参数目前仍有效后，设置自己的运行目录和程序：

```bash
RUN_DIR=/你的共享目录/runs/唯一实验名
mkdir -p "$RUN_DIR/logs"
bash -n templates/single-process.sbatch
sbatch --parsable --partition=node13_fcp1 --account=prj_149_3 --qos=qos_prj_149_3 \
  --chdir="$RUN_DIR" --output="$RUN_DIR/logs/%x-%j.out" --error="$RUN_DIR/logs/%x-%j.err" \
  templates/single-process.sbatch /绝对路径/python /绝对路径/program.py
```

模板默认 4 CPU、16GB 主机内存、1 小时，按真实需求修改或用 sbatch 参数覆盖。`#SBATCH` 行不展开 shell 变量；变量应通过命令行传给 `sbatch`。日志父目录必须在提交前创建。

## 依赖与数组

```bash
sbatch --dependency=afterok:已确认上游作业号 --kill-on-invalid-dep=yes 验收脚本.sbatch
sbatch --array=0-9%2 --output='logs/%A_%a.out' --error='logs/%A_%a.err' 分片脚本.sbatch
```

数组示例仅适用于脚本已实现 `SLURM_ARRAY_TASK_ID` 到独立输入/输出的映射；否则会重复计算并相互覆盖。必须先创建 logs。10 个分片、最多 2 个同时运行不是固定推荐配置。

## MPI 与容器

Slurm 是调度器，不是容器。容器能否工作取决于节点软件、共享文件系统、MPI ABI、PMI/PMIx、通信和安全政策。历史 WRF 的 bwrap/rootfs 使用 `plm isolated` 和 `self,vader` 单节点方式，不能只改 `-N` 就跨节点。

若无经过验证的多节点 MPI 环境，优先把独立实验/起报周期分配给不同节点。单个模型跨节点前应由管理员提供可用运行环境或原生编译，并先做小规模通信及数值一致性测试。不是所有 CPU 代码都能通过申请 GPU 自动加速。

## 停止与恢复

先 `scontrol show job JOBID` 核实用户、名称、目录，再对已授权目标执行 `scancel JOBID`。不要全账号批量取消。`scontrol suspend` 不等于释放 GPU；恢复训练依赖应用保存的 checkpoint，并非调度器自动续算。
