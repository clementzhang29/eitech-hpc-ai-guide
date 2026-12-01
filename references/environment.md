# Python、模块与安装技巧

```bash
source /etc/profile
type module
module list
module avail
command -v python python3
python3 --version
```

只加载 `module avail` 中存在且与程序兼容的版本，不猜 `module load pytorch`。`source /etc/profile` 可以初始化系统环境，但不会自动提供你所需的 Python 包。无需修改系统 Python，也不应索要 root 密码。

1. 检查项目已有可用解释器和框架版本。
2. 新依赖放独立 venv/conda 环境，避免破坏 WRF/Qwen 原环境。
3. 创建/安装和实际测试通过 Slurm，安装作业优先 CPU；仅 GPU 验收短时间申请一张卡。
4. 使用可信安装源；官方源超时可按学校政策使用可信镜像或传入离线 wheel，核对官方 SHA256。
5. 运行 `python -m pip check`，保存 `pip freeze`，执行真实张量计算、梯度、CPU/GPU 对照测试。

PyTorch 的 CUDA wheel 提供用户态运行库，但 GPU 节点驱动仍需兼容；通常无需额外混入其他 CUDA module。不要把系统 `nvidia-smi` 显示的最高 CUDA 支持版本误当成 torch 实际编译版本，应检查 `torch.version.cuda`。

安装参考见 [PyTorch](../pytorch/README.md)。该 venv 复用气象项目的 Python 解释器，依赖包隔离，但不能删除基础解释器目录。若要完全独立迁移，重新创建 Python 环境，不直接移动 venv 文件夹。
