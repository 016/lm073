# 视频创作归档工具

`视频创作归档工具` 是一个面向 NAS 场景的轻量级 Web 工具，用来管理视频成品与视频创作相关内容的归档。

Video Production Archive Tool is a lightweight web console for archiving videos, subtitles, covers, and creator assets from a NAS.

[Read in English / 查看英文](README.md)

它适合这类用户：

- 在 NAS 上管理视频创作内容
- 视频成品、字幕、封面、素材都有固定目录
- 希望通过网页确认和定时任务来归档，而不是纯命令行手工操作

## 功能特性

- 定时扫描 NAS 目录
- 在 Web 页面中确认待归档视频
- 在 Web 页面中标记待删除的 PSD
- 通过群晖 `Task Scheduler` 执行扫描和归档
- 使用 SQLite 保存状态
- 使用单密码登录保护页面

## 当前状态

当前仓库已经包含第一版可继续开发的骨架：

- Flask + Bootstrap 页面
- SQLite 数据结构
- 登录流程
- `scan/apply` 脚本入口
- Docker 部署模板
- 面向群晖的目录组织

## 快速开始

### 本地开发

```bash
cd /path/to/lm073
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/reset_runtime.py
python3 app.py
```

打开：

- `http://127.0.0.1:18080`

默认演示密码：

- `dp_1234`

### 演示数据

重置最小演示数据：

```bash
python3 scripts/reset_fixture.py
APP_CONFIG_PATH=config/app.fixture.json python3 scripts/scan.py
```

生成新的登录密码哈希：

```bash
python3 scripts/hash_password.py 'your-new-password'
```

## 文档导航

- [快速开始](docs/quick-start.zh.md)
- [配置说明](docs/configuration.zh.md)
- [存储结构适配说明](docs/storage-layout-adaptation.zh.md)
- [Docker 部署指南](docs/docker-deployment.zh.md)
- [群晖部署指南](docs/synology-deployment.zh.md)
- [排错指南](docs/troubleshooting.zh.md)
- [面向 AI / 高级用户的改造入口](docs/customization-for-ai.zh.md)

## 项目结构

```text
lm073/
├── README.md
├── README.zh.md
├── app.py
├── requirements.txt
├── app/
├── config/
├── core/
├── design/
├── docker/
├── docs/
├── fixtures/
├── runtime/
├── scripts/
└── web/
```

## 关键文件

- Web 入口：[`app.py`](app.py)
- Flask 路由：[`app/views.py`](app/views.py)
- 登录逻辑：[`app/auth.py`](app/auth.py)
- 归档核心：[`core/archive_engine.py`](core/archive_engine.py)
- SQLite 结构：[`core/schema.sql`](core/schema.sql)
- 默认配置：[`config/app.example.json`](config/app.example.json)
- Runtime 重置脚本：[`scripts/reset_runtime.py`](scripts/reset_runtime.py)
- Web 页面资源：[`web/templates/base.html`](web/templates/base.html)
- Docker 模板：[`docker/docker-compose.yml`](docker/docker-compose.yml)

## 推荐部署方式

推荐的第一版部署方式是：

- 单 Flask 容器
- 一个 SQLite 数据库
- 群晖 `Task Scheduler` 负责 `scan` 和 `apply`
- 通过现有 Nginx 反向代理访问

## 安全边界

- `.fcpbundle` 永久忽略
- `*_common` 目录永久忽略
- 视频必须先被人工标记为 `approved` 才会归档
- PSD 必须先被人工标记为 `approved_delete` 才会删除
- 当前项目定位为局域网内使用

## 对开源用户的提示

- 你的 NAS 目录结构很可能和作者不同
- 根目录路径可以通过配置修改
- 匹配逻辑目前仍以代码规则为主，不是完全配置化
- 运行数据和 fixture 数据已经拆分管理
- 如果你的存储结构不同，请优先阅读：
  - [存储结构适配说明](docs/storage-layout-adaptation.zh.md)

## License

当前工作区快照里还没有加入开源协议文件。

如果你准备发布到 GitHub，建议在正式发布前补上。
