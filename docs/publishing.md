# 镜像构建与发布

[返回快速开始](../README.md) · [构建记录](https://github.com/wsshow/pocketbase/actions/workflows/docker-publish.yml) · [GitHub Releases](https://github.com/wsshow/pocketbase/releases)

## 镜像来源

[Dockerfile](../Dockerfile) 基于 Alpine 构建，下载对应架构的 PocketBase 官方预编译包，使用上游的 `checksums.txt` 校验 SHA256。发布前分别在 `linux/amd64` 和 `linux/arm64` 上检查程序版本和 `/api/health` 响应。

## 自动发布

[GitHub Actions](../.github/workflows/docker-publish.yml) 每小时第 17 分钟读取[官方稳定版订阅源](https://ganigeorgiev.com/meta/pocketbase/pocketbase/releases.atom?channel=default)。首次只发布最新稳定版，此后按版本顺序补发订阅源中比本仓库记录更新的版本。订阅源通常只保留最近 5 条，长时间停用可能遗漏历史版本。

- 目标仓库为 `fkteams/pocketbase`。在 [Actions Secrets](https://github.com/wsshow/pocketbase/settings/secrets/actions) 设置 `DOCKERHUB_USERNAME` 和 `DOCKERHUB_TOKEN`。登录账号需有目标仓库的读写权限。使用[个人令牌](https://docs.docker.com/security/access-tokens/)时填写签发该令牌的 Docker ID 和令牌原文。使用组织令牌时填写对应的组织名称和令牌原文。
- 工作流需要允许内置 `GITHUB_TOKEN` 写入 `main`、创建标签和发布 Release。手动运行时默认勾选 `dry_run`，只构建和测试。取消勾选可执行正式发布。
- 验证固定版本和两个浮动标签的镜像索引后，工作流才会提交更新日志，再创建 Git 标签与 GitHub Release。中断后可重新运行。遇到未标明本仓库来源的镜像会停止，避免覆盖。
- 若 45 天没有新提交，下一次成功读取上游版本后会把检查日期和上游版本写入 `.github/status.json` 并提交。若定时任务已被停用，需在 Actions 页面重新启用。

## 修改文档时的注意事项

README 的版本徽章通过 Shields.io 读取[最新 GitHub Release](https://github.com/wsshow/pocketbase/releases/latest)，发布后可能因缓存稍晚刷新。[发布脚本](../scripts/release.py) 在更新日志的 `<!-- releases -->` 后插入新条目。请保留这一标记，并确保它只出现一次。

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
