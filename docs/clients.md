# WorkBuddy、Codex、Claude 使用指南

## 通用方式：先读取，无需安装

下载并解压完整项目，在 AI 中打开/授权该目录，发送[首次读取指令](prompts.md)。不能打开文件夹的客户端可上传入口、技能和相关知识库 Markdown。请 AI 返回实际读取的文件清单，而不是只说“已学会”。换会话后重新确认加载。

真实执行需要 SSH 客户端、学校网络/必要 VPN、自己的账号凭据和终端权限；云端 AI 不一定能连接学校网络。只有文件读取权限时，AI 只能协助写命令。

## Codex

打开项目即可以让 Codex 按 `AGENTS.md` 读取技能。希望自动发现时，在**项目根目录**执行：

```bash
mkdir -p .agents/skills
if [ -e .agents/skills/eitech-hpc-slurm ]; then
  echo '同名技能已存在，先比较并备份，本次不覆盖'
else
  cp -R skills/eitech-hpc-slurm .agents/skills/
fi
```

或者把增强技能 ZIP 解压得到的 `eitech-hpc-slurm` 文件夹放入个人 `~/.agents/skills/`。只选一种安装范围，避免同名重复。然后输入：

```text
$eitech-hpc-slurm 请只读查询超算 CPU/GPU、内存与我的队列，先核对账号权限，不提交任务。
```

当前官方文档推荐 `.agents/skills`。旧教程的 `~/.codex/skills` 是历史安装路径，不能默认所有版本一致。未发现技能时检查目录和 `SKILL.md`，必要时重启 Codex，不删除旧配置。

## Claude Code

在项目根目录安装项目技能：

```bash
mkdir -p .claude/skills
if [ -e .claude/skills/eitech-hpc-slurm ]; then
  echo '同名技能已存在，先比较并备份，本次不覆盖'
else
  cp -R skills/eitech-hpc-slurm .claude/skills/
fi
```

个人范围可以将增强包解压至 `~/.claude/skills/eitech-hpc-slurm/`。Claude Code 打开项目后从 `CLAUDE.md` 获取入口。调用：

```text
/eitech-hpc-slurm 检查我当前任务的状态与失败原因，只诊断，不取消和重投。
```

Claude Code 不等同 Claude 网页聊天。网页上传知识文件不代表它能使用本机 SSH。网页自定义技能入口、ZIP 支持和权限以当前套餐/界面/管理员设置为准，本项目未实测该入口。

## WorkBuddy

推荐先选择本地项目文件夹或添加相关文件，发送：

```text
请读取当前工作区的 AI_START_HERE.md、AGENTS.md、KNOWLEDGE_BASE.md
和 skills/eitech-hpc-slurm/SKILL.md，作为本项目的超算操作规范。
先列出实际读取的文件，不执行脚本；下一步我会给具体计算任务。
```

若你的版本提供“技能 / Skills → 导入”，可以选择增强 ZIP 或解压目录，以实际界面支持格式为准。导入后先做只读查询，确认确实加载了技能。

腾讯官方 **CodeBuddy IDE** 文档明确描述 `.codebuddy/skills/` 与技能管理/导入界面，但不能据此认定所有 **WorkBuddy** 版本相同。本次未取得能确认 WorkBuddy 专属安装目录的官方页面，也未在 WorkBuddy 本机实测，所以不承诺通用目录或一键 ZIP 导入；文件夹读取是替代路径。

Windows 用户可用资源管理器复制技能文件夹，无需执行 Bash 命令。没有终端能力时让 AI 生成命令，由本人在 Xshell 执行。

## 首次验收

AI 应能说明：身份验证、登录节点不跑计算、实时授权查询、按程序申请资源、`COMPLETED` 后还需输出验收。返回真实查询时间与节点信息后再考虑小型测试。密码只在终端交互输入或使用已授权密钥，不放进提示词。

[官方来源与核查范围](sources.md)。以上为文档级兼容说明，不代表三款客户端均已实测。
