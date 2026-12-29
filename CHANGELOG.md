# 镜像更新日志

<!-- releases -->

## v0.44.0 — 2026-12-29

[PocketBase v0.44.0 官方发布说明](https://ganigeorgiev.com/pocketbase/pocketbase/releases?filter=tag%3D%27v0.44.0%27)

- 镜像 `fkteams/pocketbase:0.44.0`
- 平台 `linux/amd64`、`linux/arm64`
- 镜像索引 `sha256:841c7a41d7080dca142a9cdbbe1dbf5f89f34853a582f060259627059cc11a7a`

```sh
docker pull fkteams/pocketbase:0.44.0
```

上游更新摘录（最多 5 条）

    - Added new system `tokenKeyChanged:true` prop on auth record update to signal clients that the previous tokens were invalidated ([#8392](https://ganigeorgiev.com/pocketbase/discussions/8392)).
    - Added `inflector.Slugify(str, delimiter)` helper.
    - Added common string transformation methods under the JSVM `$inflector.*` for consistency with Go:
    - Normalized OAuth2 providers without an explicit username field to generate one from the user's display name.
    - Added optional `Sec-Fetch-Site` browser check for the All-in-one OAuth2 flow as an extra protection when supported _(aka. ask the user for confirmation before completing the OAuth2 request if detected that it was initiated from a different host)_.

## v0.43.3 — 2026-12-18

[PocketBase v0.43.3 官方发布说明](https://ganigeorgiev.com/pocketbase/pocketbase/releases?filter=tag%3D%27v0.43.3%27)

- 镜像 `fkteams/pocketbase:0.43.3`
- 平台 `linux/amd64`、`linux/arm64`
- 镜像索引 `sha256:7acce33d8c922345c043a90314514f32b71f6c27141bbe9925d4d3cf665c4c77`

```sh
docker pull fkteams/pocketbase:0.43.3
```

上游更新摘录（最多 5 条）

    - (Regression from v0.43.2) Removed the extra empty dir check for new records as it breaks collections with multiple file fields ([#8384](https://ganigeorgiev.com/pocketbase/discussions/8384#comment-6udxjoj7mqmb6jb)).

## v0.43.2 — 2026-12-18

[PocketBase v0.43.2 官方发布说明](https://ganigeorgiev.com/pocketbase/pocketbase/releases?filter=tag%3D%27v0.43.2%27)

- 镜像 `fkteams/pocketbase:0.43.2`
- 平台 `linux/amd64`、`linux/arm64`
- 镜像索引 `sha256:3d265724736726674fff06d0157e06c518811bafbde3f4c8b7d903f5570f80d2`

```sh
docker pull fkteams/pocketbase:0.43.2
```

上游更新摘录（最多 5 条）

    - ⚠️ Fixed security issue related to improper files handling ([#8384](https://ganigeorgiev.com/pocketbase/discussions/8384)).
    - Changed the default `__pbDBOptimize__` cron to run twice a day instead of once and execute its `PRAGMA optimize` with `0x1fffe` bitmask to enforce checking all tables for analyze.
    - Allowed superuser clients to target hidden fields in the realtime subscription filter.
    - Normalized `record.GetUnsavedFiles(fieldName)` to always return an initialized slice for more consistent JSVM APIs.
    - Bumped `golang.org/x/*` dependencies.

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
