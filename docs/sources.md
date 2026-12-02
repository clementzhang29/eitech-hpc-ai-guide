# 来源与适用范围

核对日期：2026-12-02。以下为官方文档核查，不是三款客户端端到端实测。

| 来源 | 采用的事实 |
|---|---|
| [Codex Skills](https://developers.openai.com/codex/skills/) | SKILL.md；项目/个人 `.agents/skills`；显式调用与变更发现 |
| [Claude Code Skills](https://code.claude.com/docs/en/skills) | `.claude/skills`、`~/.claude/skills` 与 `/技能名` |
| [腾讯 CodeBuddy IDE Skills](https://www.codebuddy.ai/docs/ide/Features/Skills) | IDE `.codebuddy/skills` 与导入界面，不能证明所有 WorkBuddy 客户端通用 |
| 用户提供 ZIP | 2026-11-21 技能说明、查询脚本和作业模板，3 个文件 |
| 历史 PyTorch 实测 | 2026-11-26 CPU/A100 通过，不代表当前资源可用 |

WorkBuddy 专属技能路径、ZIP 兼容性及 Claude 网页技能入口未完成实测确认。使用指南给出文件夹/文档读取替代方式，并明确执行权限前提。旧教程 `~/.codex/skills` 保留其历史背景，新安装采用本次官方说明。
