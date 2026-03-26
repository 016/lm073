# 视频创作归档工具

`视频创作归档工具` 是一个面向 NAS 场景的轻量级 Web 工具，用来审核并归档视频成品、字幕、封面和创作素材。

Video Production Archive Tool is a lightweight web console for reviewing and archiving finished videos, subtitles, covers, and creator assets stored on a NAS.

[Read in English / 查看英文](README.md)

## 这个仓库解决什么问题

这个项目对应的是一条很直接的流程：

- 定时扫描 NAS 目录
- 在 Web 页面里人工确认
- 归档已审批视频
- 删除已审批 PSD
- 用 SQLite 保存运行状态

推荐的第一版部署方式是：

- 一个 Flask 容器
- 一个 SQLite 数据库
- 定时执行 `scan` 和 `apply`
- 按需挂到你现有的反向代理后面，只在局域网使用

## 文档入口

- [Docker 部署指南](docs/docker-deployment.zh.md) / [Docker Deployment](docs/docker-deployment.en.md)
- [Docker fixture 开发测试流程](docs/docker-fixture-dev.zh.md) / [Docker Fixture Development Workflow](docs/docker-fixture-dev.en.md)
- [存储结构适配说明](docs/storage-layout-adaptation.zh.md) / [Storage Layout Adaptation](docs/storage-layout-adaptation.en.md)

## 快速开始

如果你要正式使用，先看 Docker 部署文档，最短路径如下：

```bash
cp config/app.example.json config/app.json
docker compose -f docker/docker-compose.yml up -d --build
docker exec fcp-archive-web python /app/scripts/reset_runtime.py
docker exec fcp-archive-web python /app/scripts/scan.py
```

然后打开：

- `http://127.0.0.1:18080`

默认演示密码：

- `dp_1234`

准备正式使用前，至少要改掉：

- `auth.secret_key`
- `auth.password_hash`
- `archive_password`

如果你要用一套可重复的开发测试数据，而不是直接扫真实 NAS，请看：

- [Docker fixture 开发测试流程](docs/docker-fixture-dev.zh.md)

如果你的 NAS 目录结构和作者假设不同，请看：

- [存储结构适配说明](docs/storage-layout-adaptation.zh.md)

## 关键文件

- Web 入口：[`app.py`](app.py)
- Flask 路由：[`app/views.py`](app/views.py)
- 登录逻辑：[`app/auth.py`](app/auth.py)
- 归档核心：[`core/archive_engine.py`](core/archive_engine.py)
- SQLite 结构：[`core/schema.sql`](core/schema.sql)
- 默认配置：[`config/app.example.json`](config/app.example.json)
- fixture 配置：[`config/app.fixture.json`](config/app.fixture.json)
- Docker 模板：[`docker/docker-compose.yml`](docker/docker-compose.yml)

## 安全边界

- `.fcpbundle` 永久忽略
- `*_common` 目录永久忽略
- 视频必须先标记为 `approved` 才会归档
- PSD 必须先标记为 `approved_delete` 才会删除
- 当前项目定位为局域网内使用

## License

当前工作区快照里还没有加入开源协议文件。
