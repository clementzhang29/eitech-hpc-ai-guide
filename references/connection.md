# 连接、客户端与端口转发

## SSH

```bash
ssh -p 6777 a1158716120@hpcssh.eitech.edu.cn
```

这是当前使用者的历史账号。其他人员使用学校分配给自己的账号，不能共用账户。首次连接时向管理员核对主机指纹，不设置 `StrictHostKeyChecking=no`。输入密码时终端不显示字符属于正常现象。仓库不提供初始密码；需要由学校管理员设置或重置。

已有授权密钥时，可做不弹出密码提示的连接检测：

```bash
ssh -o BatchMode=yes -o ConnectTimeout=12 -p 6777 a1158716120@hpcssh.eitech.edu.cn 'hostname; id -un'
```

`Permission denied` 是身份验证问题，不代表需要 sudo。检查账号、端口、授权密钥和账号有效期；不要循环猜密码。超时可能涉及网络/VPN、DNS、维护或防火墙，先按学校网络规定排查。网页单点登录和 SSH 登录是独立的。

## Xshell / Xftp / WinSCP

Windows 中新建 SSH 会话：主机 `hpcssh.eitech.edu.cn`、端口 `6777`、协议 SSH。用户名填写学校账号。密码或密钥通过客户端安全设置输入，不保存到脚本。Xshell 执行命令；Xftp/WinSCP 使用相同主机与端口进行 SFTP 上传下载。不要以为 Xshell 会把另一台服务器的路径当作本机文件。

macOS 无需安装 Xshell：终端自带 SSH/SCP/SFTP。也可使用支持 SFTP 的图形客户端。

## 可选 SSH 主机别名

在自己的 `~/.ssh/config` 中设置（不要提交实际私钥）：

```sshconfig
Host eitech-hpc
    HostName hpcssh.eitech.edu.cn
    Port 6777
    User a1158716120
    ServerAliveInterval 30
    ServerAliveCountMax 3
```

之后使用 `ssh eitech-hpc`。不要覆盖已有配置；`IdentityFile` 仅指向你已获授权的私钥文件。

## Jupyter / API 服务访问

先在经 Slurm 分配的节点中启动需要鉴权的服务，查清节点地址与服务端口，并遵循学校网络政策。在本机建立仅监听回环地址的转发：

```bash
ssh -N -L 127.0.0.1:8008:已分配计算节点地址:实际服务端口 -p 6777 a1158716120@hpcssh.eitech.edu.cn
```

本地访问 `http://127.0.0.1:8008`。这只是端口映射，不会启动服务，也不会分配 GPU。关闭本地隧道不会取消 Slurm 作业；任务结束则服务不可用。服务必须能从登录节点访问；管理员可能限制端口转发。不要擅自改用公网监听、开放端口或关闭鉴权。
