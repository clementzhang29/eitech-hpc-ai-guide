# 安全与隐私

本项目用于记录操作方法，不用于保存凭据或数据。

## 禁止提交

- 密码、私钥、访问令牌、Cookie、API Key；
- `.env`、SSH 配置中的私密内容、浏览器导出文件；
- 原始观测数据、模型权重、训练数据和未脱敏日志；
- 包含内部 IP、服务令牌或个人信息的运行记录。

## 使用凭据

优先使用本机受保护的 SSH key/agent。使用密码时让 SSH 在终端交互提示，禁止 `sshpass`、命令行明文密码和写入 Slurm 脚本。GitHub 仓库创建后使用 SSH remote，并用 `ssh -T git@github.com` 验证登录。

## 提交前检查

```bash
git diff --check
git grep -n -I -E '(password|passwd|token|api[_-]?key|BEGIN .* PRIVATE KEY|sshpass)' -- . ':!SECURITY.md' || true
```

命中时先人工判断并删除敏感值。示例用户名和路径不是密码，但也应按实际项目需要替换。
