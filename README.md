# 东方理工超算 AI 使用指南与技能知识库

**让师生通过自然语言，在 AI 协助下规范使用学校 CPU/GPU 算力。**

面向科研与工程团队，适用于 WorkBuddy、Codex、Claude Code 及能读取文件的其他 AI 助手。涵盖连接、资源分配、任务提交、环境安装、排错和文件导出。本项目为使用者整理的参考，非学校官方平台，不授予超算访问权限。

## 立即下载

| 下载入口 | 内容 | 使用场景 |
|---|---|---|
| [完整项目与知识库 ZIP](downloads/eitech-hpc-project-v1.1.0.zip) | 中文指南、提示词、技能、知识库、模板、检查工具与记录 | **首次使用推荐**，解压后在 AI 中打开整个项目 |
| [Skill＋知识库 ZIP](downloads/eitech-hpc-skill-v1.1.0.zip) | 技能入口、脚本、模板、连接/调度/环境/排错及 PyTorch 知识 | 导入已有 AI 工作区 |
| [用户提供的原始 Skill ZIP](downloads/eitech-hpc-slurm-original-20261121.zip) | 原始 3 文件技能包，字节保持不变 | 来源归档、历史核对 |

登录 GitHub 后打开 ZIP，再点击 **Download raw file / 下载原始文件**。仓库保持私有，未获授权的人员和 AI 无法直接读取。[下载与校验](docs/download-and-install.md) · [SHA256](downloads/SHA256SUMS.txt) · [包内清单](downloads/package-manifest.json)。

## 给 AI 的第一句话

解压完整项目，在 AI 中打开/授权该文件夹，发送：

```text
请读取此项目的 AI_START_HERE.md、AGENTS.md、KNOWLEDGE_BASE.md
和 skills/eitech-hpc-slurm/SKILL.md，按需查阅 references/。
先列出实际读取的文件、平台连接方法、所需权限和安全限制。
确认能读取后，仅检查我的 SSH 连接和当前 CPU/GPU、内存、队列与账户权限。
不要提交、取消或修改任务。密码和私钥不要写入聊天或文件。
没有终端或网络权限时给出可执行命令，不要假装已连接。
```

这里的“学会”是让 AI 读取并遵循技能，不是训练模型权重，也不保证新会话自动记住。真实执行还需要终端、网络、学校账号和明确授权。

## 在常用 AI 工具中使用

| 工具 | 最简单方式 | 安装与边界 |
|---|---|---|
| WorkBuddy | 打开完整项目文件夹，发送上述读取指令 | 若当前版本支持技能导入，可尝试增强包；未实测其专属导入入口和目录 |
| Codex | 打开项目，通过 AGENTS.md 读取规范 | 当前官方推荐 `.agents/skills/` 或 `~/.agents/skills/`；用 `$eitech-hpc-slurm` 调用 |
| Claude Code | 打开项目，通过 CLAUDE.md 读取入口 | `.claude/skills/` 或 `~/.claude/skills/`；用 `/eitech-hpc-slurm` 调用 |
| Claude 网页聊天 | 上传解压后的相关 Markdown，辅助编写命令 | 能读文件不等于能访问本机 SSH；技能导入受产品版本和权限影响 |

[逐步安装指南](docs/clients.md) · [可复制的 AI 指令](docs/prompts.md) · [中英术语对照](docs/glossary.md)。

## 这个项目有什么意义

| 常见困难 | 解决办法 | 预期价值 |
|---|---|---|
| 超算经验只在少数人手里 | 中文知识库、技能和提示词 | 降低首次成功提交的门槛 |
| 不会选择 CPU/GPU 与核数 | 先查实时授权，再匹配程序并行能力 | 减少过量申请与排队阻塞 |
| 环境不兼容、脚本反复失败 | 隔离环境、小规模测试、输入门禁 | 减少无效核时/GPU 时 |
| 批量实验只能串行等待 | 独立实验、数组作业和并发上限 | 提升配额范围内的有效吞吐量 |
| 结果难以复现和验收 | 保存脚本、JobID、日志与输出验收 | 提高可追溯性 |

**提高学校算力利用率，不等于占满所有节点。** 不抢占他人资源、不绕过调度、不制造无意义负载。合理申请、避免失败重跑、及时结束空闲服务才有价值。本项目尚未进行校级对照评估，不承诺提升百分比。[推广方案与评价指标](docs/value-and-adoption.md)。

## 中文知识库导航

- [知识库目录](KNOWLEDGE_BASE.md) · [AI 入口](AI_START_HERE.md) · [操作约束](AGENTS.md) · [完整 Skill](skills/eitech-hpc-slurm/SKILL.md)。
- [SSH/Xshell/隧道](references/connection.md) · [CPU/GPU/MPI/数组作业](references/scheduling.md)。
- [Python/module/环境](references/environment.md) · [PyTorch](pytorch/README.md)。
- [传输](references/file-transfer.md) · [排错](references/troubleshooting.md) · [变更记录](CHANGELOG.md)。
- [来源与客户端核查范围](docs/sources.md) · [安全规范](SECURITY.md)。

## 使用前提

使用学校分配给自己的账号与配额，不共用历史示例账号。历史账户、路径和验收记录必须现场复核。仓库及下载包不保存密码、私钥、API Key、业务数据或模型权重。

当前保留私有权限；全校公开推广前须去标识化并经平台政策审核。安装技能不是获得资源权限。发布包通过 `python3 scripts/build_packages.py` 生成，运行 `python3 scripts/check_repository.py` 校验；两者不提交超算作业。
