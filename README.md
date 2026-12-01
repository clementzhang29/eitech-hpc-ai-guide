# 东方理工超算中心使用参考

这是一个面向 AI 助手、科研人员和工程人员的可执行参考项目，用于连接和使用东方理工超算平台（HPC）。内容覆盖 SSH 登录、实时资源查询、Slurm 作业提交、CPU/GPU 资源选择、环境安装、依赖作业、监控排错、文件传输，以及已验证的 PyTorch 用户环境。

## 从哪里开始

1. 先阅读 [`AI_START_HERE.md`](AI_START_HERE.md)。
2. 需要完整操作规则时阅读 [`skills/eitech-hpc-slurm/SKILL.md`](skills/eitech-hpc-slurm/SKILL.md)。
3. 查询集群时运行 [`scripts/inspect_cluster.sh`](scripts/inspect_cluster.sh)。
4. 提交普通单进程任务使用 [`templates/single-process.sbatch`](templates/single-process.sbatch)。
5. 使用 PyTorch 时阅读 [`pytorch/README.md`](pytorch/README.md)。

连接技巧：[SSH/Xshell/隧道](references/connection.md) · [资源分配与提交](references/scheduling.md) · [Python/模块安装](references/environment.md) · [文件传输](references/file-transfer.md) · [排错](references/troubleshooting.md) · [变更记录](CHANGELOG.md)。

## 安装给 AI 使用的 Skill

克隆仓库后，将整个 `skills/eitech-hpc-slurm` 文件夹复制到 AI 工具的技能目录（Codex 通常是 `~/.codex/skills/`）。如果目标已存在，先比较并备份，再合并；不要直接覆盖已有改动。其他 AI 不支持技能安装时，直接让它读取 `AI_START_HERE.md` 和 `SKILL.md` 即可。

私有仓库需先授予所用 AI 工具 GitHub 读取权限，或在本机克隆；仅给链接不代表 AI 能访问。

## 重要安全规则

- 仓库不保存密码、SSH 私钥、API Key、Cookie、令牌、原始业务数据或模型权重。
- SSH 密码由使用者在终端交互输入，优先使用受保护的 SSH key/agent。
- 登录节点只做轻量查询、文件管理和提交；实际计算、编译和批处理必须通过 Slurm。
- 分区、账户、QOS、节点状态和配额都是动态信息，必须在提交前重新查询；仓库中的历史值只是线索。
- 不取消其他用户任务，不改变节点的维护状态，不用 `--delete` 进行未经核对的同步。

## 平台入口

- Web：<https://hpc.eitech.edu.cn/>
- SSH：`hpcssh.eitech.edu.cn:6777`
- 账号名、账户和项目目录在不同用户/项目间不同；本项目中的示例值必须以当前授权为准。

## 许可与来源

操作规范整理自本项目的实际超算使用记录和平台公开/授权信息。脚本按原样提供，提交前请检查 `#SBATCH` 参数和路径。
