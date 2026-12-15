# Docker Compose 与部署配置

[返回快速开始](../README.md) · [备份、升级与排错](operations.md)

## 使用 Docker Compose 启动

如果已经按 README 启动了容器，请先阅读下方的[切换方式](#从-docker-run-切换到-compose)。两个示例默认占用同一个端口，使用不同的数据卷。

在一个空目录下载 [docker-compose.yml](../docker-compose.yml)，然后启动服务。

```sh
curl -fsSL https://raw.githubusercontent.com/wsshow/pocketbase/main/docker-compose.yml -o docker-compose.yml
docker compose up -d
docker compose logs pocketbase
```

首次使用时，复制日志中包含 `/_/#/pbinstall/` 的完整链接，把 `0.0.0.0:8090` 换成 `127.0.0.1:8090`，在浏览器中打开并创建管理员账号。以后从 [管理后台](http://127.0.0.1:8090/_/) 登录。

### 指定版本和端口

在 `docker-compose.yml` 旁创建 `.env` 文件。例如，固定使用 0.43.1 并通过本机 9090 端口访问。

```dotenv
PB_VERSION=0.43.1
PB_PORT=9090
```

执行 `docker compose up -d` 应用配置，访问 [http://127.0.0.1:9090/_/](http://127.0.0.1:9090/_/)。首次安装链接也要改用 9090 端口。未设置这两个变量时，Compose 使用 `latest` 和 `8090`。

| 标签示例 | 拉取时获得的版本 |
| --- | --- |
| `0.43.1` | 固定版本，便于控制升级时间 |
| `0.43` | 0.43 系列已发布的最新补丁版 |
| `latest` | 已发布的最新稳定版 |

[Docker Hub 标签列表](https://hub.docker.com/r/fkteams/pocketbase/tags)列出了可用版本。新镜像发布后，运行中的容器仍使用原版本，参见[升级步骤](operations.md#升级镜像)。

## 从 docker run 切换到 Compose

README 使用名为 `pocketbase_data` 的卷。Compose 默认根据项目名创建独立的 `pb_data` 卷。若希望保留原账号和数据，请先[备份](operations.md#备份数据)，然后执行以下步骤。

1. 用 `docker volume inspect pocketbase_data` 确认原卷存在，用 `docker stop pocketbase` 停止原容器。
2. 将 `docker-compose.yml` 末尾的顶层 `volumes` 段替换为以下内容，保留服务中的挂载配置。

   ```yaml
   volumes:
     pb_data:
       external: true
       name: pocketbase_data
   ```

3. 执行 `docker compose up -d`，用原账号登录并检查数据。不要让两个实例同时写入一个卷。

## 数据目录和扩展

| 容器内路径 | 用途 |
| --- | --- |
| `/pb/pb_data` | 数据库、配置和本地上传文件，必须持久化 |
| `/pb/pb_hooks` | JavaScript 扩展 |
| `/pb/pb_migrations` | 数据库迁移文件 |
| `/pb/pb_public` | 可选的静态站点文件 |

镜像以 UID/GID `10001:10001` 运行。使用宿主机目录时，请先创建目录并确认该用户对数据目录有读写权限。下例使用命名卷存储数据，把已有的扩展和静态资源以只读方式挂载。将需要的行加到 `services.pocketbase.volumes` 中即可。

```yaml
volumes:
  - pb_data:/pb/pb_data
  - ./pb_hooks:/pb/pb_hooks:ro
  - ./pb_public:/pb/pb_public:ro
```

用管理后台生成迁移文件时，需保证 `/pb/pb_migrations` 可写。

## 在远程服务器上运行

默认端口绑定在 Docker 主机的回环地址上。若要从自己的电脑访问远程实例，可以在本机运行以下命令，将 `user@server` 替换为实际 SSH 登录信息。保持终端打开，再访问 [管理后台](http://127.0.0.1:8090/_/)。

```sh
ssh -N -L 8090:127.0.0.1:8090 user@server
```

向公网提供服务前，请参考 [PocketBase 生产部署指南](https://pocketbase.io/docs/going-to-production/) 配置 HTTPS、反向代理和备份。
