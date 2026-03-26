# Docker 部署指南

[English](docker-deployment.en.md)

这是正式部署的主文档。

当你要做这些事情时，请看这篇：

- 正常部署项目
- 对接真实 NAS 目录
- 定时执行 `scan` 和 `apply`

如果你要的是 `fixture` 开发测试流程，不要看这篇，请改看 [Docker fixture 开发测试流程](docker-fixture-dev.zh.md)。

## 部署模型

第一版推荐保持简单：

- 一个 Web 容器
- 一个 SQLite 数据库
- 一个配置文件
- 一个 NAS 源目录挂载
- 一个 NAS 备份目录挂载

当前 Docker 示例默认假设：

- 源目录挂载：`/volume1/FCP` -> `/nas/FCP`
- 备份目录挂载：`/volume1/ee_backup` -> `/nas/ee_backup`
- 容器内运行目录：`/app/runtime`

相关文件：

- [`docker/docker-compose.yml`](../docker/docker-compose.yml)
- [`docker/Dockerfile`](../docker/Dockerfile)
- [`config/app.example.json`](../config/app.example.json)
- [`config/app.json`](../config/app.json)

## 1. 准备配置文件

先生成正式配置：

```bash
cp config/app.example.json config/app.json
```

然后至少检查这些字段：

- `database_path`
- `source_root`
- `backup_root`
- `archive_password`
- `auth.secret_key`
- `auth.password_hash`

当前示例值已经和仓库里的 compose 模板对齐：

```json
{
  "database_path": "/app/runtime/db/app.db",
  "source_root": "/nas/FCP/eeTable 2024",
  "backup_root": "/nas/ee_backup/FCP_backup"
}
```

最重要的一条规则：

- `config/app.json` 里必须写容器内路径，不能写宿主机路径

生成新密码哈希：

```bash
python3 scripts/hash_password.py 'your-new-password'
```

## 2. 检查挂载关系

容器实际至少需要这几类挂载：

- 配置文件
- runtime 目录
- NAS 源目录
- NAS 备份目录

当前示例：

```yaml
services:
  fcp-archive-web:
    build:
      context: ..
      dockerfile: docker/Dockerfile
    container_name: fcp-archive-web
    restart: unless-stopped
    ports:
      - "18080:18080"
    command: ["gunicorn", "--bind", "0.0.0.0:18080", "wsgi:app"]
    volumes:
      - ../config/app.json:/app/config/app.json:ro
      - ../runtime:/app/runtime
      - /volume1/FCP:/nas/FCP
      - /volume1/ee_backup:/nas/ee_backup
```

挂载原则：

- 配置文件只读
- `runtime` 必须可写
- 源目录如果只做扫描验证，可以先只读
- 如果 `apply` 需要删除源文件，源目录必须可写
- 备份目录必须可写

## 3. 构建并启动

推荐优先使用 `docker compose`，因为它更容易维护。

如果你的环境里没有 `docker compose`，或者你更习惯手工管理容器，也可以直接使用 `docker build + docker run`。

### 方案 A：使用 docker compose

```bash
docker compose -f docker/docker-compose.yml up -d --build
```

查看日志：

```bash
docker compose -f docker/docker-compose.yml logs -f
```

### 方案 B：使用 docker build + docker run

先构建镜像：

```bash
docker build -t fcp-archive-web:latest -f docker/Dockerfile .
```

再启动容器：

```bash
docker run -d \
  --name fcp-archive-web \
  --restart unless-stopped \
  -p 18080:18080 \
  -v "$PWD/config/app.json:/app/config/app.json:ro" \
  -v "$PWD/runtime:/app/runtime" \
  -v /volume1/FCP:/nas/FCP \
  -v /volume1/ee_backup:/nas/ee_backup \
  fcp-archive-web:latest \
  gunicorn --bind 0.0.0.0:18080 wsgi:app
```

查看日志：

```bash
docker logs -f fcp-archive-web
```

如果你之前已经启动过同名容器，先删除旧容器再重新运行：

```bash
docker rm -f fcp-archive-web
```

如果你直接暴露端口，访问：

- `http://127.0.0.1:18080`

## 4. 初始化运行态数据库

第一次部署时，先手工初始化：

```bash
docker exec fcp-archive-web python /app/scripts/reset_runtime.py
```

这个命令会重建 `runtime/db/app.db`。

## 5. 第一次手工扫描

在配置定时任务之前，先手工跑一次扫描：

```bash
docker exec fcp-archive-web python /app/scripts/scan.py
```

然后确认：

- 页面能打开
- 能正常登录
- 能看到候选视频
- 如果目录里有 PSD，`Issues` 页面能看到对应记录

如果扫不到数据，优先检查：

- NAS 挂载是否正确
- `source_root` 是否指向容器内路径
- 成品视频是否真的位于 `output` 目录
- 文件修改时间是否满足 `min_age_days`

如果你的目录结构和这些假设不同，请直接看 [存储结构适配说明](storage-layout-adaptation.zh.md)。

## 6. 页面审批与执行 apply

这个项目不会因为“扫描到了文件”就自动归档。

规则是：

- 视频必须先在页面里标记为 `approved`
- PSD 必须先在页面里标记为 `approved_delete`

然后再执行：

```bash
docker exec fcp-archive-web python /app/scripts/apply.py
```

在真实数据上使用前，先确认：

- 备份目录是你预期的位置
- 归档文件会写到正确路径
- 如果要删除源文件，容器确实有写权限

## 7. 群晖使用示例

如果你部署在群晖上，继续使用同一个 Docker 容器，只把周期命令交给 `Task Scheduler`。

推荐命令：

```bash
docker exec fcp-archive-web python /app/scripts/scan.py
docker exec fcp-archive-web python /app/scripts/apply.py
```

推荐节奏：

- 先执行 `scan`
- `10` 分钟后再执行 `apply`

这样比直接依赖群晖系统 Python 更简单，也更稳定。

## 8. 反向代理与访问方式

最简单的正式形态是：

- Flask 跑在 Docker 里
- 只在局域网暴露
- 按需挂到你现有的 Nginx 后面

当前项目本来就是按“局域网 + 单密码”来设计的，不需要一开始就做复杂权限系统。

## 9. 升级与备份

升级前建议：

1. 备份 `config/app.json`
2. 备份 `runtime/db/app.db`
3. 重建容器
4. 手工执行一次 `scan`
5. 确认没问题后再恢复定时任务

## 10. 常见问题

### 页面能打开，但扫不到 NAS 文件

最常见的原因是下面两者不一致：

- Docker 里的宿主机挂载路径
- `config/app.json` 里的容器内路径

### 登录失败

通常是下面几类问题：

- `auth.password_hash` 错了
- 挂进去的不是你以为的配置文件
- 改完配置后服务没有重启

### apply 没有执行任何事情

通常是下面几类问题：

- 页面里还没有审批数据
- 定时任务根本没跑
- 进程没有写权限

### 我只想要一套安全的开发测试数据

请改看 [Docker fixture 开发测试流程](docker-fixture-dev.zh.md)，不要直接拿真实 NAS 数据做调试。
