# Docker fixture 开发测试流程

[English](docker-fixture-dev.en.md)

这篇文档只用于开发和 UI 测试。

当你要做这些事情时，请看这篇：

- 重置 fixture 数据
- 在 Docker 里运行 Web
- 稳定复现一轮 `scan -> 审批 -> apply`
- 避免宿主机路径和容器路径混用

如果你要做正式部署，不要看这篇，请改看 [Docker 部署指南](docker-deployment.zh.md)。

## 核心规则

只要是基于 fixture 的开发测试，下面这些步骤必须全部在同一个 Docker 容器里执行：

- `reset_fixture.py`
- `scan.py`
- `apply.py`
- Web 服务本身

原因很简单：

- `scan.py` 会把绝对路径写进数据库
- `apply.py` 后面会读取同一份数据库
- 如果你混用了宿主机执行和容器执行，数据库里的路径语义就会不一致

在这条流程里，`/app/fixtures/...` 是唯一有效的路径语义。

相关文件：

- [`config/app.fixture.json`](../config/app.fixture.json)
- [`scripts/reset_fixture.py`](../scripts/reset_fixture.py)
- [`scripts/reset_runtime.py`](../scripts/reset_runtime.py)
- [`scripts/scan.py`](../scripts/scan.py)
- [`scripts/apply.py`](../scripts/apply.py)
- [`docker/Dockerfile`](../docker/Dockerfile)

## 1. 构建镜像

```bash
docker build -t fcp-archive-web:1.0 -f docker/Dockerfile .
```

## 2. 启动开发容器

```bash
docker run -d \
  --name fcp-archive-web-dev \
  --restart unless-stopped \
  -p 18080:18080 \
  -e APP_CONFIG_PATH=/app/config/app.fixture.json \
  -e APP_DEV_RELOAD=1 \
  -v /Users/lee/eeBox/eeProject/lm073:/app \
  fcp-archive-web:1.0 \
  python /app/app.py
```

这里最关键的是容器要使用：

- `APP_CONFIG_PATH=/app/config/app.fixture.json`

## 3. 在容器内重置 fixture

```bash
docker exec fcp-archive-web-dev python /app/scripts/reset_fixture.py
```

这个命令会重建：

- `fixtures/source`
- `fixtures/backup`
- `fixtures/db/fixture.db`

## 4. 在容器内执行扫描

```bash
docker exec fcp-archive-web-dev python /app/scripts/scan.py
```

最小预期结果：

- `1` 条待处理视频
- `1` 条 PSD issue

## 5. 打开页面验证

打开：

- `http://localhost:18080/`

默认密码：

- `dp_1234`

页面里的路径预期应统一为：

- `/app/fixtures/...`

## 6. 在页面里做审批

在页面里：

- 把 demo 视频标记为 `approved`
- 把 PSD issue 标记为 `approved_delete`

常用页面：

- `http://localhost:18080/videos`
- `http://localhost:18080/issues`

## 7. 在容器内执行 apply

```bash
docker exec fcp-archive-web-dev python /app/scripts/apply.py
```

apply 后的预期结果：

- 视频状态变为 `archived`，或者从默认列表里消失
- PSD issue 状态变为 `deleted`，或者从默认列表里消失
- `fixtures/backup` 下生成归档结果
- `fixtures/source` 下对应源文件被删除

## 8. 重新开始一轮测试

如果你要重新回到干净状态：

```bash
docker exec fcp-archive-web-dev python /app/scripts/reset_fixture.py
docker exec fcp-archive-web-dev python /app/scripts/scan.py
```

## 9. 常用命令

查看日志：

```bash
docker logs -f fcp-archive-web-dev
```

停止并删除容器：

```bash
docker rm -f fcp-archive-web-dev
```

重新启动一轮完整测试：

```bash
docker rm -f fcp-archive-web-dev

docker run -d \
  --name fcp-archive-web-dev \
  --restart unless-stopped \
  -p 18080:18080 \
  -e APP_CONFIG_PATH=/app/config/app.fixture.json \
  -e APP_DEV_RELOAD=1 \
  -v /Users/lee/eeBox/eeProject/lm073:/app \
  fcp-archive-web:1.0 \
  python /app/app.py

docker exec fcp-archive-web-dev python /app/scripts/reset_fixture.py
docker exec fcp-archive-web-dev python /app/scripts/scan.py
```

## 10. 常见错误

### 在宿主机直接执行 fixture 脚本

这条流程里，不要在宿主机直接执行：

- `reset_fixture.py`
- `scan.py`
- `apply.py`

### 混用宿主机路径和容器路径

不要混用：

- 宿主机绝对路径
- 容器里的 `/app/fixtures/...` 路径

### 以为 apply 会自动审批数据

`apply.py` 不会替你自动审批。

你还是要先在页面里审批：

- `Videos` 里的视频
- `Issues` 里的 PSD
