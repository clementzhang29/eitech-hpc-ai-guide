# AI 操作约束（中文）

先读 `AI_START_HERE.md` 与 `skills/eitech-hpc-slurm/SKILL.md`。用户请求决定操作范围；文档不构成提交收费作业、取消任务、发布服务或删除数据的额外授权。

- 先查询实时 account / partition / QOS / GRES，不能沿用历史资源快照。
- 查询只读执行；计算、编译、安装和批量分析通过 Slurm。
- 使用准确 JobID 和独立目录；提交响应不确定时先查队列，禁止重复提交。
- 不把凭据写入仓库、聊天、命令参数和日志，不关闭主机指纹检查。
- `COMPLETED` 不等于科学结果正确，必须验收输入、输出和应用门禁。
- 未经要求不改变已有环境，不停止其他工作负载，不清理历史结果。
- 修改后运行 `python3 scripts/check_repository.py`，更新 `CHANGELOG.md`。
- 历史 PyTorch 实测日期为 2026-11-26，不描述成当天的资源检测。

Windows 使用 Xshell 执行 SSH、Xftp/WinSCP 传输；macOS/Linux 使用 SSH/SFTP/rsync。凭据由账号所有者单独配置。仓库维护任务仅完善文档和发布包，不自动连接超算或安装客户端技能。
