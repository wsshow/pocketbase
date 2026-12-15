# PocketBase Docker

[`fkteams/pocketbase`](https://hub.docker.com/r/fkteams/pocketbase) 是 [PocketBase](https://pocketbase.io/) 的非官方镜像，支持 Linux AMD64 和 ARM64。当前稳定版为 <!-- version -->`0.43.1`<!-- /version -->。

## 在本机启动

安装并启动 Docker 后，在终端运行以下命令，无需克隆仓库。

```sh
docker pull fkteams/pocketbase:latest
docker run -d --name pocketbase \
  --restart unless-stopped \
  -p 127.0.0.1:8090:8090 \
  -v pocketbase_data:/pb/pb_data \
  fkteams/pocketbase:latest
```

服务仅限本机访问。数据库和上传的文件保存在 `pocketbase_data` 数据卷中，重建容器时请复用该卷。

## 第一次登录

1. 运行 `docker logs pocketbase`，找到包含 `/_/#/pbinstall/` 的完整安装链接。
2. 将链接中的 `0.0.0.0` 改成 `127.0.0.1`，保留后面的所有内容。请勿分享安装链接。
3. 在浏览器中打开修改后的链接，填写邮箱和密码，点击 **Create superuser and login**。

已有管理员账号时，直接打开 [管理后台](http://127.0.0.1:8090/_/) 登录。访问 [健康检查](http://127.0.0.1:8090/api/health) 看到 `"code":200` 即表示服务正常。

[Docker Compose 与部署配置](docs/deployment.md) · [备份、升级与排错](docs/operations.md) · [更新日志](CHANGELOG.md) · [镜像构建与发布](docs/publishing.md)
