# 文件传输

## SSH/SFTP/SCP

```bash
ssh -p 6777 USER@hpcssh.eitech.edu.cn
sftp -P 6777 USER@hpcssh.eitech.edu.cn
scp -P 6777 USER@hpcssh.eitech.edu.cn:/remote/file ./local/
```

## rsync 断点续传

```bash
rsync -av --partial --progress -e 'ssh -p 6777' \
  USER@hpcssh.eitech.edu.cn:/remote/verified-dir/ ./local-results/
```

先用 `--dry-run` 核对方向、尾斜杠和目标；不要默认使用 `--delete`。大文件传输后使用 `sha256sum` 比较源端和目标端。源路径必须存在于执行 rsync 的那台机器上；一台服务器上的本地路径不会被另一台服务器自动读取。

## 存储注意

`df -h` 显示的是文件系统容量，不等同个人/项目配额。先检查 `quota -s`，遇到配额错误不要擅自删除历史结果。
