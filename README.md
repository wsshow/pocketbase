# PocketBase Docker

为 [PocketBase](https://pocketbase.io/) 提供非官方的 Linux 容器镜像，支持 AMD64 和 ARM64。使用 Alpine 和上游预编译文件，构建时验证 SHA256，发布前分别检查两个架构的程序版本和健康接口。

[Docker Hub](https://hub.docker.com/r/fkteams/pocketbase) · [更新日志](CHANGELOG.md) · [GitHub Releases](https://github.com/wsshow/pocketbase/releases) · [构建记录](https://github.com/wsshow/pocketbase/actions/workflows/docker-publish.yml)

镜像版本　<!-- version -->`0.43.1`<!-- /version -->

## 运行

首次发布后，在本仓库目录执行以下命令。

```sh
docker compose up -d
docker compose exec pocketbase /pb/pocketbase superuser create EMAIL PASSWORD
```

将 `EMAIL` 和 `PASSWORD` 替换为管理员的邮箱和密码。通过 [管理后台](http://127.0.0.1:8090/_/) 登录，通过 [健康接口](http://127.0.0.1:8090/api/health) 检查服务状态。

Compose 默认只监听本机的 8090 端口。可在 `.env` 中设置 `PB_PORT` 和 `PB_VERSION`。数据保存在挂载到 `/pb/pb_data` 的命名卷中。容器以 UID/GID `10001:10001` 运行，使用宿主机目录时需确保该用户可写。自定义脚本可挂载到 `/pb/pb_hooks`，迁移文件可挂载到 `/pb/pb_migrations`。

| 标签示例 | 更新规则 |
| --- | --- |
| `fkteams/pocketbase:0.43.1` | 固定版本，适合生产环境 |
| `fkteams/pocketbase:0.43` | 跟随该系列的补丁版本 |
| `fkteams/pocketbase:latest` | 跟随最新稳定版，Compose 默认值 |

升级前请备份数据并阅读上游发布说明。指定版本后执行 `docker compose pull` 和 `docker compose up -d`。镜像更新不会自动升级已运行的容器。

## 自动发布

[GitHub Actions](.github/workflows/docker-publish.yml) 每小时第 17 分钟读取[官方稳定版订阅源](https://ganigeorgiev.com/meta/pocketbase/pocketbase/releases.atom?channel=default)。首次只发布最新稳定版，此后按版本顺序补发订阅源中比本仓库记录更新的版本。订阅源通常只保留最近 5 条，长时间停用可能遗漏历史版本。

- 目标仓库为 `fkteams/pocketbase`。在 [Actions Secrets](https://github.com/wsshow/pocketbase/settings/secrets/actions) 设置 `DOCKERHUB_USERNAME` 和 `DOCKERHUB_TOKEN`。登录账号需有目标仓库的读写权限。使用[个人令牌](https://docs.docker.com/security/access-tokens/)时填写签发该令牌的 Docker ID 和令牌原文。使用组织令牌时填写对应的组织名称和令牌原文。
- 工作流需要允许内置 `GITHUB_TOKEN` 写入 `main`、创建标签和发布 Release。手动运行时默认勾选 `dry_run`，只构建和测试。取消勾选可执行正式发布。
- 验证固定版本和两个浮动标签的镜像索引后，工作流才会提交 README 和更新日志，再创建 Git 标签与 GitHub Release。中断后可重新运行。遇到未标明本仓库来源的镜像会停止，避免覆盖。
- 若 45 天没有新提交，下一次成功读取上游版本后会把检查日期和上游版本写入 `.github/status.json` 并提交。若定时任务已被停用，需在 Actions 页面重新启用。

## 本地验证

需要 Python 3.9+、Docker Buildx 和支持运行两种架构的 Docker 环境。

```sh
python3 -m unittest discover -s tests -v
python3 scripts/release.py check
python3 scripts/release.py test
```

也可只构建当前架构的指定版本。

```sh
docker build --build-arg PB_VERSION=0.43.1 -t pocketbase:local .
docker run --rm -p 127.0.0.1:8090:8090 -v pb_data:/pb/pb_data pocketbase:local
```

镜像内的 `/pb/LICENSE.md` 为 PocketBase 上游许可文件。
