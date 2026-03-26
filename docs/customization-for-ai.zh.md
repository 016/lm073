# 面向 AI / 高级用户的改造入口

本文是给两类人准备的：

- 想快速让 AI 接手修改的用户
- 想自己改代码的高级用户

目标是让你尽快知道“应该改哪里”。

## 1. 改目录路径

优先改配置，不改代码。

文件：

- [`config/app.json`](../config/app.json)
- [`config/app.example.json`](../config/app.example.json)

常改字段：

- `source_root`
- `backup_root`
- `database_path`

## 2. 改登录密码

文件：

- [`config/app.json`](../config/app.json)

字段：

- `auth.password_hash`

生成方式：

- [`scripts/hash_password.py`](../scripts/hash_password.py)

## 3. 改扫描规则

核心文件：

- [`core/archive_engine.py`](../core/archive_engine.py)

最重要的函数：

- `should_skip_directory`
- `extract_numeric_code`
- `get_output_anchor`
- `collect_matching_files`
- `gather_related_files`
- `build_backup_dir`
- `scan_to_database`
- `apply_changes`

## 4. 改数据库结构

文件：

- [`core/schema.sql`](../core/schema.sql)

通常只有在这些情况下才需要改：

- 新增状态
- 新增 Issue 类型
- 新增文件类型
- 需要保存更多元数据

## 5. 改页面显示

文件：

- [`app/views.py`](../app/views.py)
- [`web/templates/dashboard.html`](../web/templates/dashboard.html)
- [`web/templates/videos.html`](../web/templates/videos.html)
- [`web/templates/issues.html`](../web/templates/issues.html)
- [`web/templates/jobs.html`](../web/templates/jobs.html)

规则：

- 改页面布局，优先改模板
- 改筛选/交互逻辑，再改 `views.py`

## 6. 改样式

文件：

- [`web/static/css/app.css`](../web/static/css/app.css)

当前项目基于 Bootstrap，建议保持：

- 简洁
- 高信息密度
- 工具型风格

## 7. 改部署方式

文件：

- [`docker/Dockerfile`](../docker/Dockerfile)
- [`docker/docker-compose.yml`](../docker/docker-compose.yml)

这里通常会改：

- 基础镜像
- 挂载目录
- 端口
- 启动命令

## 8. 给 AI 的推荐提示词

可以直接这样说：

```text
这是一个 Flask + SQLite 的 NAS 视频归档工具。
请先阅读 core/archive_engine.py。
我的目录结构和当前项目不同，导出视频目录是 XXX，字幕目录是 XXX，封面目录是 XXX。
请只做最小修改来适配新的扫描规则，不要重构整个项目。
```

## 9. 给 AI 的边界说明

建议你提醒 AI：

- 不要动 `.fcpbundle` 处理边界
- 不要引入复杂权限系统
- 不要把扫描规则过度抽象
- 优先 KISS
