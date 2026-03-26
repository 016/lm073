# 基于 fixture reset 的本地开发测试流程

## 背景与问题
- 场景：本项目本地开发时，Web 服务通过 Docker 运行，测试数据使用 `fixture` 目录。
- 目标：提供一套稳定、可重复的本地开发测试流程，用于重置 fixture、启动容器、重新扫描、执行 apply，并在页面中验证完整结果。
- 现象/报错：如果在宿主机和容器内混用脚本，数据库里可能出现不同环境的绝对路径，导致页面显示和后续 apply 行为不一致。

## 关键信息
- 环境信息：
  - 宿主机：macOS
  - 容器镜像：`fcp-archive-web:1.0`
  - 本地开发容器名：`fcp-archive-web-dev`
- 关联文件：
  - 配置文件：[`config/app.fixture.json`](../../../config/app.fixture.json)
  - 重置脚本：[`scripts/reset_fixture.py`](../../../scripts/reset_fixture.py)
  - Runtime 重置脚本：[`scripts/reset_runtime.py`](../../../scripts/reset_runtime.py)
  - 扫描脚本：[`scripts/scan.py`](../../../scripts/scan.py)
  - Web 入口：[`app.py`](../../../app.py)
  - Docker 镜像定义：[`docker/Dockerfile`](../../../docker/Dockerfile)
- 已确认事实：
  - `fixture` 数据位于 `fixtures/` 下，和 `runtime/` 已分离。
  - `reset_fixture.py` 会删除并重建 `fixtures/source`、`fixtures/backup` 和 `fixtures/db/fixture.db`。
  - `reset_runtime.py` 会清空开发期 `runtime` 数据库和日志，并重建 `runtime/db/app.db`。
  - 容器开发模式应使用 `config/app.fixture.json`。
  - `config/app.fixture.json` 中的 `app_host` 已设置为 `0.0.0.0`，适合容器端口映射。
  - 本地开发测试统一要求在 Docker 容器内执行 `reset_fixture.py`、`scan.py`、`apply.py`。

## 分析过程
1. `reset_fixture.py` 负责恢复 fixture 文件和重建数据库结构，但不会把业务扫描结果写入数据库。
2. `scan.py` 会根据当前运行环境把扫描到的绝对路径写入数据库。
3. `apply.py` 会读取数据库中的已审批记录，执行归档和 PSD 删除，因此它必须和 `scan.py` 保持同一套路径语义。
4. 为了保证页面显示和后续 `apply` 行为一致，本地开发测试统一规定：Web、`reset_fixture.py`、`scan.py`、`apply.py` 全部在 Docker 容器内执行。

## 解决方案
### 标准流程：全部在 Docker 开发环境中执行

1. 构建开发镜像

```bash
cd /Users/lee/eeBox/eeProject/lm073
docker build -t fcp-archive-web:1.0 -f docker/Dockerfile .
```

2. 启动开发容器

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

3. 在容器内重置 fixture

```bash
docker exec fcp-archive-web-dev python /app/scripts/reset_fixture.py
```

4. 在容器内执行扫描

```bash
docker exec fcp-archive-web-dev python /app/scripts/scan.py
```

5. 打开页面验证

```text
http://localhost:18080/
```

默认密码：

```text
dp_1234
```

6. 期望看到的最小结果
- `Videos` 页面有 1 条待处理视频。
- `Issues` 页面有 1 条 PSD issue。
- 页面中的 fixture 路径应统一为 `/app/fixtures/...`。

### 完整测试链条：scan -> Web 审批 -> apply

1. 打开页面并登录

```text
http://localhost:18080/
```

默认密码：

```text
dp_1234
```

2. 在 `Videos` 页面中勾选 demo 视频，并标记为 `approved`

验证页面：

```text
http://localhost:18080/videos
```

3. 在 `Issues` 页面中勾选 PSD issue，并标记为 `approved_delete`

验证页面：

```text
http://localhost:18080/issues
```

4. 在容器内执行 apply

```bash
docker exec fcp-archive-web-dev python /app/scripts/apply.py
```

5. apply 后的预期结果
- `Videos` 页面中的 demo 视频状态变为 `archived`，或从默认列表中消失。
- `Issues` 页面中的 PSD issue 状态变为 `deleted`，或从默认列表中消失。
- `fixtures/backup` 下生成归档目录、`archive.tar.enc`、`manifest.json`、`sha256.txt`。
- `fixtures/source` 中对应的成品、字幕、封面、素材、PSD 被删除。

6. 如需重新开始下一轮测试

```bash
docker exec fcp-archive-web-dev python /app/scripts/reset_fixture.py
docker exec fcp-archive-web-dev python /app/scripts/scan.py
```

### 执行约束
- 不在宿主机直接执行 `reset_fixture.py`、`scan.py`、`apply.py`。
- 不混用宿主机路径和容器路径。
- 所有 fixture 本地开发测试都以 `/app/fixtures/...` 作为唯一有效路径语义。

## 验证步骤与结果
1. 验证步骤：
   - 运行 `docker exec fcp-archive-web-dev python /app/scripts/reset_fixture.py`
   - 运行 `docker exec fcp-archive-web-dev python /app/scripts/scan.py`
   - 在页面上把视频标记为 `approved`
   - 在页面上把 PSD 标记为 `approved_delete`
   - 运行 `docker exec fcp-archive-web-dev python /app/scripts/apply.py`
   - 打开 `http://localhost:18080/videos`
   - 打开 `http://localhost:18080/issues`
2. 预期结果：
   - `videos` 和 `issues` 页面都使用 `/app/fixtures/...` 路径。
   - scan 后页面能看到 demo 数据。
   - apply 后页面状态与文件系统状态一致。
3. 实际结果：
   - 已确认 `reset_fixture.py` 能成功重置 fixture。
   - 已确认 `scan.py` 能生成 `1` 条视频和 `1` 条 PSD issue。
   - `apply.py` 可用于完成 fixture 测试闭环，但前提是先在页面中完成审批操作。
   - 已修复扫描更新时路径字段未同步刷新的问题，后续重复扫描会保持路径一致。

## 常用命令
### 查看容器日志

```bash
docker logs -f fcp-archive-web-dev
```

### 停止并删除容器

```bash
docker rm -f fcp-archive-web-dev
```

### 重新启动一轮完整 fixture 测试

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

### 执行 apply

```bash
docker exec fcp-archive-web-dev python /app/scripts/apply.py
```

## 结论
- 最终结论：本地 Docker 开发时，统一先启动容器，再在容器内执行 `reset_fixture.py`、`scan.py`、`apply.py`，这样最稳定，路径也最一致。
- 适用范围：当前 `lm073` 项目的 fixture 本地开发和 UI 测试。
- 已知限制：
  - `reset_fixture.py` 只负责恢复 fixture 文件和数据库结构，不负责生成业务扫描结果。
  - 想在页面里看到 demo 数据，仍然需要额外执行一次 `scan.py`。
  - `apply.py` 不会自动审批数据，必须先在页面中把视频标记为 `approved`、把 PSD 标记为 `approved_delete`。
