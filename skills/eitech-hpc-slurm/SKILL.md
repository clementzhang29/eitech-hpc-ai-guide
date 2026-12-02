---
name: eitech-hpc-slurm
description: 操作东方理工超算平台 hpc.eitech.edu.cn：SSH登录、查询CPU/GPU与内存资源、按程序并行能力选择Slurm任务配置、提交依赖链、监控排错及文件传输。适用于该平台的通用计算任务，不自动启动气象或大模型任务。
---

# 东方理工超算平台操作

这是面向AI的执行技能。平台信息核对来源为本地历史脚本，整理于2026-11-21；账号权限、分区、节点、资源与任务状态必须在操作时重新查询。本文件单独提供给其他AI即可使用；随包脚本是便利工具，不是必需依赖。

归档于 2026-12-01。以下运行随包脚本的相对路径以本技能目录为工作目录。GitHub 项目级补充说明在仓库根目录 `references/`，尤其是 `scheduling.md` 的 2026-11-26 GPU 历史配置；独立安装本技能时不依赖这些补充文档。历史状态不等于实时授权。

2026-12-02 增强发布包额外提供随包 `references/knowledge-base/`：连接看 `connection.md`，资源调度看 `scheduling.md`，安装环境看 `environment.md`，传输看 `file-transfer.md`，排错看 `troubleshooting.md`。`clients.md`、`prompts.md` 和 `glossary.md` 分别说明 AI 客户端、示例指令与术语；PyTorch 在 `references/pytorch/`。仅在文件存在且与任务相关时读取；仓库技能源中这些资料仍统一存放在项目根目录，构建时才加入增强包。知识读取不改变模型权重，不授予连接或计算权限。

## 1. 连接与权限

| 项目 | 值 |
|---|---|
| 网页 | `https://hpc.eitech.edu.cn/` |
| SSH/SFTP主机 | `hpcssh.eitech.edu.cn` |
| SSH端口 | `6777` |
| 用户名 | `a1158716120` |
| 历史共享存储根目录 | `/user-storage/01232459hvldc` |
| 历史气象工程（仅在用户指定时使用） | `/user-storage/01232459hvldc/weather-sim` |

```bash
ssh -p 6777 a1158716120@hpcssh.eitech.edu.cn
```

使用所有者交互输入密码或已授权SSH密钥/agent。不把密码、私钥或API密钥写入技能、脚本、日志、命令参数或提示词。网页单点登录不等于SSH已登录；首次连接核对管理员提供的主机指纹，不禁用host-key检查。无法认证时报告确切错误，不猜测密码。

登录节点仅做轻量文件管理、调度提交和状态查询。模型计算、编译、批量输入解析、大规模后处理和压缩通过Slurm；文件传输遵循平台传输节点政策。不要直接SSH到未获分配的计算节点运行程序。

用户要求查询时只读操作；要求提交/重启/暂停时，在已授权任务范围内执行，不重复索要相同授权。技能本身不授权提交收费任务、取消别的作业、清理数据或公开服务端口。暂停服务通常意味着取消其准确Slurm作业以释放资源，不关闭共享服务器。取消前核对JobID、所属用户、名称与工作目录；不要使用全账号取消替代精确目标。训练任务先判断是否有可用检查点，取消不会自动保存进度。

## 2. 获取实时状态

先确认时间、主机、身份、工作目录、分区和授权，再看队列。随包 `scripts/inspect_cluster.sh` 可通过下式只读运行，也可直接用下面命令：

```bash
ssh -p 6777 a1158716120@hpcssh.eitech.edu.cn 'bash -s' < scripts/inspect_cluster.sh
```

```bash
source /etc/profile
date '+%Y-%m-%dT%H:%M:%S%z'
hostname
id -un
sinfo -N -o '%N %P %t %C %m %e %G'
scontrol show nodes -o
scontrol show partition -o
squeue -u a1158716120 -o '%.18i %.28j %.12T %.10M %.6C %.6D %R'
sacctmgr show assoc where user=a1158716120 format=User,Account,Partition,QOS
df -h /user-storage/01232459hvldc
quota -s
```

权限受限或命令不可用时如实记录，不把未知值填成0。`%C`是已分配/空闲/其他/总CPU；`%m`是配置内存，`%e`是节点上报空闲内存，通常以MB计且可能滞后；`%G`是GPU配置，不是空闲GPU数。节点可在多个分区中重复出现，汇总时按NodeName去重。

`CPUAlloc`、`AllocMem`、`AllocTRES`是调度分配，不能冒充实时利用率。根据`CfgTRES`减`AllocTRES`估计可申请GPU，并核对类型、分区、GRES绑定及作业限制。物理内存以作业内`free -h`等补充；GPU利用率/显存以自己GPU作业内`nvidia-smi`补充，申请前无需为探测自动占用GPU。

整个文件系统df剩余空间不代表个人/项目配额充足。出现quota错误先核实配额，不能擅自删旧结果。

## 3. 按程序能力分配任务

先识别任务形态，再选择资源，不以空闲资源越多越好为目标：

| 任务类型 | 分配方式 |
|---|---|
| 串行/多线程程序 | 1节点、1 task；`cpus-per-task`对应真实线程能力 |
| 单节点MPI | 1节点、多个task；纯MPI通常`cpus-per-task=1`，rank数匹配程序分解 |
| MPI+线程 | task数为MPI rank数，每task CPU数为线程数，控制线程库防止过量创建 |
| 经验证的跨节点MPI | 多节点、每节点rank明确；统一MPI ABI、PMI/PMIx与网络，先短试验 |
| 多个独立周期/样本 | Slurm array或独立作业，使用`%并发上限`控制负载，每个worker独立输出 |
| GPU推理/训练 | 确认CUDA/框架、模型显存需求、支持的GPU并行方式，再申请GPU |

### 资源选择规则

1. 只考虑用户可用的partition/account/qos组合，检查分区时限、账号CPU/GPU上限和节点限制。DRAIN/DRAINED/DOWN/维护节点排除；MIXED只考虑剩余可调度资源。
2. 根据既往峰值、短试验或程序需求给出CPU、内存、GPU和墙钟时限。没有内存证据时先小规模试验，不凭空宣称“足够”。内存申请可结合历史同类峰值留余量，但先核对记账是否覆盖所有rank。
3. 普通任务优先让调度器选节点；用户指定节点或运行环境有约束时才加`--nodelist`。可调度资源是瞬时快照，不保证立即启动。
4. 用户此前要求不占满192核；沿用保留余量的偏好，但不固定所有作业为80或160核。根据实时空闲核数、内存与规模提出适配组合。
5. 单节点内存不能跨节点任意共享；`--mem`通常是每节点申请，`--mem-per-cpu`是每个分配CPU申请，二者不要同时使用。GPU显存与主机内存独立估算。
6. CPU任务不申请GPU。显存不足时先评估批量/上下文、精度、量化或经验证的分片，不自动扩到全部GPU。
7. 原有bwrap/rootfs程序若使用`--mca plm isolated --mca ras '^slurm' --mca btl self,vader`，只支持当前单节点启动方式。不能只改`-N`多节点运行；可先采用不同节点各运行一个独立任务。
8. 给出拟选配置和理由：节点数、总rank、每rank线程、每节点内存、GPU类型/数量、时限、输入/输出目录；再按已有授权提交。

### 历史配置仅供查询线索

| 历史用途 | Partition | Account | QOS |
|---|---|---|---|
| 普通CPU | `CPU_fcp1` | `prj_149_2` | `qos_prj_149_2` |
| 13号CPU | `node13_fcp1` | `prj_149_3` | `qos_prj_149_3` |

旧节点名包括`IDT-C-INTEL6966P-202512-111-13`、`...-18`、`...-19`。旧项目账号`prj_63_2`不作为默认。GPU节点曾配置A100，但当前GPU分区、account/qos、GPU类型拼写和授权未确认；从实时信息读取，不猜测。

## 4. 环境准备

```bash
source /etc/profile
type module
module list
module avail
command -v python python3 mpirun srun nvidia-smi
```

如需`module load`，必须使用已查到的模块名称和版本。优先复用项目已验证的用户环境；不要为找到python而索要sudo/root密码或修改系统环境。创建新环境放独立用户目录，安装/编译由Slurm或平台规定的构建环境运行。避免把宿主MPI模块随意混入容器内MPI运行库；`srun --mpi=list`可查看插件，但插件存在不证明程序已兼容。

## 5. 提交模式与依赖链

每次运行保留独立run目录、脚本、配置、输入清单、日志与作业号。先`bash -n`，有条件可用`sbatch --test-only`检查请求；后者不保留资源、不保证届时能运行。创建日志目录后再提交（Slurm不会自动创建其父目录）。

以下是单进程多线程任务的可调整模板，命令路径由任务实际确定。包内提供相同模板 `assets/single-process.sbatch`：

```bash
#!/usr/bin/env bash
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=01:00:00
source /etc/profile
set -euo pipefail
: "${SLURM_JOB_ID:?Submit this script through sbatch}"
export OMP_NUM_THREADS="${SLURM_CPUS_PER_TASK:-1}"
export MKL_NUM_THREADS="$OMP_NUM_THREADS"
export OPENBLAS_NUM_THREADS="$OMP_NUM_THREADS"
if (( $# == 0 )); then printf 'Missing executable and arguments\n' >&2; exit 2; fi
exec "$@"
```

模板用`exec`运行单个进程，**不是MPI启动器**。MPI任务使用项目经验证的`srun`或`mpirun`方式；避免在每个MPI rank再派生一组MPI任务。

以下变量须在SSH会话中设为已确认值；未设置时命令拒绝执行。不要在bash双引号变量里拼接包含密码的指令：

```bash
: "${RUN_DIR:?Set absolute run directory}"
: "${PARTITION:?Set verified partition}"
: "${ACCOUNT:?Set verified account}"
: "${QOS:?Set verified qos}"
: "${SBATCH_FILE:?Set absolute batch script path}"
: "${PROGRAM:?Set executable path}"
mkdir -p "$RUN_DIR/logs"
bash -n "$SBATCH_FILE"
JOB=$(sbatch --parsable --partition="$PARTITION" --account="$ACCOUNT" --qos="$QOS" \
  --chdir="$RUN_DIR" --output="$RUN_DIR/logs/%x-%j.out" \
  --error="$RUN_DIR/logs/%x-%j.err" "$SBATCH_FILE" "$PROGRAM")
JOB=${JOB%%;*}
[[ "$JOB" =~ ^[0-9]+$ ]] || exit 1
printf '%s\n' "$JOB"
```

有参数时在`"$PROGRAM"`后添加逐项引号参数。GPU任务在上述单进程模式中按已核实配置加入`--gres=gpu:实际类型:数量`或平台支持的GPU选项；不要填写猜测的GPU类型名。长服务设置合理时限、鉴权和访问隧道，公网暴露需单独授权。

多阶段作业使用 `--dependency=afterok:已确认上游作业号 --kill-on-invalid-dep=yes`。上游失败不允许用`afterany`绕过数据/科学验收。重投上游后，下游仍指向旧ID，需要创建新依赖链。提交命令超时但结果未知时先查队列和作业记录，禁止盲目重发；通过独立目录、提交锁与清单防重复。

对于可独立分片的任务可使用`--array=0-9%2`示例；分片数量和并发上限按真实数据确定。各分片单独命名日志/输出，最终汇集核对完整性和哈希后再放行下游。

## 6. 监控、失败与结束

把12345替换为实际JobID：

```bash
scontrol show job 12345
squeue -j 12345 -o '%.18i %.28j %.12T %.10M %.6C %.6D %R'
sacct -j 12345 --format=JobID,JobName,State,ExitCode,Elapsed,AllocCPUS,AllocTRES,MaxRSS,NodeList
sstat --helpformat
sstat -j 12345.batch --format=JobID,MaxRSS,AveRSS,MaxVMSize,AveCPU,MaxDiskRead,MaxDiskWrite
```

历史作业用明确的`sacct -S YYYY-MM-DD`限定起始查询日期。会计数据过保存期或权限不足时，空结果不是未运行的证明。`Elapsed`曾被平台sstat拒绝，应从sacct/squeue取。`.batch`统计可能不覆盖全部步骤/rank，必要时查询实际步骤；缺失统计值不要填0或据此决定内存申请。

| 状态/原因 | 下一步 |
|---|---|
| PENDING(Resources/Priority) | 核查资源、优先级、账号限制，不重复提交同任务 |
| Dependency | 核查正确上游，正常等待 |
| DependencyNeverSatisfied | 上游失败/取消，先排错再建新链 |
| RUNNING | 用程序日志里的模拟时间、epoch或已完成分片衡量进度；墙钟时间不等于进度 |
| COMPLETED 0:0 | 进程退出正常；继续做应用输出验收 |
| FAILED | 先读stderr、退出码和应用日志，定位环境/输入/数值/验收阶段 |
| OUT_OF_MEMORY | 确认步骤和内存峰值；适配内存/并行策略后独立重试 |
| TIMEOUT | 判断检查点与恢复支持，再调整时限，不能假装续跑功能存在 |
| DRAIN/DOWN节点 | 查Reason，报告管理员；不更改节点状态 |

失败修复保留原日志、输入与配置。每次重试应解决已证实原因；同一错误无新证据不要循环占资源。改变核数也可能改变浮点/分块路径，必须验证输出。

运行结果有两层：Slurm退出状态与应用验收。只有输入、预期输出、时间/样本覆盖和质量检查通过才能声明完成。不得人工生成通过标志或修改原始值掩盖失败。科学任务的输出通过不等于独立观测精度通过。

当用户要求释放GPU，仅取消其明确指向的GPU服务/排队任务并复查该任务GPU分配释放；CPU任务保留，其他用户任务不动。`scontrol suspend`通常不能保证资源释放，不应当成省费关机；`scancel JOBID`也不保证应用保存检查点。已提交sbatch不依赖用户电脑持续开机，关闭SSH不等于结束作业。

## 7. 文件传输与交付

在本机用 `scp -P 6777`、`sftp -P 6777`；`ssh`则为小写`-p`。断点续传可使用：

```bash
rsync -av --partial --progress -e 'ssh -p 6777' \
  a1158716120@hpcssh.eitech.edu.cn:/user-storage/01232459hvldc/已核实远程目录/ \
  ./local-results/
```

先用`--dry-run`核对方向、尾斜杠和目标。源路径必须存在于执行rsync的那台机器；不能在本机填写另一台服务器的本地路径而期待自动远程读取。不默认使用`--delete`。按来源/大小/SHA256核对后传完整性标记；文件系统挂载不等于S3桶，无需为提交任务先建桶。

完成时给用户：检查时间、节点分配表、JobID、运行/排队/失败原因、日志与输出路径、应用验收状态和下一步阻塞项。把实时事实、历史记录、推断与未知分开。用户要求持续监控时使用所在AI产品提供的后台调度机制；没有该能力则明确不能保证关机后继续轮询，不伪称已设置监控。
