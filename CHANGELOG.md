# 镜像更新日志

<!-- releases -->

## v0.43.1 — 2026-12-15

[PocketBase v0.43.1 官方发布说明](https://ganigeorgiev.com/pocketbase/pocketbase/releases?filter=tag%3D%27v0.43.1%27)

- 镜像 `fkteams/pocketbase:0.43.1`
- 平台 `linux/amd64`、`linux/arm64`
- 镜像索引 `sha256:831cfba3a6efec2f2218a4cc4eb2d33a8a996ec2edc631e95d111e070258804b`

```sh
docker pull fkteams/pocketbase:0.43.1
```

上游更新摘录（最多 5 条）

    - Disallow expand of hidden `relation` fields for non-superusers.
    - Fixed UI logs "Load more" overlap on heavy logging.
    - Bumped `modernc.org/sqlite` to 1.64.0 _(minor performance improvements)_.
    - Bumped `golang.org/x/*` dependencies and use Go 1.27.5 to generate the prebuilt binaries since it has some [minor security fixes](https://groups.google.com/g/golang-announce/c/m-SiZ8ZdQyI/m/aUSQXs10AQA) _(mostly resource exhaustion related)_.
