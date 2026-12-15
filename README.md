<h1 align="center">
  <img src="docs/assets/pocketbase-docker.svg" width="54" alt="" align="absmiddle">
  PocketBase Docker
</h1>

<p align="center">
  <a href="https://github.com/wsshow/pocketbase/releases/latest"><img alt="最新稳定版" src="https://img.shields.io/github/v/release/wsshow/pocketbase?label=PocketBase&amp;labelColor=29374b&amp;color=087f75"></a>
  <a href="https://hub.docker.com/r/fkteams/pocketbase"><img alt="Docker Hub · fkteams/pocketbase" src="https://img.shields.io/badge/Docker%20Hub-fkteams%2Fpocketbase-156bd2?logo=docker&amp;logoColor=white&amp;labelColor=29374b"></a>
  <a href="https://hub.docker.com/r/fkteams/pocketbase/tags"><img alt="Linux AMD64 和 ARM64" src="https://img.shields.io/badge/Linux-amd64%20%7C%20arm64-48617f?labelColor=29374b"></a>
  <a href="https://github.com/wsshow/pocketbase/actions/workflows/docker-publish.yml"><img alt="构建状态" src="https://img.shields.io/github/actions/workflow/status/wsshow/pocketbase/docker-publish.yml?branch=main&amp;label=build&amp;labelColor=29374b"></a>
</p>

<p align="center">
  <a href="https://pocketbase.io/">PocketBase</a> 的非官方 Docker 镜像，内置 SQLite、用户认证、文件存储和管理后台。
</p>

## 快速启动

在本机启动 Docker 后，复制以下命令即可运行，无需克隆仓库。

```sh
docker pull fkteams/pocketbase:latest
docker run -d --name pocketbase \
  --restart unless-stopped \
  -p 127.0.0.1:8090:8090 \
  -v pocketbase_data:/pb/pb_data \
  fkteams/pocketbase:latest
```

服务仅限本机访问。打开 [健康检查](http://127.0.0.1:8090/api/health)，看到 `"code":200` 即表示启动成功。

> [!TIP]
> 数据库和上传文件保存在 `pocketbase_data` 数据卷中。重建容器时复用该卷，即可保留账号和数据。

## 登录管理后台

已有账号？直接打开 [管理后台](http://127.0.0.1:8090/_/) 登录。首次使用请按以下步骤创建管理员账号。

1. **获取安装链接**　运行 `docker logs pocketbase`，复制包含 `/_/#/pbinstall/` 的完整链接。请勿分享此链接。
2. **打开安装页面**　将链接中的 `0.0.0.0` 改成 `127.0.0.1`，保留其余内容，在浏览器中打开。
3. **创建管理员**　填写邮箱和密码，点击 **Create superuser and login**。

---

[Docker Compose 与部署配置](docs/deployment.md) · [备份、升级与排错](docs/operations.md) · [更新日志](CHANGELOG.md) · [镜像构建与发布](docs/publishing.md)
