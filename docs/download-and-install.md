# 下载、校验、安装与更新

## 下载

首次推荐[完整项目](../downloads/eitech-hpc-project-v1.1.0.zip)，已有工作区可选[增强技能包](../downloads/eitech-hpc-skill-v1.1.0.zip)。[原始包](../downloads/eitech-hpc-slurm-original-20261121.zip)为用户附件原样归档，仅 3 个文件。

登录 GitHub 后打开 ZIP，点击下载原始文件按钮。`Code → Download ZIP` 则会下载整个仓库（含发布包），通常首页单独下载更轻便。私有仓库需授予人员或 AI 读取权限。

开发者可用已配置的 GitHub SSH 身份：

```bash
git clone git@github.com:clementzhang29/eitech-hpc-ai-guide.git
cd eitech-hpc-ai-guide
```

仅下载文档，不会申请算力。

## SHA256 校验

下载清单和三个 ZIP 到同一目录后：

```bash
# macOS
shasum -a 256 -c SHA256SUMS.txt
# Linux
sha256sum -c SHA256SUMS.txt
```

只下载一个包时可单独计算并与清单对应行比较；批量校验会报告其他包缺失。Windows PowerShell：

```powershell
Get-FileHash .\eitech-hpc-project-v1.1.0.zip -Algorithm SHA256
```

文件摘要可检测变化，不等同恶意内容安全审计。

## 解压与使用

完整包顶层为 `eitech-hpc-ai-guide/`，在 AI 中打开它。增强包顶层为 `eitech-hpc-slurm/`，内层直接有 `SKILL.md`；避免重复嵌套同名目录。

增强包除了原技能，还包含 `references/knowledge-base/` 和 `references/pytorch/`，可以脱离仓库使用。完整项目的规范技能源位于 `skills/`，知识库规范源位于项目 `references/`、`docs/` 与 `pytorch/`。增强包由这些源自动生成，不维护另一份手工知识库。

[各客户端安装](clients.md) · [复制提示词](prompts.md)。已有同名技能先备份和比较，不直接覆盖。本次发布不自动安装到任何本机客户端。

## 更新与重建

Git 用户先 `git status` 确认本地改动，再 `git pull --ff-only`。ZIP 用户解压新目录并保留旧配置。更新仓库不会自动更新此前复制到客户端目录的技能。

维护者在仓库根目录执行：

```bash
python3 scripts/build_packages.py
python3 scripts/check_repository.py
```

构建使用白名单，覆盖本仓库固定名称的两个生成 ZIP 与清单；不改用户原始附件。完整项目 ZIP 不递归包含 `downloads/` 的包，但所有包在 GitHub 上均独立提供。离线完整包中的下载入口需要登录 GitHub 使用；操作知识本身可离线读取。
