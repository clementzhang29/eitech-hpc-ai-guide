# PyTorch GPU 环境

超算用户空间中已验证的独立环境（不修改气象或 Qwen 环境）：

```text
/user-storage/01232459hvldc/software/envs/pytorch-2.9.1-cu126
```

版本：Python 3.10.20、PyTorch 2.9.1+cu126、NumPy 2.2.6。验收作业 CPU `59330`、A100 GPU `59331` 均为 `COMPLETED 0:0`，矩阵运算、NumPy roundtrip、有限梯度和优化器收敛检查通过。A100 测试结束后资源已释放。

```bash
source /user-storage/01232459hvldc/software/envs/pytorch-2.9.1-cu126/bin/activate
sbatch /user-storage/01232459hvldc/software/pytorch_setup_20261126/slurm_gpu.sh /absolute/path/train.py
```

GPU 显存和主机内存是独立资源。程序需要显式使用 `cuda`，并通过 Slurm 申请 GPU。测试脚本在本目录 `smoke_test.py`；使用细节见 [使用说明](使用说明.md)。原始安装日志及测试 JSON 留在超算安装目录，不上传仓库。

以上路径是历史用户安装，不是学校统一软件模块。脚本在提交前必须重新核对账户/分区权限。`smoke_test.py cpu /绝对路径/cpu.json` 或 `smoke_test.py cuda /绝对路径/gpu.json` 也必须在 Slurm 分配内执行。
