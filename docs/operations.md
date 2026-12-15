# 备份、升级与排错

[返回快速开始](../README.md) · [Docker Compose 与部署配置](deployment.md)

## 日常操作

下表中的容器名、服务名和端口与仓库示例一致。Compose 命令请在 `docker-compose.yml` 所在目录执行。

| 操作 | Docker CLI | Docker Compose |
| --- | --- | --- |
| 查看状态 | `docker ps -a --filter name=pocketbase` | `docker compose ps -a` |
| 查看日志 | `docker logs --tail 50 pocketbase` | `docker compose logs --tail 50 pocketbase` |
| 停止 | `docker stop pocketbase` | `docker compose stop` |
| 重新启动已停止的容器 | `docker start pocketbase` | `docker compose start` |
| 查看版本 | `docker exec pocketbase /pb/pocketbase --version` | `docker compose exec pocketbase /pb/pocketbase --version` |

访问 [健康接口](http://127.0.0.1:8090/api/health) 检查服务是否可用。首次启动的日志可能含有管理员安装链接，分享日志前请将其删除。

## 备份数据

在管理后台打开 **Settings → Backups**，创建备份并下载到另一台设备。使用外部对象存储时，请单独备份存放在外部的文件。扩展脚本和迁移文件也需要单独保存。

手动复制 `/pb/pb_data` 前请先停服，以免复制到写入中的数据库。不要运行 `docker compose down -v`，该命令会删除 Compose 管理的数据卷。恢复步骤见 [PocketBase 官方备份与恢复指南](https://pocketbase.io/docs/going-to-production/#backup-and-restore)。

## 升级镜像

先完成备份，阅读[更新日志](../CHANGELOG.md)和对应版本的上游发布说明，确认是否需要手动迁移。升级后请检查健康接口、管理员登录和原有数据。

### 使用 Docker CLI

以下命令适用于 README 的默认启动方式。自定义端口或挂载目录时，重建容器需保留原参数。要固定版本，请将两处 `latest` 换成同一版本号。

```sh
docker volume inspect pocketbase_data
docker pull fkteams/pocketbase:latest
```

确认原卷存在且拉取成功后，再停止并移除旧容器。保留数据卷。

```sh
docker stop pocketbase
docker rm pocketbase
docker run -d --name pocketbase \
  --restart unless-stopped \
  -p 127.0.0.1:8090:8090 \
  -v pocketbase_data:/pb/pb_data \
  fkteams/pocketbase:latest
```

### 使用 Docker Compose

如果指定了 `PB_VERSION`，先在 `.env` 中将其改为目标版本，然后执行以下命令。

```sh
docker compose pull
docker compose up -d
docker compose ps
```

如果新版本修改了数据库结构，回退镜像前请检查迁移说明，必要时配合升级前的备份恢复数据。

## 常见问题

**打开首页显示 404。** 管理后台地址是 [http://127.0.0.1:8090/_/](http://127.0.0.1:8090/_/)。根路径用于提供可选的静态站点。

**安装链接无法打开。** 使用最新一次启动日志中的完整链接，保留 `/_/#/pbinstall/` 后的令牌。将主机和端口改为浏览器可以访问的地址。已有管理员时直接登录后台。

**容器名已被占用。** 先查看现有容器状态。若是先前创建的同一实例，运行 `docker start pocketbase` 即可。

**8090 端口已被占用。** 在 `docker run` 中改用 `-p 127.0.0.1:9090:8090`，或为 Compose 设置 `PB_PORT=9090`。浏览器也要访问 9090 端口。

**重建后又要求创建管理员。** 先停止新实例，检查是否挂载了原数据卷。Compose 项目目录改名可能导致默认卷名变化。参见[复用已有数据卷](deployment.md#从-docker-run-切换到-compose)。

**日志提示 permission denied。** 检查挂载到 `/pb/pb_data` 的目录是否允许容器用户 `10001:10001` 读写。
